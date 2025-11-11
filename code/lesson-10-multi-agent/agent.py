"""
Lesson 10: Multi-Agent - Human-in-the-Loop Approval Workflow

This example follows the official ADK Human-in-the-Loop pattern:
1) Prepare approval request details
2) Request human approval via a function tool
3) Process decision based on the human response

Reference: https://google.github.io/adk-docs/agents/multi-agents/#human-in-the-loop-pattern
"""

import os
from pathlib import Path
from dotenv import load_dotenv

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.models.lite_llm import LiteLlm


# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# --- Configuration ---
VOLCENGINE_MODEL = LiteLlm(
    model=f"volcengine/{os.getenv('VOLCENGINE_ENDPOINT_ID')}"
)

# --- State Keys ---
STATE_APPROVAL_REQUEST = "approval_request"       # JSON string with {"amount": number, "reason": string}
STATE_HUMAN_DECISION = "human_decision"           # "approved" | "rejected"


def external_approval_tool(amount: float, reason: str) -> str:
    """
    Simulates a human approval step by returning a decision string.

    Args:
        amount (float): The requested approval amount.
        reason (str): The reason for the approval request.

    Returns:
        str: "approved" or "rejected" to simulate a human decision.

    Note:
        This is a demo placeholder. In a real integration, this function would
        send the request to an external system for human review and wait for a
        response before returning the decision.
    """
    try:
        # Simple demo policy: small requests are approved, larger ones rejected.
        amt = float(amount)
        _ = reason.strip()  # ensure 'reason' is used
        return "approved" if amt <= 1000 else "rejected"
    except (ValueError, TypeError, AttributeError):
        # If parsing fails, reject by default for safety.
        return "rejected"

 
prepare_request = LlmAgent(
    name="PrepareApproval",
    model=VOLCENGINE_MODEL,
    description="Prepares the approval request details based on user input",
    instruction=(
        "You are a request preparer. Read the user's message and extract two fields: "
        "(1) amount (number) and (2) reason (short text). "
        "Output ONLY a compact JSON object with keys 'amount' and 'reason'. "
        "Store it in state['approval_request']."
    ),
    output_key=STATE_APPROVAL_REQUEST
)


request_approval = LlmAgent(
    name="RequestHumanApproval",
    model=VOLCENGINE_MODEL,
    description="Requests a human approval decision via external_approval_tool",
    instruction=(
        "You are the approval requester. Input JSON below:\n{approval_request}\n"
        "Parse out 'amount' and 'reason', then CALL the tool 'external_approval_tool' "
        "with arguments (amount, reason). Output ONLY the returned decision string: "
        "'approved' or 'rejected'. Store it in state['human_decision']."
    ),
    tools=[external_approval_tool],
    output_key=STATE_HUMAN_DECISION
)


process_decision = LlmAgent(
    name="ProcessDecision",
    model=VOLCENGINE_MODEL,
    description="Processes the decision and informs the user",
    instruction=(
        "You are the decision processor. Decision: {human_decision}. "
        "If it is 'approved', inform the user that the request is approved and state the next step. "
        "If it is 'rejected', inform the user that the request is rejected and suggest what to do next. "
        "Keep the response concise. Answer in Chinese."
    )
)


root_agent = SequentialAgent(
    name="HumanApprovalWorkflow",
    description="Sequential workflow: prepare -> request human approval -> process decision",
    sub_agents=[
        prepare_request,
        request_approval,
        process_decision,
    ]
)

