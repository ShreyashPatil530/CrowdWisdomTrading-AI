import faiss
import numpy as np
import os
import json
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

# Configurable embedding model
EMBEDDING_MODEL_NAME = 'all-MiniLM-L6-v2'

class VectorStore:
    def __init__(self, index_path: str = "data/embeddings/faiss_index.idx"):
        self.index_path = index_path
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        # Load index if it exists, otherwise create a new one
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
            # We also need to keep track of the documents associated with each vector
            self.documents = self._load_documents()
        else:
            self.index = faiss.IndexFlatL2(self.dimension)
            self.documents = []

    def add_documents(self, docs: List[Dict[str, Any]]):
        """
        Add documents to the vector store.
        Docs should be a list of dicts with 'text' and other metadata.
        """
        if not docs:
            return
            
        texts = [doc.get('text', str(doc)) for doc in docs]
        embeddings = self.model.encode(texts)
        
        # Convert to float32 for FAISS
        embeddings = np.array(embeddings).astype('float32')
        
        # Add to index
        self.index.add(embeddings)
        self.documents.extend(docs)
        
        # Persist
        self._save_index()
        self._save_documents()

    def query_documents(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve top-k documents relevant to the query.
        """
        query_embedding = self.model.encode([query])
        query_embedding = np.array(query_embedding).astype('float32')
        
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for idx in indices[0]:
            if idx < len(self.documents) and idx != -1:
                results.append(self.documents[idx])
        
        return results

    def _save_index(self):
        faiss.write_index(self.index, self.index_path)

    def _save_documents(self):
        docs_path = self.index_path.replace(".idx", ".json")
        with open(docs_path, "w") as f:
            json.dump(self.documents, f, indent=4)

    def _load_documents(self):
        docs_path = self.index_path.replace(".idx", ".json")
        if os.path.exists(docs_path):
            with open(docs_path, "r") as f:
                return json.load(f)
        return []

# Simple usage
if __name__ == "__main__":
    store = VectorStore()
    # store.add_documents([{"text": "Polymarket is a decentralized prediction market.", "source": "web"}])
    # print(store.query_documents("What is Polymarket?"))
