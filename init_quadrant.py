#!/usr/bin/env python3
"""
Quadrant DB Initialization Script
This script helps set up and test the Quadrant DB connection
"""

import os
import sys
import requests
import time
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_quadrant_health():
    """Check if Quadrant DB is healthy"""
    try:
        api_url = os.getenv("QUADRANT_API_URL", "http://localhost:8001")
        response = requests.get(f"{api_url}/health", timeout=10)
        
        if response.status_code == 200:
            print("✅ Quadrant DB is healthy")
            return True
        else:
            print(f"❌ Quadrant DB health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to Quadrant DB: {e}")
        return False

def create_collection():
    """Create the knowledge base collection"""
    try:
        api_url = os.getenv("QUADRANT_API_URL", "http://localhost:8001")
        api_key = os.getenv("QUADRANT_API_KEY", "dev_key_123")
        collection_name = os.getenv("VECTOR_STORE_COLLECTION", "vidya_knowledge_base")
        project_id = os.getenv("QUADRANT_PROJECT_ID", "vidya_chat_agent")
        environment = os.getenv("QUADRANT_ENVIRONMENT", "development")
        
        # Check if collection exists
        response = requests.get(
            f"{api_url}/collections/{collection_name}",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=10
        )
        
        if response.status_code == 200:
            print(f"✅ Collection '{collection_name}' already exists")
            return True
        elif response.status_code == 404:
            # Create collection
            collection_config = {
                "name": collection_name,
                "description": f"Knowledge base for {project_id}",
                "metadata": {
                    "project": project_id,
                    "environment": environment,
                    "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ")
                }
            }
            
            response = requests.post(
                f"{api_url}/collections",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json=collection_config,
                timeout=10
            )
            
            if response.status_code == 201:
                print(f"✅ Created collection '{collection_name}'")
                return True
            else:
                print(f"❌ Failed to create collection: {response.status_code}")
                return False
        else:
            print(f"❌ Unexpected response checking collection: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to create collection: {e}")
        return False

def add_sample_data():
    """Add sample knowledge base entries"""
    try:
        api_url = os.getenv("QUADRANT_API_URL", "http://localhost:8001")
        api_key = os.getenv("QUADRANT_API_KEY", "dev_key_123")
        collection_name = os.getenv("VECTOR_STORE_COLLECTION", "vidya_knowledge_base")
        
        # Sample knowledge entries
        sample_entries = [
            {
                "content": "Python functions are blocks of reusable code that perform specific tasks. They are defined using the def keyword and can accept parameters and return values.",
                "subject": "python",
                "topic": "functions",
                "difficulty": "beginner",
                "source": "Python Documentation",
                "tags": ["functions", "basics", "programming"]
            },
            {
                "content": "Decorators in Python are a way to modify or enhance functions without changing their core functionality. They use the @ symbol and are a powerful feature of Python.",
                "subject": "python",
                "topic": "decorators",
                "difficulty": "intermediate",
                "source": "Python Documentation",
                "tags": ["decorators", "advanced", "functions"]
            },
            {
                "content": "Async/await is a modern way to handle asynchronous operations in JavaScript. It makes asynchronous code look and behave more like synchronous code.",
                "subject": "javascript",
                "topic": "async_await",
                "difficulty": "intermediate",
                "source": "MDN Web Docs",
                "tags": ["async", "javascript", "es6"]
            }
        ]
        
        print(f"📚 Adding {len(sample_entries)} sample knowledge entries...")
        
        for i, entry in enumerate(sample_entries):
            # Create a simple document ID
            doc_id = f"sample_{i+1}"
            
            # Add document (without vector for now - will be created by the vector store)
            document_data = {
                "id": doc_id,
                "metadata": {
                    "subject": entry["subject"],
                    "topic": entry["topic"],
                    "content_type": "text",
                    "difficulty": entry["difficulty"],
                    "source": entry["source"],
                    "tags": entry["tags"],
                    "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "original_content": entry["content"]
                }
            }
            
            response = requests.post(
                f"{api_url}/collections/{collection_name}/documents",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json=document_data,
                timeout=10
            )
            
            if response.status_code == 201:
                print(f"  ✅ Added: {entry['topic']} ({entry['subject']})")
            else:
                print(f"  ❌ Failed to add {entry['topic']}: {response.status_code}")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to add sample data: {e}")
        return False

def test_search():
    """Test search functionality"""
    try:
        api_url = os.getenv("QUADRANT_API_URL", "http://localhost:8001")
        api_key = os.getenv("QUADRANT_API_KEY", "dev_key_123")
        collection_name = os.getenv("VECTOR_STORE_COLLECTION", "vidya_knowledge_base")
        
        # Test search
        search_data = {
            "query": "python functions",
            "limit": 5
        }
        
        response = requests.post(
            f"{api_url}/collections/{collection_name}/search",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=search_data,
            timeout=10
        )
        
        if response.status_code == 200:
            results = response.json()
            print(f"✅ Search test successful: {len(results.get('results', []))} results")
            return True
        else:
            print(f"❌ Search test failed: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Search test failed: {e}")
        return False

def main():
    """Main initialization function"""
    print("🚀 Quadrant DB Initialization")
    print("=" * 40)
    
    # Check health
    if not check_quadrant_health():
        print("❌ Quadrant DB is not available. Please start the service first.")
        sys.exit(1)
    
    # Create collection
    if not create_collection():
        print("❌ Failed to create collection")
        sys.exit(1)
    
    # Add sample data
    if not add_sample_data():
        print("❌ Failed to add sample data")
        sys.exit(1)
    
    # Test search
    if not test_search():
        print("❌ Search test failed")
        sys.exit(1)
    
    print("\n🎉 Quadrant DB initialization completed successfully!")
    print("\n📋 Next steps:")
    print("1. Start your application: uv run python main.py")
    print("2. Test the vector store integration")
    print("3. Access Quadrant UI at: http://localhost:8002")

if __name__ == "__main__":
    main()
