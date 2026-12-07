"""Pricing: deterministic totals on the demo price list, validation, ownership, tampering."""

import pytest

from app.models import PrintArea, Quote, Variant

URL = "/api/v1/quotes"


def quote(client, **kw):
    body = {
        "color_code": "black",
        "quantities": {"M": 10, "L": 20},
        "decorations": [{"area": "left_chest", "method": "embroidery"}],
    } | kw
    return client.post(URL, json=body)


def test_thirty_black_embroidered_shirts(guest, db):
    r = quote(guest)
    assert r.status_code == 201, r.text
    q = r.json()
    lines = {line["code"]: line for line in q["lines"]}
    assert lines["garment"]["total_minor"] == 30 * 29900
    assert lines["decoration"]["unit_minor"] == 9000
    items = 30 * (29900 + 9000)  # 1 167 000
    assert lines["discount"]["total_minor"] == -(items // 10)  # 25+ items: 10 %
    assert lines["setup"]["total_minor"] == 49000
    assert q["total_minor"] == items - items // 10 + 49000 == 1_099_300
    assert q["discount_percent"] == 10
    assert q["vat_included"] and not q["delivery_included"] and q["indicative"]
    assert q["price_list"].startswith("demo")
    assert (q["expires_at"][:10] > q["created_at"][:10]) and not q["expired"]

    stored = db.get(Quote, q["id"])
    assert stored.total_minor == q["total_minor"] and stored.source == "api"
    assert guest.get(f"{URL}/{q['id']}").json()["total_minor"] == q["total_minor"]


@pytest.mark.parametrize(
    ("qty", "percent"), [(9, 0), (10, 5), (24, 5), (25, 10), (50, 15), (100, 20)]
)
def test_discount_tiers(guest, qty, percent):
    q = quote(guest, quantities={"M": qty}, decorations=[]).json()
    assert q["discount_percent"] == percent
    items = qty * 29900
    assert q["total_minor"] == items - (items * percent * 100 + 5000) // 10000


def test_print_has_no_setup_fee_and_each_embroidered_area_has_one(guest):
    q = quote(
        guest,
        decorations=[
            {"area": "front", "method": "print"},
            {"area": "back", "method": "embroidery"},
            {"area": "left_chest", "method": "embroidery"},
        ],
    ).json()
    assert [line["code"] for line in q["lines"]].count("setup") == 2


@pytest.mark.parametrize(
    ("override", "code"),
    [
        ({"color_code": "purple"}, "unknown_color"),
        ({"quantities": {"XS": 1}}, "unknown_size"),
        ({"decorations": [{"area": "sleeve", "method": "print"}]}, "unknown_area"),
        (
            {"decorations": [{"area": "front", "method": "print"}] * 2},
            "duplicate_area",
        ),
        ({"product_slug": "hoodie"}, "unknown_product"),
    ],
)
def test_invalid_requests(guest, override, code):
    r = quote(guest, **override)
    assert r.status_code == 422
    assert code in {e["code"] for e in r.json()["detail"]["errors"]}


def test_method_not_allowed(guest, db):
    db.query(PrintArea).filter_by(code="left_chest").one().methods = ["print"]
    db.flush()
    r = quote(guest)
    assert "method_not_allowed" in {e["code"] for e in r.json()["detail"]["errors"]}


@pytest.mark.parametrize(
    "tampered",
    [{"total_minor": 1}, {"discount_percent": 90}, {"unit_price_minor": 0}],
)
def test_price_fields_cannot_be_sent(guest, tampered):
    assert quote(guest, **tampered).status_code == 422


@pytest.mark.parametrize("qty", [0, -1, 10_001])
def test_quantity_bounds(guest, qty):
    assert quote(guest, quantities={"M": qty}).status_code == 422


def test_quotes_are_private(guest, new_client):
    q = quote(guest).json()
    other = new_client()
    other.post("/api/v1/auth/guest")
    assert other.get(f"{URL}/{q['id']}").status_code == 404


def test_foreign_design_link_is_404(guest, new_client):
    d = guest.post(
        "/api/v1/designs",
        json={"product_slug": "classic-tshirt", "document": {"color_code": "black"}},
    ).json()
    other = new_client()
    other.post("/api/v1/auth/guest")
    assert quote(other, design_id=d["id"]).status_code == 404
    assert quote(guest, design_id=d["id"]).status_code == 201


def test_stock(guest, db):
    v = db.query(Variant).filter_by(color_code="black", size="L").one()
    v.stock = 5
    db.flush()
    r = guest.post("/api/v1/stock", json={"color_code": "black", "quantities": {"M": 10, "L": 6}})
    assert r.json() == [
        {"size": "M", "requested": 10, "available": True},
        {"size": "L", "requested": 6, "available": False},
    ]
    q = quote(guest, quantities={"L": 6}).json()
    assert q["stock"] == [{"size": "L", "requested": 6, "available": False}]


def test_quote_survives_sign_up(guest):
    q = quote(guest).json()
    r = guest.post(
        "/api/v1/auth/register", json={"email": "q@example.com", "password": "long-pass-123"}
    )
    assert r.status_code == 201
    assert guest.get(f"{URL}/{q['id']}").status_code == 200
