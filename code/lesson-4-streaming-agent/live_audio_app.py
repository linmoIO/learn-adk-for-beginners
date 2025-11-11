"""
Live Audio Application - Bidirectional voice conversation with Science Teacher Agent
Based on official ADK Java tutorial LiveAudioRun.java
"""

import asyncio
import sys
from pathlib import Path
from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.genai import types
from agent import root_agent

# Load environment variables
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

# Check for audio support
try:
    import pyaudio
    AUDIO_ENABLED = True
except ImportError:
    print("ERROR: PyAudio not found.")
    print("To enable audio support, run: pip install pyaudio")
    AUDIO_ENABLED = False
    sys.exit(1)

# Audio configuration constants (matching Java tutorial)
MIC_AUDIO_FORMAT = pyaudio.paInt16
MIC_SAMPLE_RATE = 16000  # 16kHz
MIC_CHANNELS = 1
SPEAKER_AUDIO_FORMAT = pyaudio.paInt16
SPEAKER_SAMPLE_RATE = 24000  # 24kHz
SPEAKER_CHANNELS = 1
BUFFER_SIZE = 4096


class LiveAudioRun:
    """
    Main class to demonstrate running the ScienceTeacherAgent for voice conversation.
    Equivalent to Java's LiveAudioRun class.
    """
    
    def __init__(self):
        self.user_id = "test_user"
        self.app_name = "LiveAudioApp"
        
        # Initialize session service
        self.session_service = InMemorySessionService()
        
        # Create runner with the agent
        self.runner = Runner(
            app_name=self.app_name,
            agent=root_agent,
            session_service=self.session_service
        )
        
        # Initialize PyAudio
        self.pya = pyaudio.PyAudio()
        self.is_running = True
    
    async def run_conversation(self):
        """
        Main method to run the live audio conversation.
        Equivalent to Java's runConversation() method.
        """
        print("Initializing microphone input and speaker output...")
        
        # Create a session
        session = await self.session_service.create_session(self.user_id)
        
        # Configure BIDI streaming with audio settings (matching Java tutorial)
        run_config = RunConfig(
            streaming_mode=StreamingMode.BIDI,
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name="Aoede"
                    )
                ),
                language_code="en-US"
            )
        )
        
        # Create live request queue
        live_request_queue = LiveRequestQueue()
        
        # Setup audio streams
        try:
            # Setup input stream (microphone)
            input_stream = self.pya.open(
                format=MIC_AUDIO_FORMAT,
                channels=MIC_CHANNELS,
                rate=MIC_SAMPLE_RATE,
                input=True,
                frames_per_buffer=BUFFER_SIZE
            )
            
            # Setup output stream (speaker)
            output_stream = self.pya.open(
                format=SPEAKER_AUDIO_FORMAT,
                channels=SPEAKER_CHANNELS,
                rate=SPEAKER_SAMPLE_RATE,
                output=True,
                frames_per_buffer=BUFFER_SIZE
            )
            
            print("Conversation started. Press Ctrl+C to stop...")
            print("Microphone initialized. Start speaking...")
            print("-" * 60)
            
            # Task for capturing microphone input
            async def capture_and_send_microphone_audio():
                """Capture audio from microphone and send to agent"""
                try:
                    while self.is_running:
                        # Read audio chunk from microphone
                        audio_data = input_stream.read(
                            BUFFER_SIZE, 
                            exception_on_overflow=False
                        )
                        
                        if len(audio_data) > 0:
                            # Create audio blob
                            audio_blob = types.Blob(
                                data=audio_data,
                                mime_type="audio/pcm"
                            )
                            
                            # Send to agent via live request queue
                            live_request_queue.send_realtime(audio_blob)
                        
                        # Small delay to prevent overwhelming the system
                        await asyncio.sleep(0.001)
                except (IOError, OSError) as e:
                    print(f"Error capturing audio: {e}")
                    self.is_running = False
            
            # Task for processing agent responses and playing audio
            async def process_audio_output():
                """Receive audio from agent and play through speaker"""
                try:
                    # Get event stream from runner
                    async for event in self.runner.run_live(
                        session=session,
                        live_request_queue=live_request_queue,
                        run_config=run_config
                    ):
                        if not self.is_running:
                            break
                        
                        # Check for audio content in the event
                        if event.content and event.content.parts:
                            for part in event.content.parts:
                                # Check if part contains audio data
                                if (part.inline_data and 
                                    part.inline_data.mime_type and 
                                    part.inline_data.mime_type.startswith("audio/")):
                                    
                                    audio_bytes = part.inline_data.data
                                    if audio_bytes and len(audio_bytes) > 0:
                                        # Play audio through speaker
                                        output_stream.write(audio_bytes)
                                        print(f"Playing audio ({part.inline_data.mime_type}): {len(audio_bytes)} bytes")
                
                except (IOError, OSError) as e:
                    print(f"Error processing audio output: {e}")
                    self.is_running = False
            
            # Run both tasks concurrently
            try:
                mic_task = asyncio.create_task(capture_and_send_microphone_audio())
                output_task = asyncio.create_task(process_audio_output())
                
                # Wait for either task to complete or user interrupt
                await asyncio.gather(mic_task, output_task)
                
            except KeyboardInterrupt:
                print("\n\nEnding conversation...")
                self.is_running = False
            
        finally:
            # Cleanup
            print("Cleaning up audio resources...")
            
            # Close live request queue
            live_request_queue.close()
            
            # Stop and close audio streams
            if 'input_stream' in locals():
                if input_stream.is_active():
                    input_stream.stop_stream()
                input_stream.close()
            
            if 'output_stream' in locals():
                if output_stream.is_active():
                    output_stream.stop_stream()
                output_stream.close()
            
            # Terminate PyAudio
            self.pya.terminate()
            
            print("Conversation ended.")


async def main():
    """Main entry point"""
    if not AUDIO_ENABLED:
        return
    
    live_audio_run = LiveAudioRun()
    await live_audio_run.run_conversation()
    print("Exiting Live Audio Run.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    except (IOError, OSError, RuntimeError) as e:
        print(f"Error: {e}")
        sys.exit(1)

