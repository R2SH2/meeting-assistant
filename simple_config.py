#!/usr/bin/env python3
"""
Simplified Configuration for Meeting Assistant
Uses environment variables for secure configuration.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # OpenAI API Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    MAX_TOKENS = int(os.getenv("OPENAI_MAX_TOKENS", "150"))
    TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    
    # Server Configuration
    HOST = os.getenv("HOST", "localhost")
    PORT = int(os.getenv("PORT", "8000"))
    
    # File Upload Configuration
    UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
    MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE_MB", "10")) * 1024 * 1024  # Convert MB to bytes
    ALLOWED_EXTENSIONS = {'.pdf', '.docx', '.txt'}
    
    # Security Configuration
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")
    
    # Logging Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = os.getenv("LOG_FILE", "meeting_assistant.log")
    
    # Meeting Types
    MEETING_TYPES = {
        'interview': 'Job Interview',
        'general': 'General Conversation', 
        'office': 'Office Meeting'
    }
    
    @classmethod
    def is_api_key_configured(cls) -> bool:
        """Check if OpenAI API key is properly configured."""
        return bool(cls.OPENAI_API_KEY and cls.OPENAI_API_KEY != "your-openai-api-key-here")
    
    @classmethod
    def validate_config(cls) -> list:
        """Validate configuration and return any warnings."""
        warnings = []
        
        if not cls.is_api_key_configured():
            warnings.append("OPENAI_API_KEY not configured - using mock suggestions")
        
        if cls.SECRET_KEY == "dev-secret-key-change-in-production":
            warnings.append("SECRET_KEY is using default value - change for production")
        
        return warnings

# Create upload directory if it doesn't exist
Config.UPLOAD_DIR.mkdir(exist_ok=True)

# Global config instance
config = Config()
