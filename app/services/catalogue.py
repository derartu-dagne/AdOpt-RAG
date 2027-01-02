import re

def normalise_product(item):
    try: rating = float(item.get("avg_rating", item.get("average_rating", -1)) or -1)
    except (TypeError, ValueError): rating = -1.0
    if rating != rating: rating = -1.0
    raw = str(item.get("image_url") or "")
    match = re.search(r"https?://[^\\s\\])]+", raw)
    return {"parent_asin":str(item.get("parent_asin") or ""), "title":str(item.get("title") or ""),
        "category":str(item.get("category") or item.get("main_category") or ""), "avg_rating":rating,
        "image_url":match.group(0).replace(r"\\_", "_") if match else "",
        "product_text":str(item.get("product_text") or "")}
