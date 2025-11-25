"""
Agent Team example - Weather bot with greeting and farewell agents
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# Weather tool function
def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city (e.g., "New York", "London", "Tokyo").

    Returns:
        dict: A dictionary containing the weather information.
              Includes a 'status' key ('success' or 'error').
              If 'success', includes a 'report' key with weather details.
              If 'error', includes an 'error_message' key.
    """
    print(f"--- Tool: get_weather called for city: {city} ---")  # Log tool execution
    city_normalized = city.lower().replace(" ", "")  # Basic normalization

    # Mock weather database
    mock_weather_db = {
        "newyork": {"status": "success", "report": "The weather in New York is sunny with a temperature of 25°C."},
        "london": {"status": "success", "report": "It's cloudy in London with a temperature of 15°C."},
        "tokyo": {"status": "success", "report": "Tokyo is experiencing light rain and a temperature of 18°C."},
    }
    
    if city_normalized in mock_weather_db:
        return mock_weather_db[city_normalized]
    else:
        return {"status": "error", "error_message": f"Sorry, I don't have weather information for '{city}'."}


# Tools for sub-agents
def say_hello(name: Optional[str] = None) -> str:
    """Provides a simple greeting. If a name is provided, it will be used.

    Args:
        name (str, optional): The name of the person to greet. Defaults to a generic greeting if not provided.

    Returns:
        str: A friendly greeting message.
    """
    if name:
        greeting = f"Hello, {name}!"
        print(f"--- Tool: say_hello called with name: {name} ---")
    else:
        greeting = "Hello there!"  # Default greeting if name is None or not explicitly passed
        print(f"--- Tool: say_hello called without a specific name (name_arg_value: {name}) ---")
    return greeting


def say_goodbye() -> str:
    """Provides a simple farewell message to conclude the conversation."""
    print("--- Tool: say_goodbye called ---")
    return "Goodbye! Have a great day."


# Create specialized sub-agents
endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')

# Greeting Agent
greeting_agent = Agent(
    name="greeting_agent",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Handles user greetings, welcomes, and hello messages.",
    instruction=(
        "You are a friendly greeting specialist. "
        "When users say hello, hi, greet you, or similar, respond warmly and cheerfully. "
        "Use the 'say_hello' tool to generate the greeting. "
        "Keep responses brief and friendly. Answer in Chinese."
    ),
    tools=[say_hello],
)

# Farewell Agent
farewell_agent = Agent(
    name="farewell_agent",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Handles user farewells, goodbyes, and parting messages.",
    instruction=(
        "You are a friendly farewell specialist. "
        "When users say goodbye, bye, see you, or similar, respond warmly and wish them well. "
        "Use the 'say_goodbye' tool. "
        "Keep responses brief and friendly. Answer in Chinese."
    ),
    tools=[say_goodbye],
)

# Root Agent - coordinates the team
root_agent = Agent(
    name="weather_agent_v2",  # Give it a version name
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="The main coordinator agent. Handles weather requests and delegates greetings/farewells to specialists.",
    instruction=(
        "You are the main Weather Agent coordinating a team. Your primary responsibility is to provide weather information. "
        "Use the 'get_weather' tool ONLY for specific weather requests (e.g., 'weather in London'). "
        "You have specialized sub-agents: "
        "1. 'greeting_agent': Handles simple greetings like 'Hi', 'Hello'. Delegate to it for these. "
        "2. 'farewell_agent': Handles simple farewells like 'Bye', 'See you'. Delegate to it for these. "
        "Analyze the user's query. If it's a greeting, delegate to 'greeting_agent'. If it's a farewell, delegate to 'farewell_agent'. "
        "If it's a weather request, handle it yourself using 'get_weather'. "
        "For anything else, respond appropriately or state you cannot handle it. "
        "Answer in Chinese."
    ),
    tools=[get_weather],  # Root agent still needs the weather tool for its core task
    # Key change: Link the sub-agents here!
    sub_agents=[greeting_agent, farewell_agent],
)

# root agent（tl, search for weather) -> greeting_agent (say hello), farewell_agent (say goodbye)