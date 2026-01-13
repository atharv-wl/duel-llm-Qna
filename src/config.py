"""
Configuration module for Dual-LLM Q&A Agents.

Provides centralized settings management and environment variable loading.
Import with: from src.config import settings
"""

import os
from dotenv import load_dotenv
from typing import List, Optional
from dataclasses import dataclass

# Load environment variables at module level
load_dotenv()


@dataclass
class Settings:
    """Application configuration settings."""
    
    # === LLM CONFIGURATION ===
    openai_api_key: Optional[str] = None
    model_name: str = "llama-3.3-70b-versatile"  # Groq's current free model
    temperature_question: float = 0.8
    temperature_answer: float = 0.7
    max_tokens_question: int = 150
    max_tokens_answer: int = 200
    
    # === API SERVER CONFIGURATION ===
    api_host: str = "127.0.0.1"  # Use localhost for Windows compatibility
    api_port: int = 8000
    reload: bool = True
    
    # === BUSINESS LOGIC CONSTRAINTS ===
    max_pairs: int = 50
    default_pairs: int = 10  # Matches assignment default
    allowed_difficulties: List[str] = None
    
    # === LOGGING ===
    log_file: str = "logs/qa_session.log"
    log_level: str = "INFO"


def get_settings() -> Settings:
    """Load and validate application settings from environment."""
    settings = Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        allowed_difficulties=["easy", "medium", "hard"]
    )
    
    # Validate required API key
    if not settings.openai_api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable is required. "
            "Add it to your .env file."
        )
    
    return settings


# Load settings once at module import
settings = get_settings()
