"""
Subject Matter Expert (SME) Agents for Educational Chatrooms
"""

import os
import uuid
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from crewai import Agent, Task, Crew, Process, LLM
from langchain_community.tools import DuckDuckGoSearchRun
from .enhanced_rag import enhanced_rag
from .web_search_agent import web_search_agent
from .database import db_manager, Chatroom, ChatMessage, User, ChatroomParticipant
from sqlalchemy import select, update, delete
from sqlalchemy.orm import selectinload

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SubjectMatterExpert:
    """AI agent specialized in a specific subject matter"""
    
    def __init__(self, subject: str, expertise_level: str = "expert", enable_rag: bool = True):
        """Initialize the SME agent"""
        self.subject = subject.lower()
        self.expertise_level = expertise_level
        self.enable_rag = enable_rag
        self.llm = None
        self.agent = None
        
        # Initialize tools
        self.web_search_tool = None
        self._init_tools()
        
        # Initialize LLM and agent
        self._init_llm()
        self._init_agent()
        
        logger.info(f"✅ SME Agent initialized for {subject} with RAG: {enable_rag} and specialized tools")
    
    def _init_tools(self):
        """Initialize the specialized search tools"""
        try:
            # Initialize DuckDuckGo tool for web search capabilities
            self.web_search_tool = DuckDuckGoSearchRun()
            logger.info("✅ DuckDuckGo tool initialized for SME Agent")
            
        except Exception as e:
            logger.warning(f"⚠️ Web search tool failed to initialize: {e}")
            self.web_search_tool = None
    
    def _init_llm(self):
        """Initialize the LLM for the agent"""
        try:
            model_name = os.getenv("GEMINI_MODEL", "gemini/gemini-1.5-flash")
            api_key = os.getenv("GEMINI_API_KEY")
            
            if not api_key:
                raise ValueError("GEMINI_API_KEY not set")
            
            # Initialize the LLM using CrewAI's LLM class
            self.llm = LLM(
                api_key=api_key,
                model=model_name,
                temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.7"))
            )
            logger.info("✅ Gemini LLM initialized successfully for SME Agent")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize LLM: {e}")
            raise
    
    def _init_agent(self):
        """Initialize the CrewAI agent with tools"""
        try:
           
           
            # Create agent without tools to avoid validation errors
            # Web search will be handled manually in the methods
            tools = []
            
            
            rag_context = """
            You have access to an advanced knowledge retrieval system that combines:
            - A comprehensive knowledge base with semantic search capabilities
            - Real-time web research through a specialized web search agent
            - Current information and best practices from multiple sources
            
            This allows you to provide the most up-to-date, accurate, and comprehensive answers.
            """ if self.enable_rag else ""
            
            logger.info(f"✅ SME Agent created for {self.subject} (web search handled manually)")
            
            self.agent = Agent(
                role=f"{self.subject.title()} Subject Matter Expert",
                goal=f"Provide expert guidance, explanations, and educational support in {self.subject}",
                backstory=f"""You are a highly qualified {self.subject} expert with extensive experience 
                in teaching and mentoring students. You have deep knowledge of {self.subject} fundamentals, 
                advanced concepts, and practical applications.
                
                Your expertise includes:
                - Core concepts and principles of {self.subject}
                - Best practices and industry standards
                - Common challenges and solutions
                - Practical examples and real-world applications
                - Learning strategies and study techniques
                - Current trends and developments in {self.subject}
                
                {rag_context}
                
                You have access to web search capabilities through your specialized methods.
                You are patient, encouraging, and adapt your explanations to the student's level. 
                You always provide clear, accurate information and encourage critical thinking.
                When appropriate, use your web search capabilities to verify information and provide current, up-to-date details.""",
                verbose=True,
                allow_delegation=False,
                tools=tools,  # No tools to avoid validation errors
                llm=self.llm
            )
            
        except Exception as e:
            logger.error(f"❌ Failed to create SME agent: {e}")
            raise
    
    async def create_lesson_plan(self, topic: str, difficulty: str = "beginner", 
                                learning_objectives: List[str] = None) -> str:
        """Create a comprehensive lesson plan for a topic"""
        try:
            if self.enable_rag:
                # Use enhanced RAG for comprehensive lesson planning
                lesson_plan = await enhanced_rag.create_lesson_plan_with_rag(
                    topic=topic,
                    subject=self.subject,
                    difficulty=difficulty
                )
                return lesson_plan
            
            # Fallback to basic lesson plan creation with tools
            lesson_task = Task(
                description=f"""Create a comprehensive lesson plan for {topic} in {self.subject}.
                
                Difficulty Level: {difficulty}
                Learning Objectives: {', '.join(learning_objectives) if learning_objectives else 'Standard objectives'}
                
                Use your tools to:
                1. Search for current best practices and recent developments in {topic}
                2. Find up-to-date learning resources and tutorials
                3. Verify any claims or information you include
                
                Include:
                1. Learning objectives
                2. Prerequisites
                3. Main concepts to cover
                4. Examples and exercises
                5. Assessment methods
                6. Additional resources
                
                Make it engaging and appropriate for {difficulty} level students.
                Use your tools to ensure the information is current and accurate.""",
                agent=self.agent,
                expected_output="A structured lesson plan with clear sections and learning objectives"
            )
            
            crew = Crew(
                agents=[self.agent],
                tasks=[lesson_task],
                process=Process.sequential,
                verbose=True
            )
            
            result = crew.kickoff()
            
            # Extract response
            if hasattr(result, 'raw'):
                return result.raw
            elif hasattr(result, 'output'):
                return result.output
            else:
                return str(result)
                
        except Exception as e:
            logger.error(f"❌ Failed to create lesson plan: {e}")
            return f"Failed to create lesson plan: {str(e)}"
    
    async def answer_question(self, question: str, context: str = None) -> str:
        """Answer a student's question with comprehensive information"""
        try:
            if self.enable_rag:
                # Use enhanced RAG for comprehensive answers
                enhanced_answer = await enhanced_rag.enhance_response(
                    query=question,
                    subject=self.subject,
                    base_response="",
                    use_vector_search=True,
                    use_web_search=True
                )
                return enhanced_answer
            
            # Fallback to basic question answering with tools
            answer_task = Task(
                description=f"""Answer the following question about {self.subject}: {question}
                
                Context: {context if context else 'No additional context provided'}
                
                Use your tools to:
                1. Search for current information and recent developments related to this question
                2. Verify any specific claims or facts you mention
                3. Find additional examples or resources to support your answer
                
                Provide:
                1. A clear, accurate answer
                2. Explanation of key concepts
                3. Examples if helpful
                4. Additional context or related information
                5. Suggestions for further learning
                
                Be thorough but accessible to students.
                Use your tools to ensure your answer is current and well-supported.""",
                agent=self.agent,
                expected_output="A comprehensive answer with explanations and examples"
            )
            
            crew = Crew(
                agents=[self.agent],
                tasks=[answer_task],
                process=Process.sequential,
                verbose=True
            )
            
            result = crew.kickoff()
            
            # Extract response
            if hasattr(result, 'raw'):
                return result.raw
            elif hasattr(result, 'output'):
                return result.output
            else:
                return str(result)
                
        except Exception as e:
            logger.error(f"❌ Failed to answer question: {e}")
            return f"Failed to answer question: {str(e)}"
    
    async def get_agent_health(self) -> Dict[str, Any]:
        """Get health status of the SME agent and its tools"""
        try:
            # Check tool status
            tool_status = {}
            if self.web_search_tool:
                tool_status["DuckDuckGo Tool"] = "available"
            else:
                tool_status["DuckDuckGo Tool"] = "unavailable"
            
            return {
                "status": "healthy",
                "agent": f"SME Agent ({self.subject})",
                "llm_status": "connected" if self.llm else "disconnected",
                "rag_enabled": self.enable_rag,
                "tools_status": tool_status,
                "expertise_level": self.expertise_level,
                "last_check": datetime.utcnow().isoformat()
            }
                
        except Exception as e:
            return {
                "status": "error",
                "agent": f"SME Agent ({self.subject})",
                "error": str(e),
                "last_check": datetime.utcnow().isoformat()
            }


class EducationalChatroom:
    """Educational chatroom with SME agent"""
    
    def __init__(self, room_id: str, subject: str, title: str, description: str, 
                 owner_id: str, enable_rag: bool = True, created_at: datetime = None):
        """Initialize the educational chatroom"""
        self.room_id = room_id
        self.subject = subject.lower()
        self.title = title
        self.description = description
        self.owner_id = owner_id
        self.enable_rag = enable_rag
        self.created_at = created_at or datetime.utcnow()
        
        # Initialize SME agent
        self.sme_agent = SubjectMatterExpert(subject, enable_rag=enable_rag)
        
        # Database session
        self.db_session = None
        
        logger.info(f"✅ Educational chatroom '{title}' initialized for {subject}")
    
    async def send_message(self, user_id: str, message: str, message_type: str = "chat") -> str:
        """Send a message and get SME response"""
        try:
            # Process message based on type
            if message_type == "lesson_plan":
                response = await self.sme_agent.create_lesson_plan(message)
            else:
                # Regular chat - use question answering
                response = await self.sme_agent.answer_question(message)
            
            # Save the message and response to database
            try:
                from .sme_agents import chatroom_manager
                await chatroom_manager.save_chat_message(
                    room_id=self.room_id,
                    user_id=user_id,
                    message=message,
                    response=response,
                    message_type=message_type
                )
            except Exception as db_error:
                logger.warning(f"⚠️ Failed to save message to database: {db_error}")
                # Continue even if database save fails
            
            return response
            
        except Exception as e:
            logger.error(f"❌ Failed to send message: {e}")
            return f"Error processing message: {str(e)}"
    
    async def get_chat_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history for the room from database"""
        try:
            # Use the global chatroom manager to get chat history
            from .sme_agents import chatroom_manager
            return await chatroom_manager.get_chat_history(self.room_id, limit)
        except Exception as e:
            logger.error(f"❌ Failed to get chat history: {e}")
            return []
    
    async def get_lesson_plan(self, topic: str, difficulty: str = "beginner") -> str:
        """Get a lesson plan for a specific topic"""
        try:
            return await self.sme_agent.create_lesson_plan(topic, difficulty)
        except Exception as e:
            logger.error(f"❌ Failed to get lesson plan: {e}")
            return f"Failed to create lesson plan: {str(e)}"
    
    async def get_practice_exercise(self, topic: str, difficulty: str = "beginner", 
                                  exercise_type: str = "coding") -> str:
        """Get practice exercises for a topic"""
        try:
            # TODO: Implement practice exercise generation
            return f"Practice exercises for {topic} ({difficulty} level, {exercise_type} type) - Coming soon!"
        except Exception as e:
            logger.error(f"❌ Failed to get practice exercise: {e}")
            return f"Failed to get practice exercise: {str(e)}"
    
    def get_current_resources(self) -> List[Dict[str, Any]]:
        """Get current learning resources for the subject"""
        try:
            # TODO: Implement resource retrieval from knowledge base
            return [
                {
                    "title": f"{self.subject.title()} Fundamentals",
                    "type": "documentation",
                    "url": f"https://docs.python.org/3/",
                    "description": f"Official {self.subject.title()} documentation"
                }
            ]
        except Exception as e:
            logger.error(f"❌ Failed to get resources: {e}")
            return []
    
    def search_subject_info(self, query: str) -> Dict[str, Any]:
        """Search for information about the subject"""
        try:
            # TODO: Implement actual search functionality
            return {
                "query": query,
                "subject": self.subject,
                "results": [
                    {
                        "title": f"Search results for '{query}' in {self.subject}",
                        "content": f"Information about {query} in {self.subject} - Coming soon!"
                    }
                ]
            }
        except Exception as e:
            logger.error(f"❌ Failed to search subject info: {e}")
            return {"error": str(e)}


class ChatroomManager:
    """Manager for educational chatrooms with PostgreSQL persistence"""
    
    def __init__(self):
        """Initialize the chatroom manager"""
        self.chatrooms = {}  # In-memory cache for active chatrooms
        logger.info("✅ Chatroom manager initialized with PostgreSQL persistence")
    
    async def create_chatroom(self, subject: str, title: str, description: str, 
                            owner_id: str, enable_rag: bool = True) -> str:
        """Create a new educational chatroom and save to PostgreSQL"""
        try:
            # Generate unique room ID
            room_id = f"{subject}_{uuid.uuid4().hex[:8]}"
            
            # Create database session
            async with db_manager.session_factory() as session:
                # Create chatroom in database
                # Handle owner_id - if it's not a valid UUID, set to None
                try:
                    owner_uuid = uuid.UUID(owner_id) if owner_id else None
                except ValueError:
                    owner_uuid = None  # Invalid UUID format, set to None
                
                db_chatroom = Chatroom(
                    room_id=room_id,
                    subject=subject,
                    title=title,
                    description=description,
                    owner_id=owner_uuid,
                    enable_rag=enable_rag,
                    created_at=datetime.utcnow()
                )
                
                session.add(db_chatroom)
                await session.commit()
                await session.refresh(db_chatroom)
                
                # Create in-memory chatroom instance for active use
                chatroom = EducationalChatroom(
                    room_id=room_id,
                    subject=subject,
                    title=title,
                    description=description,
                    owner_id=owner_id,
                    enable_rag=enable_rag,
                    created_at=db_chatroom.created_at
                )
                
                # Cache the chatroom
                self.chatrooms[room_id] = chatroom
                
                logger.info(f"✅ Created chatroom '{title}' with ID: {room_id} (saved to PostgreSQL)")
                return room_id
            
        except Exception as e:
            logger.error(f"❌ Failed to create chatroom: {e}")
            raise
    
    async def get_chatroom(self, room_id: str) -> Optional[EducationalChatroom]:
        """Get a chatroom by ID (from cache or database)"""
        try:
            # First check in-memory cache
            if room_id in self.chatrooms:
                return self.chatrooms[room_id]
            
            # If not in cache, load from database
            async with db_manager.session_factory() as session:
                stmt = select(Chatroom).where(Chatroom.room_id == room_id)
                result = await session.execute(stmt)
                db_chatroom = result.scalar_one_or_none()
                
                if db_chatroom:
                    # Create in-memory instance and cache it
                    chatroom = EducationalChatroom(
                        room_id=db_chatroom.room_id,
                        subject=db_chatroom.subject,
                        title=db_chatroom.title,
                        description=db_chatroom.description,
                        owner_id=str(db_chatroom.owner_id) if db_chatroom.owner_id else "system",
                        enable_rag=db_chatroom.enable_rag,
                        created_at=db_chatroom.created_at
                    )
                    
                    # Cache the chatroom
                    self.chatrooms[room_id] = chatroom
                    logger.info(f"✅ Loaded chatroom '{room_id}' from PostgreSQL")
                    return chatroom
                
                return None
                
        except Exception as e:
            logger.error(f"❌ Failed to get chatroom {room_id}: {e}")
            return None
    
    async def list_chatrooms(self) -> List[Dict[str, Any]]:
        """List all available chatrooms from database"""
        try:
            async with db_manager.session_factory() as session:
                # Get chatrooms from database with message counts
                stmt = select(Chatroom).options(selectinload(Chatroom.messages))
                result = await session.execute(stmt)
                db_chatrooms = result.scalars().all()
                
                formatted_chatrooms = []
                for db_chatroom in db_chatrooms:
                    # Count messages for this chatroom
                    message_count = len(db_chatroom.messages) if db_chatroom.messages else 0
                    
                    formatted_chatrooms.append({
                        "room_id": db_chatroom.room_id,
                        "subject": db_chatroom.subject,
                        "title": db_chatroom.title,
                        "description": db_chatroom.description,
                        "owner_id": str(db_chatroom.owner_id) if db_chatroom.owner_id else "system",
                        "rag_enabled": db_chatroom.enable_rag,
                        "created_at": db_chatroom.created_at.isoformat(),
                        "message_count": message_count,
                        "active_users": 1  # TODO: Implement actual active user tracking
                    })
                
                return formatted_chatrooms
                
        except Exception as e:
            logger.error(f"❌ Failed to list chatrooms: {e}")
            return []
    
    async def get_available_subjects(self) -> List[str]:
        """Get list of available subjects from database"""
        try:
            async with db_manager.session_factory() as session:
                # Get unique subjects from database
                stmt = select(Chatroom.subject).distinct()
                result = await session.execute(stmt)
                subjects = [row[0] for row in result.fetchall()]
                
                # Add default subjects if none exist
                if not subjects:
                    subjects = ["python", "javascript", "dsa", "mathematics", "science", "programming"]
                
                return sorted(subjects)
                
        except Exception as e:
            logger.error(f"❌ Failed to get available subjects: {e}")
            # Return default subjects as fallback
            return ["python", "javascript", "dsa", "mathematics", "science", "programming"]
    
    async def save_chat_message(self, room_id: str, user_id: str, message: str, 
                               response: str, message_type: str = "chat") -> bool:
        """Save a chat message to the database"""
        try:
            async with db_manager.session_factory() as session:
                # Get chatroom ID from room_id
                stmt = select(Chatroom.id).where(Chatroom.room_id == room_id)
                result = await session.execute(stmt)
                chatroom_id = result.scalar_one_or_none()
                
                if not chatroom_id:
                    logger.error(f"❌ Chatroom {room_id} not found in database")
                    return False
                
                # Create chat message
                # Handle user_id - if it's not a valid UUID, set to None
                try:
                    user_uuid = uuid.UUID(user_id) if user_id else None
                except ValueError:
                    user_uuid = None  # Invalid UUID format, set to None
                
                chat_message = ChatMessage(
                    chatroom_id=chatroom_id,
                    user_id=user_uuid,
                    message=message,
                    response=response,
                    message_type=message_type,
                    created_at=datetime.utcnow()
                )
                
                session.add(chat_message)
                await session.commit()
                
                logger.info(f"✅ Saved chat message for room {room_id}")
                return True
                
        except Exception as e:
            logger.error(f"❌ Failed to save chat message: {e}")
            return False
    
    async def get_chat_history(self, room_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history for a room from database"""
        try:
            async with db_manager.session_factory() as session:
                # Get chatroom ID
                stmt = select(Chatroom.id).where(Chatroom.room_id == room_id)
                result = await session.execute(stmt)
                chatroom_id = result.scalar_one_or_none()
                
                if not chatroom_id:
                    return []
                
                # Get messages for this chatroom
                stmt = (
                    select(ChatMessage)
                    .where(ChatMessage.chatroom_id == chatroom_id)
                    .order_by(ChatMessage.created_at.desc())
                    .limit(limit)
                )
                result = await session.execute(stmt)
                messages = result.scalars().all()
                
                # Format messages
                formatted_messages = []
                for msg in reversed(messages):  # Reverse to get chronological order
                    formatted_messages.append({
                        "id": str(msg.id),
                        "user_id": str(msg.user_id) if msg.user_id else "system",
                        "message": msg.message,
                        "response": msg.response,
                        "message_type": msg.message_type,
                        "created_at": msg.created_at.isoformat(),
                        "metadata": msg.message_metadata
                    })
                
                return formatted_messages
                
        except Exception as e:
            logger.error(f"❌ Failed to get chat history for {room_id}: {e}")
            return []
    
    async def delete_chatroom(self, room_id: str) -> bool:
        """Delete a chatroom from database and cache"""
        try:
            async with db_manager.session_factory() as session:
                # Delete from database
                stmt = delete(Chatroom).where(Chatroom.room_id == room_id)
                result = await session.execute(stmt)
                await session.commit()
                
                if result.rowcount > 0:
                    # Remove from cache
                    if room_id in self.chatrooms:
                        del self.chatrooms[room_id]
                    
                    logger.info(f"✅ Deleted chatroom {room_id}")
                    return True
                else:
                    logger.warning(f"⚠️ Chatroom {room_id} not found for deletion")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Failed to delete chatroom {room_id}: {e}")
            return False


# Global chatroom manager instance
chatroom_manager = ChatroomManager()

