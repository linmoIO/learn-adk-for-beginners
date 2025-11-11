"""
Loop Agent example - Iterative Document Improvement

This example demonstrates the LoopAgent workflow pattern:
1. Initial Writer Agent - Creates the first draft
2. Refinement Loop:
   - Critic Agent - Reviews the document and provides feedback
   - Refiner Agent - Improves the document based on feedback OR calls exit_loop

The loop continues until the critic indicates completion or max iterations reached.

Reference: https://google.github.io/adk-docs/agents/workflow-agents/loop-agents/
"""

# Part of agent.py --> Follow https://google.github.io/adk-docs/get-started/quickstart/ to learn the setup
import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import LoopAgent, LlmAgent, SequentialAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.tools.tool_context import ToolContext


# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# --- Constants ---
# LiteLlm model configuration for volcengine
VOLCENGINE_MODEL = LiteLlm(
    model=f"volcengine/{os.getenv('VOLCENGINE_ENDPOINT_ID')}"
)

# --- State Keys ---
STATE_CURRENT_DOC = "current_document"
STATE_CRITICISM = "criticism"

# Define the exact phrase the Critic should use to signal completion
COMPLETION_PHRASE = "No major issues found."


# --- Tool Definition ---
def exit_loop(tool_context: ToolContext):
    """Call this function ONLY when the critique indicates no further changes are needed,
    signaling the iterative process should end.
    
    Args:
        tool_context (ToolContext): The tool execution context containing agent information.
    
    Returns:
        dict: Empty dictionary (tools should return JSON-serializable output).
    """
    print(f"  [Tool Call] exit_loop triggered by {tool_context.agent_name}")
    tool_context.actions.escalate = True
    # Mark this tool response as final so LLM flow doesn't keep looping
    tool_context.actions.skip_summarization = True
    # Return empty dict as tools should typically return JSON-serializable output
    return {}


# --- Step 1: Initial Writer Agent (Runs ONCE at the beginning) ---
initial_writer_agent = LlmAgent(
    name="InitialWriterAgent",
    model=VOLCENGINE_MODEL,
    include_contents='none',
    instruction="""You are a Creative Writing Assistant tasked with starting a story.
Write the *first draft* of a short story (aim for 2-4 sentences).
Base the content *only* on the topic provided in the user's message. 
Try to introduce a specific element (like a character, a setting detail, or a starting action) to make it engaging.

Output *only* the story/document text. Do not add introductions or explanations.
""",
    description="Writes the initial document draft based on the topic, aiming for some initial substance.",
    output_key=STATE_CURRENT_DOC
)


# --- Step 2a: Critic Agent (Inside the Refinement Loop) ---
critic_agent_in_loop = LlmAgent(
    name="CriticAgent",
    model=VOLCENGINE_MODEL,
    include_contents='none',
    instruction=f"""You are a Constructive Critic AI reviewing a short document draft.

**Document to Review:**
```
{{{STATE_CURRENT_DOC}}}
```

**Acceptance checklist (ALL must be satisfied to be considered complete):**
- A named protagonist is introduced.
- A concrete setting with at least one sensory detail is present.
- There is a clear goal or tension/conflict driving the scene.
- At least one vivid image or specific action advances the scene.
- A closing beat implies consequence or the next step.
- Overall length is roughly 100–180 words (not just 1–2 short sentences).

**Task:**
- If ANY checklist item is missing or weak, provide 1–2 concise, actionable suggestions that directly fix the highest‑impact gaps (e.g., "Name the character and add a concrete goal", "Add a sensory detail about the setting"). Output only the critique text.
- ONLY IF every checklist item is satisfied, respond exactly with the phrase "{COMPLETION_PHRASE}" and nothing else.

Do not add meta explanations. Output only the critique OR the exact completion phrase.
""",
    description="Reviews the draft; outputs critique, or completion phrase when quality is sufficient.",
    output_key=STATE_CRITICISM
)


# --- Step 2b: Refiner Agent (Inside the Refinement Loop) ---
refiner_agent_in_loop = LlmAgent(
    name="RefinerAgent",
    model=VOLCENGINE_MODEL,
    include_contents='none',
    instruction=f"""You are a Creative Writing Assistant.

**Current Document:**
```
{{{STATE_CURRENT_DOC}}}
```
**Critique/Suggestions:**
{{{STATE_CRITICISM}}}

**Rules:**
- IF the critique text is exactly "{COMPLETION_PHRASE}":
  You MUST call the 'exit_loop' function. Do not output any text.
- ELSE (the critique contains actionable feedback):
  Revise the document to directly address the critique and satisfy the following checklist as much as possible in one pass:
  - Introduce a named protagonist.
  - Provide a concrete setting with at least one sensory detail.
  - Establish a clear goal or tension/conflict.
  - Include at least one vivid image or specific action that advances the scene.
  - End with a closing beat that implies consequence or the next step.
  - Aim for 100–180 words total; keep the language clear and engaging.

Constraints:
- Preserve any strong lines; add missing elements succinctly rather than restarting the story.
- Keep proper nouns consistent; avoid generic advice or meta commentary.
- Output only the refined document text.
""",
    description="Refines the document based on critique or exits the loop when complete.",
    tools=[exit_loop],
    output_key=STATE_CURRENT_DOC
)


# --- Step 2: Refinement Loop Agent ---
refinement_loop = LoopAgent(
    name="RefinementLoop",
    # Agent order is crucial: Critique first, then Refine/Exit
    sub_agents=[
        critic_agent_in_loop,
        refiner_agent_in_loop,
    ],
    max_iterations=5  # Limit loops
)

# --- Step 3: Overall Sequential Pipeline ---
# For ADK tools compatibility, the root agent must be named `root_agent`
root_agent = SequentialAgent(
    name="IterativeWritingPipeline",
    sub_agents=[
        initial_writer_agent,  # Run first to create initial doc
        refinement_loop        # Then run the critique/refine loop
    ],
    description="Writes an initial document and then iteratively refines it with critique using an exit tool."
)

