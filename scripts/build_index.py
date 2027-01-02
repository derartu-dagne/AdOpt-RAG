
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd
import chromadb
import torch

from sentence_transformers import SentenceTransformer
from app.core.config import get_settings


def clean_text(value):
    if pd.isna(value):
        return ""
    if isinstance(value, (list, dict)):
        return str(value)
    return str(value).strip()


def create_product_text(row):
    fields = [
        f"Product: {clean_text(row.get('title'))}",
        f"Brand: {clean_text(row.get('brand'))}",
        f"Category: {clean_text(row.get('category'))}",
        f"Description: {clean_text(row.get('description'))}",
        f"Features: {clean_text(row.get('features'))}",
    ]

    return "\n".join(
        field for field in fields
        if field.split(": ", 1)[-1].strip()
    )


def main():
    cfg = get_settings()

    dataset_path = cfg.path(cfg.dataset_path)

    if not dataset_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {dataset_path}"
        )

    print(f"Loading dataset: {dataset_path}")

    df = pd.read_parquet(dataset_path)

    required_columns = ["product_id", "title"]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    df = df.dropna(subset=["product_id"])
    df["product_id"] = df["product_id"].astype(str)
    df = df.drop_duplicates(subset=["product_id"])

    df["product_text"] = df.apply(
        create_product_text,
        axis=1
    )

    df = df[df["product_text"].str.strip() != ""]

    print(f"Products loaded: {len(df):,}")

    device = (
        "cuda" if torch.cuda.is_available()
        else "cpu"
    )

    print(f"Embedding device: {device}")
    print(f"Loading model: {cfg.embedding_model}")

    model = SentenceTransformer(
        cfg.embedding_model,
        device=device
    )

    client = chromadb.PersistentClient(
        path=str(cfg.path(cfg.chroma_path))
    )

    collection = client.get_or_create_collection(
        name=cfg.collection_name,
        metadata={"hnsw:space": "cosine"}
    )

    batch_size = 128

    for start in range(0, len(df), batch_size):

        batch = df.iloc[start:start + batch_size]

        documents = batch["product_text"].tolist()

        ids = batch["product_id"].tolist()

        embeddings = model.encode(
            documents,
            normalize_embeddings=True,
            show_progress_bar=False
        ).tolist()

        metadata = []

        for row in batch.to_dict("records"):

            try:
                price = float(row.get("price", 0))
            except (ValueError, TypeError):
                price = 0.0

            try:
                rating = float(row.get("rating", 0))
            except (ValueError, TypeError):
                rating = 0.0

            try:
                rating_count = int(row.get("rating_count", 0))
            except (ValueError, TypeError):
                rating_count = 0

            metadata.append({
                "product_id": str(row.get("product_id", "")),
                "title": clean_text(row.get("title"))[:1000],
                "brand": clean_text(row.get("brand"))[:500],
                "category": clean_text(row.get("category"))[:500],
                "price": price if price >= 0 else 0.0,
                "rating": rating if rating >= 0 else 0.0,
                "rating_count": max(rating_count, 0),
                "image_url": clean_text(row.get("image_url"))[:2000],
            })

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadata
        )

        print(
            f"Indexed {min(start + len(batch), len(df)):,}"
            f"/{len(df):,} products"
        )

    print("\nIndex building completed.")
    print("Collection:", cfg.collection_name)
    print("Collection count:", collection.count())
    print("Chroma path:", cfg.path(cfg.chroma_path))


if __name__ == "__main__":
    main()
