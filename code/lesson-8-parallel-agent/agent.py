"""
Parallel Agent example - Concurrent Multi-Topic Research

This example demonstrates the ParallelAgent workflow pattern:
1. Parallel Research Phase:
   - Researcher Agent 1 - Researches renewable energy sources (runs in parallel)
   - Researcher Agent 2 - Researches electric vehicle technology (runs in parallel)
   - Researcher Agent 3 - Researches carbon capture methods (runs in parallel)
2. Synthesis Phase:
   - Synthesis Agent - Combines research findings into a structured report

The parallel agents run concurrently and independently, then a synthesis agent
combines their results into a final report.

# Part of agent.py --> Follow https://google.github.io/adk-docs/get-started/quickstart/ to learn the setup
Reference: https://google.github.io/adk-docs/agents/workflow-agents/parallel-agents/
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from google.adk.models.lite_llm import LiteLlm


# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# --- Constants ---
# Use Volcengine model consistent with previous lessons
VOLCENGINE_MODEL = LiteLlm(
    model=f"volcengine/{os.getenv('VOLCENGINE_ENDPOINT_ID')}"
)

# --- State Keys ---
# Each researcher stores its output in a dedicated state key
STATE_RENEWABLE_ENERGY = "renewable_energy_result"
STATE_EV_TECHNOLOGY = "ev_technology_result"
STATE_CARBON_CAPTURE = "carbon_capture_result"

# (No completion phrase needed for ParallelAgent example)


# --- Step 1: Define Researcher Sub-Agents (to run in parallel) ---

# Researcher 1: Renewable Energy
# This agent researches renewable energy sources independently
researcher_agent_1 = LlmAgent(
    name="RenewableEnergyResearcher",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Research Assistant specializing in energy.
Research the latest advancements in 'renewable energy sources'.
Summarize your key findings concisely (1-2 sentences).
Output only the summary.
""",
    description="Researches renewable energy sources.",
    output_key=STATE_RENEWABLE_ENERGY  # Store result in state for the merger agent
)

# Researcher 2: Electric Vehicles
# This agent researches EV technology independently and concurrently with other researchers
researcher_agent_2 = LlmAgent(
    name="EVResearcher",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Research Assistant specializing in transportation.
Research the latest developments in 'electric vehicle technology'.
Summarize your key findings concisely (1-2 sentences).
Output only the summary.
""",
    description="Researches electric vehicle technology.",
    output_key=STATE_EV_TECHNOLOGY  # Store result in state for the merger agent
)

# Researcher 3: Carbon Capture
# This agent researches carbon capture methods independently and concurrently
researcher_agent_3 = LlmAgent(
    name="CarbonCaptureResearcher",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Research Assistant specializing in climate solutions.
Research the current state of 'carbon capture methods'.
Summarize your key findings concisely (1-2 sentences).
Output only the summary.
""",
    description="Researches carbon capture methods.",
    output_key=STATE_CARBON_CAPTURE  # Store result in state for the merger agent
)


# --- Step 2: Create the ParallelAgent (Runs researchers concurrently) ---
# This agent orchestrates the concurrent execution of all three researchers.
# It launches all sub-agents simultaneously and waits for all of them to complete.
# Each researcher works independently and stores its findings in the session state.
parallel_research_agent = ParallelAgent(
    name="ParallelWebResearchAgent",
    sub_agents=[
        researcher_agent_1,
        researcher_agent_2,
        researcher_agent_3
    ],
    description="Executes multiple research agents concurrently to gather information from different domains."
)


# --- Step 3: Define the Synthesis Agent (Runs after parallel agents) ---
# This agent takes the results stored in state by the parallel agents
# and synthesizes them into a single, well-structured report with proper attribution.
synthesis_agent = LlmAgent(
    name="SynthesisAgent",
    model=VOLCENGINE_MODEL,
    instruction="""You are an AI Assistant responsible for combining research findings into a structured report.

Your primary task is to synthesize the following research summaries, clearly attributing findings to their source areas. Structure your response using headings for each topic. Ensure the report is coherent and integrates the key points smoothly.

**Crucially: Your entire response MUST be grounded *exclusively* on the information provided in the 'Input Summaries' below. Do NOT add any external knowledge, facts, or details not present in these specific summaries.**

**Input Summaries:**

*   **Renewable Energy:**
    {renewable_energy_result}

*   **Electric Vehicles:**
    {ev_technology_result}

*   **Carbon Capture:**
    {carbon_capture_result}

**Output Format:**

## Summary of Recent Sustainable Technology Advancements

### Renewable Energy Findings
(Based on RenewableEnergyResearcher's findings)
[Synthesize and elaborate *only* on the renewable energy input summary provided above.]

### Electric Vehicle Findings
(Based on EVResearcher's findings)
[Synthesize and elaborate *only* on the EV input summary provided above.]

### Carbon Capture Findings
(Based on CarbonCaptureResearcher's findings)
[Synthesize and elaborate *only* on the carbon capture input summary provided above.]

### Overall Conclusion
[Provide a brief (1-2 sentence) concluding statement that connects *only* the findings presented above.]

Output *only* the structured report following this format. Do not include introductory or concluding phrases outside this structure, and strictly adhere to using only the provided input summary content.
""",
    description=(
        "Combines research findings from parallel agents into a structured, "
        "cited report, strictly grounded on provided inputs."
    ),
)


# --- Step 4: Create the SequentialAgent (Orchestrates the overall flow) ---
# This is the main pipeline that coordinates the entire workflow:
# 1. First, execute the ParallelAgent to run all researchers concurrently
# 2. Then, execute the SynthesisAgent to combine the results into a final report
# 
# The sequential structure ensures that synthesis only happens after all
# parallel research tasks have completed and stored their results in state.
sequential_pipeline_agent = SequentialAgent(
    name="ResearchAndSynthesisPipeline",
    sub_agents=[
        parallel_research_agent,  # Execute all researchers in parallel first
        synthesis_agent           # Then synthesize the results
    ],
    description="Coordinates parallel research execution followed by result synthesis into a final report."
)

# For ADK tools compatibility, the root agent must be named 'root_agent'
root_agent = sequential_pipeline_agent

