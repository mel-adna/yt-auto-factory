import edge_tts
import asyncio
import os

class VoiceEngine:
    def __init__(self, voice: str = "en-US-ChristopherNeural"):
        self.voice = voice

    async def generate_audio(self, text: str, output_file: str) -> str:
        """
        Generates audio from text using Microsoft Edge's TTS.
        """
        try:
            communicate = edge_tts.Communicate(text, self.voice)
            await communicate.save(output_file)
            if not os.path.exists(output_file):
                 raise FileNotFoundError(f"Audio file was not created at {output_file}")
            return output_file
        except Exception as e:
            print(f"Error in VoiceEngine: {e}")
            raise

if __name__ == "__main__":
    # Test
    async def main():
        engine = VoiceEngine()
        await engine.generate_audio("This is a test of the stoic voice engine.", "test_audio.mp3")
        print("Audio generated: test_audio.mp3")
    
    asyncio.run(main())
