from app.models import Feedback

URL = "/api/v1/feedback"
BASE = {"name": "Jana", "email": "jana@example.com", "message": "Chci 30 triček s logem."}


def test_feedback_without_session(new_client, db):
    r = new_client().post(URL, json=BASE)
    assert r.status_code == 201
    fb = db.get(Feedback, r.json()["id"])
    assert fb.whatsapp_consent is False and fb.consent_at is None


def test_consent_requires_phone(new_client):
    r = new_client().post(URL, json=BASE | {"whatsapp_consent": True})
    assert r.status_code == 422


def test_consent_with_phone_is_timestamped(guest, db):
    r = guest.post(URL, json=BASE | {"whatsapp_consent": True, "phone": "+420 777 123 456"})
    assert r.status_code == 201
    fb = db.get(Feedback, r.json()["id"])
    assert fb.phone == "+420777123456" and fb.consent_at is not None and fb.session_id is not None


def test_invalid_phone_and_email(new_client):
    assert new_client().post(URL, json=BASE | {"phone": "12345"}).status_code == 422
    assert new_client().post(URL, json=BASE | {"email": "not-an-email"}).status_code == 422
