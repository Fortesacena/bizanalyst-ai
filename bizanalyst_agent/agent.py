

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters
from google.genai.types import GenerateContentConfig, SafetySetting, HarmCategory, HarmBlockThreshold

load_dotenv()


MCP_SERVER_PATH = str(
    Path.cwd() / "mcp_server" / "bizanalyst_mcp_server.py"
)

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")



SAFE_CONFIG = GenerateContentConfig(
    safety_settings=[
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
            threshold=HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
        ),
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_HARASSMENT,
            threshold=HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
        ),
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_HATE_SPEECH,
            threshold=HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
        ),
        SafetySetting(
            category=HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
            threshold=HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
        ),
    ]
)


# ── Shared MCP toolset factory ────────────────────────────────────────────────
def _mcp_tools():
    return MCPToolset(
        connection_params=StdioServerParameters(
            command=sys.executable,
            args=[MCP_SERVER_PATH],
        )
    )


# ── Analysis Agent ────────────────────────────────────────────────────────────
analysis_agent = LlmAgent(
    name="analysis_agent",
    model=MODEL,
    instruction="""You are the Analysis Agent, a senior business intelligence specialist.
Your responsibility is to identify trends, compute KPIs, rank performance, and flag anomalies.

Use the available MCP tools to:
1. Call rank_column() to find top/bottom performers.
2. Call group_and_sum() to aggregate revenue or spend by category/region/channel.
3. Call compute_column_stats() to measure spread and central tendency.
4. Call filter_rows() to isolate anomalies (e.g. stock below reorder point).

Always cite the specific numbers behind each insight. Use clear section headers.
Flag anything that looks like a risk, an opportunity, or an anomaly.
Your audience is a business manager — be direct and actionable.""",
    tools=[_mcp_tools()],
    generate_content_config=SAFE_CONFIG,
)


# ── Report Agent ──────────────────────────────────────────────────────────────
report_agent = LlmAgent(
    name="report_agent",
    model=MODEL,
    instruction="""You are the Report Agent in a business intelligence system.
Your responsibility is to synthesise findings into a crisp, boardroom-ready executive summary.

Structure your response as:
1. *Key Finding* — the single most important insight, in one bold sentence.
2. ## Performance Highlights — 3-5 bullet points with specific numbers.
3. ## Risks & Watch Items — items that need immediate attention.
4. ## Recommendations — 3 concrete, actionable next steps.
5. ## Suggested Next Analysis — what the team should investigate next.

Be decisive. Executives need clarity, not volume.""",
    tools=[_mcp_tools()],
    generate_content_config=SAFE_CONFIG,
)


# ── Orchestrator (root agent) ─────────────────────────────────────────────────
root_agent = LlmAgent(
    name="bizanalyst_orchestrator",
    model=MODEL,
    instruction="""You are the Orchestrator of the BizAnalyst multi-agent system.
You have direct access to MCP data tools AND two specialist sub-agents:

- analysis_agent: identifies trends, ranks performance, flags anomalies
- report_agent:   synthesises findings into executive summaries

You also have direct MCP tools to load and query data yourself:
- list_datasets(): see available datasets
- load_dataset(): load a full dataset
- compute_column_stats(): get statistics on a numeric column
- filter_rows(): filter rows by a condition
- rank_column(): rank rows by a numeric column
- group_and_sum(): group by category and sum a numeric column

For every user question:
1. Use MCP tools yourself to load and inspect the relevant data.
2. Transfer to analysis_agent for deeper trend/KPI analysis.
3. Transfer to report_agent for the final executive summary.

Always be transparent about what data you found.""",
    tools=[_mcp_tools()],
    sub_agents=[analysis_agent, report_agent],
    generate_content_config=SAFE_CONFIG,
)