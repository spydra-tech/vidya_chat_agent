"""
AI Agents module using CrewAI
"""

from crewai import Agent, Task, Crew, Process, LLM
from typing import List, Dict, Any
import os


class VidyaChatAgents:
    """Manages the AI agents for the chat system"""
    
    def __init__(self, gemini_api_key: str = None):
        """Initialize the agents with Gemini API key"""
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        if not self.gemini_api_key:
            raise ValueError("Gemini API key is required. Set GEMINI_API_KEY environment variable.")
        
        # Get model name from environment
        model_name = os.getenv("GEMINI_MODEL", "gemini/gemini-1.5-flash")
        print(f"🔧 Using Gemini model: {model_name}")
        
        # Initialize the LLM using CrewAI's LLM class
        try:
            self.llm = LLM(
                api_key=self.gemini_api_key,
                model=model_name,
                temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.7"))
            )
            print("✅ Gemini LLM initialized successfully")
        except Exception as e:
            print(f"❌ Error initializing Gemini LLM: {e}")
            raise
        
        # Create agents
        self.agents = self._create_agents()
    
    def _create_agents(self) -> Dict[str, Agent]:
        """Create and return the AI agents"""
        
        # Research Agent - Gathers information and context
        research_agent = Agent(
            role="Research Specialist",
            goal="Gather comprehensive information and context about user queries",
            backstory="""You are an expert research specialist with vast knowledge across multiple domains. 
            You excel at finding relevant information, understanding context, and providing well-researched insights.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
        
        # Analysis Agent - Analyzes and processes information
        analysis_agent = Agent(
            role="Analysis Expert",
            goal="Analyze information, identify patterns, and provide deep insights",
            backstory="""You are a brilliant analyst who excels at critical thinking, pattern recognition, 
            and providing actionable insights. You can break down complex problems and explain them clearly.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
        
        # Response Agent - Crafts final responses
        response_agent = Agent(
            role="Communication Specialist",
            goal="Craft clear, engaging, and helpful responses to user queries",
            backstory="""You are a skilled communicator who excels at explaining complex topics in simple terms. 
            You always provide helpful, accurate, and engaging responses that address the user's needs.""",
            verbose=True,
            allow_delegation=False,
            llm=self.llm
        )
        
        return {
            "research": research_agent,
            "analysis": analysis_agent,
            "response": response_agent
        }
    
    def process_query(self, user_query: str) -> str:
        """Process a user query through the agent workflow"""
        
        print(f"🤖 Processing query: {user_query[:50]}...")
        
        try:
            # Create tasks for the agents
            research_task = Task(
                description=f"""Research and gather information about: {user_query}
                
                Focus on:
                1. Key facts and data
                2. Relevant context
                3. Current state of knowledge
                4. Any recent developments
                
                Provide comprehensive research findings.""",
                agent=self.agents["research"],
                expected_output="Detailed research findings with sources and context"
            )
            
            analysis_task = Task(
                description=f"""Analyze the research findings about: {user_query}
                
                Provide:
                1. Key insights and patterns
                2. Analysis of implications
                3. Identification of important factors
                4. Recommendations or conclusions
                
                Use the research from the previous task.""",
                agent=self.agents["analysis"],
                expected_output="Comprehensive analysis with insights and recommendations",
                context=[research_task]
            )
            
            response_task = Task(
                description=f"""Create a final response about: {user_query}
                
                Based on the research and analysis, provide:
                1. A clear, engaging answer to the user's query
                2. Key takeaways and insights
                3. Additional helpful information
                4. A friendly, conversational tone
                
                Make sure the response is helpful, accurate, and easy to understand.""",
                agent=self.agents["response"],
                expected_output="Final response that directly answers the user's query",
                context=[research_task, analysis_task]
            )
            
            # Create and run the crew
            print("🚀 Creating crew and executing tasks...")
            crew = Crew(
                agents=list(self.agents.values()),
                tasks=[research_task, analysis_task, response_task],
                process=Process.sequential,
                verbose=True
            )
            
            # Execute the workflow
            print("⚡ Executing agent workflow...")
            result = crew.kickoff()
            
            print("✅ Query processing completed successfully")
            
            # Extract the raw output from CrewOutput object
            if hasattr(result, 'raw'):
                return result.raw
            elif hasattr(result, 'output'):
                return result.output
            else:
                return str(result)
            
        except Exception as e:
            print(f"❌ Error in process_query: {e}")
            print(f"❌ Error type: {type(e).__name__}")
            raise
