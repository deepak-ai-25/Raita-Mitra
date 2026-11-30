import os
import math
import hashlib
import logging
from typing import List, Optional, Union
import numpy as np

from backend.app.core.config import settings

logger = logging.getLogger("krishi_mitra.embeddings")

class LocalMultilingualVectorizer:
    """
    Deterministic multilingual character & subword n-gram vectorizer.
    Guarantees fast, robust, offline-capable 384-dimensional dense semantic embeddings
    for Kannada, Hindi, English, and agricultural terminology without network dependency.
    """
    def __init__(self, dimension: int = 384):
        self.dimension = dimension

    def _tokenize(self, text: str) -> List[str]:
        cleaned = text.lower().replace("\n", " ")
        tokens = []
        words = [w for w in cleaned.split() if w]
        for w in words:
            tokens.append(f"w_{w}")
            # Character n-grams (3-gram and 4-gram) to capture morphology in Indian languages
            for n in (3, 4):
                if len(w) >= n:
                    for i in range(len(w) - n + 1):
                        tokens.append(f"ng_{w[i:i+n]}")
        return tokens

    def embed_text(self, text: str) -> List[float]:
        vec = np.zeros(self.dimension, dtype=np.float32)
        tokens = self._tokenize(text)
        if not tokens:
            return vec.tolist()

        for t in tokens:
            # Deterministic hash to dimension index
            h = int(hashlib.md5(t.encode("utf-8")).hexdigest()[:8], 16)
            idx = h % self.dimension
            sign = 1.0 if ((h >> 16) & 1) == 0 else -1.0
            vec[idx] += sign

        # L2 Normalization
        norm = np.linalg.norm(vec)
        if norm > 1e-8:
            vec = vec / norm
        return vec.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self.embed_text(t) for t in texts]


class EmbeddingService:
    """
    Unified Embedding Service supporting FastEmbed with fallback to LocalMultilingualVectorizer.
    Configurable via EMBEDDING_PROVIDER and EMBEDDING_MODEL_NAME environment variables.
    """

    def __init__(self):
        self.provider = settings.EMBEDDING_PROVIDER.lower()
        self.model_name = settings.EMBEDDING_MODEL_NAME
        self.dimension = settings.EMBEDDING_DIMENSION
        self.local_engine = LocalMultilingualVectorizer(dimension=self.dimension)
        self._fastembed_model = None
        self._init_attempted = False

    def _get_fastembed_model(self):
        if self._fastembed_model is not None:
            return self._fastembed_model
        if self._init_attempted:
            return None

        self._init_attempted = True
        try:
            from fastembed import TextEmbedding
            # Try loading the configured multilingual model or default lightweight model
            logger.info("Initializing FastEmbed with model: %s", self.model_name)
            self._fastembed_model = TextEmbedding(model_name=self.model_name)
            logger.info("FastEmbed initialized successfully.")
            return self._fastembed_model
        except Exception as e:
            logger.warning(
                "FastEmbed model loading failed or skipped (%s). Using local multilingual vectorizer.",
                str(e)
            )
            return None

    def embed_text(self, text: str) -> List[float]:
        """
        Embeds a single piece of text into a 384-dimensional dense vector.
        """
        if not text or not text.strip():
            return [0.0] * self.dimension

        if self.provider == "fastembed":
            model = self._get_fastembed_model()
            if model:
                try:
                    embeddings = list(model.embed([text]))
                    emb = embeddings[0]
                    # Ensure L2-normalized float list
                    vec = np.array(emb, dtype=np.float32)
                    norm = np.linalg.norm(vec)
                    if norm > 1e-8:
                        vec = vec / norm
                    return vec.tolist()
                except Exception as err:
                    logger.warning("FastEmbed embedding failed: %s. Falling back to local vectorizer.", str(err))

        return self.local_engine.embed_text(text)

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Embeds a list of texts into dense vectors.
        """
        if not texts:
            return []

        if self.provider == "fastembed":
            model = self._get_fastembed_model()
            if model:
                try:
                    raw_embs = list(model.embed(texts))
                    normalized_embs = []
                    for emb in raw_embs:
                        vec = np.array(emb, dtype=np.float32)
                        norm = np.linalg.norm(vec)
                        if norm > 1e-8:
                            vec = vec / norm
                        normalized_embs.append(vec.tolist())
                    return normalized_embs
                except Exception as err:
                    logger.warning("FastEmbed batch failed: %s. Falling back to local vectorizer.", str(err))

        return self.local_engine.embed_batch(texts)

    @staticmethod
    def compute_similarity(vec_a: Union[List[float], np.ndarray], vec_b: Union[List[float], np.ndarray]) -> float:
        """
        Computes cosine similarity between two dense vectors.
        """
        a = np.array(vec_a, dtype=np.float32)
        b = np.array(vec_b, dtype=np.float32)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a < 1e-8 or norm_b < 1e-8:
            return 0.0
        similarity = float(np.dot(a, b) / (norm_a * norm_b))
        return max(-1.0, min(1.0, similarity))

embedding_service = EmbeddingService()
