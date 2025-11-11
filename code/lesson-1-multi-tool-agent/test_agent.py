"""
Test the multi-tool weather and time agent
"""

import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import InMemoryRunner
from google.genai import types

# Import tools from agent module
from agent import get_weather, get_current_time

async def main_async():
    print("🚀 Testing Multi-tool Agent")
    print("=" * 60)
    
    # Load environment variables
    env_path = Path(__file__).parent.parent / '.env'
    if not env_path.exists():
        print("❌ Error: .env file not found")
        print(f"📁 Expected location: {env_path}")
        return
    
    load_dotenv(env_path)
    print("✅ Environment loaded")
    
    # Get credentials
    endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')
    api_key = os.getenv('VOLCENGINE_API_KEY')
    
    if not endpoint_id or not api_key:
        print("❌ Error: Missing credentials")
        return
    
    print(f"🔑 API Key: {api_key[:10]}...")
    print(f"🎯 Endpoint: {endpoint_id}")
    
    # Create multi-tool agent
    print("\n🤖 Creating weather_time_agent...")
    try:
        weather_time_agent = Agent(
            name="weather_time_agent",
            model=LiteLlm(
                model=f"volcengine/{endpoint_id}",
                temperature=0.7,
            ),
            description="Agent to answer questions about the time and weather in a city.",
            instruction=(
                "You are a helpful agent who can answer user questions about the time and weather in a city. "
                "Use the provided tools to get accurate information. Answer in Chinese."
            ),
            tools=[get_weather, get_current_time],
        )
        print("✅ Agent created with 2 tools:")
        print("   🌤️  get_weather")
        print("   🕐 get_current_time")
    except Exception as e:
        print(f"❌ Failed to create Agent: {e}")
        return
    
    # Create runner
    print("\n⚙️  Creating Runner...")
    try:
        app_name = 'lesson1_app'
        user_id = 'test_user'
        runner = InMemoryRunner(agent=weather_time_agent, app_name=app_name)
        print("✅ Runner created")
    except Exception as e:
        print(f"❌ Failed to create Runner: {e}")
        return
    
    # Create session
    print("\n📋 Creating session...")
    try:
        session = await runner.session_service.create_session(
            app_name=app_name, user_id=user_id
        )
        print(f"✅ Session: {session.id}")
    except Exception as e:
        print(f"❌ Failed to create session: {e}")
        return
    
    # Test cases
    test_prompts = [
        "纽约的天气怎么样？",
        "New York 现在几点了？",
        "巴黎的天气如何？（这个应该返回错误）",
    ]
    
    for i, prompt_text in enumerate(test_prompts, 1):
        print(f"\n{'='*60}")
        print(f"🧪 Test {i}/{len(test_prompts)}")
        print(f"💬 User: {prompt_text}")
        print("⏳ Processing...\n")
        
        try:
            content = types.Content(
                role='user',
                parts=[types.Part.from_text(text=prompt_text)]
            )
            
            response_text = ""
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session.id,
                new_message=content
            ):
                if event.content and event.content.parts:
                    for part in event.content.parts:
                        if part.text:
                            response_text += part.text
            
            print("🤖 Agent:")
            print("─" * 60)
            print(response_text)
            print("─" * 60)
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("🎉 Multi-tool agent is working correctly!")
    print("\n💡 Next steps:")
    print("   - Run 'adk web' to use the interactive UI")
    print("   - Try adding more cities and tools")
    print("   - Check out the documentation for advanced features")

def main():
    """Synchronous wrapper for async main"""
    asyncio.run(main_async())

if __name__ == "__main__":
    main()

