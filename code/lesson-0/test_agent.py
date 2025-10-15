"""
Create and test Agent with Volcengine Doubao model
"""

import os
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import InMemoryRunner
from google.genai import types

async def main_async():
    print("🚀 Starting ADK Agent Test")
    print("=" * 60)
    
    # Load environment variables
    env_path = Path(__file__).parent.parent / '.env'
    if not env_path.exists():
        print("❌ Error: .env file not found")
        print(f"📁 Expected location: {env_path}")
        print("💡 Tip: Copy .env.example to .env and fill in your credentials")
        return
    
    load_dotenv(env_path)
    print("✅ Environment file loaded")
    
    # Get endpoint ID from environment
    endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')
    api_key = os.getenv('VOLCENGINE_API_KEY')
    
    if not endpoint_id or not api_key:
        print("❌ Error: Missing required environment variables")
        if not api_key:
            print("   Missing: VOLCENGINE_API_KEY")
        if not endpoint_id:
            print("   Missing: VOLCENGINE_ENDPOINT_ID")
        print("💡 Tip: Check your .env file configuration")
        return
    
    print("✅ Environment variables loaded")
    print(f"🔑 API Key: {api_key[:10]}...")
    print(f"🎯 Endpoint ID: {endpoint_id}")
    
    # Create Agent with Volcengine model
    print("\n🤖 Creating Agent...")
    try:
        test_agent = Agent(
            name="test_assistant",
            model=LiteLlm(
                model=f"volcengine/{endpoint_id}",
                temperature=0.7,
            ),
            instruction="You are a friendly assistant. Answer questions in Chinese.",
            description="Simple assistant for testing environment setup"
        )
        print("✅ Agent created successfully!")
        print(f"   📝 Agent name: {test_agent.name}")
        print(f"   🔧 Model: volcengine/{endpoint_id}")
    except Exception as e:
        print(f"❌ Failed to create Agent: {e}")
        return
    
    # Create Runner with Agent
    print("\n⚙️  Creating Runner...")
    try:
        app_name = 'test_app'
        user_id = 'test_user'
        runner = InMemoryRunner(agent=test_agent, app_name=app_name)
        print("✅ Runner created successfully!")
    except Exception as e:
        print(f"❌ Failed to create Runner: {e}")
        return
    
    # Create session
    print("\n📋 Creating session...")
    try:
        session = await runner.session_service.create_session(
            app_name=app_name, user_id=user_id
        )
        print(f"✅ Session created: {session.id}")
    except Exception as e:
        print(f"❌ Failed to create session: {e}")
        return
    
    # Send test message
    print("\n🧪 Running test...")
    prompt_text = "你好！请用一句话介绍什么是 ADK(Agent Development Kit)。"
    print(f"💬 User prompt: {prompt_text}")
    print("⏳ Waiting for response...\n")
    
    try:
        # Create Content object
        content = types.Content(
            role='user',
            parts=[types.Part.from_text(text=prompt_text)]
        )
        
        # Run agent and collect response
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
        
        # Display results
        print("🤖 Agent response:")
        print("─" * 60)
        print(response_text)
        print("─" * 60)
        print("\n✅ Test completed successfully!")
        print("🎉 Environment setup verified! You can start using ADK now.")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        print(f"📝 Error details: {type(e).__name__}")
        print("💡 Tip: Check your network connection and API credentials")
        import traceback
        print("\n📊 Full traceback:")
        traceback.print_exc()
        return

def main():
    """Synchronous wrapper for the async main function"""
    asyncio.run(main_async())

if __name__ == "__main__":
    main()
