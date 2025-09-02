# 🎓 Educational Chatroom Features

## Overview

The Vidya Chat Agent now includes **Subject Matter Expert (SME) Agents** that act as specialized teachers for specific subjects. Students can create chatrooms for different topics and learn through interactive conversations with AI-powered experts.

## 🚀 Key Features

### 1. **Subject Matter Expert Agents**
- **Specialized Knowledge**: Each agent is an expert in their specific subject
- **Teaching Expertise**: Designed to break down complex concepts into understandable explanations
- **Adaptive Learning**: Adjusts teaching style based on student level and needs
- **Real-time Updates**: Stays current with latest developments and best practices

### 2. **Web Search Integration**
- **DuckDuckGo**: No API key required, instant answers and related topics
- **Wikipedia**: Comprehensive article search and information
- **Stack Overflow**: Programming-specific questions and solutions
- **Multi-source Search**: Combines results from multiple sources for comprehensive information

### 3. **RAG (Retrieval-Augmented Generation)**
- **Enhanced Responses**: Combines AI knowledge with real-time web information
- **Current Information**: Always provides the most up-to-date knowledge
- **Source Attribution**: Includes links and references to original sources
- **Knowledge Validation**: Cross-references information across multiple sources

### 4. **Educational Tools**
- **Lesson Planning**: Structured learning plans for specific topics
- **Practice Exercises**: Hands-on problems with solutions and explanations
- **Resource Discovery**: Current learning materials and tutorials
- **Progress Tracking**: Chat history and learning progress

## 📚 Supported Subjects

### **Programming & Development**
- **Python**: Fundamentals, data science, web development, automation
- **JavaScript**: Core concepts, frameworks, Node.js, modern features
- **DSA**: Data structures, algorithms, complexity analysis, problem-solving
- **Web Development**: Full-stack development, modern frameworks, best practices
- **Machine Learning**: Algorithms, neural networks, practical applications

### **Custom Subjects**
- Add any subject by creating a new chatroom
- Agents automatically adapt their expertise to the subject
- Knowledge base expands based on web search results

## 🏫 How to Use

### 1. **Create a Chatroom**
```bash
# Create a Python programming chatroom
curl -X POST "http://localhost:8000/educational/chatrooms" \
     -H "Content-Type: application/json" \
     -d '{
       "subject": "python",
       "enable_rag": true
     }'
```

### 2. **Start Learning**
```bash
# Ask a question in the chatroom
curl -X POST "http://localhost:8000/educational/chatrooms/{room_id}/chat" \
     -H "Content-Type: application/json" \
     -d '{
       "message": "What are Python decorators?",
       "user_id": "student1"
     }'
```

### 3. **Get Lesson Plans**
```bash
# Request a lesson plan for a specific topic
curl -X POST "http://localhost:8000/educational/chatrooms/{room_id}/lesson-plan" \
     -H "Content-Type: application/json" \
     -d '{
       "topic": "object-oriented programming",
       "difficulty": "intermediate"
     }'
```

### 4. **Practice with Exercises**
```bash
# Get a practice exercise
curl -X POST "http://localhost:8000/educational/chatrooms/{room_id}/practice-exercise" \
     -H "Content-Type: application/json" \
     -d '{
       "topic": "functions",
       "difficulty": "beginner"
     }'
```

## 🔧 API Endpoints

### **Chatroom Management**
- `POST /educational/chatrooms` - Create a new chatroom
- `GET /educational/chatrooms` - List all chatrooms
- `GET /educational/chatrooms/{room_id}` - Get chatroom info
- `DELETE /educational/chatrooms/{room_id}` - Delete a chatroom

### **Learning Features**
- `POST /educational/chatrooms/{room_id}/chat` - Chat with the SME
- `POST /educational/chatrooms/{room_id}/lesson-plan` - Get lesson plan
- `POST /educational/chatrooms/{room_id}/practice-exercise` - Get practice exercise
- `GET /educational/chatrooms/{room_id}/resources` - Get current resources
- `GET /educational/chatrooms/{room_id}/search` - Search subject information

### **Information & Discovery**
- `GET /educational/subjects` - List available subjects
- `GET /educational/health` - Health check for educational services

## 💡 Learning Scenarios

### **Scenario 1: Learning Python from Scratch**
1. Create a Python chatroom
2. Ask: "What is Python and why should I learn it?"
3. Request lesson plan for "variables and data types"
4. Practice with exercises on "functions"
5. Get current resources and tutorials

### **Scenario 2: JavaScript Interview Preparation**
1. Create a JavaScript chatroom
2. Ask: "What are closures in JavaScript?"
3. Get practice exercises on "async programming"
4. Search for latest ES2024 features
5. Review chat history for learning progress

### **Scenario 3: DSA Problem Solving**
1. Create a DSA chatroom
2. Ask: "How do I solve the two-sum problem?"
3. Get lesson plan on "hash tables"
4. Practice with similar problems
5. Learn optimization techniques

## 🎯 Benefits for Students

### **Personalized Learning**
- **Adaptive Teaching**: Agents adjust to your learning level
- **Custom Pace**: Learn at your own speed
- **Focused Topics**: Concentrate on specific areas you want to master

### **Real-time Knowledge**
- **Current Information**: Always up-to-date with latest developments
- **Best Practices**: Learn industry-standard approaches
- **Trending Topics**: Stay current with emerging technologies

### **Interactive Experience**
- **Natural Conversation**: Chat naturally like with a real teacher
- **Immediate Feedback**: Get instant answers to your questions
- **Follow-up Questions**: Deep dive into any topic

### **Practical Application**
- **Hands-on Exercises**: Practice with real problems
- **Real-world Examples**: See how concepts apply in practice
- **Project Guidance**: Get help with your coding projects

## 🔍 Web Search Sources

### **DuckDuckGo**
- **Instant Answers**: Quick facts and definitions
- **Related Topics**: Discover connected concepts
- **No API Key**: Free to use, no setup required

### **Wikipedia**
- **Comprehensive Articles**: In-depth explanations
- **Academic Sources**: Scholarly information and references
- **Multilingual**: Access to knowledge in multiple languages

### **Stack Overflow**
- **Programming Solutions**: Real-world code examples
- **Community Knowledge**: Best practices from developers
- **Problem-Solving**: Learn from actual coding challenges

## 🚀 Getting Started

### **1. Install Dependencies**
```bash
uv sync
```

### **2. Test the System**
```bash
python test_educational.py
```

### **3. Start the Server**
```bash
python main.py
```

### **4. Explore the API**
- Visit: http://localhost:8000/docs
- Navigate to: http://localhost:8000/educational
- Try creating your first chatroom!

### **5. Create Your First Chatroom**
```bash
# Example: Python Programming Chatroom
curl -X POST "http://localhost:8000/educational/chatrooms" \
     -H "Content-Type: application/json" \
     -d '{"subject": "python"}'
```

## 🎓 Best Practices

### **For Students**
1. **Start Simple**: Begin with basic concepts before moving to advanced topics
2. **Ask Follow-ups**: Don't hesitate to ask for clarification or examples
3. **Practice Regularly**: Use the practice exercises to reinforce learning
4. **Explore Resources**: Take advantage of the current resources provided
5. **Track Progress**: Review chat history to see your learning journey

### **For Educators**
1. **Create Focused Rooms**: Use specific subjects for targeted learning
2. **Enable RAG**: Turn on web search for comprehensive knowledge
3. **Monitor Progress**: Check chat history to understand student needs
4. **Customize Content**: Adapt lesson plans to your curriculum
5. **Integrate with LMS**: Use the API to integrate with existing systems

## 🔮 Future Enhancements

### **Planned Features**
- **Multi-language Support**: Learn in your preferred language
- **Video Integration**: Combine with video tutorials and demonstrations
- **Collaborative Learning**: Group chatrooms for team learning
- **Assessment Tools**: Quizzes and progress tracking
- **Integration APIs**: Connect with popular learning platforms

### **Customization Options**
- **Subject Templates**: Pre-built expertise for common subjects
- **Difficulty Levels**: Automatic content adaptation
- **Learning Styles**: Visual, auditory, and kinesthetic preferences
- **Progress Analytics**: Detailed learning metrics and insights

## 🆘 Troubleshooting

### **Common Issues**
1. **Chatroom Creation Fails**: Check if the subject is supported
2. **Web Search Errors**: Verify internet connectivity
3. **Slow Responses**: Complex queries may take longer to process
4. **Memory Issues**: Large chat histories may impact performance

### **Getting Help**
- Check the API documentation at `/docs`
- Review the health endpoint for service status
- Test individual components with the test scripts
- Check server logs for detailed error information

---

**🎉 Ready to start learning? Create your first educational chatroom and begin your journey with AI-powered education!**
