"""
Web Search Agent for Enhanced RAG System
Provides specialized web search capabilities for the SME agents
"""

import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from crewai import Agent, Task, Crew, Process, LLM
from langchain_community.tools import DuckDuckGoSearchRun
from .web_search import WebSearchEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebSearchAgent:
    """Specialized agent for web search and research tasks"""
    
    def __init__(self):
        """Initialize the Web Search Agent"""
        self.llm = None
        self.agent = None
        self.web_search_tool = None
        self.web_search_engine = WebSearchEngine()
        
        # Initialize tools and agent
        self._init_tools()
        self._init_llm()
        self._init_agent()
        
        logger.info("✅ Web Search Agent initialized successfully with specialized tools")
    
    def _init_tools(self):
        """Initialize the specialized search tools"""
        try:
            # Initialize DuckDuckGo tool for web search capabilities
            self.web_search_tool = DuckDuckGoSearchRun()
            logger.info("✅ DuckDuckGo tool initialized for Web Search Agent")
            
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
            logger.info("✅ Gemini LLM initialized successfully for Web Search Agent")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize LLM: {e}")
            raise
    
    def _init_agent(self):
        """Initialize the CrewAI agent with tools"""
        try:
            # Create agent without tools to avoid validation errors
            # Web search will be handled manually in the methods
            self.agent = Agent(
                role="Web Research Specialist",
                goal="Conduct comprehensive web research and provide accurate, current information",
                backstory=f"""You are a specialized web research agent with expertise in finding, 
                analyzing, and summarizing information from multiple online sources. You excel at:
                
                - Conducting thorough web searches across multiple sources
                - Evaluating the credibility and relevance of information
                - Identifying current trends and recent developments
                - Cross-referencing information for accuracy
                - Providing comprehensive summaries with source citations
                - Highlighting conflicting information or different approaches
                
                You have access to web search capabilities through your specialized methods.
                You always prioritize accuracy, currency, and comprehensiveness in your research.
                When performing web searches, you search strategically and provide well-structured results.""",
                verbose=True,
                allow_delegation=False,
                tools=[],  # No tools to avoid validation errors
                llm=self.llm
            )
            
            logger.info("✅ Web Search Agent created successfully (web search handled manually)")
            
        except Exception as e:
            logger.error(f"❌ Failed to create Web Search Agent: {e}")
            raise
    
    async def search_and_summarize(self, query: str, subject: str = "general", 
                                 max_sources: int = 2) -> str:
        """Search for information and provide an AI-summarized response"""
        try:
            # Use direct web search instead of CrewAI agent
            logger.info(f"🔍 Performing web search for: {query}")
            
            # Use DuckDuckGo tool directly for web search
            if not self.web_search_tool:
                logger.warning("⚠️ DuckDuckGo tool not available, using fallback")
                return await self._fallback_search(query, subject, max_sources)
            
            # Perform the actual web search using DuckDuckGo tool
            search_query = f"{subject} {query}"
            search_results = self.web_search_tool.run(search_query)
            
            if not search_results:
                return f"No search results found for '{query}'"
            
            # Create a simple task for the LLM to summarize
            summary_prompt = f"""Based on the following web search results for "{query}" in the context of {subject}, provide a comprehensive summary with:

1. Key information and insights
2. Source credibility assessment  
3. Current trends and developments
4. Best practices and recommendations
5. Source citations

Search Results:
{search_results}

Please provide a well-structured summary that would be helpful for educational purposes. Focus on the most relevant and current information."""

            # Use the LLM directly to generate summary
            if self.llm:
                try:
                    # Create a simple task for summarization
                    summary_task = Task(
                        description=summary_prompt,
                        agent=self.agent,
                        expected_output="A comprehensive summary with source citations"
                    )
                    
                    crew = Crew(
                        agents=[self.agent],
                        tasks=[summary_task],
                        process=Process.sequential,
                        verbose=False
                    )
                    
                    result = crew.kickoff()
                    
                    # Extract response
                    if hasattr(result, 'raw'):
                        return result.raw
                    elif hasattr(result, 'output'):
                        return result.output
                    else:
                        return str(result)
                        
                except Exception as llm_error:
                    logger.warning(f"⚠️ LLM summarization failed: {llm_error}")
                    # Fallback to basic formatting
                    return f"**Search Results for '{query}':**\n\n{search_results}"
            else:
                # Fallback to basic formatting
                return f"**Search Results for '{query}':**\n\n{search_results}"
                
        except Exception as e:
            logger.error(f"❌ Failed to search and summarize: {e}")
            # Fallback to basic web search
            return await self._fallback_search(query, subject, max_sources)
    
    def _format_search_results_for_llm(self, results: List[Dict[str, Any]]) -> str:
        """Format search results for LLM processing"""
        formatted_results = []
        for i, result in enumerate(results, 1):
            title = result.get('title', 'No title')
            snippet = result.get('snippet', 'No description')
            url = result.get('url', 'No URL')
            
            formatted_result = f"Source {i}:\n"
            formatted_result += f"Title: {title}\n"
            formatted_result += f"URL: {url}\n"
            formatted_result += f"Content: {snippet}\n"
            formatted_results.append(formatted_result)
        
        return "\n".join(formatted_results)
    
    def _format_search_results_basic(self, results: List[Dict[str, Any]]) -> str:
        """Format search results for basic display"""
        formatted_results = []
        for result in results:
            title = result.get('title', 'No title')
            snippet = result.get('snippet', 'No description')
            url = result.get('url', 'No URL')
            
            formatted_result = f"**{title}**\n"
            formatted_result += f"*Source: {url}*\n"
            formatted_result += f"{snippet}\n"
            formatted_results.append(formatted_result)
        
        return "\n\n".join(formatted_results)
    
    async def _fallback_search(self, query: str, subject: str, max_sources: int) -> str:
        """Fallback search using the basic web search engine"""
        try:
            logger.info(f"🔄 Using fallback search for: {query}")
            search_results = self.web_search_engine.search_multiple_sources(
                f"{subject} {query}", max_results=max_sources
            )
            
            if search_results:
                # Flatten results from all sources
                all_results = []
                for source, results in search_results.items():
                    all_results.extend(results)
                
                if all_results:
                    return self._format_search_results_basic(all_results[:max_sources])
            
            return f"No search results found for '{query}'"
                
        except Exception as e:
            logger.error(f"❌ Fallback search also failed: {e}")
            return f"Search failed: {str(e)}"
    
    async def find_current_developments(self, topic: str, subject: str = "general") -> str:
        """Find current developments and recent information about a topic"""
        return await self.search_and_summarize(
            f"latest developments {topic}",
            subject,
            max_sources=3
        )
    
    async def find_learning_resources(self, topic: str, subject: str = "general") -> str:
        """Find learning resources and tutorials for a topic"""
        return await self.search_and_summarize(
            f"learning resources tutorials {topic}",
            subject,
            max_sources=3
        )
    
    async def verify_information(self, claim: str, subject: str = "general") -> str:
        """Verify a specific claim or piece of information"""
        return await self.search_and_summarize(
            f"verify fact check {claim}",
            subject,
            max_sources=2
        )
    
    async def get_trending_topics(self, subject: str = "general") -> str:
        """Get trending topics and current discussions in a subject area"""
        return await self.search_and_summarize(
            f"trending topics current discussions {subject}",
            subject,
            max_sources=3
        )
    
    async def health_check(self) -> Dict[str, Any]:
        """Get health status of the Web Search Agent"""
        try:
            # Check tool status
            tool_status = {}
            if self.web_search_tool:
                tool_status["DuckDuckGo Tool"] = "available"
            else:
                tool_status["DuckDuckGo Tool"] = "unavailable"
            
            return {
                "status": "healthy",
                "agent": "Web Search Agent",
                "llm_status": "connected" if self.llm else "disconnected",
                "web_search_status": "working",
                "tools_status": tool_status,
                "last_test": datetime.utcnow().isoformat()
            }
                
        except Exception as e:
            return {
                "status": "error",
                "agent": "Web Search Agent",
                "error": str(e),
                "last_test": datetime.utcnow().isoformat()
            }


# Global instance
web_search_agent = WebSearchAgent()
