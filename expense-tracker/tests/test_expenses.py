from decimal import Decimal

from tests.conftest import make_expense


# ---------- Create ----------
def test_create_expense(client, food):
    response = make_expense(client, food["id"])
    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "Lunch"
    assert Decimal(body["amount"]) == Decimal("10.50")
    assert body["category_id"] == food["id"]


def test_create_with_unknown_category_returns_404(client):
    assert make_expense(client, 999).status_code == 404


def test_create_with_negative_amount_returns_422(client, food):
    assert make_expense(client, food["id"], amount="-5").status_code == 422


def test_create_with_zero_amount_returns_422(client, food):
    assert make_expense(client, food["id"], amount="0").status_code == 422


def test_create_with_three_decimals_returns_422(client, food):
    assert make_expense(client, food["id"], amount="1.999").status_code == 422


def test_create_with_future_date_returns_422(client, food):
    assert make_expense(client, food["id"], expense_date="2999-01-01").status_code == 422


def test_create_with_missing_title_returns_422(client, food):
    response = client.post(
        "/expenses",
        json={"amount": "5", "expense_date": "2026-11-05", "category_id": food["id"]},
    )
    assert response.status_code == 422


# ---------- Read ----------
def test_get_expense(client, food):
    created = make_expense(client, food["id"]).json()
    response = client.get(f"/expenses/{created['id']}")
    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_missing_expense_returns_404(client):
    assert client.get("/expenses/999").status_code == 404


# ---------- Update ----------
def test_partial_update_changes_only_sent_fields(client, food):
    created = make_expense(client, food["id"]).json()
    response = client.patch(f"/expenses/{created['id']}", json={"title": "Dinner"})
    assert response.status_code == 200
    body = response.json()
    assert body["title"] == "Dinner"
    assert Decimal(body["amount"]) == Decimal("10.50")  # unchanged


def test_update_to_unknown_category_returns_404(client, food):
    created = make_expense(client, food["id"]).json()
    response = client.patch(f"/expenses/{created['id']}", json={"category_id": 999})
    assert response.status_code == 404


def test_update_with_invalid_amount_returns_422(client, food):
    created = make_expense(client, food["id"]).json()
    response = client.patch(f"/expenses/{created['id']}", json={"amount": "-1"})
    assert response.status_code == 422


def test_update_missing_expense_returns_404(client):
    assert client.patch("/expenses/999", json={"title": "x"}).status_code == 404


# ---------- Delete ----------
def test_delete_expense(client, food):
    created = make_expense(client, food["id"]).json()
    assert client.delete(f"/expenses/{created['id']}").status_code == 204
    assert client.get(f"/expenses/{created['id']}").status_code == 404


def test_delete_missing_expense_returns_404(client):
    assert client.delete("/expenses/999").status_code == 404


# ---------- Filters ----------
def test_filter_by_category(client, food, travel):
    make_expense(client, food["id"], title="Lunch")
    make_expense(client, travel["id"], title="Bus")
    response = client.get("/expenses", params={"category_id": travel["id"]})
    assert [e["title"] for e in response.json()] == ["Bus"]


def test_filter_by_date_range(client, food):
    make_expense(client, food["id"], title="Early", expense_date="2026-10-01")
    make_expense(client, food["id"], title="Middle", expense_date="2026-10-15")
    make_expense(client, food["id"], title="Late", expense_date="2026-10-30")
    response = client.get(
        "/expenses", params={"start_date": "2026-10-10", "end_date": "2026-10-20"}
    )
    assert [e["title"] for e in response.json()] == ["Middle"]


def test_filter_with_reversed_dates_returns_400(client):
    response = client.get(
        "/expenses", params={"start_date": "2026-10-20", "end_date": "2026-10-10"}
    )
    assert response.status_code == 400


def test_list_is_newest_first(client, food):
    make_expense(client, food["id"], title="Old", expense_date="2026-01-01")
    make_expense(client, food["id"], title="New", expense_date="2026-02-01")
    titles = [e["title"] for e in client.get("/expenses").json()]
    assert titles == ["New", "Old"]


def test_pagination(client, food):
    for i in range(3):
        make_expense(client, food["id"], title=f"Item {i}")
    response = client.get("/expenses", params={"limit": 2})
    assert len(response.json()) == 2
    assert client.get("/expenses", params={"limit": 0}).status_code == 422


# ---------- Monthly summary ----------
def test_monthly_summary(client, food, travel):
    make_expense(client, food["id"], amount="10.50", expense_date="2026-11-05")
    make_expense(client, food["id"], amount="4.50", expense_date="2026-11-20")
    make_expense(client, travel["id"], amount="20.00", expense_date="2026-11-12")
    make_expense(client, food["id"], amount="99.00", expense_date="2026-10-31")  # other month
    make_expense(client, food["id"], amount="99.00", expense_date="2026-12-01")  # other month

    response = client.get("/expenses/summary", params={"year": 2026, "month": 11})
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 3
    assert Decimal(body["total"]) == Decimal("35.00")
    totals = {row["category"]: Decimal(row["total"]) for row in body["by_category"]}
    assert totals == {"Food": Decimal("15.00"), "Travel": Decimal("20.00")}


def test_summary_for_december_includes_last_day(client, food):
    make_expense(client, food["id"], amount="7.00", expense_date="2026-12-15")
    body = client.get("/expenses/summary", params={"year": 2026, "month": 12}).json()
    assert Decimal(body["total"]) == Decimal("7.00")


def test_summary_of_empty_month(client):
    body = client.get("/expenses/summary", params={"year": 2026, "month": 3}).json()
    assert body["count"] == 0
    assert Decimal(body["total"]) == Decimal("0.00")
    assert body["by_category"] == []


def test_summary_with_invalid_month_returns_422(client):
    assert client.get("/expenses/summary", params={"year": 2026, "month": 13}).status_code == 422


def test_summary_requires_year_and_month(client):
    assert client.get("/expenses/summary").status_code == 422
