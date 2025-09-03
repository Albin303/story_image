import requests
from openai import OpenAI
from typing import Dict, Any
import logging
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from utils.cache import cache_result

logger = logging.getLogger(__name__)

class TextGenerator:
    def __init__(self):
        self.config = Config()
        self.hf_headers = {
            "Authorization": f"Bearer {self.config.HUGGING_FACE_API_KEY}",
            "Content-Type": "application/json"
        }
        try:
            self.openai_client = OpenAI(api_key=self.config.OPENAI_API_KEY)
        except:
            self.openai_client = None
        
    @cache_result(timeout=3600)
    def generate_story_huggingface(self, prompt: str) -> Dict[str, Any]:
        """Generate story using Hugging Face API"""
        try:
            url = f"{self.config.HUGGING_FACE_API_URL}/{self.config.TEXT_MODEL}"
            
            payload = {
                "inputs": f"Write a creative story about: {prompt}",
                "parameters": {
                    "max_new_tokens": self.config.MAX_STORY_LENGTH,
                    "temperature": 0.8,
                    "top_p": 0.9,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            response = requests.post(url, headers=self.hf_headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                story = result[0].get('generated_text', '')
                return {
                    "story": story,
                    "source": "huggingface",
                    "model": self.config.TEXT_MODEL,
                    "success": True
                }
            else:
                raise Exception("Unexpected response format")
                
        except Exception as e:
            logger.error(f"Hugging Face API error: {str(e)}")
            return self.generate_fallback_story(prompt)
    
    def generate_fallback_story(self, prompt: str) -> Dict[str, Any]:
        """Generate creative fallback story"""
        story = f"""In a world where {prompt} was not just a dream but reality, an incredible adventure began.

The morning sun cast golden rays across the landscape as our story unfolds. In this magical realm, extraordinary events were about to change everything. The air itself seemed to shimmer with possibility, and ancient secrets whispered through the wind.

As the day progressed, what started as an ordinary moment transformed into something magnificent. Characters emerged from the shadows of imagination, each carrying their own piece of the grand puzzle that would soon reveal itself.

The journey ahead promised wonder, mystery, and the kind of magic that lives in the space between what is and what could be. Every step forward brought new discoveries, and every discovery brought them closer to understanding the true power that lay within {prompt}."""

        return {
            "story": story,
            "source": "creative_fallback",
            "model": "local_generator",
            "success": True
        }
    
    def generate_story(self, prompt: str) -> Dict[str, Any]:
        """Main method to generate story"""
        return self.generate_story_huggingface(prompt)