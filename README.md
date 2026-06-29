# BizAnalyst AI — Multi-Agent Business Intelligence System

> **Kaggle AI Agents Capstone — Agents for Business track**
> Built with Google ADK · Gemini · MCP · Python

---

## What it does

BizAnalyst AI is a multi-agent system that answers business intelligence questions in natural language. You ask a question like *"Which marketing channel has the best ROI?"* and a pipeline of four specialized agents collaborates to load the relevant data, compute KPIs, and deliver a boardroom-ready executive summary.

---

## Architecture

```
User Question
     │
     ▼
┌─────────────────────────────────────────────────┐
│  Orchestrator (root_agent)                       │
│  google.adk LlmAgent — gemini-2.0-flash          │
│  Routes questions to specialist sub-agents       │
└──────┬──────────────┬──────────────┬─────────────┘
       │              │              │
       ▼              ▼              ▼
┌──────────┐   ┌──────────┐   ┌──────────┐
│  Data    │   │ Analysis │   │  Report  │
│  Agent   │   │  Agent   │   │  Agent   │
│          │   │          │   │          │
│Loads &   │   │Trends,   │   │Executive │
│queries   │   │KPIs,     │   │summary + │
│datasets  │   │anomalies │   │recommend │
└────┬─────┘   └────┬─────┘   └────┬─────┘
     │              │              │
     └──────────────┴──────────────┘
                    │
                    ▼ (MCP stdio)
     ┌──────────────────────────────┐
     │   BizAnalyst MCP Server      │
     │   FastMCP — bizanalyst_mcp   │
     │                              │
     │  Tools exposed:              │
     │  • list_datasets()           │
     │  • load_dataset()            │
     │  • compute_column_stats()    │
     │  • filter_rows()             │
     │  • rank_column()             │
     │  • group_and_sum()           │
     └──────────────────────────────┘
                    │
                    ▼
            data/  (CSV files)
            ├── sales.csv
            ├── marketing.csv
            └── inventory.csv
```

### Key concepts demonstrated (per evaluation rubric)

| Concept | Where |
|---|---|
| **Multi-agent system (ADK)** | `bizanalyst_agent/agent.py` — 4 LlmAgents with sub-agent delegation |
| **MCP Server** | `mcp_server/bizanalyst_mcp_server.py` — FastMCP server with 6 tools |
| **Security** | API key in `.env` only; `.gitignore` prevents accidental commit |
| **Deployability** | `adk web` one-command launch; standard Python project |
| **Agent skills** | Each agent has a focused `instruction=` defining its skill set |

---

## Project structure

```
bizanalyst_adk/
├── bizanalyst_agent/
│   ├── __init__.py          ← ADK package marker
│   └── agent.py             ← All 4 agents defined here
├── mcp_server/
│   └── bizanalyst_mcp_server.py   ← MCP server (6 data tools)
├── data/
│   ├── sales.csv            ← 12 months of revenue data
│   ├── marketing.csv        ← 6 channel marketing data
│   └── inventory.csv        ← 6 SKU inventory data
├── run_agent.py             ← CLI runner (alternative to adk web)
├── requirements.txt
├── .env.example             ← Copy this to .env
├── .env                     ← YOUR KEY (never committed)
├── .gitignore
└── README.md
```

---

## Setup in VS Code

### Prerequisites
- Python 3.10 or higher
- A free Google AI Studio API key from [aistudio.google.com/apikey](https://aistudio.google.com/apikey)

### Step-by-step

**1. Open the project**
```
VS Code → File → Open Folder → select bizanalyst_adk/
```

**2. Create and activate a virtual environment** (VS Code terminal, Ctrl+`)
```bash
python -m venv .venv

# Windows:
.venv\Scripts\activate

# Mac/Linux:
source .venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Add your API key**
```bash
cp .env.example .env
```
Open `.env` and replace `your_google_api_key_here` with your real key.

**5. Run the app**

Option A — ADK Web UI (recommended, shows agent activity visually):
```bash
adk web bizanalyst_agent/
```
Then open [http://localhost:8000](http://localhost:8000)

Option B — Terminal CLI:
```bash
python run_agent.py
```

---

## Example questions to ask

- *"What are the top revenue trends this year?"*
- *"Which marketing channel has the best ROI?"*
- *"Are there any inventory risks I should know about?"*
- *"Which product has the highest margin?"*
- *"Give me a full business health report"*
- *"Compare North vs South region revenue"*

---

## Datasets included

| Dataset | Rows | Columns |
|---|---|---|
| sales.csv | 12 months | month, revenue, units, region, category |
| marketing.csv | 6 channels | channel, spend, leads, conversions, cac |
| inventory.csv | 6 SKUs | product, stock, reorder_point, turnover_rate, margin_pct |

---

## Security notes

- Your API key lives only in `.env` — never in any Python file
- `.env` is listed in `.gitignore` and will not be committed to GitHub
- The MCP server runs as a local subprocess — no external network calls for data

---

## License
MIT
