"""
Vector store integration using Qdrant for semantic search
"""

import os
import json
import uuid
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import numpy as np
from sentence_transformers import SentenceTransformer
import asyncio
import logging
import requests

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QdrantVectorStore:
    """Vector store using Qdrant for semantic search"""
    
    def __init__(self, collection_name: str = "vidya_knowledge_base"):
        """Initialize Qdrant vector store"""
        self.collection_name = collection_name
        self.embedding_model = None
        self.api_url = None
        
        # Initialize configuration
        self._init_config()
        
        # Initialize embedding model
        self._init_embedding_model()
        
        # Initialize collection
        self._init_collection()
        
        logger.info(f"✅ Qdrant vector store initialized: {collection_name}")
    
    def _init_config(self):
        """Initialize configuration from environment"""
        self.api_url = os.getenv("QDRANT_API_URL", "http://localhost:6333")
        
        logger.info(f"🔗 Connecting to Qdrant at: {self.api_url}")
    
    def _init_embedding_model(self):
        """Initialize the sentence transformer model"""
        try:
            # Use a lightweight but effective model
            model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
            self.embedding_model = SentenceTransformer(model_name)
            logger.info(f"✅ Embedding model loaded: {model_name}")
        except Exception as e:
            logger.error(f"❌ Failed to load embedding model: {e}")
            # Fallback to a simpler model
            try:
                self.embedding_model = SentenceTransformer("paraphrase-MiniLM-L3-v2")
                logger.info("✅ Fallback embedding model loaded")
            except Exception as e2:
                logger.error(f"❌ Failed to load fallback model: {e2}")
                raise
    
    def _init_collection(self):
        """Initialize or get the collection"""
        try:
            # Check if collection exists, create if not
            self._ensure_collection_exists()
            logger.info(f"✅ Collection '{self.collection_name}' ready")
        except Exception as e:
            logger.error(f"❌ Failed to initialize collection: {e}")
            # Fallback to mock implementation
            logger.warning("⚠️ Falling back to mock implementation")
            self._init_mock_client()
    
    def _ensure_collection_exists(self):
        """Ensure the collection exists in Qdrant"""
        try:
            # Try to get collection info
            response = requests.get(
                f"{self.api_url}/collections/{self.collection_name}",
                timeout=10
            )
            
            if response.status_code == 404:
                # Collection doesn't exist, create it
                self._create_collection()
            elif response.status_code == 200:
                logger.info(f"✅ Collection '{self.collection_name}' already exists")
            else:
                raise Exception(f"Unexpected response: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Failed to connect to Qdrant: {e}")
            raise
    
    def _create_collection(self):
        """Create a new collection in Qdrant"""
        try:
            collection_config = {
                "name": self.collection_name,
                "vectors": {
                    "size": 768, # Qdrant default for all-MiniLM-L6-v2
                    "distance": "Cosine"
                },
                "shard_number": 1,
                "replication_factor": 1,
                "on_disk_payload": True,
                "store_payload": True,
                "hnsw_config": {
                    "m": 16,
                    "ef_construction": 100,
                    "full_scan_threshold": 1000
                }
            }
            
            response = requests.post(
                f"{self.api_url}/collections",
                json=collection_config,
                timeout=10
            )
            
            if response.status_code == 201:
                logger.info(f"✅ Created collection '{self.collection_name}'")
            else:
                raise Exception(f"Failed to create collection: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Failed to create collection: {e}")
            raise
    
    def _init_mock_client(self):
        """Initialize mock client as fallback"""
        self.client = MockQdrantClient()
        self.collection = self.client.get_collection(self.collection_name)
        logger.warning("⚠️ Using Mock Qdrant Client - replace with actual client in production")
    
    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for a list of texts"""
        try:
            if not self.embedding_model:
                raise ValueError("Embedding model not initialized")
            
            embeddings = self.embedding_model.encode(texts, convert_to_tensor=False)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"❌ Failed to create embeddings: {e}")
            raise
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Add documents to the vector store"""
        try:
            if not documents:
                return []
            
            # Extract text content for embedding
            texts = [doc.get("content", "") for doc in documents]
            
            # Create embeddings
            embeddings = self.create_embeddings(texts)
            
            # Prepare documents for storage
            doc_ids = []
            for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
                doc_id = str(uuid.uuid4())
                
                # Prepare document data for Qdrant
                document_data = {
                    "id": doc_id,
                    "vector": embedding,
                    "payload": {
                        "subject": doc.get("subject", ""),
                        "topic": doc.get("topic", ""),
                        "content_type": doc.get("content_type", "text"),
                        "difficulty": doc.get("difficulty", "beginner"),
                        "source": doc.get("source", ""),
                        "source_url": doc.get("source_url", ""),
                        "tags": doc.get("tags", []),
                        "created_at": doc.get("created_at", datetime.utcnow().isoformat()),
                        "original_content": doc.get("content", "")[:1000]  # Store truncated content
                    }
                }
                
                # Add to Qdrant
                response = requests.post(
                    f"{self.api_url}/collections/{self.collection_name}/points",
                    json=[document_data],
                    timeout=10
                )
                
                if response.status_code == 200:
                    doc_ids.append(doc_id)
                    logger.info(f"✅ Added document {doc_id} to vector store")
                else:
                    logger.error(f"❌ Failed to add document: {response.status_code}")
            
            return doc_ids
            
        except Exception as e:
            logger.error(f"❌ Failed to add documents: {e}")
            # Fallback to mock implementation
            return self._add_documents_mock(documents)
    
    def _add_documents_mock(self, documents: List[Dict[str, Any]]) -> List[str]:
        """Fallback mock implementation for adding documents"""
        try:
            if not hasattr(self, 'collection'):
                self._init_mock_client()
            
            texts = [doc.get("content", "") for doc in documents]
            embeddings = self.create_embeddings(texts)
            
            doc_ids = []
            for i, (doc, embedding) in enumerate(zip(documents, embeddings)):
                doc_id = str(uuid.uuid4())
                
                self.collection.add(
                    ids=[doc_id],
                    embeddings=[embedding],
                    payloads=[{
                        "subject": doc.get("subject", ""),
                        "topic": doc.get("topic", ""),
                        "content_type": doc.get("content_type", "text"),
                        "difficulty": doc.get("difficulty", "beginner"),
                        "source": doc.get("source", ""),
                        "source_url": doc.get("source_url", ""),
                        "tags": doc.get("tags", []),
                        "created_at": doc.get("created_at", datetime.utcnow().isoformat()),
                        "original_content": doc.get("content", "")[:1000]
                    }]
                )
                
                doc_ids.append(doc_id)
                logger.info(f"✅ Added document {doc_id} to mock vector store")
            
            return doc_ids
            
        except Exception as e:
            logger.error(f"❌ Mock implementation also failed: {e}")
            return []
    
    def search_similar(self, query: str, subject: str = None, 
                      top_k: int = 5, similarity_threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Search for similar documents using semantic similarity"""
        try:
            # Create embedding for the query
            query_embedding = self.create_embeddings([query])[0]
            
            # Prepare search query
            search_data = {
                "vector": query_embedding,
                "limit": top_k,
                "filter": {"subject": subject} if subject else None
            }
            
            # Search in Qdrant
            response = requests.post(
                f"{self.api_url}/collections/{self.collection_name}/points/search",
                json=search_data,
                timeout=10
            )
            
            if response.status_code == 200:
                results = response.json()
                return self._process_search_results(results, similarity_threshold)
            else:
                logger.error(f"❌ Search failed: {response.status_code}")
                return self._search_similar_mock(query, subject, top_k, similarity_threshold)
                
        except Exception as e:
            logger.error(f"❌ Failed to search similar documents: {e}")
            return self._search_similar_mock(query, subject, top_k, similarity_threshold)
    
    def _search_similar_mock(self, query: str, subject: str = None, 
                           top_k: int = 5, similarity_threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Fallback mock implementation for search"""
        try:
            if not hasattr(self, 'collection'):
                self._init_mock_client()
            
            query_embedding = self.create_embeddings([query])[0]
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where={"subject": subject} if subject else None
            )
            
            return self._process_mock_results(results, similarity_threshold)
            
        except Exception as e:
            logger.error(f"❌ Mock search also failed: {e}")
            return []
    
    def _process_search_results(self, results: Dict[str, Any], similarity_threshold: float) -> List[Dict[str, Any]]:
        """Process search results from Qdrant"""
        similar_docs = []
        
        if "result" in results:
            for result in results["result"]:
                doc_id = result.get("id")
                metadata = result.get("payload", {})
                score = result.get("score", 0)
                
                if score >= similarity_threshold:
                    similar_docs.append({
                        "id": doc_id,
                        "similarity_score": score,
                        "metadata": metadata,
                        "content": metadata.get("original_content", "")
                    })
        
        # Sort by similarity score
        similar_docs.sort(key=lambda x: x["similarity_score"], reverse=True)
        return similar_docs
    
    def _process_mock_results(self, results: Dict[str, Any], similarity_threshold: float) -> List[Dict[str, Any]]:
        """Process mock search results"""
        similar_docs = []
        
        if results["ids"] and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                metadata = results["payloads"][0][i]
                distance = results["distances"][0][i]
                similarity_score = 1.0 - distance
                
                if similarity_score >= similarity_threshold:
                    similar_docs.append({
                        "id": doc_id,
                        "similarity_score": similarity_score,
                        "metadata": metadata,
                        "content": metadata.get("original_content", "")
                    })
        
        similar_docs.sort(key=lambda x: x["similarity_score"], reverse=True)
        return similar_docs
    
    def search_by_topic(self, topic: str, subject: str = None, 
                       difficulty: str = None, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search documents by topic and filters"""
        try:
            # Create embedding for the topic
            topic_embedding = self.create_embeddings([topic])[0]
            
            # Build filter
            search_filter = {}
            if subject:
                search_filter["subject"] = subject
            if difficulty:
                search_filter["difficulty"] = difficulty
            
            # Search in Qdrant
            search_data = {
                "vector": topic_embedding,
                "limit": top_k,
                "filter": search_filter if search_filter else None
            }
            
            response = requests.post(
                f"{self.api_url}/collections/{self.collection_name}/points/search",
                json=search_data,
                timeout=10
            )
            
            if response.status_code == 200:
                results = response.json()
                return self._process_search_results(results, 0.0)  # No threshold for topic search
            else:
                logger.error(f"❌ Topic search failed: {response.status_code}")
                return self._search_by_topic_mock(topic, subject, difficulty, top_k)
                
        except Exception as e:
            logger.error(f"❌ Failed to search by topic: {e}")
            return self._search_by_topic_mock(topic, subject, difficulty, top_k)
    
    def _search_by_topic_mock(self, topic: str, subject: str = None, 
                            difficulty: str = None, top_k: int = 10) -> List[Dict[str, Any]]:
        """Fallback mock implementation for topic search"""
        try:
            if not hasattr(self, 'collection'):
                self._init_mock_client()
            
            topic_embedding = self.create_embeddings([topic])[0]
            
            where_clause = {}
            if subject:
                where_clause["subject"] = subject
            if difficulty:
                where_clause["difficulty"] = difficulty
            
            results = self.collection.query(
                query_embeddings=[topic_embedding],
                n_results=top_k,
                where=where_clause if where_clause else None
            )
            
            return self._process_mock_results(results, 0.0)
            
        except Exception as e:
            logger.error(f"❌ Mock topic search also failed: {e}")
            return []
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from the vector store"""
        try:
            response = requests.delete(
                f"{self.api_url}/collections/{self.collection_name}/points/{doc_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"✅ Deleted document {doc_id} from vector store")
                return True
            else:
                logger.error(f"❌ Failed to delete document: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to delete document {doc_id}: {e}")
            return self._delete_document_mock(doc_id)
    
    def _delete_document_mock(self, doc_id: str) -> bool:
        """Fallback mock implementation for delete"""
        try:
            if not hasattr(self, 'collection'):
                self._init_mock_client()
            
            self.collection.delete(ids=[doc_id])
            logger.info(f"✅ Deleted document {doc_id} from mock vector store")
            return True
            
        except Exception as e:
            logger.error(f"❌ Mock delete also failed: {e}")
            return False
    
    def update_document(self, doc_id: str, new_content: str, 
                       new_metadata: Dict[str, Any] = None) -> bool:
        """Update a document in the vector store"""
        try:
            # Create new embedding for updated content
            new_embedding = self.create_embeddings([new_content])[0]
            
            # Prepare update data
            update_data = {
                "vector": new_embedding
            }
            
            if new_metadata:
                update_data["payload"] = new_metadata
            
            # Update the document
            response = requests.patch(
                f"{self.api_url}/collections/{self.collection_name}/points/{doc_id}",
                json=update_data,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"✅ Updated document {doc_id} in vector store")
                return True
            else:
                logger.error(f"❌ Failed to update document: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to update document {doc_id}: {e}")
            return self._update_document_mock(doc_id, new_content, new_metadata)
    
    def _update_document_mock(self, doc_id: str, new_content: str, 
                            new_metadata: Dict[str, Any] = None) -> bool:
        """Fallback mock implementation for update"""
        try:
            if not hasattr(self, 'collection'):
                self._init_mock_client()
            
            new_embedding = self.create_embeddings([new_content])[0]
            
            if not new_metadata:
                # Get existing metadata
                results = self.collection.get(ids=[doc_id])
                if results["payloads"]:
                    new_metadata = results["payloads"][0]
                else:
                    new_metadata = {}
            
            self.collection.update(
                ids=[doc_id],
                embeddings=[new_embedding],
                payloads=[new_metadata]
            )
            
            logger.info(f"✅ Updated document {doc_id} in mock vector store")
            return True
            
        except Exception as e:
            logger.error(f"❌ Mock update also failed: {e}")
            return False
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection"""
        try:
            response = requests.get(
                f"{self.api_url}/collections/{self.collection_name}/points/count",
                timeout=10
            )
            
            if response.status_code == 200:
                stats = response.json()
                logger.info(f"✅ Retrieved collection stats: {stats}")
                return stats
            else:
                logger.error(f"❌ Failed to get collection stats: {response.status_code}")
                return self._get_collection_stats_mock()
                
        except Exception as e:
            logger.error(f"❌ Failed to get collection stats: {e}")
            return self._get_collection_stats_mock()
    
    def _get_collection_stats_mock(self) -> Dict[str, Any]:
        """Fallback mock implementation for stats"""
        try:
            if not hasattr(self, 'collection'):
                self._init_mock_client()
            
            count = self.collection.count()
            sample_results = self.collection.get(limit=100)
            
            subjects = set()
            topics = set()
            difficulties = set()
            
            if sample_results["payloads"]:
                for payload in sample_results["payloads"]:
                    if payload.get("subject"):
                        subjects.add(payload["subject"])
                    if payload.get("topic"):
                        topics.add(payload["topic"])
                    if payload.get("difficulty"):
                        difficulties.add(payload["difficulty"])
            
            return {
                "total_documents": count,
                "unique_subjects": len(subjects),
                "unique_topics": len(topics),
                "difficulty_levels": list(difficulties),
                "subjects": list(subjects),
                "topics": list(topics)
            }
            
        except Exception as e:
            logger.error(f"❌ Mock stats also failed: {e}")
            return {}
    
    def clear_collection(self) -> bool:
        """Clear all documents from the collection"""
        try:
            response = requests.delete(
                f"{self.api_url}/collections/{self.collection_name}/points",
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info("✅ Cleared all documents from collection")
                return True
            else:
                logger.error(f"❌ Failed to clear collection: {response.status_code}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to clear collection: {e}")
            return self._clear_collection_mock()
    
    def _clear_collection_mock(self) -> bool:
        """Fallback mock implementation for clear"""
        try:
            if not hasattr(self, 'collection'):
                self._init_mock_client()
            
            results = self.collection.get()
            if results["ids"]:
                self.collection.delete(ids=results["ids"])
                logger.info(f"✅ Cleared {len(results['ids'])} documents from mock collection")
            return True
            
        except Exception as e:
            logger.error(f"❌ Mock clear also failed: {e}")
            return False


class MockQdrantClient:
    """Mock Qdrant client for development/testing"""
    
    def __init__(self):
        self.collections = {}
        logger.warning("⚠️ Using Mock Qdrant Client - replace with actual client in production")
    
    def get_collection(self, name: str):
        """Get or create a collection"""
        if name not in self.collections:
            self.collections[name] = MockCollection(name)
        return self.collections[name]


class MockCollection:
    """Mock collection for development/testing"""
    
    def __init__(self, name: str):
        self.name = name
        self.documents = {}  # id -> {embedding, metadata}
        self.embeddings = {}  # id -> embedding
        self.payloads = {}  # id -> payload
    
    def add(self, ids: List[str], embeddings: List[List[float]], payloads: List[Dict[str, Any]]):
        """Add documents to collection"""
        for doc_id, embedding, payload in zip(ids, embeddings, payloads):
            self.documents[doc_id] = {"embedding": embedding, "payload": payload}
            self.embeddings[doc_id] = embedding
            self.payloads[doc_id] = payload
    
    def query(self, query_embeddings: List[List[float]], n_results: int = 5, 
              where: Dict[str, Any] = None) -> Dict[str, List]:
        """Query collection for similar documents"""
        if not self.documents:
            return {"ids": [[]], "distances": [[]], "payloads": [[]]}
        
        # Simple similarity search using cosine distance
        query_embedding = query_embeddings[0]
        similarities = []
        
        for doc_id, embedding in self.embeddings.items():
            # Apply filters if specified
            if where:
                payload = self.payloads[doc_id]
                skip = False
                for key, value in where.items():
                    if payload.get(key) != value:
                        skip = True
                        break
                if skip:
                    continue
            
            # Calculate cosine similarity
            similarity = self._cosine_similarity(query_embedding, embedding)
            similarities.append((doc_id, similarity))
        
        # Sort by similarity and take top results
        similarities.sort(key=lambda x: x[1], reverse=True)
        top_results = similarities[:n_results]
        
        if not top_results:
            return {"ids": [[]], "distances": [[]], "payloads": [[]]}
        
        ids = [doc_id for doc_id, _ in top_results]
        distances = [1.0 - similarity for _, similarity in top_results]  # Convert to distance
        payloads = [self.payloads[doc_id] for doc_id in ids]
        
        return {
            "ids": [ids],
            "distances": [distances],
            "payloads": [payloads]
        }
    
    def get(self, ids: List[str] = None, limit: int = None) -> Dict[str, List]:
        """Get documents by IDs or with limit"""
        if ids:
            # Get specific documents
            result_ids = [doc_id for doc_id in ids if doc_id in self.documents]
        else:
            # Get all documents up to limit
            result_ids = list(self.documents.keys())[:limit] if limit else list(self.documents.keys())
        
        embeddings = [self.embeddings[doc_id] for doc_id in result_ids]
        payloads = [self.payloads[doc_id] for doc_id in result_ids]
        
        return {
            "ids": result_ids,
            "embeddings": embeddings,
            "payloads": payloads
        }
    
    def delete(self, ids: List[str]):
        """Delete documents by IDs"""
        for doc_id in ids:
            if doc_id in self.documents:
                del self.documents[doc_id]
                del self.embeddings[doc_id]
                del self.payloads[doc_id]
    
    def update(self, ids: List[str], embeddings: List[List[float]], payloads: List[Dict[str, Any]]):
        """Update documents"""
        for doc_id, embedding, payload in zip(ids, embeddings, payloads):
            if doc_id in self.documents:
                self.documents[doc_id] = {"embedding": embedding, "payload": payload}
                self.embeddings[doc_id] = embedding
                self.payloads[doc_id] = payload
    
    def count(self) -> int:
        """Get total document count"""
        return len(self.documents)
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            vec1 = np.array(vec1)
            vec2 = np.array(vec2)
            
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return dot_product / (norm1 * norm2)
        except Exception:
            return 0.0


# Global vector store instance
vector_store = QdrantVectorStore()
