import numpy as np
from typing import List, Dict, Any

class VectorStore:
    def __init__(self):
        self.embeddings = None
        self.chunks = []

    def add_documents(self, chunks: List[Dict[str, Any]], embeddings: List[List[float]]):
        """
        Adds documents and their embeddings to the store.
        """
        self.chunks = chunks
        self.embeddings = np.array(embeddings).astype('float32')
        print(f"VectorStore: Added {len(chunks)} documents.")

    def search(self, query_embedding: List[float], k: int = 5) -> List[Dict[str, Any]]:
        """
        Searches for the k most similar documents to the query embedding.
        """
        if self.embeddings is None or len(self.chunks) == 0:
            print("VectorStore is empty.")
            return []

        query_vec = np.array(query_embedding).astype('float32')
        
        # Cosine similarity: (A . B) / (||A|| * ||B||)
        # OpenAI embeddings are normalized, so dot product is sufficient for ranking
        # but let's do full cosine similarity to be safe.
        norm_query = np.linalg.norm(query_vec)
        norm_embeddings = np.linalg.norm(self.embeddings, axis=1)
        
        # Avoid division by zero
        if norm_query == 0:
            return []
            
        similarities = np.dot(self.embeddings, query_vec) / (norm_embeddings * norm_query)
        
        # Get top k indices
        top_k_indices = np.argsort(similarities)[::-1][:k]
        
        results = []
        for idx in top_k_indices:
            results.append({
                "chunk": self.chunks[idx],
                "score": float(similarities[idx])
            })
            
        return results
