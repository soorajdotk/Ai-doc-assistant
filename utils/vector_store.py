import os
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

class VectorStore:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initializes the SentenceTransformer model and FAISS index."""
        self.model = SentenceTransformer(model_name)
        self.index = None
        self.metadata = []

    def add_documents(self, chunks: list[dict]):
        """Generates embeddings for text chunks and adds them to the FAISS index."""
        if not chunks:
            return
            
        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.model.encode(texts, show_progress_bar=False)
        embeddings = np.array(embeddings).astype('float32')
        
        dimension = embeddings.shape[1]
        if self.index is None:
            self.index = faiss.IndexFlatL2(dimension)
            
        self.index.add(embeddings)
        
        for chunk in chunks:
            self.metadata.append({
                "source": chunk["source"],
                "page": chunk["page"],
                "text": chunk["text"]
            })

    def similarity_search(self, query: str, k: int = 4, source_filter: str = None) -> list[dict]:
        """Performs L2 similarity search on the FAISS index and returns matching metadata, supporting source filtering."""
        if self.index is None or not self.metadata:
            return []
            
        query_embedding = self.model.encode([query], show_progress_bar=False)
        query_embedding = np.array(query_embedding).astype('float32')
        
        search_k = max(k * 10, 50) if source_filter else k
        distances, indices = self.index.search(query_embedding, search_k)
        
        results = []
        for idx in indices[0]:
            if idx != -1 and idx < len(self.metadata):
                chunk = self.metadata[idx]
                if source_filter and chunk["source"] != source_filter:
                    continue
                results.append(chunk)
                if len(results) == k:
                    break
        return results


    def save(self, directory: str):
        """Saves the FAISS index and serialized metadata to a local directory."""
        if self.index is None:
            return
            
        os.makedirs(directory, exist_ok=True)
        faiss.write_index(self.index, os.path.join(directory, "index.faiss"))
        with open(os.path.join(directory, "metadata.pkl"), "wb") as f:
            pickle.dump(self.metadata, f)

    def load(self, directory: str):
        """Loads the FAISS index and serialized metadata from a local directory."""
        index_path = os.path.join(directory, "index.faiss")
        metadata_path = os.path.join(directory, "metadata.pkl")
        
        if os.path.exists(index_path) and os.path.exists(metadata_path):
            self.index = faiss.read_index(index_path)
            with open(metadata_path, "rb") as f:
                self.metadata = pickle.load(f)
