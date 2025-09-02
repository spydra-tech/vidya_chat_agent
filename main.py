#!/usr/bin/env python3
"""
Main entry point for the Vidya Chat Agent
"""

import uvicorn
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from vidya_chat_agent.config import config
from vidya_chat_agent.api import app

def main():
    """Main function to run the FastAPI server"""
    print("🚀 Starting Vidya Chat Agent...")
    
    # Validate configuration
    if not config.validate():
        print("❌ Configuration validation failed. Please check your environment variables.")
        sys.exit(1)
    
    # Print configuration
    config.print_config()
    
    print(f"🌐 Starting server on {config.HOST}:{config.PORT}")
    print(f"📚 API Documentation available at: http://{config.HOST}:{config.PORT}/docs")
    print(f"🔍 Health check available at: http://{config.HOST}:{config.PORT}/health")
    
    # Start the server
    uvicorn.run(
        "vidya_chat_agent.api:app",
        host=config.HOST,
        port=config.PORT,
        reload=config.DEBUG,
        log_level="info" if config.DEBUG else "warning"
    )

if __name__ == "__main__":
    main()
