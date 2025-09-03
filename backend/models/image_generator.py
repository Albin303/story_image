import requests
import base64
import io
from PIL import Image
import time
from typing import Dict, Any, Optional
from backend.config import Config
from backend.utils.cache import cache_result
from backend.utils.cloud_storage import upload_to_cloud
import logging

logger = logging.getLogger(__name__)

class ImageGenerator:
    def __init__(self):
        self.config = Config()
        self.stability_headers = {
            "Authorization": f"Bearer {self.config.STABILITY_AI_API_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        self.hf_headers = {
            "Authorization": f"Bearer {self.config.HUGGING_FACE_API_KEY}"
        }
    
    @cache_result(timeout=7200)
    def generate_image_stability(self, story: str) -> Dict[str, Any]:
        """Generate image using Stability AI API"""
        try:
            # Extract key visual elements from story for better prompts
            visual_prompt = self.extract_visual_elements(story)
            
            url = f"{self.config.STABILITY_API_URL}/stable-diffusion-xl-1024-v1-0/text-to-image"
            
            payload = {
                "text_prompts": [
                    {
                        "text": visual_prompt,
                        "weight": 1
                    },
                    {
                        "text": "blurry, bad quality, distorted",
                        "weight": -1
                    }
                ],
                "cfg_scale": 7,
                "height": 1024,
                "width": 1024,
                "samples": 1,
                "steps": 30,
                "style_preset": "digital-art"
            }
            
            response = requests.post(url, headers=self.stability_headers, json=payload)
            response.raise_for_status()
            
            data = response.json()
            if "artifacts" in data and len(data["artifacts"]) > 0:
                image_data = data["artifacts"][0]["base64"]
                
                # Save to cloud storage
                cloud_url = upload_to_cloud(image_data, "stability_image.png")
                
                return {
                    "image_base64": image_data,
                    "cloud_url": cloud_url,
                    "prompt": visual_prompt,
                    "source": "stability",
                    "success": True
                }
            else:
                raise Exception("No image generated")
                
        except Exception as e:
            logger.error(f"Stability AI error: {str(e)}")
            return self.fallback_to_huggingface(story)
    
    def fallback_to_huggingface(self, story: str) -> Dict[str, Any]:
        """Fallback to Hugging Face Stable Diffusion"""
        try:
            visual_prompt = self.extract_visual_elements(story)
            url = f"{self.config.HUGGING_FACE_API_URL}/stabilityai/stable-diffusion-xl-base-1.0"
            
            payload = {"inputs": visual_prompt}
            
            response = requests.post(url, headers=self.hf_headers, json=payload)
            response.raise_for_status()
            
            # HF returns image bytes directly
            image_bytes = response.content
            image_base64 = base64.b64encode(image_bytes).decode()
            
            # Save to cloud storage
            cloud_url = upload_to_cloud(image_base64, "hf_image.png")
            
            return {
                "image_base64": image_base64,
                "cloud_url": cloud_url,
                "prompt": visual_prompt,
                "source": "huggingface",
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Hugging Face image generation error: {str(e)}")
            return self.generate_placeholder_image(story)
    
    def extract_visual_elements(self, story: str) -> str:
        """Extract visual elements from story for better image prompts"""
        # Simple keyword extraction - you can enhance this with NLP
        visual_keywords = []
        
        # Common visual descriptors
        descriptors = ["beautiful", "dark", "bright", "mystical", "ancient", "modern", "colorful"]
        settings = ["forest", "city", "ocean", "mountain", "desert", "castle", "garden"]
        objects = ["tree", "building", "character", "animal", "magic", "light", "shadow"]
        
        story_lower = story.lower()
        
        for word_list in [descriptors, settings, objects]:
            for word in word_list:
                if word in story_lower:
                    visual_keywords.append(word)
        
        # Combine keywords with style instructions
        if visual_keywords:
            prompt = f"A {', '.join(visual_keywords[:5])}, highly detailed, digital art, cinematic lighting"
        else:
            prompt = "A beautiful scene inspired by a story, highly detailed, digital art, cinematic lighting"
        
        return prompt
    
    def generate_placeholder_image(self, story: str) -> Dict[str, Any]:
        """Generate a simple placeholder image"""
        try:
            # Create a simple colored image with text
            img = Image.new('RGB', (512, 512), color='lightblue')
            
            # Convert to base64
            buffered = io.BytesIO()
            img.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode()
            
            return {
                "image_base64": img_base64,
                "cloud_url": None,
                "prompt": "Placeholder image",
                "source": "placeholder",
                "success": False,
                "error": "All image generation APIs failed"
            }
            
        except Exception as e:
            logger.error(f"Placeholder generation error: {str(e)}")
            return {
                "error": "Complete image generation failure",
                "success": False
            }
    
    def generate_image(self, story: str) -> Dict[str, Any]:
        """Main method to generate image with fallback options"""
        return self.generate_image_stability(story)