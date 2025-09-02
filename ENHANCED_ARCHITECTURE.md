# 🚀 Enhanced Vidya Chat Agent Architecture

## Overview

The enhanced Vidya Chat Agent now features a **production-ready architecture** with:

- **🔄 Vector Database (Quadrant DB)**: For semantic search and similarity matching
- **🗄️ PostgreSQL**: For persistent storage of chatrooms, users, and chat history
- **🧠 Enhanced RAG**: Advanced knowledge retrieval combining vector search and web search
- **📊 Analytics**: Learning session tracking and performance metrics
- **🐳 Docker**: Easy deployment and scaling

## 🏗️ Architecture Components

### 1. Vector Database (Quadrant DB)
- **Purpose**: Semantic search and similarity matching
- **Deployment**: Docker container with health checks
- **Features**:
  - Document embeddings using Sentence Transformers
  - Similarity search with configurable thresholds
  - Topic-based filtering and categorization
  - Metadata storage for enhanced search
  - RESTful API for easy integration
  - Web-based management interface

### 2. PostgreSQL Database
- **Purpose**: Persistent storage and relational data management
- **Deployment**: Docker container with persistent volumes
- **Tables**:
  - `users`: User management and authentication
  - `chatrooms`: Educational chatroom configuration
  - `chat_messages`: Chat history and responses
  - `knowledge_base`: Knowledge entries with vector references
  - `learning_sessions`: Analytics and progress tracking
  - `chatroom_participants`: User participation management

### 3. Enhanced RAG System
- **Purpose**: Advanced knowledge retrieval and response enhancement
- **Features**:
  - Vector store semantic search
  - Real-time web search integration
  - Knowledge base enrichment
  - Response enhancement with multiple sources
  - Deduplication and relevance scoring

### 4. SME Agents
- **Purpose**: Subject Matter Expert AI agents for education
- **Capabilities**:
  - Subject-specific expertise
  - RAG-enhanced responses
  - Lesson plan generation
  - Practice exercise creation
  - Adaptive difficulty levels

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.11+
- UV package manager
- Gemini API key

### 1. Setup Environment
```bash
# Clone the repository
git clone <your-repo>
cd Vidya_chat_agent

# Run the enhanced setup script
./setup_enhanced.sh
```

### 2. Configure Environment
```bash
# Edit .env file
cp config.example .env

# Set your API keys
GEMINI_API_KEY=your_actual_gemini_key
QUADRANT_API_KEY=dev_key_123  # For development
```

### 3. Start Services
```bash
# Start all services (PostgreSQL, Quadrant DB, Redis)
docker-compose up -d

# Initialize Quadrant DB
python init_quadrant.py

# Run database migrations
uv run alembic upgrade head
```

### 4. Start Application
```bash
uv run python main.py
```

## 🐳 Docker Services

### Service Overview
```yaml
# PostgreSQL Database
postgres:5432 - Main database

# Quadrant DB Vector Store  
quadrant:8001 - Vector database API

# Redis Cache
redis:6379 - Caching and sessions

# pgAdmin
pgadmin:5050 - Database management

# Quadrant UI
quadrant_ui:8002 - Vector store management
```

### Service Management
```bash
# Start all services
docker-compose up -d

# View service status
docker-compose ps

# View logs
docker-compose logs -f quadrant

# Stop services
docker-compose down

# Restart specific service
docker-compose restart quadrant
```

## 📊 Database Schema

### Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);
```

### Chatrooms Table
```sql
CREATE TABLE chatrooms (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    room_id VARCHAR(100) UNIQUE NOT NULL,
    subject VARCHAR(100) NOT NULL,
    title VARCHAR(255),
    description TEXT,
    owner_id UUID REFERENCES users(id),
    enable_rag BOOLEAN DEFAULT TRUE,
    is_public BOOLEAN DEFAULT TRUE,
    max_participants INTEGER DEFAULT 50,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Knowledge Base Table
```sql
CREATE TABLE knowledge_base (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    chatroom_id UUID REFERENCES chatrooms(id),
    subject VARCHAR(100) NOT NULL,
    topic VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    content_type VARCHAR(50) DEFAULT 'text',
    difficulty VARCHAR(50) DEFAULT 'beginner',
    source VARCHAR(255),
    source_url VARCHAR(500),
    tags JSONB,
    embedding_id VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

## 🔍 Vector Store Operations

### Adding Documents
```python
from src.vidya_chat_agent.vector_store import vector_store

# Add knowledge to vector store
documents = [
    {
        "content": "Python functions are blocks of reusable code...",
        "subject": "python",
        "topic": "functions",
        "difficulty": "beginner",
        "source": "Python Documentation"
    }
]

doc_ids = vector_store.add_documents(documents)
```

### Semantic Search
```python
# Search for similar documents
similar_docs = vector_store.search_similar(
    query="How do I create a function in Python?",
    subject="python",
    top_k=5,
    similarity_threshold=0.7
)

# Search by topic
topic_docs = vector_store.search_by_topic(
    topic="functions",
    subject="python",
    difficulty="beginner"
)
```

## 🧠 Enhanced RAG Usage

### Response Enhancement
```python
from src.vidya_chat_agent.enhanced_rag import enhanced_rag

# Enhance a response with RAG
enhanced_response = await enhanced_rag.enhance_response(
    query="What are Python decorators?",
    subject="python",
    base_response="Decorators are a way to modify functions...",
    use_vector_search=True,
    use_web_search=True
)
```

### Knowledge Base Management
```python
# Add knowledge to the system
knowledge_entries = [
    {
        "content": "Decorators use the @ symbol...",
        "subject": "python",
        "topic": "decorators",
        "difficulty": "intermediate"
    }
]

doc_ids = await enhanced_rag.add_knowledge_to_vector_store(knowledge_entries)

# Search knowledge base
results = await enhanced_rag.search_knowledge_base(
    query="decorators",
    subject="python",
    difficulty="intermediate"
)
```

## 🎓 Educational Features

### Creating Chatrooms
```python
from src.vidya_chat_agent.sme_agents import chatroom_manager

# Create a new chatroom
room_id = await chatroom_manager.create_chatroom(
    subject="python",
    title="Python Fundamentals",
    description="Learn Python basics with AI assistance",
    enable_rag=True
)
```

### Chatting with SME Agents
```python
# Get chatroom
chatroom = await chatroom_manager.get_chatroom(room_id)

# Send a message
response = await chatroom.send_message(
    user_id="student_123",
    message="What are Python functions?",
    message_type="chat"
)
```

### Getting Lesson Plans
```python
# Get a lesson plan
lesson_plan = await chatroom.send_message(
    user_id="student_123",
    message="functions",
    message_type="lesson_plan"
)
```

## 🔧 Configuration Options

### Environment Variables
```bash
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/vidya_chat_agent
DB_ECHO=false

# Vector Store (Quadrant DB)
QUADRANT_API_URL=http://localhost:8001
QUADRANT_API_KEY=your_quadrant_api_key_here
QUADRANT_PROJECT_ID=vidya_chat_agent
QUADRANT_ENVIRONMENT=development
VECTOR_STORE_COLLECTION=vidya_knowledge_base
EMBEDDING_MODEL=all-MiniLM-L6-v2

# RAG Configuration
RAG_ENABLED=true
RAG_VECTOR_RESULTS=3
RAG_WEB_RESULTS=2
RAG_SIMILARITY_THRESHOLD=0.6

# Web Search
WEB_SEARCH_ENABLED=true
WEB_SEARCH_TIMEOUT=10
```

### Performance Tuning
```python
# Adjust similarity thresholds
vector_store.search_similar(
    query="your query",
    similarity_threshold=0.8  # Higher = more strict
)

# Control result counts
enhanced_rag.enhance_response(
    query="your query",
    max_vector_results=5,  # More vector results
    max_web_results=3      # More web results
)
```

## 📈 Monitoring and Analytics

### Database Statistics
```python
# Get chatroom statistics
chatrooms = await chatroom_manager.list_chatrooms()

# Get detailed room info
room_info = await chatroom_manager.get_room_info(room_id)

# Get knowledge base stats
kb_stats = await enhanced_rag.get_knowledge_stats()
```

### Learning Analytics
```python
# Track learning sessions
# (Implemented in the database schema)
# - Session duration
# - Topics covered
# - Difficulty progression
# - Completion rates
```

## 🐳 Docker Deployment

### Services
- **PostgreSQL**: Main database
- **Quadrant DB**: Vector database with API
- **Redis**: Caching and session storage
- **pgAdmin**: Database management interface
- **Quadrant UI**: Vector store management interface

### Ports
- PostgreSQL: 5432
- Quadrant DB: 8001
- Redis: 6379
- pgAdmin: 5050
- Quadrant UI: 8002
- Application: 8000

### Commands
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Restart specific service
docker-compose restart quadrant
```

## 🔒 Security Considerations

### Database Security
- Use strong passwords for PostgreSQL
- Limit network access to database
- Regular backups
- Connection pooling

### Vector Store Security
- API key authentication for Quadrant DB
- Network isolation in Docker
- Rate limiting (future enhancement)
- Access control (future enhancement)

### API Security
- Rate limiting
- Input validation
- CORS configuration
- Authentication (future enhancement)

## 🚀 Scaling Considerations

### Horizontal Scaling
- Multiple application instances
- Load balancer
- Database read replicas
- Redis clustering
- Quadrant DB clustering

### Performance Optimization
- Database indexing
- Query optimization
- Caching strategies
- Vector store optimization
- Embedding model optimization

## 🧪 Testing

### Database Tests
```bash
# Test database connection
uv run python -c "
import asyncio
from src.vidya_chat_agent.database import db_manager
asyncio.run(db_manager.create_tables())
"
```

### Vector Store Tests
```bash
# Test vector store
uv run python -c "
from src.vidya_chat_agent.vector_store import vector_store
print(vector_store.get_collection_stats())
"
```

### RAG Tests
```bash
# Test enhanced RAG
uv run python -c "
import asyncio
from src.vidya_chat_agent.enhanced_rag import enhanced_rag
asyncio.run(enhanced_rag.get_knowledge_stats())
"
```

### Quadrant DB Tests
```bash
# Test Quadrant DB connection
python init_quadrant.py
```

## 📚 API Endpoints

### Educational Endpoints
- `POST /educational/chatrooms` - Create chatroom
- `GET /educational/chatrooms` - List chatrooms
- `POST /educational/chatrooms/{room_id}/chat` - Send message
- `GET /educational/chatrooms/{room_id}/history` - Get chat history
- `POST /educational/chatrooms/{room_id}/lesson-plan` - Get lesson plan
- `POST /educational/chatrooms/{room_id}/practice-exercise` - Get exercise

### Vector Store Endpoints
- `GET /vector/stats` - Get collection statistics
- `POST /vector/add` - Add documents
- `GET /vector/search` - Search documents
- `DELETE /vector/{doc_id}` - Delete document

### Database Endpoints
- `GET /db/health` - Database health check
- `GET /db/stats` - Database statistics
- `POST /db/migrate` - Run migrations

## 🔮 Future Enhancements

### Planned Features
- User authentication and authorization
- Advanced analytics dashboard
- Multi-language support
- Mobile application
- Integration with LMS platforms
- Advanced ML model training
- Real-time collaboration features

### Performance Improvements
- Vector store optimization
- Database query optimization
- Caching strategies
- CDN integration
- Microservices architecture

## 📞 Support

### Troubleshooting
1. Check Docker containers: `docker-compose ps`
2. View logs: `docker-compose logs -f`
3. Test database: `uv run alembic current`
4. Test Quadrant DB: `python init_quadrant.py`
5. Verify environment: Check `.env` file

### Common Issues
- **Database connection failed**: Check if PostgreSQL is running
- **Vector store errors**: Check if Quadrant DB is running and accessible
- **RAG not working**: Check web search API limits and vector store health
- **Performance issues**: Review database indexes, caching, and vector store optimization

### Health Checks
```bash
# Check all services
docker-compose ps

# Check specific service logs
docker-compose logs quadrant

# Test Quadrant DB health
curl http://localhost:8001/health

# Test PostgreSQL connection
docker exec vidya_chat_postgres pg_isready -U postgres
```

---

**🎉 Congratulations!** You now have a production-ready educational AI platform with advanced vector search, persistent storage, and enhanced RAG capabilities, all running in Docker containers for easy management and scaling.
