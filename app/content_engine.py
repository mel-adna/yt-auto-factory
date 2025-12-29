import os
import json
import google.generativeai as genai
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv()

class ContentEngine:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables.")
        
        genai.configure(api_key=self.api_key)
        # Using 2.0 Flash as it is available and fast
        self.model_name = 'gemini-2.0-flash'
        self.model = genai.GenerativeModel(self.model_name)

    def generate_content(self, topic: str = "Stoic Psychology Facts") -> Dict[str, Any]:
        """
        Generates a script, keywords, and metadata for a YouTube Short.
        """
        prompt = f"""
        You are a YouTube Shorts expert. Create a viral script for the niche: "{topic}".
        Background style: Dark, atmospheric, moody, nature.
        Target Audience: USA, male 18-35.
        
        Output MUST be a valid JSON object with absolute NO markdown formatting.
        Structure:
        {{
            "script": "The spoken text for the voiceover. Use short, punchy sentences. Total length should be 30-45 seconds when read aloud. Focus on a deep psychological truth or stoic lesson.",
            "visual_keywords": ["keyword1", "keyword2", "keyword3"], (3-4 single-word or two-word queries for Pexels stock video search that match the mood, e.g. 'storm', 'forest', 'calm sea')",
            "title": "Engaging Viral Title",
            "description": "Short description for the video with hashtags"
        }}
        """
        
        try:
            # First try
            try:
                response = self.model.generate_content(prompt)
            except Exception:
                # Fallback to older flash-latest if 2.0 fails
                print("gemini-2.0-flash failed, falling back to gemini-flash-latest...")
                self.model = genai.GenerativeModel('gemini-flash-latest')
                response = self.model.generate_content(prompt)

            # Clean possible markdown ```json ... ``` wrapper
            text = response.text.replace('```json', '').replace('```', '').strip()
            data = json.loads(text)
            return data
        except Exception as e:
            print(f"Error in ContentEngine: {e}")
            raise

if __name__ == "__main__":
    # Test
    try:
        engine = ContentEngine()
        print(json.dumps(engine.generate_content(), indent=2))
    except Exception as e:
        print(f"Skipping test due to missing key or error: {e}")
