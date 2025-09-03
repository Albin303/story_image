import requests
import base64
import io
from PIL import Image
import numpy as np
from typing import Dict, Any, Tuple
from backend.config import Config
from backend.utils.cache import cache_result
import logging

logger = logging.getLogger(__name__)

class SimilarityEvaluator:
    def __init__(self):
        self.config = Config()
        self.hf_headers = {
            "Authorization": f"Bearer {self.config.HUGGING_FACE_API_KEY}",
            "Content-Type": "application/json"
        }
    
    @cache_result(timeout=3600)
    def evaluate_similarity_hf(self, story: str, image_base64: str) -> Dict[str, Any]:
        """Evaluate similarity using Hugging Face CLIP API"""
        try:
            # Use Hugging Face's zero-shot classification for image-text similarity
            url = f"{self.config.HUGGING_FACE_API_URL}/openai/clip-vit-large-patch14"
            
            # Prepare image data
            image_data = base64.b64decode(image_base64)
            
            # Create text candidates for classification
            text_candidates = [
                f"An image that perfectly matches this story: {story[:100]}...",
                "An image that somewhat matches the story",
                "An image that doesn't match the story"
            ]
            
            # Prepare payload for zero-shot image classification
            payload = {
                "inputs": {
                    "image": image_base64,
                    "candidate_labels": text_candidates
                }
            }
            
            response = requests.post(
                f"{self.config.HUGGING_FACE_API_URL}/openai/clip-vit-base-patch32",
                headers=self.hf_headers,
                json=payload
            )
            
            if response.status_code == 200:
                result = response.json()
                # Extract similarity score (confidence of first label)
                similarity_score = result.get('scores', [0.5])[0]
                
                return {
                    "similarity_score": float(similarity_score),
                    "confidence_scores": result.get('scores', []),
                    "labels": result.get('labels', []),
                    "method": "huggingface_clip",
                    "success": True
                }
            else:
                return self.fallback_similarity_calculation(story, image_base64)
                
        except Exception as e:
            logger.error(f"Hugging Face CLIP error: {str(e)}")
            return self.fallback_similarity_calculation(story, image_base64)
    
    def fallback_similarity_calculation(self, story: str, image_base64: str) -> Dict[str, Any]:
        """Simple fallback similarity calculation"""
        try:
            # Simple keyword-based similarity
            story_keywords = self.extract_keywords(story.lower())
            
            # Simple heuristic based on story length and content
            base_score = 0.5
            
            # Boost score if story has visual descriptors
            visual_words = ["beautiful", "bright", "dark", "colorful", "large", "small", "red", "blue", "green"]
            visual_count = sum(1 for word in visual_words if word in story.lower())
            visual_boost = min(0.3, visual_count * 0.05)
            
            # Random component to simulate model uncertainty
            import random
            random_factor = random.uniform(-0.1, 0.1)
            
            final_score = max(0.1, min(0.9, base_score + visual_boost + random_factor))
            
            return {
                "similarity_score": final_score,
                "confidence_scores": [final_score, 1-final_score],
                "labels": ["matches story", "doesn't match"],
                "method": "fallback_heuristic",
                "success": False,
                "keywords_found": story_keywords[:5]
            }
            
        except Exception as e:
            logger.error(f"Fallback similarity error: {str(e)}")
            return {
                "similarity_score": 0.5,
                "method": "error_default",
                "success": False,
                "error": str(e)
            }
    
    def extract_keywords(self, text: str) -> list:
        """Extract keywords from text"""
        # Simple keyword extraction
        import re
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out common words
        stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "is", "was", "are", "were"}
        keywords = [word for word in words if len(word) > 3 and word not in stop_words]
        return list(set(keywords))  # Remove duplicates
    
    def evaluate_similarity(self, story: str, image_base64: str) -> Dict[str, Any]:
        """Main method to evaluate similarity"""
        return self.evaluate_similarity_hf(story, image_base64)