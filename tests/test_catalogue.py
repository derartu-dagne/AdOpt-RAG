from app.services.catalogue import normalise_product

def test_normalise_product():
    p = normalise_product({"parent_asin":"B1","title":"Stand","average_rating":"4.5","image_url":"https://example.org/a.jpg"})
    assert p["parent_asin"] == "B1"
    assert p["avg_rating"] == 4.5
    assert p["image_url"].startswith("https://")
