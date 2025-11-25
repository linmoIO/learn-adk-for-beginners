"""
Agent-as-Tool example.

Demonstrates wrapping a specialized LLM Agent as a tool
so that other Agents can explicitly invoke it.
Dependency: VOLCENGINE_ENDPOINT_ID in environment variables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.agent_tool import AgentTool

# Load environment variables from the root code/.env
_ENV_PATH = Path(__file__).resolve().parents[2] / '.env'
load_dotenv(_ENV_PATH)

_endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')

# A child Agent specializing in summarization
_summarizer_agent = LlmAgent(
    name="Summarizer",
    model=LiteLlm(model=f"volcengine/{_endpoint_id}" if _endpoint_id else "volcengine/ep-missing"),
    description="Specializes in concise summarization of input.",
    instruction=(
        "You are an efficient summarization assistant.\n"
        "- Compress the input into 1-2 concise English sentences.\n"
        "- Keep key information and avoid unnecessary expansion.\n"
    ),
)

# Wrap the Agent as a tool for upper-level Agents
summarizer_tool = AgentTool(agent=_summarizer_agent)
