"""
Web search capabilities for enhanced knowledge retrieval
"""

import requests
import json
from typing import List, Dict, Any, Optional
import os
from datetime import datetime
import time


class WebSearchEngine:
    """Web search engine for real-time information retrieval"""
    
    def __init__(self):
        """Initialize the web search engine"""
        # You can add API keys for different search services here
        self.search_apis = {
            "duckduckgo": self._search_duckduckgo,
            "wikipedia": self._search_wikipedia,
            "stackoverflow": self._search_stackoverflow
        }
    
    def search(self, query: str, source: str = "duckduckgo", max_results: int = 5) -> List[Dict[str, Any]]:
        """Search for information on the web"""
        try:
            if source in self.search_apis:
                return self.search_apis[source](query, max_results)
            else:
                return self._search_duckduckgo(query, max_results)
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    def _search_duckduckgo(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search using DuckDuckGo (no API key required)"""
        try:
            # DuckDuckGo Instant Answer API
            url = "https://api.duckduckgo.com/"
            params = {
                "q": query,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            # Extract relevant information
            if data.get("Abstract"):
                results.append({
                    "title": data.get("Heading", "DuckDuckGo Result"),
                    "snippet": data.get("Abstract", ""),
                    "url": data.get("AbstractURL", ""),
                    "source": "duckduckgo",
                    "type": "instant_answer"
                })
            
            # Add related topics
            for topic in data.get("RelatedTopics", [])[:max_results-1]:
                if isinstance(topic, dict) and topic.get("Text"):
                    results.append({
                        "title": topic.get("Text", "").split(" - ")[0] if " - " in topic.get("Text", "") else topic.get("Text", ""),
                        "snippet": topic.get("Text", ""),
                        "url": topic.get("FirstURL", ""),
                        "source": "duckduckgo",
                        "type": "related_topic"
                    })
            
            return results[:max_results]
            
        except Exception as e:
            print(f"DuckDuckGo search error: {e}")
            return []
    
    def _search_wikipedia(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search Wikipedia for information"""
        try:
            # Wikipedia Search API
            search_url = "https://en.wikipedia.org/w/api.php"
            search_params = {
                "action": "query",
                "format": "json",
                "list": "search",
                "srsearch": query,
                "srlimit": max_results
            }
            
            response = requests.get(search_url, params=search_params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            for item in data.get("query", {}).get("search", []):
                results.append({
                    "title": item.get("title", ""),
                    "snippet": item.get("snippet", "").replace("<span class=\"searchmatch\">", "").replace("</span>", ""),
                    "url": f"https://en.wikipedia.org/wiki/{item.get('title', '').replace(' ', '_')}",
                    "source": "wikipedia",
                    "type": "article"
                })
            
            return results
            
        except Exception as e:
            print(f"Wikipedia search error: {e}")
            return []
    
    def _search_stackoverflow(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search Stack Overflow for programming questions"""
        try:
            # Stack Exchange API
            url = "https://api.stackexchange.com/2.3/search/advanced"
            params = {
                "order": "desc",
                "sort": "relevance",
                "q": query,
                "site": "stackoverflow",
                "pagesize": max_results,
                "filter": "withbody"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = []
            
            for item in data.get("items", []):
                results.append({
                    "title": item.get("title", ""),
                    "snippet": item.get("body", "")[:200] + "..." if len(item.get("body", "")) > 200 else item.get("body", ""),
                    "url": item.get("link", ""),
                    "source": "stackoverflow",
                    "type": "question",
                    "score": item.get("score", 0),
                    "answer_count": item.get("answer_count", 0)
                })
            
            return results
            
        except Exception as e:
            print(f"Stack Overflow search error: {e}")
            return []
    
    def search_multiple_sources(self, query: str, sources: List[str] = None, max_results: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        """Search multiple sources and return organized results"""
        if sources is None:
            sources = ["duckduckgo", "wikipedia", "stackoverflow"]
        
        results = {}
        for source in sources:
            if source in self.search_apis:
                results[source] = self.search(query, source, max_results)
        
        return results


class RAGEnhancer:
    """Retrieval-Augmented Generation enhancer for SME agents"""
    
    def __init__(self, web_search: WebSearchEngine = None):
        """Initialize the RAG enhancer"""
        self.web_search = web_search or WebSearchEngine()
        self.knowledge_cache = {}
        self.cache_ttl = 3600  # 1 hour cache TTL
    
    def enhance_response(self, query: str, subject: str, base_response: str = "") -> str:
        """Enhance a response with real-time web information"""
        try:
            # Search for relevant information
            search_query = f"{subject} {query}"
            web_results = self.web_search.search_multiple_sources(search_query, max_results=3)
            
            # Filter and process results
            relevant_info = self._process_web_results(web_results, query, subject)
            
            if not relevant_info:
                return base_response
            
            # Enhance the response
            enhanced_response = f"""{base_response}

**📚 Additional Information from Recent Sources:**

{relevant_info}

**💡 Note:** This information has been retrieved from current sources to provide you with the most up-to-date knowledge. Always verify critical information from official sources."""
            
            return enhanced_response
            
        except Exception as e:
            print(f"RAG enhancement error: {e}")
            return base_response
    
    def _process_web_results(self, web_results: Dict[str, List[Dict[str, Any]]], query: str, subject: str) -> str:
        """Process web search results into relevant information"""
        relevant_info = []
        
        for source, results in web_results.items():
            if results:
                source_name = source.replace("_", " ").title()
                relevant_info.append(f"**{source_name}:**")
                
                for result in results[:2]:  # Limit to 2 results per source
                    title = result.get("title", "")
                    snippet = result.get("snippet", "")
                    url = result.get("url", "")
                    
                    if title and snippet:
                        relevant_info.append(f"• **{title}**: {snippet}")
                        if url:
                            relevant_info.append(f"  Source: {url}")
                        relevant_info.append("")
        
        return "\n".join(relevant_info) if relevant_info else ""
    
    def get_subject_resources(self, subject: str) -> List[Dict[str, Any]]:
        """Get current resources and information for a subject"""
        try:
            search_query = f"latest {subject} learning resources tutorials 2024"
            results = self.web_search.search_multiple_sources(search_query, max_results=5)
            
            resources = []
            for source, source_results in results.items():
                for result in source_results:
                    resources.append({
                        "title": result.get("title", ""),
                        "description": result.get("snippet", ""),
                        "url": result.get("url", ""),
                        "source": source,
                        "timestamp": datetime.now().isoformat()
                    })
            
            return resources
            
        except Exception as e:
            print(f"Error getting subject resources: {e}")
            return []
    
    def clear_cache(self):
        """Clear the knowledge cache"""
        self.knowledge_cache.clear()
