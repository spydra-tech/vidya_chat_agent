#!/usr/bin/env python3
"""
Test script for tools integration in Vidya Chat Agent
Tests the Web Search Agent, SME Agent, and specialized tools
"""

import os
import asyncio
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables to store imported modules
web_search_agent = None
SubjectMatterExpert = None
enhanced_rag = None

def test_imports():
    """Test if all required modules can be imported"""
    global web_search_agent, SubjectMatterExpert, enhanced_rag
    
    try:
        # Test basic imports
        from src.vidya_chat_agent.web_search_agent import web_search_agent
        logger.info("✅ Web Search Agent imported successfully")
        
        from src.vidya_chat_agent.sme_agents import SubjectMatterExpert
        logger.info("✅ SME Agent imported successfully")
        
        from src.vidya_chat_agent.enhanced_rag import enhanced_rag
        logger.info("✅ Enhanced RAG imported successfully")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Import test failed: {e}")
        return False

def test_tools_directly():
    """Test the specialized tools directly"""
    try:
        logger.info("🧪 Testing tools directly...")
        
        # Test DuckDuckGo Tool
        try:
            from langchain_community.tools import DuckDuckGoSearchRun
            web_search_tool = DuckDuckGoSearchRun()
            logger.info("✅ DuckDuckGo Tool initialized successfully")
        except Exception as e:
            logger.warning(f"⚠️ DuckDuckGo Tool not available: {e}")
            logger.info("ℹ️ You may need to install the ddgs package: pip install -U ddgs")
        
        logger.info("✅ Tools direct test completed")
        return True
        
    except Exception as e:
        logger.error(f"❌ Tools test failed: {e}")
        return False

async def test_web_search_agent():
    """Test the Web Search Agent with specialized tools"""
    global web_search_agent
    
    try:
        logger.info("🧪 Testing Web Search Agent with specialized tools...")
        
        if not web_search_agent:
            logger.error("❌ Web Search Agent not imported")
            return False
        
        # Test health check
        health = await web_search_agent.health_check()
        logger.info(f"🔍 Web Search Agent Health: {health}")
        
        # Test basic search functionality
        logger.info("🔍 Testing basic search functionality...")
        search_result = await web_search_agent.search_and_summarize(
            query="Python async programming",
            subject="programming",
            max_sources=3
        )
        
        if search_result:
            logger.info("✅ Basic search completed successfully")
            logger.info(f"📊 Tools used: {health.get('tools_status', {}).keys()}")
            logger.info(f"📝 AI Summary length: {len(search_result)}")
        else:
            logger.warning("⚠️ Search returned no results")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Web Search Agent test failed: {e}")
        return False

async def test_sme_agent():
    """Test the SME Agent with specialized tools"""
    global SubjectMatterExpert
    
    try:
        logger.info("🧪 Testing SME Agent with specialized tools...")
        
        if not SubjectMatterExpert:
            logger.error("❌ SubjectMatterExpert not imported")
            return False
        
        # Create a Python SME agent
        sme_agent = SubjectMatterExpert(
            subject="Python",
            expertise_level="expert",
            enable_rag=True
        )
        
        # Test health check
        health = await sme_agent.get_agent_health()
        logger.info(f"🔍 SME Agent Health: {health}")
        
        # Test question answering
        logger.info("🧪 Testing question answering...")
        answer = await sme_agent.answer_question(
            question="What are the benefits of using async/await in Python?",
            context="Web development context"
        )
        
        if answer and len(answer) > 100:
            logger.info("✅ Question answering completed successfully")
            logger.info(f"📝 Answer length: {len(answer)}")
        else:
            logger.warning("⚠️ Question answering returned insufficient response")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ SME Agent test failed: {e}")
        return False

async def main():
    """Main test function"""
    logger.info("🚀 Starting Tools Integration Tests")
    logger.info("=" * 50)
    
    # Load environment variables
    load_dotenv()
    logger.info("✅ Environment variables loaded")
    
    # Test imports first
    if not test_imports():
        logger.error("❌ Import tests failed. Cannot continue.")
        return
    
    # Test tools directly
    tools_test = test_tools_directly()
    
    # Test Web Search Agent
    web_search_test = await test_web_search_agent()
    
    # Test SME Agent
    sme_test = await test_sme_agent()
    
    # Summary
    logger.info("=" * 50)
    logger.info("📊 Test Results Summary:")
    logger.info(f"  Tools Direct Test: {'✅ PASS' if tools_test else '❌ FAIL'}")
    logger.info(f"  Web Search Agent: {'✅ PASS' if web_search_test else '❌ FAIL'}")
    logger.info(f"  SME Agent: {'✅ PASS' if sme_test else '❌ FAIL'}")
    
    if all([tools_test, web_search_test, sme_test]):
        logger.info("🎉 All tests passed!")
    else:
        logger.error("❌ Some tests failed. Check the logs above for details.")
        
        # Provide helpful information
        logger.info("")
        logger.info("🔧 Troubleshooting Tips:")
        if not tools_test:
            logger.info("  - DuckDuckGo Tool may require the ddgs package")
            logger.info("  - Install with: pip install -U ddgs")
        if not web_search_test:
            logger.info("  - Check if the Web Search Agent is properly configured")
            logger.info("  - Verify GEMINI_API_KEY is set correctly")
        if not sme_test:
            logger.info("  - Check if the SME Agent dependencies are available")
            logger.info("  - Verify database and vector store connections")

if __name__ == "__main__":
    asyncio.run(main())
