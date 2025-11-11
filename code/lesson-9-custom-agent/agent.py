"""
Custom Agent example - Adaptive Story Writing Workflow

This example demonstrates creating a custom agent by inheriting from BaseAgent
and implementing custom orchestration logic in _run_async_impl.

The workflow:
1. Story Generation - Generate initial story based on topic
2. Critic-Reviser Loop - Iteratively critique and improve the story (max 2 iterations)
3. Grammar & Tone Check - Sequential post-processing checks
4. Conditional Regeneration - If tone is negative, regenerate the story

This showcases:
- Custom control flow (conditional logic based on state)
- Combining different workflow patterns (loop + sequential)
- Dynamic agent selection based on runtime evaluation

Reference: https://google.github.io/adk-docs/agents/custom-agents/
"""

import os
import logging
from pathlib import Path
from typing import AsyncGenerator
from dotenv import load_dotenv
from typing_extensions import override

from google.adk.agents import BaseAgent, LlmAgent, LoopAgent, SequentialAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.adk.models.lite_llm import LiteLlm


# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# --- Configure Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Constants ---
VOLCENGINE_MODEL = LiteLlm(
    model=f"volcengine/{os.getenv('VOLCENGINE_ENDPOINT_ID')}"
)

# --- State Keys ---
STATE_CURRENT_STORY = "current_story"
STATE_CRITICISM = "criticism"
STATE_GRAMMAR_SUGGESTIONS = "grammar_suggestions"
STATE_TONE_RESULT = "tone_check_result"


# --- Sub-Agents Definitions ---

# 1. Story Generator - Creates the initial story draft
story_generator = LlmAgent(
    name="StoryGenerator",
    model=VOLCENGINE_MODEL,
    instruction="""You are a story writer. Write a short story (around 100 words), on the following topic: {topic}""",
    input_schema=None,
    output_key=STATE_CURRENT_STORY
)


# 2. Critic Agent (inside loop) - Reviews the story and provides feedback
critic = LlmAgent(
    name="Critic",
    model=VOLCENGINE_MODEL,
    instruction="""You are a story critic. Review the story provided: {current_story}. Provide 1-2 sentences of constructive criticism on how to improve it. Focus on plot or character.""",
    input_schema=None,
    output_key=STATE_CRITICISM
)


# 3. Reviser Agent (inside loop) - Improves the story based on critique
reviser = LlmAgent(
    name="Reviser",
    model=VOLCENGINE_MODEL,
    instruction="""You are a story reviser. Revise the story provided: {current_story}, based on the criticism in {criticism}. Output only the revised story.""",
    input_schema=None,
    output_key=STATE_CURRENT_STORY  # Overwrites the original story
)


# 4. Grammar Check Agent - Checks grammar of the final story
grammar_check = LlmAgent(
    name="GrammarCheck",
    model=VOLCENGINE_MODEL,
    instruction="""You are a grammar checker. Check the grammar of the story provided: {current_story}. Output only the suggested corrections as a list, or output 'Grammar is good!' if there are no errors.""",
    input_schema=None,
    output_key=STATE_GRAMMAR_SUGGESTIONS
)


# 5. Tone Check Agent - Analyzes the tone of the story
tone_check = LlmAgent(
    name="ToneCheck",
    model=VOLCENGINE_MODEL,
    instruction="""You are a tone analyzer. Analyze the tone of the story provided: {current_story}. Output only one word: 'positive' if the tone is generally positive, 'negative' if the tone is generally negative, or 'neutral' otherwise.""",
    input_schema=None,
    output_key=STATE_TONE_RESULT  # This agent's output determines the conditional flow
)


# --- Custom Agent: StoryFlowAgent ---
class StoryFlowAgent(BaseAgent):
    """
    Custom agent for a story generation and refinement workflow.

    This agent orchestrates a sequence of LLM agents to generate a story,
    critique it, revise it, check grammar and tone, and potentially
    regenerate the story if the tone is negative.
    """

    # --- Field Declarations for Pydantic ---
    # Declare the agents passed during initialization as class attributes with type hints
    story_generator: LlmAgent
    critic: LlmAgent
    reviser: LlmAgent
    grammar_check: LlmAgent
    tone_check: LlmAgent

    loop_agent: LoopAgent
    sequential_agent: SequentialAgent

    # model_config allows setting Pydantic configurations if needed, e.g., arbitrary_types_allowed
    model_config = {"arbitrary_types_allowed": True}

    def __init__(
        self,
        name: str,
        story_generator: LlmAgent,
        critic: LlmAgent,
        reviser: LlmAgent,
        grammar_check: LlmAgent,
        tone_check: LlmAgent,
        **kwargs
    ):
        """
        Initializes the StoryFlowAgent.

        Args:
            name: The name of the agent.
            story_generator: An LlmAgent to generate the initial story.
            critic: An LlmAgent to critique the story.
            reviser: An LlmAgent to revise the story based on criticism.
            grammar_check: An LlmAgent to check the grammar.
            tone_check: An LlmAgent to analyze the tone.
            **kwargs: Additional BaseAgent arguments
        """
        # Create internal agents *before* calling super().__init__
        loop_agent = LoopAgent(
            name="CriticReviserLoop", sub_agents=[critic, reviser], max_iterations=2
        )
        sequential_agent = SequentialAgent(
            name="PostProcessing", sub_agents=[grammar_check, tone_check]
        )

        # Define the sub_agents list for the framework
        sub_agents_list = [
            story_generator,
            loop_agent,
            sequential_agent,
        ]

        # Pydantic will validate and assign them based on the class annotations.
        super().__init__(
            name=name,
            story_generator=story_generator,
            critic=critic,
            reviser=reviser,
            grammar_check=grammar_check,
            tone_check=tone_check,
            loop_agent=loop_agent,
            sequential_agent=sequential_agent,
            sub_agents=sub_agents_list,  # Pass the sub_agents list directly
            **kwargs
        )

    @override
    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        """
        Implements the custom orchestration logic for the story workflow.
        Uses the instance attributes assigned by Pydantic (e.g., self.story_generator).
        """
        logger.info("[%s] Starting story generation workflow.", self.name)

        # 1. Ensure topic exists in session state before StoryGenerator runs
        #    If missing, try extracting from the last user message; otherwise, use a safe default.
        if not ctx.session.state.get("topic"):
            extracted_topic = None
            content = getattr(ctx, "user_content", None)
            try:
                if content and getattr(content, "parts", None):
                    for part in content.parts:
                        text = getattr(part, "text", None)
                        if text:
                            candidate = text.strip()
                            # Strip common prefixes if present
                            for pref in (
                                "Generate a story about:",
                                "Write a story about:",
                                "生成一个关于",
                                "写一个关于",
                            ):
                                if candidate.lower().startswith(pref.lower()):
                                    candidate = candidate[len(pref):].strip(" :，。.")
                                    break
                            extracted_topic = candidate or None
                            break
            except Exception:
                extracted_topic = None

            ctx.session.state["topic"] = extracted_topic or "a brave kitten exploring a haunted house"

        # Replace the {topic} placeholder directly in the instruction to avoid
        # instruction injection errors if any pre-processing happens earlier.
        topic_value = ctx.session.state.get("topic", "")
        try:
            if topic_value and "{topic}" in getattr(self.story_generator, "instruction", ""):
                self.story_generator.instruction = (
                    self.story_generator.instruction.replace("{topic}", topic_value)
                )
        except Exception:
            # If any unexpected issue occurs during replacement, proceed with state-based injection.
            pass

        # 1. Initial Story Generation
        logger.info("[%s] Running StoryGenerator...", self.name)
        async for event in self.story_generator.run_async(ctx):
            logger.info("[%s] Event from StoryGenerator: %s", self.name, event.model_dump_json(indent=2, exclude_none=True))
            yield event

        # Check if story was generated before proceeding
        if STATE_CURRENT_STORY not in ctx.session.state or not ctx.session.state[STATE_CURRENT_STORY]:
            logger.error("[%s] Failed to generate initial story. Aborting workflow.", self.name)
            return  # Stop processing if initial story failed

        logger.info("[%s] Story state after generator: %s", self.name, ctx.session.state.get(STATE_CURRENT_STORY))

        # 2. Critic-Reviser Loop
        logger.info("[%s] Running CriticReviserLoop...", self.name)
        # Use the loop_agent instance attribute assigned during init
        async for event in self.loop_agent.run_async(ctx):
            logger.info("[%s] Event from CriticReviserLoop: %s", self.name, event.model_dump_json(indent=2, exclude_none=True))
            yield event

        logger.info("[%s] Story state after loop: %s", self.name, ctx.session.state.get(STATE_CURRENT_STORY))

        # 3. Sequential Post-Processing (Grammar and Tone Check)
        logger.info("[%s] Running PostProcessing...", self.name)
        # Use the sequential_agent instance attribute assigned during init
        async for event in self.sequential_agent.run_async(ctx):
            logger.info("[%s] Event from PostProcessing: %s", self.name, event.model_dump_json(indent=2, exclude_none=True))
            yield event

        # 4. Tone-Based Conditional Logic
        tone_check_result = ctx.session.state.get(STATE_TONE_RESULT)
        logger.info("[%s] Tone check result: %s", self.name, tone_check_result)

        if tone_check_result == "negative":
            logger.info("[%s] Tone is negative. Regenerating story...", self.name)
            async for event in self.story_generator.run_async(ctx):
                logger.info("[%s] Event from StoryGenerator (Regen): %s", self.name, event.model_dump_json(indent=2, exclude_none=True))
                yield event
        else:
            logger.info("[%s] Tone is not negative. Keeping current story.", self.name)

        logger.info("[%s] Workflow finished.", self.name)


# --- Root Agent ---
# Create the custom agent instance
root_agent = StoryFlowAgent(
    name="StoryFlowAgent",
    description="Custom agent with adaptive story writing workflow including conditional logic.",
    story_generator=story_generator,
    critic=critic,
    reviser=reviser,
    grammar_check=grammar_check,
    tone_check=tone_check
)

