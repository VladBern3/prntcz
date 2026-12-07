"""Orders: checkout from a design, own orders, the admin order desk (M9)."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import func, select

from app.models import Asset, AuditEvent, Design, Order, OrderAsset, Variant
from app.services import retention

DOC = {
    "color_code": "black",
    "quantities": {"M": 10, "L": 20},
    "placements": [
        {
            "asset_id": None,
            "area": "left_chest",
            "method": "embroidery",
            "x": 0.2,
            "y": 0.2,
            "width": 0.6,
            "height": 0.6,
        }
    ],
}


def make_design(client, upload, doc=None) -> dict:
    doc = {**(doc or DOC)}
    if doc["placements"]:
        asset = upload(client)["id"]
        doc["placements"] = [{**p, "asset_id": asset} for p in doc["placements"]]
    r = client.post("/api/v1/designs", json={"product_slug": "classic-tshirt", "document": doc})
    assert r.status_code == 201, r.text
    return r.json()


def order_body(design, **kw) -> dict:
    return {
        "design_id": design["id"],
        "expected_revision": design["revision"],
        "name": "Jana Nováková",
        "email": "Jana@Example.com",
        "phone": "+420 777 123 456",
        "delivery_method": "zasilkovna",
        "pickup_point": "Zásilkovna Praha 2, Vinohradská 12",
        "note": "Prosím do pátku",
    } | kw


def place(client, upload, **kw) -> dict:
    design = make_design(client, upload)
    r = client.post("/api/v1/orders", json=order_body(design, **kw))
    assert r.status_code == 201, r.text
    return r.json()


# --- checkout ---


def test_guest_places_an_order_with_a_frozen_snapshot(guest, upload, db):
    design = make_design(guest, upload)
    r = guest.post("/api/v1/orders", json=order_body(design))
    assert r.status_code == 201, r.text
    order = r.json()
    assert order["number"] >= 1001 and order["status"] == "new"
    assert order["total_minor"] == 1_099_300  # same price as the quote/chat (10 993 Kč)
    assert order["pricing"]["indicative"] is True
    asset_id = design["document"]["placements"][0]["asset_id"]
    assert db.scalar(select(OrderAsset.asset_id)) is not None
    assert str(db.scalar(select(OrderAsset.asset_id))) == asset_id

    # Editing the design later does not change what was ordered.
    doc = {**design["document"], "color_code": "white"}
    r = guest.patch(
        f"/api/v1/designs/{design['id']}", json={"expected_revision": 1, "document": doc}
    )
    assert r.status_code == 200
    again = guest.get(f"/api/v1/orders/{order['id']}").json()
    assert again["document"]["color_code"] == "black"
    stored = db.get(Order, order["id"])
    assert stored.email == "jana@example.com" and stored.phone == "+420777123456"


@pytest.mark.parametrize(
    "change",
    [
        {"pickup_point": None},  # Zásilkovna needs a pickup point
        {"phone": "777"},
        {"email": "not-an-email"},
        {"unit_price": 1},  # no price fields from the client
        {"name": ""},
    ],
)
def test_invalid_checkout_is_rejected(guest, upload, change):
    design = make_design(guest, upload)
    body = {k: v for k, v in (order_body(design) | change).items()}
    assert guest.post("/api/v1/orders", json=body).status_code == 422


def test_personal_pickup_needs_no_address(guest, upload):
    order = place(guest, upload, delivery_method="pickup", pickup_point="ignored")
    assert order["delivery_method"] == "pickup" and order["pickup_point"] is None


def test_stale_revision_conflicts(guest, upload):
    design = make_design(guest, upload)
    r = guest.post("/api/v1/orders", json=order_body(design, expected_revision=7))
    assert r.status_code == 409 and r.json()["detail"]["current_revision"] == 1


def test_empty_design_or_missing_stock_cannot_be_ordered(guest, upload, db):
    empty = make_design(guest, upload, {**DOC, "placements": []})
    r = guest.post("/api/v1/orders", json=order_body(empty))
    assert r.status_code == 422
    assert {"field": "document.placements", "code": "no_logo"} in r.json()["detail"]["errors"]

    for v in db.scalars(select(Variant).where(Variant.color_code == "black", Variant.size == "L")):
        v.stock = 5
    db.flush()
    r = guest.post("/api/v1/orders", json=order_body(make_design(guest, upload)))
    assert r.status_code == 422
    assert {"field": "quantities.L", "code": "out_of_stock"} in r.json()["detail"]["errors"]
    assert db.scalar(select(func.count()).select_from(Order)) == 0


def test_orders_are_private(guest, upload, new_client):
    order = place(guest, upload)
    other = new_client()
    other.post("/api/v1/auth/guest")
    assert other.get(f"/api/v1/orders/{order['id']}").status_code == 404
    assert other.get("/api/v1/orders").json() == []
    foreign = make_design(guest, upload)
    other_body = order_body(foreign)
    assert other.post("/api/v1/orders", json=other_body).status_code == 404
    assert [o["id"] for o in guest.get("/api/v1/orders").json()] == [order["id"]]


def test_guest_orders_move_to_the_new_account(guest, upload):
    order = place(guest, upload)
    r = guest.post("/api/v1/auth/register", json={"email": "j@example.com", "password": "x" * 12})
    assert r.status_code == 201
    assert [o["id"] for o in guest.get("/api/v1/orders").json()] == [order["id"]]


# --- admin desk ---


def test_admin_desk_lists_details_and_production_spec(guest, upload, admin):
    order = place(guest, upload)
    rows = admin.get("/api/v1/admin/orders").json()
    assert [r["number"] for r in rows] == [order["number"]]
    assert rows[0]["customer_name"] == "Jana Nováková" and rows[0]["total_quantity"] == 30
    assert admin.get("/api/v1/admin/orders?status=confirmed").json() == []
    assert len(admin.get("/api/v1/admin/orders?q=nováková").json()) == 1
    assert len(admin.get(f"/api/v1/admin/orders?q=%23{order['number']}").json()) == 1

    d = admin.get(f"/api/v1/admin/orders/{order['id']}").json()
    assert d["owner"] == "guest" and d["color_name"] and d["color_hex"].startswith("#")
    assert d["pickup_point"].startswith("Zásilkovna") and d["customer_note"] == "Prosím do pátku"
    spec = d["production"][0]
    assert spec["area"] == "left_chest" and spec["method"] == "embroidery"
    assert (spec["width_mm"], spec["height_mm"], spec["x_mm"], spec["y_mm"]) == (60, 60, 20, 20)
    assert spec["dpi"] == round(spec["width_px"] / (60 / 25.4))
    assert d["allowed_transitions"] == ["cancelled", "confirmed"]


def test_status_workflow_and_audit(guest, upload, admin, db):
    order = place(guest, upload)
    url = f"/api/v1/admin/orders/{order['id']}"
    r = admin.patch(url, json={"status": "dispatched"})
    assert r.status_code == 409 and r.json()["detail"]["code"] == "invalid_transition"
    for status in ("confirmed", "in_production", "dispatched", "completed"):
        r = admin.patch(url, json={"status": status})
        assert r.status_code == 200 and r.json()["status"] == status
    r = admin.patch(url, json={"admin_note": "Nit Madeira 1800, předáno 12.12."})
    assert r.json()["admin_note"].startswith("Nit")
    assert admin.patch(url, json={"status": "cancelled"}).status_code == 409  # completed is final
    events = db.scalars(select(AuditEvent).where(AuditEvent.action == "order.updated")).all()
    assert len(events) == 5 and "Madeira" not in str([e.data for e in events])
    assert guest.get(f"/api/v1/orders/{order['id']}").json()["status"] == "completed"


def test_admin_endpoints_need_admin(guest, upload):
    order = place(guest, upload)
    for method, path in [
        ("get", "/api/v1/admin/orders"),
        ("get", f"/api/v1/admin/orders/{order['id']}"),
        ("patch", f"/api/v1/admin/orders/{order['id']}"),
    ]:
        kw = {"json": {"status": "confirmed"}} if method == "patch" else {}
        assert getattr(guest, method)(path, **kw).status_code in (401, 403)


def test_admin_downloads_only_order_logos(guest, upload, admin):
    order = place(guest, upload)
    asset_id = order["document"]["placements"][0]["asset_id"]
    base = f"/api/v1/admin/orders/{order['id']}/assets"
    r = admin.get(f"{base}/{asset_id}?download=true")
    assert r.status_code == 200 and r.content.startswith(b"\x89PNG")
    assert "attachment" in r.headers["content-disposition"]
    unrelated = upload(guest)["id"]  # exists, but no order uses it
    assert admin.get(f"{base}/{unrelated}").status_code == 404
    assert guest.get(f"{base}/{asset_id}").status_code in (401, 403)


# --- records outlive retention and erasure ---


class FakeStorage:
    def __init__(self):
        self.deleted: list[str] = []

    def delete(self, key: str) -> None:
        self.deleted.append(key)


def test_orders_and_their_logos_survive_guest_expiry(guest, upload, db):
    order = place(guest, upload)
    storage = FakeStorage()
    retention.purge(db, now=datetime.now(UTC) + timedelta(days=8), storage=storage)
    kept = db.get(Order, order["id"])
    assert kept is not None and kept.owner_session_id is None
    assert db.scalar(select(func.count()).select_from(Asset)) == 1 and storage.deleted == []
    assert db.scalar(select(func.count()).select_from(Design)) == 0  # the live design is gone


def test_customer_erasure_keeps_the_order_snapshot(new_client, upload, db, admin):
    c = new_client()
    c.post("/api/v1/auth/register", json={"email": "e@example.com", "password": "x" * 12})
    order = place(c, upload)
    r = c.post("/api/v1/auth/erase", json={"password": "x" * 12})
    assert r.status_code == 200, r.text
    kept = db.get(Order, order["id"])
    assert kept.owner_user_id is None and kept.customer_name == "Jana Nováková"
    d = admin.get(f"/api/v1/admin/orders/{order['id']}").json()
    assert d["owner"] == "guest" and d["production"]  # logo still available for production


def test_deleting_a_design_keeps_its_orders(guest, upload, new_client, db):
    design = make_design(guest, upload)
    r = guest.post("/api/v1/orders", json=order_body(design))
    order = r.json()
    other = new_client()
    other.post("/api/v1/auth/guest")
    assert other.delete(f"/api/v1/designs/{design['id']}").status_code == 404
    assert guest.delete(f"/api/v1/designs/{design['id']}").status_code == 204
    assert guest.get("/api/v1/designs").json() == []
    kept = guest.get(f"/api/v1/orders/{order['id']}").json()
    assert kept["design_id"] is None and kept["document"]["color_code"] == "black"
