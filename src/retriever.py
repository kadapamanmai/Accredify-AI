import numpy as np
from sentence_transformers import SentenceTransformer

class LocalRetriever:
    def __init__(self, embedding_model_name):
        self.model_name = embedding_model_name
        self.model = SentenceTransformer(embedding_model_name)
        self.chunks = []
        self.matrix = None

    def build(self, chunks):
        if not chunks:
            raise ValueError("No text passages were extracted from the PDF.")
        self.chunks = chunks
        texts = [item["text"] for item in chunks]
        self.matrix = self.model.encode(
            texts, normalize_embeddings=True, convert_to_numpy=True,
            show_progress_bar=False
        ).astype("float32")

    def search(self, query, top_k=3):
        if self.matrix is None:
            raise RuntimeError("The document index has not been built.")
        query_vector = self.model.encode(
            [query], normalize_embeddings=True, convert_to_numpy=True
        ).astype("float32")[0]
        scores = self.matrix @ query_vector
        indices = np.argsort(scores)[::-1][:top_k]
        return [
            {**self.chunks[int(i)], "score": float(scores[int(i)])}
            for i in indices
        ]
