import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys - NEVER hardcode these!
    HUGGING_FACE_API_KEY = os.getenv('HUGGING_FACE_API_KEY', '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')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'your_openai_key_here')
    STABILITY_AI_API_KEY = os.getenv('STABILITY_AI_API_KEY', 'your_stability_key_here')
    
    # Google Cloud
    GOOGLE_CLOUD_PROJECT = os.getenv('GOOGLE_CLOUD_PROJECT', 'your_project_id')
    GOOGLE_CLOUD_BUCKET = os.getenv('GOOGLE_CLOUD_BUCKET', 'your_bucket_name')
    
    # Redis Cache
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
    
    # API URLs
    HUGGING_FACE_API_URL = "https://api-inference.huggingface.co/models"
    STABILITY_API_URL = "https://api.stability.ai/v1/generation"
    OPENAI_API_URL = "https://api.openai.com/v1"
    
    # Model Settings
    TEXT_MODEL = os.getenv('TEXT_MODEL', 'EleutherAI/gpt-neo-2.7B')
    IMAGE_MODEL = os.getenv('IMAGE_MODEL', 'stable-diffusion-xl-base-1.0')
    CLIP_MODEL = os.getenv('CLIP_MODEL', 'openai/clip-vit-large-patch14')
    
    # Performance
    MAX_STORY_LENGTH = 300
    IMAGE_SIZE = 512
    CACHE_TIMEOUT = 3600  # 1 hour