import pandas as pd
import requests

df = pd.read_csv("data/processed/products_clean.csv")

products = df[df["image_url"].notna()].head(10)

for _, row in products.iterrows():
    url = str(row["image_url"]).strip()

    print("\nProduct:", row["title"])
    print("Image URL:", url)

    try:
        response = requests.get(url, timeout=15)
        print("HTTP status:", response.status_code)
        print("Content type:", response.headers.get("Content-Type"))
    except Exception as e:
        print("Error:", e)
