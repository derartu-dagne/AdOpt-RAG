import chromadb

client = chromadb.PersistentClient(path="vector_store/chroma")
collection = client.get_collection("adopt_products")

query = "wireless Bluetooth speaker for home use"

results = collection.query(
    query_texts=[query],
    n_results=5
)

print("\nCUSTOMER QUERY:", query)
print("=" * 80)

for i, metadata in enumerate(results["metadatas"][0], 1):
    print(f"\n{i}. {metadata.get('title', 'Unknown')}")
    print("Brand:", metadata.get("brand", "Unknown"))
    print("Category:", metadata.get("category", "Unknown"))
    print("Price:", metadata.get("price", "Not available"))
    print("Rating:", metadata.get("rating", "Not available"))
    print("Product ID:", metadata.get("product_id", "Unknown"))
    print("Image URL:", metadata.get("image_url", "Not available"))
