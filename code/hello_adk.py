"""
ADK Hello World Example
Using Volcengine (火山引擎) Doubao model via LiteLLM
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import InMemoryRunner


def main():
    # Load environment variables
    env_path = Path(__file__).parent / '.env'
    load_dotenv(env_path)
    
    print("🤖 ADK with Volcengine (Doubao) Example")
    print("=" * 50)
    
    # Get endpoint ID from environment
    endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')
    
    if not endpoint_id:
        print("❌ Error: VOLCENGINE_ENDPOINT_ID not found in .env file")
        print("Please set your Volcengine endpoint ID in .env file")
        return
    
    # Create Agent with Volcengine model
    agent = Agent(
        name="volcengine_agent",
        model=LiteLlm(
            model=f"volcengine/{endpoint_id}",
            temperature=0.7,
        ),
        instruction="You are a friendly assistant. Answer questions in Chinese.",
        description="Volcengine Doubao assistant"
    )
    
    # Create Runner
    runner = InMemoryRunner()
    
    # Run Agent
    prompt = "你好！请用一句话介绍什么是 ADK(Agent Development Kit)。"
    print(f"\nUser prompt: {prompt}\n")
    
    result = runner.run(agent=agent, prompt=prompt)
    
    print(f"Agent response:\n{result.response.text}")
    print("\n" + "=" * 50)
    print("✅ Test successful!")


if __name__ == "__main__":
    main()

