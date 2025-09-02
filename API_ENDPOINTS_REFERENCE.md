# Vidya Chat Agent API - Complete Endpoints Reference

## Overview
The Vidya Chat Agent API provides a comprehensive platform for AI-powered educational chatrooms with Subject Matter Expert (SME) agents, web search integration, and RAG (Retrieval-Augmented Generation) enhancement.

## Base URL
```
http://localhost:8000
```

## API Documentation
Interactive API documentation is available at: `/docs` (Swagger UI)

---

## 1. Core API Endpoints

### 1.1 Root Endpoint
**GET** `/`
- **Description**: Welcome message and API overview
- **Response**: API information, version, and available features
- **Example Response**:
```json
{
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
```

### 1.2 Health Check
**GET** `/health`
- **Description**: Overall system health status
- **Response**: System status and version information
- **Example Response**:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "agents_ready": true
}
```

### 1.3 Agents Information
**GET** `/agents/info`
- **Description**: Information about available AI agents
- **Response**: Details about research, analysis, and communication agents
- **Example Response**:
```json
{
  "total_agents": 3,
  "agents": {
    "research": {
      "role": "Research Specialist",
      "goal": "Gather comprehensive information and context about user queries"
    },
    "analysis": {
      "role": "Analysis Expert", 
      "goal": "Analyze information, identify patterns, and provide deep insights"
    },
    "response": {
      "role": "Communication Specialist",
      "goal": "Craft clear, engaging, and helpful responses to user queries"
    }
  }
}
```

### 1.4 Reset Agents
**POST** `/agents/reset`
- **Description**: Reset all AI agents to their initial state
- **Response**: Confirmation of reset operation

---

## 2. Educational Chatrooms Endpoints

### 2.1 Educational Health Check
**GET** `/educational/health`
- **Description**: Health status of educational services
- **Response**: Service status and available features
- **Example Response**:
```json
{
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
```

### 2.2 Available Subjects
**GET** `/educational/subjects`
- **Description**: List of available educational subjects
- **Response**: Available subjects and total count
- **Example Response**:
```json
{
  "available_subjects": [
    "dsa",
    "javascript", 
    "mathematics",
    "programming",
    "python",
    "science"
  ],
  "total_subjects": 6
}
```

### 2.3 List Chatrooms
**GET** `/educational/chatrooms`
- **Description**: List all available educational chatrooms
- **Response**: Array of chatroom information
- **Example Response**:
```json
[
  {
    "room_id": "python_abc12345",
    "subject": "python",
    "title": "Python Basics",
    "description": "Learn Python fundamentals",
    "owner_id": "user123",
    "enable_rag": true,
    "created_at": "2024-01-01T00:00:00",
    "message_count": 0,
    "active_users": 1
  }
]
```

### 2.4 Create Chatroom
**POST** `/educational/chatrooms`
- **Description**: Create a new educational chatroom
- **Request Body**:
```json
{
  "subject": "python",
  "title": "Python Basics",
  "description": "Learn Python fundamentals",
  "owner_id": "user123",
  "enable_rag": true
}
```
- **Response**: Created chatroom information
- **Example Response**:
```json
{
  "room_id": "python_abc12345",
  "subject": "python",
  "title": "Python Basics",
  "description": "Learn Python fundamentals",
  "owner_id": "user123",
  "enable_rag": true,
  "created_at": "2024-01-01T00:00:00",
  "message_count": 0,
  "active_users": 1
}
```

### 2.5 Get Chatroom Info
**GET** `/educational/chatrooms/{room_id}`
- **Description**: Get information about a specific chatroom
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Response**: Detailed chatroom information

### 2.6 Delete Chatroom
**DELETE** `/educational/chatrooms/{room_id}`
- **Description**: Delete a specific chatroom
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Response**: Confirmation of deletion

---

## 3. Chat and Learning Endpoints

### 3.1 Send Chat Message
**POST** `/educational/chatrooms/{room_id}/chat`
- **Description**: Send a message in a chatroom and get SME response
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Request Body**:
```json
{
  "message": "What are Python decorators?",
  "user_id": "user123"
}
```
- **Response**: AI-generated response from the SME agent
- **Example Response**:
```json
{
  "response": "Python decorators are functions that modify or enhance other functions...",
  "room_id": "python_abc12345",
  "user_id": "user123",
  "timestamp": "2024-01-01T00:00:00"
}
```

### 3.2 Get Chat History
**GET** `/educational/chatrooms/{room_id}/history`
- **Description**: Get chat history for a specific room
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Response**: Array of chat messages and responses

### 3.3 Create Lesson Plan
**POST** `/educational/chatrooms/{room_id}/lesson-plan`
- **Description**: Generate a lesson plan for a specific topic
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Request Body**:
```json
{
  "topic": "Python Decorators",
  "difficulty": "intermediate"
}
```
- **Response**: Comprehensive lesson plan with learning objectives, content, and exercises

### 3.4 Get Practice Exercise
**POST** `/educational/chatrooms/{room_id}/practice-exercise`
- **Description**: Generate practice exercises for a topic
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Request Body**:
```json
{
  "topic": "Python Functions",
  "difficulty": "beginner",
  "exercise_type": "coding"
}
```
- **Response**: Practice exercises with solutions and explanations

### 3.5 Get Learning Resources
**GET** `/educational/chatrooms/{room_id}/resources`
- **Description**: Get current learning resources for a subject
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Response**: Curated learning resources, tutorials, and references

### 3.6 Search Subject Information
**GET** `/educational/chatrooms/{room_id}/search?query={search_query}`
- **Description**: Search for current information about the subject
- **Path Parameters**: `room_id` - Unique identifier of the chatroom
- **Query Parameters**: `query` - Search term
- **Response**: Search results with current information and sources

---

## 4. AI Chat Endpoints

### 4.1 General Chat
**POST** `/chat`
- **Description**: Send a general query to the AI agents
- **Request Body**:
```json
{
  "query": "Explain machine learning concepts",
  "context": "For a beginner audience"
}
```
- **Response**: AI-generated response using the research, analysis, and communication agents

---

## 5. Data Models

### 5.1 Chatroom Response
```json
{
  "room_id": "string",
  "subject": "string", 
  "title": "string",
  "description": "string",
  "owner_id": "string",
  "enable_rag": "boolean",
  "created_at": "string (ISO datetime)",
  "message_count": "integer",
  "active_users": "integer"
}
```

### 5.2 Chat Message Request
```json
{
  "message": "string",
  "user_id": "string"
}
```

### 5.3 Chat Message Response
```json
{
  "response": "string",
  "room_id": "string",
  "user_id": "string", 
  "timestamp": "string (ISO datetime)"
}
```

### 5.4 Lesson Plan Request
```json
{
  "topic": "string",
  "difficulty": "string (beginner|intermediate|advanced)"
}
```

### 5.5 Practice Exercise Request
```json
{
  "topic": "string",
  "difficulty": "string (beginner|intermediate|advanced)",
  "exercise_type": "string (coding|quiz|problem_solving)"
}
```

---

## 6. Error Responses

All endpoints return consistent error responses:

```json
{
  "detail": "Error description message"
}
```

Common HTTP status codes:
- **200**: Success
- **201**: Created
- **400**: Bad Request
- **404**: Not Found
- **500**: Internal Server Error

---

## 7. Usage Examples

### 7.1 Complete Learning Session Flow

1. **Check available subjects**:
   ```bash
   curl http://localhost:8000/educational/subjects
   ```

2. **Create a Python chatroom**:
   ```bash
   curl -X POST http://localhost:8000/educational/chatrooms \
     -H "Content-Type: application/json" \
     -d '{
       "subject": "python",
       "title": "Python Basics",
       "description": "Learn Python fundamentals",
       "owner_id": "user123",
       "enable_rag": true
     }'
   ```

3. **Ask a question**:
   ```bash
   curl -X POST http://localhost:8000/educational/chatrooms/python_abc12345/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "What are Python functions?",
       "user_id": "user123"
     }'
   ```

4. **Get a lesson plan**:
   ```bash
   curl -X POST http://localhost:8000/educational/chatrooms/python_abc12345/lesson-plan \
     -H "Content-Type: application/json" \
     -d '{
       "topic": "Python Functions",
       "difficulty": "beginner"
     }'
   ```

5. **Get practice exercises**:
   ```bash
   curl -X POST http://localhost:8000/educational/chatrooms/python_abc12345/practice-exercise \
     -H "Content-Type: application/json" \
     -d '{
       "topic": "Python Functions",
       "difficulty": "beginner",
       "exercise_type": "coding"
     }'
   ```

### 7.2 General AI Chat

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Explain the concept of recursion in programming",
    "context": "For a computer science student"
  }'
```

---

## 8. Configuration

The API requires the following environment variables:

```bash
# Gemini AI Configuration
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini/gemini-1.5-flash
GEMINI_TEMPERATURE=0.7

# Qdrant Vector Database
QDRANT_API_URL=http://localhost:6333

# PostgreSQL Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/vidya_chat_agent

# Redis (optional)
REDIS_HOST=localhost
REDIS_PORT=6379
```

---

## 9. Features and Capabilities

### 9.1 AI Agents
- **Research Specialist**: Gathers comprehensive information
- **Analysis Expert**: Identifies patterns and provides insights
- **Communication Specialist**: Crafts clear, engaging responses

### 9.2 Subject Matter Experts
- Specialized agents for different subjects (Python, JavaScript, DSA, etc.)
- Web search integration for current information
- RAG enhancement for comprehensive answers

### 9.3 Educational Features
- Interactive lesson planning
- Practice exercise generation
- Real-time chat with AI tutors
- Learning resource curation
- Progress tracking

### 9.4 Technical Features
- Vector database integration (Qdrant)
- PostgreSQL for persistent storage
- Redis for caching (optional)
- Docker containerization
- Comprehensive logging and monitoring

---

## 10. Troubleshooting

### 10.1 Common Issues

1. **Tool Validation Errors**: The API now handles tools manually to avoid CrewAI validation issues
2. **Async/Await Issues**: All database and external service calls are properly awaited
3. **Database Connection**: Ensure PostgreSQL is running and accessible
4. **Vector Database**: Verify Qdrant is running on port 6333

### 10.2 Health Checks

- **System Health**: `/health`
- **Educational Services**: `/educational/health`
- **Database**: Check Docker container status
- **Vector Store**: Check Qdrant container status

### 10.3 Logs

Check application logs for detailed error information and debugging.

---

This API provides a comprehensive platform for AI-powered education with real-time chat, lesson planning, and interactive learning experiences.
