import argparse, re
from pathlib import Path
import numpy as np
import pandas as pd

def clean_text(x):
    if x is None: return ""
    if isinstance(x, (list, tuple, np.ndarray)):
        return " | ".join(str(v).strip() for v in x if v is not None)
    return str(x).strip()

def image_url(x):
    if isinstance(x, dict):
        for k in ("hi_res", "large", "thumb"):
            if k in x:
                u = image_url(x[k])
                if u: return u
        for v in x.values():
            u = image_url(v)
            if u: return u
        return ""
    if isinstance(x, (list, tuple, np.ndarray)):
        for v in x:
            u = image_url(v)
            if u: return u
        return ""
    m = re.search(r"https?://[^\s\])]+", str(x or ""))
    return m.group(0).replace(r"\_", "_") if m else ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True)
    ap.add_argument("--output", default="data/processed/electronics_catalogue.parquet")
    ap.add_argument("--max-products", type=int, default=50000, help="0 processes all rows")
    args = ap.parse_args()
    paths = sorted(Path(args.input_dir).rglob("*.parquet"))
    if not paths: raise FileNotFoundError(f"No Parquet files under {args.input_dir}")
    chunks, remaining = [], args.max_products
    for path in paths:
        df = pd.read_parquet(path)
        if not {"parent_asin", "title"}.issubset(df.columns):
            print(f"Skipping {path.name}: required columns missing"); continue
        part = pd.DataFrame({
            "parent_asin": df["parent_asin"].astype("string"),
            "title": df["title"].fillna("").astype(str),
            "category": df.get("main_category", pd.Series("", index=df.index)).fillna("").astype(str),
            "features": df.get("features", pd.Series("", index=df.index)).apply(clean_text),
            "avg_rating": pd.to_numeric(df.get("average_rating", pd.Series(-1, index=df.index)), errors="coerce").fillna(-1),
            "image_url": df.get("images", pd.Series("", index=df.index)).apply(image_url)
        })
        part = part.dropna(subset=["parent_asin"])
        part = part[(part.parent_asin.astype(str).str.strip() != "") & (part.title.str.strip() != "")]
        part["product_text"] = "Product: " + part.title + ". Category: " + part.category + ". Features: " + part.features
        chunks.append(part)
        if args.max_products:
            remaining -= len(part)
            if remaining <= 0: break
    if not chunks: raise ValueError("No valid products found.")
    products = pd.concat(chunks, ignore_index=True).drop_duplicates("parent_asin")
    if args.max_products: products = products.head(args.max_products)
    output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
    products.to_parquet(output, index=False)
    print(f"Saved {len(products):,} products to {output}")
    print(f"Image coverage: {products.image_url.ne('').mean()*100:.1f}%")

if __name__ == "__main__": main()
