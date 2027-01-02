import pandas as pd
from pathlib import Path

source = Path("data/raw/amazon_electronics/electronics_sample.parquet")
output = Path("data/processed")

if not source.exists():
    raise FileNotFoundError(f"Dataset not found: {source}")

output.mkdir(parents=True, exist_ok=True)

df = pd.read_parquet(source)

print("Total available products:", len(df))
print("\nDataset columns:")
print(df.columns.tolist())

# Select up to 1,000 products
sample = df.head(1000).copy()

print("\nFirst 5 products:")
print(sample.head().to_string())

# Save sample
sample.to_csv(output / "electronics_1000.csv", index=False)

print("\nSaved 1,000-product sample successfully.")
