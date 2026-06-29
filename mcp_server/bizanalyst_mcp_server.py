"""
BizAnalyst MCP Server
---------------------
Exposes business data tools via the Model Context Protocol (MCP).
Agents connect to this server using ADK's McpToolset to load,
query, and compute statistics on business datasets.

Run standalone:
    python mcp_server/bizanalyst_mcp_server.py

The server communicates over stdio, which ADK uses by default
when launching it as a subprocess.
"""

import csv
import json
import os
import statistics
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# ── Server instance ───────────────────────────────────────────────────────────
mcp = FastMCP("BizAnalyst Data Server")

# Resolve the data directory relative to this file
DATA_DIR = Path(__file__).parent.parent / "data"


# ── Helper ────────────────────────────────────────────────────────────────────
def _load_csv(filename: str) -> list[dict]:
    """Load a CSV file from the data directory and return list of row dicts."""
    filepath = DATA_DIR / filename
    if not filepath.exists():
        raise FileNotFoundError(f"Dataset not found: {filename}")
    with open(filepath, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ── Tools ─────────────────────────────────────────────────────────────────────

@mcp.tool()
def list_datasets() -> str:
    """
    List all available business datasets on the server.
    Returns a JSON array of dataset names (without .csv extension).
    """
    datasets = [f.stem for f in DATA_DIR.glob("*.csv")]
    return json.dumps({"datasets": datasets})


@mcp.tool()
def load_dataset(dataset_name: str) -> str:
    """
    Load a full business dataset and return it as JSON.

    Args:
        dataset_name: Name of the dataset to load (e.g. 'sales', 'marketing', 'inventory').

    Returns:
        JSON string with 'columns', 'row_count', and 'rows' fields.
    """
    rows = _load_csv(f"{dataset_name}.csv")
    if not rows:
        return json.dumps({"error": f"Dataset '{dataset_name}' is empty."})
    return json.dumps({
        "dataset": dataset_name,
        "columns": list(rows[0].keys()),
        "row_count": len(rows),
        "rows": rows,
    })


@mcp.tool()
def compute_column_stats(dataset_name: str, column_name: str) -> str:
    """
    Compute descriptive statistics for a numeric column in a dataset.

    Args:
        dataset_name: Name of the dataset (e.g. 'sales').
        column_name:  Name of the numeric column (e.g. 'revenue').

    Returns:
        JSON with min, max, mean, median, stdev, and sum.
    """
    rows = _load_csv(f"{dataset_name}.csv")
    try:
        values = [float(row[column_name]) for row in rows if row.get(column_name)]
    except (KeyError, ValueError) as e:
        return json.dumps({"error": f"Cannot parse column '{column_name}': {e}"})

    if not values:
        return json.dumps({"error": "No numeric values found."})

    result = {
        "dataset": dataset_name,
        "column": column_name,
        "count": len(values),
        "min": min(values),
        "max": max(values),
        "mean": round(statistics.mean(values), 2),
        "median": round(statistics.median(values), 2),
        "stdev": round(statistics.stdev(values), 2) if len(values) > 1 else 0,
        "sum": round(sum(values), 2),
    }
    return json.dumps(result)


@mcp.tool()
def filter_rows(dataset_name: str, column_name: str, operator: str, value: str) -> str:
    """
    Filter dataset rows by a column condition.

    Args:
        dataset_name: Name of the dataset.
        column_name:  Column to filter on.
        operator:     One of: 'eq', 'neq', 'gt', 'lt', 'gte', 'lte', 'contains'.
        value:        Value to compare against (as string; numeric columns auto-cast).

    Returns:
        JSON with matching rows and count.
    """
    rows = _load_csv(f"{dataset_name}.csv")
    matched = []

    for row in rows:
        cell = row.get(column_name, "")
        try:
            cell_num = float(cell)
            val_num  = float(value)
            is_numeric = True
        except ValueError:
            is_numeric = False

        match = False
        if operator == "eq":
            match = (cell_num == val_num) if is_numeric else (cell == value)
        elif operator == "neq":
            match = (cell_num != val_num) if is_numeric else (cell != value)
        elif operator == "gt"  and is_numeric: match = cell_num >  val_num
        elif operator == "lt"  and is_numeric: match = cell_num <  val_num
        elif operator == "gte" and is_numeric: match = cell_num >= val_num
        elif operator == "lte" and is_numeric: match = cell_num <= val_num
        elif operator == "contains": match = value.lower() in cell.lower()

        if match:
            matched.append(row)

    return json.dumps({
        "dataset": dataset_name,
        "filter": f"{column_name} {operator} {value}",
        "match_count": len(matched),
        "rows": matched,
    })


@mcp.tool()
def rank_column(dataset_name: str, column_name: str, top_n: int = 5, ascending: bool = True) -> str:
    """
    Rank rows by a numeric column and return the top N.

    Args:
        dataset_name: Name of the dataset.
        column_name:  Numeric column to rank by.
        top_n:        How many rows to return (default 5).
        ascending:    If True, return lowest values first (default False = highest first).

    Returns:
        JSON with ranked rows.
    """
    rows = _load_csv(f"{dataset_name}.csv")
    try:
        ranked = sorted(rows, key=lambda r: float(r.get(column_name, 0)), reverse=not ascending)
    except ValueError as e:
        return json.dumps({"error": str(e)})

    return json.dumps({
        "dataset": dataset_name,
        "ranked_by": column_name,
        "ascending": ascending,
        "top_n": top_n,
        "rows": ranked[:top_n],
    })


@mcp.tool()
def group_and_sum(dataset_name: str, group_column: str, sum_column: str) -> str:
    """
    Group dataset by a categorical column and sum a numeric column per group.

    Args:
        dataset_name:  Name of the dataset.
        group_column:  Categorical column to group by (e.g. 'region', 'category').
        sum_column:    Numeric column to sum within each group (e.g. 'revenue').

    Returns:
        JSON with group totals sorted descending.
    """
    rows = _load_csv(f"{dataset_name}.csv")
    totals: dict[str, float] = {}

    for row in rows:
        key = row.get(group_column, "Unknown")
        try:
            totals[key] = totals.get(key, 0.0) + float(row.get(sum_column, 0))
        except ValueError:
            pass

    sorted_totals = sorted(totals.items(), key=lambda x: x[1], reverse=True)
    return json.dumps({
        "dataset": dataset_name,
        "group_by": group_column,
        "sum_of": sum_column,
        "results": [{"group": k, "total": round(v, 2)} for k, v in sorted_totals],
    })


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
