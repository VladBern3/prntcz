import pytest

from app.schemas.designs import Placement
from app.services.designs import placement_fits

URL = "/api/v1/designs"


def doc(asset_id=None, **placement):
    d = {"color_code": "black", "quantities": {"M": 10, "L": 5}, "placements": []}
    if asset_id:
        d["placements"] = [
            {
                "asset_id": asset_id,
                "area": "front",
                "x": 0.25,
                "y": 0.1,
                "width": 0.5,
                "height": 0.3,
            }
            | placement
        ]
    return d


def create(client, document):
    return client.post(URL, json={"product_slug": "classic-tshirt", "document": document})


def test_create_get_update_flow(guest, upload):
    a = upload()
    r = create(guest, doc(a["id"]))
    assert r.status_code == 201, r.text
    d = r.json()
    assert d["revision"] == 1

    d2 = doc(a["id"], x=0.1)
    r = guest.patch(f"{URL}/{d['id']}", json={"expected_revision": 1, "document": d2})
    assert r.status_code == 200 and r.json()["revision"] == 2
    assert guest.get(f"{URL}/{d['id']}").json()["document"]["placements"][0]["x"] == 0.1
    assert [x["id"] for x in guest.get(URL).json()] == [d["id"]]


def test_stale_revision_conflict(guest):
    d = create(guest, doc()).json()
    guest.patch(f"{URL}/{d['id']}", json={"expected_revision": 1, "document": doc()})
    r = guest.patch(f"{URL}/{d['id']}", json={"expected_revision": 1, "document": doc()})
    assert r.status_code == 409
    assert r.json()["detail"] == {"code": "revision_conflict", "current_revision": 2}


def test_revisions_are_stored(guest, db):
    from sqlalchemy import func, select

    from app.models import DesignRevision

    d = create(guest, doc()).json()
    guest.patch(f"{URL}/{d['id']}", json={"expected_revision": 1, "document": doc()})
    n = db.scalar(
        select(func.count()).select_from(DesignRevision).where(DesignRevision.design_id == d["id"])
    )
    assert n == 2


def test_other_session_gets_404(guest, new_client):
    d = create(guest, doc()).json()
    other = new_client()
    other.post("/api/v1/auth/guest")
    assert other.get(f"{URL}/{d['id']}").status_code == 404
    assert (
        other.patch(
            f"{URL}/{d['id']}", json={"expected_revision": 1, "document": doc()}
        ).status_code
        == 404
    )
    assert other.get(URL).json() == []


def test_foreign_asset_is_rejected(guest, upload, new_client):
    other = new_client()
    other.post("/api/v1/auth/guest")
    foreign = upload(client=other)
    r = create(guest, doc(foreign["id"]))
    assert r.status_code == 422
    assert {"field": "placements.0.asset_id", "code": "unknown_asset"} in r.json()["detail"][
        "errors"
    ]


@pytest.mark.parametrize(
    ("override", "code"),
    [
        ({"x": 0.7}, "outside_print_area"),  # 0.7 + 0.5 > 1
        ({"area": "sleeve"}, "unknown_area"),
    ],
)
def test_invalid_placements(guest, upload, override, code):
    r = create(guest, doc(upload()["id"], **override))
    assert r.status_code == 422
    assert code in {e["code"] for e in r.json()["detail"]["errors"]}


def test_method_not_allowed_on_area(guest, upload, db):
    from app.models import PrintArea

    area = db.query(PrintArea).filter_by(code="front").one()
    area.methods = ["print"]  # e.g. an area where embroidery is not offered
    db.flush()
    r = create(guest, doc(upload()["id"], method="embroidery"))
    assert r.status_code == 422
    assert "method_not_allowed" in {e["code"] for e in r.json()["detail"]["errors"]}


def test_embroidery_allowed_on_every_tshirt_area(guest, upload):
    a = upload()["id"]
    for area, w, h in (("front", 0.5, 0.3), ("back", 0.5, 0.3), ("left_chest", 0.5, 0.5)):
        r = create(guest, doc(a, area=area, method="embroidery", width=w, height=h))
        assert r.status_code == 201, (area, r.text)


def test_unknown_size_and_color(guest):
    r = create(guest, {"color_code": "pink", "quantities": {"XXXS": 1}})
    codes = {e["code"] for e in r.json()["detail"]["errors"]}
    assert r.status_code == 422 and codes == {"unknown_color", "unknown_size"}


def test_extra_fields_rejected(guest):
    r = create(guest, {"color_code": "black", "price": 1})
    assert r.status_code == 422


def test_unknown_product(guest):
    r = guest.post(URL, json={"product_slug": "nope", "document": doc()})
    assert r.status_code == 404


def _p(**kw):
    base = {"asset_id": "00000000-0000-0000-0000-000000000000", "area": "front"}
    return Placement(**(base | kw))


def test_placement_fits_rotation():
    # Square 100x100 mm area, placement 80% wide/high centered: fits unrotated, not at 45°.
    p = _p(x=0.1, y=0.1, width=0.8, height=0.8)
    assert placement_fits(p, 100, 100)
    assert not placement_fits(p.model_copy(update={"rotation": 45}), 100, 100)
    small = _p(x=0.3, y=0.3, width=0.4, height=0.4, rotation=45)
    assert placement_fits(small, 100, 100)
