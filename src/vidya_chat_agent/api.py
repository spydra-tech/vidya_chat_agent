"""
FastAPI application for serving the AI chat agents
"""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import os
from .agents import VidyaChatAgents
from .educational_api import router as educational_router

# Pydantic models for API requests and responses
class ChatRequest(BaseModel):
    """Request model for chat queries"""
    message: str = Field(..., description="User's message or query", min_length=1, max_length=1000)
    session_id: Optional[str] = Field(None, description="Optional session ID for conversation continuity")
    
class ChatResponse(BaseModel):
    """Response model for chat queries"""
    response: str = Field(..., description="AI agent's response")
    session_id: Optional[str] = Field(None, description="Session ID for future reference")
    processing_time: Optional[float] = Field(None, description="Time taken to process the query")
    
class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="API version")
    agents_ready: bool = Field(..., description="Whether AI agents are ready")

# Initialize FastAPI app
app = FastAPI(
    title="Vidya Chat Agent API",
    description="AI-powered chat system using CrewAI agents with Educational Chatrooms",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the educational API router
app.include_router(educational_router)

# Global variable for agents (in production, use proper dependency injection)
_agents: Optional[VidyaChatAgents] = None

def get_agents() -> VidyaChatAgents:
    """Dependency to get the AI agents instance"""
    global _agents
    if _agents is None:
        try:
            _agents = VidyaChatAgents()
        except ValueError as e:
            raise HTTPException(status_code=500, detail=str(e))
    return _agents

@app.on_event("startup")
async def startup_event():
    """Initialize the AI agents on startup"""
    global _agents
    try:
        _agents = VidyaChatAgents()
        print("✅ AI Agents initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize AI Agents: {e}")
        _agents = None

@app.get("/", response_model=dict)
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Vidya Chat Agent API",
        "version": "0.1.0",
        "features": [
            "AI Chat Agents",
            "Educational Chatrooms",
            "Subject Matter Experts",
            "Web Search Integration",
            "RAG Enhancement"
        ],
        "docs": "/docs",
        "health": "/health",
        "educational": "/educational"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    global _agents
    return HealthResponse(
        status="healthy" if _agents is not None else "unhealthy",
        version="0.1.0",
        agents_ready=_agents is not None
    )

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, agents: VidyaChatAgents = Depends(get_agents)):
    """Main chat endpoint that processes user queries through AI agents"""
    try:
        import time
        start_time = time.time()
        
        # Process the query through the AI agents
        response = agents.process_query(request.message)
        
        processing_time = time.time() - start_time
        
        return ChatResponse(
            response=response,
            session_id=request.session_id,
            processing_time=processing_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/agents/info")
async def get_agents_info(agents: VidyaChatAgents = Depends(get_agents)):
    """Get information about the available AI agents"""
    try:
        agent_info = {}
        for name, agent in agents.agents.items():
            agent_info[name] = {
                "role": agent.role,
                "goal": agent.goal,
                "backstory": agent.backstory[:100] + "..." if len(agent.backstory) > 100 else agent.backstory
            }
        
        return {
            "total_agents": len(agent_info),
            "agents": agent_info
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting agents info: {str(e)}")

@app.post("/agents/reset")
async def reset_agents():
    """Reset the AI agents (useful for testing or troubleshooting)"""
    global _agents
    try:
        _agents = None
        _agents = VidyaChatAgents()
        return {"message": "Agents reset successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resetting agents: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
