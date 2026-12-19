def test_create_category(client):
    response = client.post("/categories", json={"name": "Food"})
    assert response.status_code == 201
    assert response.json()["name"] == "Food"
    assert "id" in response.json()


def test_name_is_trimmed(client):
    response = client.post("/categories", json={"name": "  Food  "})
    assert response.json()["name"] == "Food"


def test_duplicate_category_returns_409(client):
    client.post("/categories", json={"name": "Food"})
    response = client.post("/categories", json={"name": "Food"})
    assert response.status_code == 409


def test_empty_name_returns_422(client):
    response = client.post("/categories", json={"name": "   "})
    assert response.status_code == 422


def test_list_categories_sorted_by_name(client):
    client.post("/categories", json={"name": "Travel"})
    client.post("/categories", json={"name": "Food"})
    response = client.get("/categories")
    assert response.status_code == 200
    assert [c["name"] for c in response.json()] == ["Food", "Travel"]
