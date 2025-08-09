import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Config:
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Audio Settings
    SAMPLE_RATE = 16000
    CHANNELS = 1
    CHUNK_SIZE = 1024
    AUDIO_FORMAT = "wav"
    
    # Transcription Settings
    WHISPER_MODEL = "base"  # base, small, medium, large
    TRANSCRIPTION_CHUNK_DURATION = 5  # seconds
    
    # Context Management
    SLIDING_WINDOW_MINUTES = 10
    SUMMARIZATION_INTERVAL_MINUTES = 2
    TOPIC_CHANGE_THRESHOLD = 0.7
    MAX_CONTEXT_TOKENS = 4000
    
    # LLM Settings
    LLM_MODEL = "gpt-3.5-turbo"
    MAX_TOKENS_PER_REQUEST = 500
    TEMPERATURE = 0.3
    
    # UI Settings
    WEBSOCKET_PORT = 8001
    API_PORT = 8000
    STATIC_FILES_DIR = Path("web_interface/build")
    
    # Storage
    REDIS_HOST = "localhost"
    REDIS_PORT = 6379
    REDIS_DB = 0
    SESSION_DURATION_HOURS = 24
    
    # File Paths
    BASE_DIR = Path(__file__).parent
    UPLOADS_DIR = BASE_DIR / "uploads"
    LOGS_DIR = BASE_DIR / "logs"
    
    def __init__(self):
        # Create directories if they don't exist
        self.UPLOADS_DIR.mkdir(exist_ok=True)
        self.LOGS_DIR.mkdir(exist_ok=True)
        
        # API key is optional - we can use mock services
        if not self.OPENAI_API_KEY:
            print("⚠️  OPENAI_API_KEY not found - will use mock services")

config = Config()