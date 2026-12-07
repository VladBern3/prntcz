from sqlalchemy import select

from app.models import AuditEvent, Product, Variant


def test_list_products_is_public(new_client):
    r = new_client().get("/api/v1/products")
    assert r.status_code == 200
    [p] = r.json()
    assert p["slug"] == "classic-tshirt"
    assert p["base_price_minor"] == 29900 and p["currency"] == "CZK"
    assert len(p["variants"]) == 4 * 5
    assert {a["code"] for a in p["print_areas"]} == {"front", "back", "left_chest"}
    front = next(a for a in p["print_areas"] if a["code"] == "front")
    assert front["prices_minor"] == {"print": 12000, "embroidery": 18000}
    assert p["embroidery_setup_minor"] == 49000


def test_discount_tiers_are_public(new_client):
    r = new_client().get("/api/v1/discount-tiers")
    assert r.status_code == 200
    tiers = [(t["min_quantity"], t["percent_bp"]) for t in r.json()]
    assert tiers == [(10, 500), (25, 1000), (50, 1500), (100, 2000)]


def test_exact_stock_is_not_exposed(new_client):
    v = new_client().get("/api/v1/products/classic-tshirt").json()["variants"][0]
    assert "stock" not in v and v["in_stock"] is True


def test_unknown_product_404(new_client):
    assert new_client().get("/api/v1/products/nope").status_code == 404


def test_guest_and_customer_cannot_use_admin_endpoints(guest, new_client, db):
    pid = db.scalar(select(Product.id))
    assert (
        guest.patch(f"/api/v1/admin/products/{pid}", json={"base_price_minor": 1}).status_code
        == 403
    )
    customer = new_client()
    customer.post(
        "/api/v1/auth/register", json={"email": "c@example.com", "password": "password-123"}
    )
    assert (
        customer.patch(f"/api/v1/admin/products/{pid}", json={"base_price_minor": 1}).status_code
        == 403
    )
    assert (
        new_client()
        .patch(f"/api/v1/admin/products/{pid}", json={"base_price_minor": 1})
        .status_code
        == 401
    )


def test_admin_price_change_is_audited(admin, db):
    pid = db.scalar(select(Product.id))
    assert (
        admin.patch(f"/api/v1/admin/products/{pid}", json={"base_price_minor": 34900}).status_code
        == 204
    )
    assert db.get(Product, pid).base_price_minor == 34900
    event = db.scalar(select(AuditEvent).where(AuditEvent.action == "product.update"))
    assert event.data == {"base_price_minor": {"from": 29900, "to": 34900}}


def test_admin_out_of_stock_variant_shows_unavailable(admin, db, new_client):
    vid = db.scalar(select(Variant.id).order_by(Variant.id))
    assert admin.patch(f"/api/v1/admin/variants/{vid}", json={"stock": 0}).status_code == 204
    variants = new_client().get("/api/v1/products/classic-tshirt").json()["variants"]
    assert next(v for v in variants if v["id"] == vid)["in_stock"] is False


def test_admin_rejects_negative_price_and_unknown_fields(admin, db):
    pid = db.scalar(select(Product.id))
    assert (
        admin.patch(f"/api/v1/admin/products/{pid}", json={"base_price_minor": -1}).status_code
        == 422
    )
    assert admin.patch(f"/api/v1/admin/products/{pid}", json={"slug": "x"}).status_code == 422
