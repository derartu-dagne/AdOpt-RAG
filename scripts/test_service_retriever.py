from app.services.retriever import ProductRetriever

retriever = ProductRetriever()

print("Total indexed products:", retriever.count())

query = "wireless Bluetooth speaker for home use"

print("\nCustomer query:", query)

results = retriever.search(query, top_k=5)

for i, product in enumerate(results, 1):
    print(f"\n{i}. {product.get('title')}")
    print("Brand:", product.get("brand"))
    print("Price:", product.get("price", "Not available"))
    print("Rating:", product.get("rating"))
    print("Image:", product.get("image_url"))
    print("Distance:", product.get("distance"))
