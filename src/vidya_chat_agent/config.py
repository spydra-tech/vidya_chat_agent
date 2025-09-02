"""
Configuration management for Vidya Chat Agent
"""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for the application"""
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Google Gemini Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini/gemini-1.5-flash")
    GEMINI_TEMPERATURE: float = float(os.getenv("GEMINI_TEMPERATURE", "0.7"))
    
    # Database Configuration
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql+asyncpg://postgres:password@localhost:5432/vidya_chat_agent"
    )
    DB_ECHO: bool = os.getenv("DB_ECHO", "false").lower() == "true"
    
    # Vector Store Configuration (Quadrant DB)
    QUADRANT_API_URL: str = os.getenv("QUADRANT_API_URL", "http://localhost:8001")
    QUADRANT_API_KEY: str = os.getenv("QUADRANT_API_KEY", "your_quadrant_api_key_here")
    QUADRANT_PROJECT_ID: str = os.getenv("QUADRANT_PROJECT_ID", "vidya_chat_agent")
    QUADRANT_ENVIRONMENT: str = os.getenv("QUADRANT_ENVIRONMENT", "development")
    VECTOR_STORE_COLLECTION: str = os.getenv("VECTOR_STORE_COLLECTION", "vidya_knowledge_base")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    
    # Agent Configuration
    AGENT_TEMPERATURE: float = float(os.getenv("AGENT_TEMPERATURE", "0.7"))
    AGENT_MAX_ITERATIONS: int = int(os.getenv("AGENT_MAX_ITERATIONS", "3"))
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # RAG Configuration
    RAG_ENABLED: bool = os.getenv("RAG_ENABLED", "true").lower() == "true"
    RAG_VECTOR_RESULTS: int = int(os.getenv("RAG_VECTOR_RESULTS", "3"))
    RAG_WEB_RESULTS: int = int(os.getenv("RAG_WEB_RESULTS", "2"))
    RAG_SIMILARITY_THRESHOLD: float = float(os.getenv("RAG_SIMILARITY_THRESHOLD", "0.6"))
    
    # Web Search Configuration
    WEB_SEARCH_ENABLED: bool = os.getenv("WEB_SEARCH_ENABLED", "true").lower() == "true"
    WEB_SEARCH_TIMEOUT: int = int(os.getenv("WEB_SEARCH_TIMEOUT", "10"))
    
    def validate(self) -> bool:
        """Validate configuration values"""
        required_fields = [
            "GEMINI_API_KEY",
        ]
        
        for field in required_fields:
            if not getattr(self, field):
                print(f"❌ Missing required configuration: {field}")
                return False
        
        # Validate database URL format
        if not self.DATABASE_URL.startswith(("postgresql://", "postgresql+asyncpg://")):
            print("❌ Invalid DATABASE_URL format. Must start with postgresql:// or postgresql+asyncpg://")
            return False
        
        # Validate Quadrant DB configuration
        if not self.QUADRANT_API_URL.startswith(("http://", "https://")):
            print("❌ Invalid QUADRANT_API_URL format. Must start with http:// or https://")
            return False
        
        print("✅ Configuration validation passed")
        return True
    
    def print_config(self):
        """Print current configuration (excluding sensitive data)"""
        print("🔧 Configuration:")
        print(f"  Server: {self.HOST}:{self.PORT}")
        print(f"  Debug: {self.DEBUG}")
        print(f"  Gemini Model: {self.GEMINI_MODEL}")
        print(f"  Database: {self.DATABASE_URL.split('@')[-1] if '@' in self.DATABASE_URL else 'Unknown'}")
        print(f"  Quadrant DB: {self.QUADRANT_API_URL}")
        print(f"  Vector Store: {self.VECTOR_STORE_COLLECTION}")
        print(f"  Embedding Model: {self.EMBEDDING_MODEL}")
        print(f"  RAG Enabled: {self.RAG_ENABLED}")
        print(f"  Web Search: {self.WEB_SEARCH_ENABLED}")
        print(f"  CORS Origins: {self.CORS_ORIGINS}")

# Global configuration instance
config = Config()
