"""
Advanced LLM Agent Examples
Demonstrates:
1. Dynamic Instructions (using state variables)
2. Multi-tool coordination
3. Temperature comparison
"""

import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import InMemoryRunner
from google.genai import types
from google.genai.types import GenerateContentConfig

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')


# Tool: Get population estimate
def get_population(city: str) -> str:
    """Get estimated population of a capital city.
    
    Args:
        city (str): The name of the capital city.
    
    Returns:
        str: Population estimate or error message.
    """
    print(f"--- Tool: get_population called for: {city} ---")
    
    population_data = {
        "paris": "2.2 million (city), 12.5 million (metro)",
        "tokyo": "14 million (city), 37.4 million (metro)",
        "ottawa": "1 million (city), 1.4 million (metro)",
        "washington, d.c.": "700,000 (city), 6.3 million (metro)",
        "berlin": "3.6 million (city), 6 million (metro)",
        "rome": "2.8 million (city), 4.3 million (metro)",
        "madrid": "3.3 million (city), 6.7 million (metro)",
        "london": "9 million (city), 14.3 million (metro)",
        "beijing": "21.5 million (city), 24 million (metro)",
        "new delhi": "32.9 million (metro area)",
    }
    
    city_normalized = city.lower().strip()
    if city_normalized in population_data:
        result = population_data[city_normalized]
        print(f"--- Tool: Found population: {result} ---")
        return result
    else:
        error = f"Sorry, I don't have population data for {city}."
        print(f"--- Tool: {error} ---")
        return error


# Tool: Get country info
def get_country_info(country: str) -> dict:
    """Get comprehensive information about a country.
    
    Args:
        country (str): The name of the country.
    
    Returns:
        dict: Country information including capital, language, currency.
    """
    print(f"--- Tool: get_country_info called for: {country} ---")
    
    country_db = {
        "france": {
            "capital": "Paris",
            "language": "French",
            "currency": "Euro (EUR)",
            "continent": "Europe"
        },
        "japan": {
            "capital": "Tokyo",
            "language": "Japanese",
            "currency": "Yen (JPY)",
            "continent": "Asia"
        },
        "canada": {
            "capital": "Ottawa",
            "language": "English, French",
            "currency": "Canadian Dollar (CAD)",
            "continent": "North America"
        },
    }
    
    country_normalized = country.lower().strip()
    if country_normalized in country_db:
        info = country_db[country_normalized]
        print(f"--- Tool: Found info: {info} ---")
        return info
    else:
        return {"error": f"No information found for {country}"}


# Example 1: Agent with Dynamic Instructions (using state variables)
dynamic_instruction_agent = Agent(
    name="dynamic_instruction_agent",
    description="Agent that uses state variables in instructions.",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    # Instructions can reference state variables using {var} syntax
    instruction="""You are a personalized geography assistant.

User Preferences (from state):
- Language preference: {language_preference?}
- Detail level: {detail_level?}

Use the 'get_country_info' tool to provide comprehensive country information.

If language_preference is set to 'formal', use formal language.
If language_preference is set to 'casual', use casual, friendly language.

If detail_level is 'brief', keep responses short.
If detail_level is 'detailed', provide comprehensive information.""",
    tools=[get_country_info],
    output_key="country_response",
)


# Example 2: Multi-tool Agent with Complex Instructions
comprehensive_agent = Agent(
    name="comprehensive_geography_agent",
    description="Provides comprehensive geographical information using multiple tools.",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.5,
    ),
    instruction="""You are an expert geography assistant with access to multiple tools.

You have two tools:
1. 'get_country_info': Get country data (capital, language, currency, continent)
2. 'get_population': Get population estimates for capital cities

Use both tools when needed to provide complete information.
Organize data clearly using bullet points.
Respond in the same language as the user's query.
""",
    tools=[get_country_info, get_population],
    generate_content_config=GenerateContentConfig(
        temperature=0.5,
        max_output_tokens=300,
    ),
    output_key="comprehensive_response",
)


# Example 3: Comparison Agent - Shows impact of temperature
def create_temperature_agent(temp_value: float, agent_name: str):
    """Factory function to create agents with different temperatures.
    
    Args:
        temp_value (float): Temperature value (0.0-1.0)
        agent_name (str): Name for the agent
    
    Returns:
        Agent: Configured agent
    """
    return Agent(
        name=agent_name,
        description=f"Geography agent with temperature={temp_value}",
        model=LiteLlm(
            model=f"volcengine/{endpoint_id}",
            temperature=temp_value,
        ),
        instruction="""You are a geography assistant.
Use 'get_country_info' to answer questions about countries.
Be informative and engaging.""",
        tools=[get_country_info],
        generate_content_config=GenerateContentConfig(
            temperature=temp_value,
            max_output_tokens=200,
        ),
    )


# Test function
async def test_advanced_features():
    """Test advanced agent features."""
    print("\n" + "=" * 70)
    print("  Advanced LLM Agent Features Demo")
    print("=" * 70)
    
    app_name = "advanced_lesson_5"
    user_id = "test_user"
    
    # Test 1: Dynamic Instructions with State
    print("\n" + "-" * 70)
    print("Test 1: Dynamic Instructions (State Variables)")
    print("-" * 70)
    
    runner1 = InMemoryRunner(agent=dynamic_instruction_agent, app_name=app_name)
    session1 = await runner1.session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        state={
            "language_preference": "casual",
            "detail_level": "brief"
        }
    )
    
    print("\nState Set: language_preference='casual', detail_level='brief'")
    print("Query: Tell me about France\n")
    
    content = types.Content(role='user', parts=[types.Part.from_text(text="Tell me about France")])
    response_text = ""
    async for event in runner1.run_async(user_id=user_id, session_id=session1.id, new_message=content):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    response_text += part.text
    
    print("Response:")
    print("-" * 70)
    print(response_text)
    print("-" * 70)
    
    # Test 2: Multi-tool Comprehensive Agent
    print("\n" + "-" * 70)
    print("Test 2: Multi-Tool Comprehensive Agent")
    print("-" * 70)
    
    runner2 = InMemoryRunner(agent=comprehensive_agent, app_name=app_name)
    
    queries = [
        "Tell me about Japan",
        "What's the population of Tokyo?",
        "Give me complete information about Canada including its capital's population"
    ]
    
    for idx, query in enumerate(queries):
        print(f"\n>>> Query {idx + 1}: {query}")
        
        session2 = await runner2.session_service.create_session(app_name=app_name, user_id=user_id)
        content = types.Content(role='user', parts=[types.Part.from_text(text=query)])
        
        response_text = ""
        async for event in runner2.run_async(user_id=user_id, session_id=session2.id, new_message=content):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        response_text += part.text
        
        print("<<< Response:")
        print("-" * 70)
        print(response_text)
        print("-" * 70)
    
    # Test 3: Temperature Comparison
    print("\n" + "-" * 70)
    print("Test 3: Temperature Comparison (0.0 vs 0.5 vs 1.0)")
    print("-" * 70)
    print("Note: Lower temperature = more deterministic, Higher = more creative\n")
    
    temperatures = [0.0, 0.5, 1.0]
    query = "Describe France in an interesting way"
    
    for idx, temp in enumerate(temperatures):
        temp_name = str(temp).replace('.', '_')
        agent = create_temperature_agent(temp, f"temp_{temp_name}_agent")
        runner = InMemoryRunner(agent=agent, app_name=app_name)
        
        session_temp = await runner.session_service.create_session(app_name=app_name, user_id=user_id)
        
        print(f">>> Temperature = {temp}")
        print(f">>> Query: {query}")
        
        content = types.Content(role='user', parts=[types.Part.from_text(text=query)])
        
        response_text = ""
        async for event in runner.run_async(user_id=user_id, session_id=session_temp.id, new_message=content):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        response_text += part.text
        
        print("<<< Response:")
        print("-" * 70)
        print(response_text)
        print("-" * 70)
    
    # Summary
    print("\n" + "=" * 70)
    print("Advanced Features Summary:")
    print("=" * 70)
    print("""
1. Dynamic Instructions:
   - Use {variable?} syntax to insert state values
   - Enables personalization based on user preferences
   - The '?' makes it optional (won't error if missing)

2. Multi-Tool Coordination:
   - Agents can use multiple tools together
   - LLM decides which tools to call based on instructions
   - Can chain tool calls for comprehensive responses

3. Temperature Control:
   - 0.0: Most deterministic, consistent responses
   - 0.5: Balanced creativity and consistency
   - 1.0: Most creative, varied responses

4. Generation Config:
   - max_output_tokens: Control response length
   - top_p, top_k: Fine-tune sampling behavior
   - Override model defaults for specific use cases
""")


def main():
    """Synchronous wrapper for async main"""
    asyncio.run(test_advanced_features())

if __name__ == "__main__":
    main()

