"""
LLM Agent Configuration - Capital City Information Agent
Demonstrates core LLM Agent features from official ADK documentation:
1. Agent Identity (name, description, model)
2. Instructions (instruction)
3. Tools (tools)
4. Advanced Configuration (generate_content_config)
5. Data Structuring (input_schema, output_schema, output_key)

Reference: https://google.github.io/adk-docs/agents/llm-agents/
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.genai.types import GenerateContentConfig
from pydantic import BaseModel, Field

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)


# Tool function: Get capital city
def get_capital_city(country: str) -> str:
    """Retrieves the capital city of a given country.
    
    Args:
        country (str): The name of the country (e.g., "France", "Japan", "Canada").
    
    Returns:
        str: The capital city name, or an error message if not found.
    """
    print(f"--- Tool: get_capital_city called for country: {country} ---")
    
    # Mock database of countries and their capitals
    capital_database = {
        "france": "Paris",
        "japan": "Tokyo",
        "canada": "Ottawa",
        "united states": "Washington, D.C.",
        "germany": "Berlin",
        "italy": "Rome",
        "spain": "Madrid",
        "united kingdom": "London",
        "china": "Beijing",
        "india": "New Delhi",
    }
    
    country_normalized = country.lower().strip()
    if country_normalized in capital_database:
        capital = capital_database[country_normalized]
        print(f"--- Tool: Found capital: {capital} ---")
        return capital
    else:
        error_msg = f"Sorry, I couldn't find the capital for {country}."
        print(f"--- Tool: {error_msg} ---")
        return error_msg


# Schemas using Pydantic BaseModel (Python ADK requirement)
class CountryInput(BaseModel):
    """Input schema for country information queries."""
    country: str = Field(description="The country to get information about.")


class CapitalInfo(BaseModel):
    """Structured output containing capital city information."""
    country: str = Field(description="The country name")
    capital: str = Field(description="The capital city of the country")
    confidence: str = Field(description="Confidence level: high, medium, or low")


# Agent 1: Basic LLM Agent with Tools
# Demonstrates: name, description, model, instruction, tools
endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')

basic_capital_agent = Agent(
    # Identity: Define what the agent is
    name="basic_capital_agent",
    description="Answers user questions about the capital city of a given country.",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    
    # Instructions: Guide the agent's behavior
    instruction="""You are a helpful geography assistant specializing in capital cities.

Your task:
1. Identify the country name from the user's query.
2. Use the 'get_capital_city' tool to find the capital.
3. Respond clearly and conversationally to the user.

Examples:
- User: "What's the capital of France?"
- You: "The capital of France is Paris."

Be friendly and informative. Respond in the same language as the user's query.""",
    
    # Tools: Equip the agent with capabilities
    tools=[get_capital_city],
)


# Agent 2: Agent with Generate Content Config
# Demonstrates: generate_content_config for controlling LLM generation
configured_capital_agent = Agent(
    name="configured_capital_agent",
    description="Capital city agent with controlled generation parameters.",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.3,  # Lower temperature for more consistent output
    ),
    instruction="""You are a precise geography assistant.
Use the 'get_capital_city' tool to provide accurate capital city information.
Keep responses concise and factual. Respond in the same language as the user's query.""",
    tools=[get_capital_city],
    
    generate_content_config=GenerateContentConfig(
        temperature=0.3,
        max_output_tokens=150,
        top_p=0.8,
        top_k=20,
    ),
)


# Agent 3: Agent with Input and Output Schema (NO TOOLS)
# Note: output_schema prevents tool use (per official docs)
structured_capital_agent = Agent(
    name="structured_capital_agent",
    description="Returns capital city information in a structured JSON format using LLM knowledge.",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.5,
    ),
    instruction="""You are a geography data provider.

Respond ONLY with a JSON object matching the exact output schema.
Use your built-in knowledge to determine the capital and assess confidence.

Set confidence to:
- "high" if you are very confident about the capital
- "medium" if you are somewhat confident  
- "low" if you are not sure

Do not use any tools. Use your knowledge directly.""",
    
    # Data Structuring: input/output schemas
    input_schema=CountryInput,
    output_schema=CapitalInfo,
    output_key="capital_info",
)


# Agent 4: Agent with Output Key (no output schema)
# Demonstrates: output_key for storing results in session state
stateful_capital_agent = Agent(
    name="stateful_capital_agent",
    description="Stores capital city responses in session state.",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    instruction="""You are a friendly geography assistant.
Use the 'get_capital_city' tool to answer questions about capitals.
Provide conversational, helpful responses. Respond in the same language as the user's query.""",
    tools=[get_capital_city],
    
    output_key="last_capital_response",
)


# Root Agent: Coordinator that routes to different agents
# This allows testing all 4 agents through intelligent routing
root_agent = Agent(
    name="lesson5_coordinator",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Main coordinator for Lesson 5 - routes queries to specialized capital city agents.",
    instruction="""You are the Lesson 5 Coordinator Agent managing a team of 4 specialized agents, each demonstrating different LLM Agent configuration features.

When users greet you or ask about capabilities, introduce your team:

"Hello! I am the Lesson 5 Coordinator. I manage 4 specialized capital query agents, each demonstrating different configurations:

1. Basic Agent (basic_capital_agent)
   - Features: Uses tools, conversational responses
   - How to use: Say 'use agent 1' or 'basic agent'
   - Example: 'Use agent 1: What is the capital of France?'

2. Configured Agent (configured_capital_agent)
   - Features: Low temperature, concise and precise
   - How to use: Say 'use agent 2' or 'configured agent'
   - Example: 'Use agent 2: What is Canada's capital?'

3. Structured Agent (structured_capital_agent)
   - Features: Returns JSON format, uses LLM knowledge (no tools)
   - How to use: Say 'use agent 3' or 'structured agent'
   - Example: 'Use agent 3: {"country": "Germany"}'

4. Stateful Agent (stateful_capital_agent)
   - Features: Stores conversation history, multi-turn support
   - How to use: Say 'use agent 4' or 'stateful agent'
   - Example: 'Use agent 4: What is Spain's capital?'

Please specify which agent you want to use!"

---

Routing Rules:
1. Greeting/capability questions -> Answer directly (no delegation)
2. User says 'agent 1' or 'basic' -> Delegate to 'basic_capital_agent'
3. User says 'agent 2' or 'configured' -> Delegate to 'configured_capital_agent'
4. User says 'agent 3' or 'structured' -> Delegate to 'structured_capital_agent'
5. User says 'agent 4' or 'stateful' -> Delegate to 'stateful_capital_agent'
6. No agent specified -> Ask user to specify which agent to use

Important:
- Answer greetings and introductions directly without delegation
- Users MUST explicitly specify which agent to use
- If no agent is specified, ask: "Please specify which agent (1-4) you want to use"
- Always respond in the same language as the user's query""",
    
    # Link all 4 agents as sub-agents
    sub_agents=[
        basic_capital_agent,
        configured_capital_agent,
        structured_capital_agent,
        stateful_capital_agent,
    ],
)

