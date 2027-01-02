import pandas as pd

df = pd.read_csv("data/processed/products_clean.csv")

print("Total products:", len(df))
print("Products with image URLs:", df["image_url"].notna().sum())
print("Products without image URLs:", df["image_url"].isna().sum())

print("\nSample products and image URLs:")
print(df[["title", "image_url"]].head(10).to_string(index=False))
