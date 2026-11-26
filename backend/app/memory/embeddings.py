"""Vector embeddings for semantic search and similarity matching."""
import json
from typing import List, Dict, Any, Optional
import numpy as np
import os
import hashlib

try:
    from sentence_transformers import SentenceTransformer
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False


class TextEmbedder:
    """Create and manage text embeddings for semantic search."""
    
    def __init__(self):
        """Initialize the embedding model."""
        self.model = None
        self.use_hash_embeddings = True  # Fallback mode
        
        if EMBEDDINGS_AVAILABLE:
            try:
                # Set environment variable for parallelism
                os.environ['TOKENIZERS_PARALLELISM'] = 'false'
                
                # Try to load with offline mode first
                print("[*] Loading embedding model (offline mode)...")
                self.model = SentenceTransformer(
                    'all-MiniLM-L6-v2',
                    device='cpu',
                    cache_folder='./embedding_cache'
                )
                self.use_hash_embeddings = False
                print("[+] Embedding model loaded successfully")
            except Exception as e:
                print(f"[!] Sentence-transformers unavailable: {str(e)[:100]}")
                print("    Using fallback hash-based embeddings (keyword-based search)")
                self.model = None
                self.use_hash_embeddings = True
    
    def _create_hash_embedding(self, text: str) -> List[float]:
        """Create a simple hash-based embedding when real models aren't available.
        
        This extracts keywords and creates a 384-dimensional vector.
        """
        # Extract keywords (words > 3 chars, lowercase)
        words = set(w.lower() for w in text.split() if len(w) > 3 and w.isalnum())
        
        # Create 384-dimensional vector based on keyword hashes
        embedding = np.zeros(384, dtype=np.float32)
        
        for word in words:
            # Hash word to get indices
            h = int(hashlib.md5(word.encode()).hexdigest(), 16)
            for i in range(10):  # Map each word to 10 dimensions
                idx = (h + i * 1000) % 384
                embedding[idx] += 0.1
        
        # Normalize
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
        
        return embedding.tolist()
    
    def embed(self, text: str) -> Optional[List[float]]:
        """Convert text to vector embedding.
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats (384 dimensions) or None if failed
        """
        if not text or not isinstance(text, str):
            return None
        
        try:
            if self.use_hash_embeddings or not self.model:
                return self._create_hash_embedding(text)
            
            # Use real model
            vector = self.model.encode(text, convert_to_numpy=False)
            return vector.tolist() if hasattr(vector, 'tolist') else list(vector)
            
        except Exception as e:
            print(f"Error embedding text: {e}")
            # Fallback to hash embedding
            try:
                return self._create_hash_embedding(text)
            except:
                return None
    
    def embed_multiple(self, texts: List[str]) -> List[Optional[List[float]]]:
        """Embed multiple texts at once (more efficient).
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of vectors
        """
        try:
            if self.use_hash_embeddings or not self.model:
                return [self._create_hash_embedding(t) if t else None for t in texts]
            
            # Use real model
            vectors = self.model.encode(texts, convert_to_numpy=False)
            return [v.tolist() if hasattr(v, 'tolist') else list(v) for v in vectors]
        except Exception as e:
            print(f"Error embedding multiple texts: {e}")
            # Fallback to hash embeddings
            return [self._create_hash_embedding(t) if t else None for t in texts]


class VectorSearch:
    """Semantic search using vector embeddings."""
    
    @staticmethod
    def cosine_similarity(vector_a: List[float], vector_b: List[float]) -> float:
        """Calculate cosine similarity between two vectors (0-1, higher = more similar).
        
        Args:
            vector_a: First vector
            vector_b: Second vector
            
        Returns:
            Similarity score (0.0 to 1.0)
        """
        try:
            if not vector_a or not vector_b:
                return 0.0
            
            # Convert to numpy arrays
            a = np.array(vector_a, dtype=np.float32)
            b = np.array(vector_b, dtype=np.float32)
            
            # Normalize
            norm_a = np.linalg.norm(a)
            norm_b = np.linalg.norm(b)
            
            if norm_a == 0 or norm_b == 0:
                return 0.0
            
            a = a / norm_a
            b = b / norm_b
            
            # Calculate dot product (cosine similarity)
            similarity = float(np.dot(a, b))
            
            # Clamp to 0-1
            return max(0.0, min(1.0, similarity))
            
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
    @staticmethod
    def find_similar(
        query_vector: List[float],
        candidate_vectors: List[Dict[str, Any]],
        threshold: float = 0.0,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Find similar vectors to query vector.
        
        Args:
            query_vector: Query vector to search for
            candidate_vectors: List of dicts with 'vector' and other fields
            threshold: Minimum similarity score (0-1)
            top_k: Return top K results
            
        Returns:
            Sorted list of similar candidates with similarity scores
        """
        results = []
        
        for candidate in candidate_vectors:
            if 'vector' not in candidate or not candidate['vector']:
                continue
            
            similarity = VectorSearch.cosine_similarity(
                query_vector,
                candidate['vector']
            )
            
            if similarity >= threshold:
                result = candidate.copy()
                result['similarity_score'] = round(similarity, 4)
                results.append(result)
        
        # Sort by similarity (highest first)
        results.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        # Return top K
        if top_k:
            results = results[:top_k]
        
        return results


# Global embedder instance
_embedder: Optional[TextEmbedder] = None


def get_embedder() -> Optional[TextEmbedder]:
    """Get or create global embedder instance."""
    global _embedder
    if _embedder is None:
        _embedder = TextEmbedder()
    return _embedder


def embed_text(text: str) -> Optional[List[float]]:
    """Convenience function to embed text."""
    embedder = get_embedder()
    if embedder:
        return embedder.embed(text)
    return None


def embed_texts(texts: List[str]) -> List[Optional[List[float]]]:
    """Convenience function to embed multiple texts."""
    embedder = get_embedder()
    if embedder:
        return embedder.embed_multiple(texts)
    return [None] * len(texts)


def calculate_similarity(vector_a: List[float], vector_b: List[float]) -> float:
    """Convenience function to calculate similarity."""
    return VectorSearch.cosine_similarity(vector_a, vector_b)
