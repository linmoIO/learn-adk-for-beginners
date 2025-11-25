"""
Lesson 12: Custom Tools demo Agent.

- Covered tool types: Function, Agent-as-Tool, Long Running, Built-in (emulated), Third-Party (Volcengine)
- Note: VOLCENGINE_* environment variables in code/.env are optional.
  Set VOLCENGINE_ENDPOINT_ID (and VOLCENGINE_API_KEY) if you want to demo
  summarize (Agent-as-Tool) or real Volcengine calls. Without them, most tools
  still run using mocked implementations, and the summarize demo is skipped.
"""

import os
import sys
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from typing import List

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import InMemoryRunner
from google.genai import types

# Allow importing local 'tools' package when running as a script
_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

# Import tools from the sibling 'tools' package
from tools.function_tools import get_weather_report, analyze_sentiment
from tools.agent_as_tool import summarizer_tool
from tools.long_running_tools import generate_report, generate_report_async_compat
from tools.built_in_tools import exec_python, simple_rag
from tools.third_party_tools_volcengine import volc_chat, volc_embeddings


APP_NAME = "lesson-12-custom-tools"
USER_ID = "user1234"
SESSION_ID = "lesson12-session"


def build_agent() -> Agent:
    """Construct the demo Agent with all tool types registered.

    Loads environment variables from code/.env, builds a LiteLlm model
    referencing the Volcengine endpoint, and configures tool usage rules
    in the Agent's instruction.
    """
    env_path = Path(__file__).parent.parent / '.env'
    load_dotenv(env_path)

    endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')
    if not endpoint_id:
        print("[Warn] VOLCENGINE_ENDPOINT_ID is missing. Using a placeholder model name; calls may fail.")

    model = LiteLlm(model=f"volcengine/{endpoint_id if endpoint_id else 'ep-missing'}", temperature=0.6)

    instruction = (
        "You can call multiple tools. Follow these rules:\n"
        "- Weather queries: call get_weather_report(city). If error, politely ask for another city.\n"
        "- After providing weather, if user gives feedback: call analyze_sentiment(text) and briefly respond.\n"
        "- Prefix 'summarize:': pass the text after ':' to summarizer_tool.\n"
        "- Prefix 'long task:': parse topic and seconds, call generate_report or generate_report_async_compat.\n"
        "- Prefix 'run python:': call exec_python to evaluate the expression.\n"
        "- Prefix 'search docs:': call simple_rag to return relevant snippets.\n"
        "- Prefix 'volc chat:': call volc_chat to talk with Volcengine.\n"
        "- Prefix 'embed:': split by ';' and call volc_embeddings, then report vector dims.\n"
    )

    agent = Agent(
        name="custom_tools_demo_agent",
        model=model,
        instruction=instruction,
        description="Demonstrate Function / Agent-as-Tool / LongRunning / Built-in(emulated) / Third-Party tools",
        tools=[
            # Function Tools
            get_weather_report,
            analyze_sentiment,
            # Agent-as-Tool
            summarizer_tool,
            # Long Running Tools (two interfaces for comparison)
            generate_report,
            generate_report_async_compat,
            # Built-in (emulated)
            exec_python,
            simple_rag,
            # Third-Party (Volcengine Ark)
            volc_chat,
            volc_embeddings,
        ],
    )
    return agent


async def _async_demo() -> None:
    """Async variant: create session and iterate events in one event loop."""
    agent = build_agent()
    runner = InMemoryRunner(app_name=APP_NAME, agent=agent)
    await runner.session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )

    demos: List[str] = [
        # Function Tools: weather + sentiment
        "weather in London?",
        "That's good.",
        # Long Running
        "long task: topic=AI market trend; seconds=2",
        # Built-in (emulated)
        "run python: 2 + 40 / 5",
        "search docs: ADK tools long running",
        # Third-Party (Volcengine Ark, mocked)
        "volc chat: say good morning in English",
        "embed: hello world; generative AI; Volcengine",
    ]

    # Include Agent-as-Tool demo only when a Volcengine endpoint is configured
    if os.getenv('VOLCENGINE_ENDPOINT_ID'):
        demos.insert(2, "summarize: Generative AI improves complex tasks via tools and memory")

    for i, prompt in enumerate(demos, start=1):
        print("\n" + "=" * 80)
        print(f"[Case {i}] User: {prompt}")
        # Build content and run via async event generator API.
        content = types.Content(role='user', parts=[types.Part(text=prompt)])
        events_aiter = runner.run_async(
            user_id=USER_ID, session_id=SESSION_ID, new_message=content
        )

        print("--- Agent ---")
        final_text = None
        async for ev in events_aiter:
            if getattr(ev, "is_final_response", None) and ev.is_final_response():
                # Extract text from final response content
                try:
                    final_text = ev.content.parts[0].text
                except Exception:
                    final_text = str(getattr(ev, "content", ""))
        if final_text is not None:
            print(final_text)
        else:
            print("[No final response event emitted]")


def demo() -> None:
    """Entry point for running the async demo from a sync context."""
    asyncio.run(_async_demo())


if __name__ == "__main__":
    demo()
