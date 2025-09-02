"""
Enhanced RAG (Retrieval-Augmented Generation) system with vector store integration
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from .vector_store import vector_store
from .web_search_agent import web_search_agent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedRAGSystem:
    """Enhanced RAG system combining vector store, web search agent, and knowledge base"""
    
    def __init__(self):
        """Initialize the enhanced RAG system"""
        self.vector_store = vector_store
        self.web_search_agent = web_search_agent
        self.knowledge_cache = {}
        self.cache_ttl = 3600  # 1 hour cache TTL
        
        logger.info("✅ Enhanced RAG system initialized with dedicated web search agent")
    
    async def enhance_response(self, query: str, subject: str, base_response: str = "",
                             use_vector_search: bool = True, use_web_search: bool = True,
                             max_vector_results: int = 3, max_web_results: int = 2) -> str:
        """Enhance a response using multiple knowledge sources"""
        try:
            enhanced_response = base_response
            enhancement_sources = []
            
            # 1. Vector Store Search (Semantic Similarity)
            if use_vector_search:
                vector_results = await self._search_vector_store(query, subject, max_vector_results)
                if vector_results:
                    vector_enhancement = self._format_vector_results(vector_results)
                    enhanced_response += f"\n\n**🧠 Related Knowledge from Database:**\n\n{vector_enhancement}"
                    enhancement_sources.append("Vector Database")
            
            # 2. Web Search Agent (Intelligent Information Gathering)
            if use_web_search:
                web_results = await self._search_web_intelligently(query, subject, max_web_results)
                if web_results:
                    web_enhancement = self._format_web_agent_results(web_results)
                    enhanced_response += f"\n\n**📚 Current Information from Web Research:**\n\n{web_enhancement}"
                    enhancement_sources.append("Web Search Agent")
            
            # 3. Add enhancement note
            if enhancement_sources:
                enhanced_response += f"\n\n**💡 Note:** This response has been enhanced using: {', '.join(enhancement_sources)}. Always verify critical information from official sources."
            
            logger.info(f"✅ Enhanced response using: {enhancement_sources}")
            return enhanced_response
            
        except Exception as e:
            logger.error(f"❌ Error in enhanced RAG: {e}")
            return base_response
    
    async def _search_vector_store(self, query: str, subject: str, max_results: int) -> List[Dict[str, Any]]:
        """Search the vector store for similar knowledge"""
        try:
            # Search for similar documents
            similar_docs = self.vector_store.search_similar(
                query=query,
                subject=subject,
                top_k=max_results,
                similarity_threshold=0.6
            )
            
            # Also search by topic for broader context
            topic_docs = self.vector_store.search_by_topic(
                topic=query,
                subject=subject,
                top_k=max_results
            )
            
            # Combine and deduplicate results
            all_docs = similar_docs + topic_docs
            unique_docs = self._deduplicate_documents(all_docs)
            
            return unique_docs[:max_results]
            
        except Exception as e:
            logger.error(f"❌ Vector store search error: {e}")
            return []
    
    async def _search_web_intelligently(self, query: str, subject: str, max_results: int) -> str:
        """Use the web search agent for intelligent information gathering"""
        try:
            # Use the web search agent for comprehensive search and analysis
            web_results = await self.web_search_agent.search_and_summarize(
                query=query,
                subject=subject,
                max_sources=max_results
            )
            
            return web_results
            
        except Exception as e:
            logger.error(f"❌ Web search agent error: {e}")
            return ""
    
    def _format_vector_results(self, vector_results: List[Dict[str, Any]]) -> str:
        """Format vector search results for display"""
        if not vector_results:
            return ""
        
        formatted_results = []
        for doc in vector_results:
            metadata = doc.get("metadata", {})
            content = doc.get("content", "")
            similarity = doc.get("similarity_score", 0)
            
            # Format the result
            topic = metadata.get("topic", "Unknown Topic")
            difficulty = metadata.get("difficulty", "Unknown")
            source = metadata.get("source", "Database")
            
            formatted_result = f"**{topic}** (Relevance: {similarity:.2f})\n"
            formatted_result += f"*Difficulty: {difficulty} | Source: {source}*\n"
            formatted_result += f"{content[:300]}{'...' if len(content) > 300 else ''}\n"
            
            formatted_results.append(formatted_result)
        
        return "\n".join(formatted_results)
    
    def _format_web_agent_results(self, web_results: str) -> str:
        """Format web search agent results for display"""
        if not web_results:
            return ""
        
        # Since web_results is now a string (AI summary), format it directly
        formatted_result = "**🤖 AI Research Summary:**\n"
        formatted_result += f"{web_results}\n"
        
        return formatted_result
    
    def _deduplicate_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicate documents based on content similarity"""
        if not documents:
            return []
        
        unique_docs = []
        seen_contents = set()
        
        for doc in documents:
            content = doc.get("content", "")
            # Create a simple hash of the content
            content_hash = hash(content[:100])  # Use first 100 chars
            
            if content_hash not in seen_contents:
                seen_contents.add(content_hash)
                unique_docs.append(doc)
        
        return unique_docs
    
    async def add_knowledge_to_vector_store(self, knowledge_entries: List[Dict[str, Any]]) -> List[str]:
        """Add knowledge entries to the vector store"""
        try:
            if not knowledge_entries:
                return []
            
            # Prepare documents for vector store
            documents = []
            for entry in knowledge_entries:
                document = {
                    "content": entry.get("content", ""),
                    "subject": entry.get("subject", ""),
                    "topic": entry.get("topic", ""),
                    "content_type": entry.get("content_type", "text"),
                    "difficulty": entry.get("difficulty", "beginner"),
                    "source": entry.get("source", ""),
                    "source_url": entry.get("source_url", ""),
                    "tags": entry.get("tags", []),
                    "created_at": entry.get("created_at", datetime.utcnow().isoformat())
                }
                documents.append(document)
            
            # Add to vector store
            doc_ids = self.vector_store.add_documents(documents)
            logger.info(f"✅ Added {len(doc_ids)} knowledge entries to vector store")
            
            return doc_ids
            
        except Exception as e:
            logger.error(f"❌ Failed to add knowledge to vector store: {e}")
            return []
    
    async def search_knowledge_base(self, query: str, subject: str = None, 
                                  difficulty: str = None, max_results: int = 10) -> List[Dict[str, Any]]:
        """Search the knowledge base using vector similarity"""
        try:
            results = self.vector_store.search_by_topic(
                topic=query,
                subject=subject,
                difficulty=difficulty,
                top_k=max_results
            )
            
            logger.info(f"✅ Found {len(results)} knowledge base entries for query: {query[:50]}...")
            return results
            
        except Exception as e:
            logger.error(f"❌ Knowledge base search error: {e}")
            return []
    
    async def get_knowledge_stats(self) -> Dict[str, Any]:
        """Get statistics about the knowledge base"""
        try:
            stats = self.vector_store.get_collection_stats()
            return stats
        except Exception as e:
            logger.error(f"❌ Failed to get knowledge stats: {e}")
            return {}
    
    async def update_knowledge_entry(self, doc_id: str, new_content: str, 
                                   new_metadata: Dict[str, Any] = None) -> bool:
        """Update a knowledge entry in the vector store"""
        try:
            success = self.vector_store.update_document(doc_id, new_content, new_metadata)
            if success:
                logger.info(f"✅ Updated knowledge entry {doc_id}")
            return success
        except Exception as e:
            logger.error(f"❌ Failed to update knowledge entry {doc_id}: {e}")
            return False
    
    async def delete_knowledge_entry(self, doc_id: str) -> bool:
        """Delete a knowledge entry from the vector store"""
        try:
            success = self.vector_store.delete_document(doc_id)
            if success:
                logger.info(f"✅ Deleted knowledge entry {doc_id}")
            return success
        except Exception as e:
            logger.error(f"❌ Failed to delete knowledge entry {doc_id}: {e}")
            return False
    
    async def create_lesson_plan_with_rag(self, topic: str, subject: str, 
                                        difficulty: str = "beginner") -> str:
        """Create a lesson plan using RAG-enhanced knowledge"""
        try:
            # Search knowledge base for relevant content
            knowledge_results = await self.search_knowledge_base(
                query=topic,
                subject=subject,
                difficulty=difficulty,
                max_results=5
            )
            
            # Use web search agent for current information
            web_results = await self.web_search_agent.search_and_summarize(
                query=f"lesson plan {topic} {subject} {difficulty}",
                subject=subject,
                max_sources=3
            )
            
            # Combine knowledge sources
            combined_knowledge = self._combine_knowledge_sources(knowledge_results, web_results)
            
            # Create enhanced lesson plan
            lesson_plan = self._generate_lesson_plan(topic, subject, difficulty, combined_knowledge)
            
            return lesson_plan
            
        except Exception as e:
            logger.error(f"❌ Failed to create lesson plan with RAG: {e}")
            return f"Failed to create lesson plan: {str(e)}"
    
    def _combine_knowledge_sources(self, vector_results: List[Dict[str, Any]], 
                                 web_results: str) -> Dict[str, Any]:
        """Combine knowledge from vector store and web search agent"""
        combined = {
            "vector_knowledge": vector_results,
            "web_knowledge": web_results,
            "total_sources": len(vector_results) + (1 if web_results else 0)
        }
        return combined
    
    def _generate_lesson_plan(self, topic: str, subject: str, difficulty: str, 
                             knowledge: Dict[str, Any]) -> str:
        """Generate a lesson plan using combined knowledge"""
        try:
            lesson_plan = f"# Lesson Plan: {topic.title()} ({subject.title()})\n\n"
            lesson_plan += f"**Difficulty Level:** {difficulty.title()}\n\n"
            
            # Add knowledge base insights
            vector_knowledge = knowledge.get("vector_knowledge", [])
            if vector_knowledge:
                lesson_plan += "## 📚 Knowledge Base Insights\n\n"
                for doc in vector_knowledge[:3]:
                    metadata = doc.get("metadata", {})
                    content = doc.get("content", "")
                    lesson_plan += f"**{metadata.get('topic', 'Topic')}:** {content[:200]}...\n\n"
            
            # Add web search agent insights
            web_knowledge = knowledge.get("web_knowledge", "")
            if web_knowledge:
                lesson_plan += "## 🌐 Current Information & Best Practices\n\n"
                lesson_plan += f"{web_knowledge}\n\n"
            
            lesson_plan += "## 📋 Learning Objectives\n\n"
            lesson_plan += f"By the end of this lesson, students will be able to:\n"
            lesson_plan += f"• Understand the fundamentals of {topic}\n"
            lesson_plan += f"• Apply {topic} concepts in practical scenarios\n"
            lesson_plan += f"• Demonstrate proficiency at {difficulty} level\n\n"
            
            lesson_plan += "## 🔧 Prerequisites\n\n"
            lesson_plan += f"• Basic understanding of {subject}\n"
            lesson_plan += f"• Familiarity with fundamental programming concepts\n\n"
            
            lesson_plan += "## 📖 Lesson Content\n\n"
            lesson_plan += f"This lesson will cover:\n"
            lesson_plan += f"1. Introduction to {topic}\n"
            lesson_plan += f"2. Core concepts and principles\n"
            lesson_plan += f"3. Practical examples and exercises\n"
            lesson_plan += f"4. Common challenges and solutions\n\n"
            
            lesson_plan += "## 💡 Additional Resources\n\n"
            lesson_plan += f"• Official {subject.title()} documentation\n"
            lesson_plan += f"• Online tutorials and courses\n"
            lesson_plan += f"• Community forums and discussions\n\n"
            
            lesson_plan += "---\n"
            lesson_plan += f"*This lesson plan was generated using AI-enhanced knowledge retrieval with current web research.*"
            
            return lesson_plan
            
        except Exception as e:
            logger.error(f"❌ Failed to generate lesson plan: {e}")
            return f"Error generating lesson plan: {str(e)}"
    
    async def clear_knowledge_base(self) -> bool:
        """Clear all knowledge from the vector store"""
        try:
            success = self.vector_store.clear_collection()
            if success:
                logger.info("✅ Cleared knowledge base")
            return success
        except Exception as e:
            logger.error(f"❌ Failed to clear knowledge base: {e}")
            return False
    
    async def get_web_search_agent_health(self) -> Dict[str, Any]:
        """Get health status of the web search agent"""
        try:
            return await self.web_search_agent.health_check()
        except Exception as e:
            return {
                "status": "error",
                "agent": "Web Search Agent",
                "error": str(e)
            }


# Global enhanced RAG instance
enhanced_rag = EnhancedRAGSystem()

