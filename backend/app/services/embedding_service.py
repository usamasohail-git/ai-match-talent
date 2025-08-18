"""
Embedding service using Sentence Transformers for vector generation.
Supports pgvector storage and FAISS adapter interface.
"""
import uuid
import numpy as np
import structlog
from typing import Any
from app.config import get_settings

logger = structlog.get_logger(__name__)
settings = get_settings()

_model = None

def _get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info("embedding_model_loaded", model=settings.EMBEDDING_MODEL)
        except Exception as e:
            logger.warning("embedding_model_load_failed", error=str(e))
            _model = "unavailable"
    return _model

class EmbeddingService:
    """Generate vector embeddings for text content."""

    def generate_embedding(self, text: str) -> list[float]:
        """Generate embedding vector for a single text."""
        model = _get_model()
        if model == "unavailable":
            return [0.0] * settings.EMBEDDING_DIMENSION
        embedding = model.encode(text, normalize_embeddings=True)
        return embedding.tolist()

    def generate_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a batch of texts."""
        model = _get_model()
        if model == "unavailable":
            return [[0.0] * settings.EMBEDDING_DIMENSION for _ in texts]
        embeddings = model.encode(texts, normalize_embeddings=True, batch_size=settings.EMBEDDING_BATCH_SIZE)
        return embeddings.tolist()

    def cosine_similarity(self, vec_a: list[float], vec_b: list[float]) -> float:
        """Compute cosine similarity between two vectors."""
        a = np.array(vec_a)
        b = np.array(vec_b)
        dot = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(dot / (norm_a * norm_b))

    def generate_resume_embeddings(self, raw_text: str, skills: list[str] | None = None, experience_text: str | None = None) -> dict[str, list[float]]:
        """Generate all resume-related embeddings."""
        embeddings = {"resume_full": self.generate_embedding(raw_text[:2000])}
        if skills:
            embeddings["resume_skills"] = self.generate_embedding(", ".join(skills))
        if experience_text:
            embeddings["resume_experience"] = self.generate_embedding(experience_text[:1500])
        return embeddings

    def generate_job_embeddings(self, description: str, requirements: list[str] | None = None) -> dict[str, list[float]]:
        """Generate all job-related embeddings."""
        embeddings = {"job_description": self.generate_embedding(description[:2000])}
        if requirements:
            embeddings["job_requirements"] = self.generate_embedding(", ".join(requirements))
        return embeddings

embedding_service = EmbeddingService()
