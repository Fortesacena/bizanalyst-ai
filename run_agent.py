"""
run_agent.py — Interactive CLI for BizAnalyst AI
-------------------------------------------------
Run this if you want a simple terminal interface instead of adk web.

Usage:
    python run_agent.py

The script starts an interactive loop. Type your business question,
press Enter, and the multi-agent pipeline runs.
Type 'quit' or 'exit' to stop.
"""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Verify API key before anything else
api_key = os.getenv("GROQ_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("\n❌  Missing API key!")
    print("    1. Copy .env.example to .env")
    print("    2. Add your GROQ_API_KEY from https://console.groq.com\n")
    sys.exit(1)

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai.types import Content, Part

from bizanalyst_agent.agent import root_agent

# ── Session setup ─────────────────────────────────────────────────────────────
SESSION_SERVICE = InMemorySessionService()
APP_NAME        = "bizanalyst_ai"
USER_ID         = "analyst_user"
SESSION_ID      = "session_001"

runner = Runner(
    agent=root_agent,
    app_name=APP_NAME,
    session_service=SESSION_SERVICE,
)


async def setup_session():
    await SESSION_SERVICE.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )


async def ask(question: str) -> str:
    """Send a question to the agent pipeline and return the final response."""
    message = Content(role="user", parts=[Part(text=question)])
    final_response = ""

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=SESSION_ID,
        new_message=message,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response = event.content.parts[0].text
    return final_response


async def main():
    await setup_session()

    print("\n" + "═" * 60)
    print("  BizAnalyst AI — Multi-Agent Business Intelligence")
    print("  Powered by Google ADK + Groq + MCP")
    print("═" * 60)
    print("  Datasets available: sales, marketing, inventory")
    print("  Type 'quit' to exit\n")
    print("  Example questions:")
    print("  - What are the top revenue trends this year?")
    print("  - Which marketing channel has the best ROI?")
    print("  - Are there any inventory risks I should know about?")
    print("  - Give me a full business health report")
    print("═" * 60 + "\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not question:
            continue
        if question.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        print("\nAnalysing...\n")
        response = await ask(question)
        print(f"BizAnalyst:\n{response}\n")
        print("─" * 60 + "\n")


if _name_ == "_main_":
    asyncio.run(main())