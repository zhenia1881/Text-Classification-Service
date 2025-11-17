"""Configuration settings for the text classification service."""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Configuration settings for the service."""
    
    # Model inference mode: "local" or "api"
    ml_mode: str = "local"  # Use local model by default
    
    # Hugging Face API configuration (used only if ml_mode == "api")
    huggingface_api_key: Optional[str] = None
    ml_model_name: str = "cardiffnlp/twitter-roberta-base-sentiment"
    # Default to old endpoint - can be overridden via .env or environment variable
    # Note: Old endpoint shows deprecation but may still work with API key
    # Router endpoint (https://router.huggingface.co/hf-inference/models) requires special permissions
    ml_api_base_url: str = "https://api-inference.huggingface.co/models"
    ml_api_timeout: float = 30.0
    
    # Cache configuration
    cache_size: int = 1000
    
    # Full API URL (can be overridden directly, used only if ml_mode == "api")
    ml_api_url: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        # Allow both HUGGINGFACE_API_KEY and huggingface_api_key
        env_prefix = ""
    
    def model_post_init(self, __context):
        """Build API URL if not explicitly set."""
        if not self.ml_api_url:
            self.ml_api_url = f"{self.ml_api_base_url}/{self.ml_model_name}"
    
    @property
    def ml_api_key(self) -> Optional[str]:
        """Backward compatibility property for ml_api_key."""
        return self.huggingface_api_key


# Создаем экземпляр настроек
settings = Settings()