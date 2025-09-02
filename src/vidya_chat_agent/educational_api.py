
"""
Educational Chatroom API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import os
from datetime import datetime
from .sme_agents import ChatroomManager, SubjectMatterExpert

# Create router for educational endpoints
router = APIRouter(prefix="/educational", tags=["Educational Chatrooms"])

# Import the global chatroom manager instance
from .sme_agents import chatroom_manager

def get_chatroom_manager() -> ChatroomManager:
    """Dependency to get the chatroom manager"""
    return chatroom_manager

# Pydantic models for API requests and responses
class CreateChatroomRequest(BaseModel):
    """Request model for creating a chatroom"""
    subject: str = Field(..., description="Subject for the chatroom (e.g., 'python', 'javascript', 'dsa')", min_length=1, max_length=50)
    title: str = Field(..., description="Title for the chatroom", min_length=1, max_length=100)
    description: str = Field(..., description="Description of the chatroom", min_length=1, max_length=500)
    owner_id: str = Field(..., description="ID of the user creating the chatroom")
    enable_rag: bool = Field(True, description="Enable RAG and web search capabilities")

class ChatroomResponse(BaseModel):
    """Response model for chatroom information"""
    room_id: str
    subject: str
    created_at: str
    message_count: int
    active_users: int
    rag_enabled: bool

class ChatMessageRequest(BaseModel):
    """Request model for sending a chat message"""
    message: str = Field(..., description="Student's message or question", min_length=1, max_length=2000)
    user_id: Optional[str] = Field("student", description="User ID for the message")

class ChatMessageResponse(BaseModel):
    """Response model for chat messages"""
    response: str
    room_id: str
    user_id: str
    timestamp: str

class LessonPlanRequest(BaseModel):
    """Request model for getting a lesson plan"""
    topic: str = Field(..., description="Topic for the lesson plan", min_length=1, max_length=100)
    difficulty: str = Field("beginner", description="Difficulty level (beginner, intermediate, advanced)")

class PracticeExerciseRequest(BaseModel):
    """Request model for getting a practice exercise"""
    topic: str = Field(..., description="Topic for the practice exercise", min_length=1, max_length=100)
    difficulty: str = Field("beginner", description="Difficulty level (beginner, intermediate, advanced)")

class SubjectInfoResponse(BaseModel):
    """Response model for subject information"""
    subject: str
    available_topics: List[str]
    current_resources: List[Dict[str, Any]]
    search_results: Optional[Dict[str, Any]] = None

# API Endpoints

@router.post("/chatrooms", response_model=ChatroomResponse)
async def create_chatroom(
    request: CreateChatroomRequest,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Create a new educational chatroom"""
    try:
        room_id = await chatroom_manager.create_chatroom(
            subject=request.subject,
            title=request.title,
            description=request.description,
            owner_id=request.owner_id,
            enable_rag=request.enable_rag
        )
        
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=500, detail="Failed to retrieve created chatroom")
        
        # Format response manually since EducationalChatroom doesn't have get_room_info()
        return ChatroomResponse(
            room_id=room_id,
            subject=chatroom.subject,
            created_at=datetime.utcnow().isoformat(),
            message_count=0,
            active_users=1,
            rag_enabled=chatroom.enable_rag
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create chatroom: {str(e)}")

@router.get("/chatrooms", response_model=List[ChatroomResponse])
async def list_chatrooms(
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """List all available educational chatrooms"""
    try:
        chatrooms = await chatroom_manager.list_chatrooms()
        return [ChatroomResponse(**chatroom) for chatroom in chatrooms]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list chatrooms: {str(e)}")

@router.get("/chatrooms/{room_id}", response_model=ChatroomResponse)
async def get_chatroom_info(
    room_id: str,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Get information about a specific chatroom"""
    try:
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
        
        # Format response manually since EducationalChatroom doesn't have get_room_info()
        return ChatroomResponse(
            room_id=room_id,
            subject=chatroom.subject,
            created_at=datetime.utcnow().isoformat(),
            message_count=0,
            active_users=1,
            rag_enabled=chatroom.enable_rag
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chatroom info: {str(e)}")

@router.post("/chatrooms/{room_id}/chat", response_model=ChatMessageResponse)
async def chat_in_room(
    room_id: str,
    request: ChatMessageRequest,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Send a message in a specific chatroom and get SME response"""
    try:
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
        response = await chatroom.send_message(request.user_id, request.message)
        
        # Get the last message from chat history (the SME response)
        chat_history = await chatroom.get_chat_history()
        last_message = chat_history[-1] if chat_history else {}
        
        return ChatMessageResponse(
            response=response,
            room_id=room_id,
            user_id=request.user_id,
            timestamp=last_message.get("timestamp", "")
        )
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process chat message: {str(e)}")

@router.get("/chatrooms/{room_id}/history")
async def get_chat_history(
    room_id: str,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Get the chat history for a specific room"""
    try:
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
        return await chatroom.get_chat_history()
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat history: {str(e)}")

@router.post("/chatrooms/{room_id}/lesson-plan")
async def get_lesson_plan(
    room_id: str,
    request: LessonPlanRequest,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Get a lesson plan for a specific topic in a chatroom"""
    try:
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
        lesson_plan = await chatroom.get_lesson_plan(request.topic, request.difficulty)
        
        return {
            "room_id": room_id,
            "topic": request.topic,
            "difficulty": request.difficulty,
            "lesson_plan": lesson_plan,
            "timestamp": chatroom.created_at.isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get lesson plan: {str(e)}")

@router.post("/chatrooms/{room_id}/practice-exercise")
async def get_practice_exercise(
    room_id: str,
    request: PracticeExerciseRequest,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Get a practice exercise for a specific topic in a chatroom"""
    try:
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
        exercise = await chatroom.get_practice_exercise(request.topic, request.difficulty)
        
        return {
            "room_id": room_id,
            "topic": request.topic,
            "difficulty": request.difficulty,
            "exercise": exercise,
            "timestamp": chatroom.created_at.isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get practice exercise: {str(e)}")

@router.get("/chatrooms/{room_id}/resources")
async def get_current_resources(
    room_id: str,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Get current learning resources for a subject"""
    try:
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
        resources = chatroom.get_current_resources()
        
        return {
            "room_id": room_id,
            "subject": chatroom.subject,
            "resources": resources,
            "timestamp": chatroom.created_at.isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get resources: {str(e)}")

@router.get("/chatrooms/{room_id}/search")
async def search_subject_info(
    room_id: str,
    query: str,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Search for current information about the subject"""
    try:
        chatroom = await chatroom_manager.get_chatroom(room_id)
        if not chatroom:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
        search_results = chatroom.search_subject_info(query)
        
        return {
            "room_id": room_id,
            "subject": chatroom.subject,
            "query": query,
            "search_results": search_results,
            "timestamp": chatroom.created_at.isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to search subject info: {str(e)}")

@router.get("/subjects")
async def get_available_subjects(
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Get list of available subjects"""
    try:
        subjects = await chatroom_manager.get_available_subjects()
        return {
            "available_subjects": subjects,
            "total_subjects": len(subjects)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get subjects: {str(e)}")

@router.delete("/chatrooms/{room_id}")
async def delete_chatroom(
    room_id: str,
    chatroom_manager: ChatroomManager = Depends(get_chatroom_manager)
):
    """Delete a chatroom"""
    try:
        success = await chatroom_manager.delete_chatroom(room_id)
        if success:
            return {"message": f"Chatroom {room_id} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail=f"Chatroom {room_id} not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete chatroom: {str(e)}")

@router.get("/health")
async def educational_health_check():
    """Health check for educational services"""
    return {
        "status": "healthy",
        "service": "Educational Chatrooms",
        "features": [
            "Subject Matter Expert Agents",
            "Web Search Integration",
            "RAG Enhancement",
            "Lesson Planning",
            "Practice Exercises",
            "Real-time Chat"
        ]
    }
