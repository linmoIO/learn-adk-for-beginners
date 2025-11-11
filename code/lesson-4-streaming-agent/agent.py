"""
Streaming Agent - Science teacher with text streaming and audio bidirectional streaming
Based on official ADK Java streaming tutorial
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)


# Create science teacher agent for streaming
endpoint_id = os.getenv('VOLCENGINE_ENDPOINT_ID')

root_agent = Agent(
    name="science_teacher_agent",
    model=LiteLlm(
        model=f"volcengine/{endpoint_id}",
        temperature=0.7,
    ),
    description="Science teacher agent that explains concepts to kids and teenagers.",
    instruction=(
        "You are a helpful science teacher that explains science concepts to kids and teenagers. "
        "Make your explanations clear, engaging, and age-appropriate. "
        "Use examples and analogies to help students understand complex topics. "
        "Answer in Chinese when user asks in Chinese, otherwise answer in English."
    ),
)

