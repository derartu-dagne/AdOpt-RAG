
import chromadb
from sentence_transformers import SentenceTransformer

from app.core.config import get_settings


class ProductRetriever:

    def __init__(self):
        self.cfg = get_settings()
        self.client = None
        self.collection = None
        self.embedder = None

    def _ready(self):

        if self.collection is None:

            path = self.cfg.path(self.cfg.chroma_path)

            if not path.exists():
                raise RuntimeError(
                    f"Chroma index missing at {path}. "
                    "Run scripts/build_index.py first."
                )

            self.client = chromadb.PersistentClient(
                path=str(path)
            )

            try:
                self.collection = self.client.get_collection(
                    self.cfg.collection_name
                )

            except Exception as exc:
                raise RuntimeError(
                    "Product collection missing. "
                    "Build the index first."
                ) from exc

        if self.embedder is None:

            import torch

            device = (
                "cuda"
                if torch.cuda.is_available()
                and self.cfg.device != "cpu"
                else "cpu"
            )

            self.embedder = SentenceTransformer(
                self.cfg.embedding_model,
                device=device
            )

    def count(self):

        self._ready()

        return self.collection.count()

    def search(self, query: str, top_k: int = 5):

        self._ready()

        count = self.collection.count()

        if count < 1:
            return []

        top_k = max(1, min(int(top_k), count))

        vector = self.embedder.encode(
            [query],
            normalize_embeddings=True
        )[0].tolist()

        result = self.collection.query(
            query_embeddings=[vector],
            n_results=top_k,
            include=[
                "metadatas",
                "distances",
                "documents"
            ]
        )

        rows = []

        for meta, distance, doc in zip(
            result["metadatas"][0],
            result["distances"][0],
            result["documents"][0]
        ):

            meta = meta or {}

            try:
                price = float(meta.get("price", 0) or 0)
            except (ValueError, TypeError):
                price = 0.0

            try:
                rating = float(meta.get("rating", 0) or 0)
            except (ValueError, TypeError):
                rating = 0.0

            try:
                rating_count = int(
                    meta.get("rating_count", 0) or 0
                )
            except (ValueError, TypeError):
                rating_count = 0

            product = {
                "product_id": str(
                    meta.get("product_id", "")
                ),
                "title": str(
                    meta.get("title", "")
                ),
                "brand": str(
                    meta.get("brand", "")
                ),
                "category": str(
                    meta.get("category", "")
                ),
                "price": price,
                "rating": rating,
                "rating_count": rating_count,
                "image_url": str(
                    meta.get("image_url", "")
                ),
                "distance": float(distance),
                "product_text": doc or ""
            }

            rows.append(product)

        return rows
