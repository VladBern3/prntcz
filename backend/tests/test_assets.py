import io

from PIL import Image

from tests.conftest import png_bytes


def post(client, data: bytes, name="logo.png", mime="image/png"):
    return client.post("/api/v1/assets", files={"file": (name, data, mime)})


def test_upload_png_and_fetch_as_owner(guest, upload):
    a = upload()
    assert (a["width_px"], a["height_px"]) == (200, 100)
    r = guest.get(f"/api/v1/assets/{a['id']}/content")
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"
    assert r.headers["x-content-type-options"] == "nosniff"
    Image.open(io.BytesIO(r.content)).verify()


def test_jpeg_is_reencoded_to_png(guest):
    r = post(guest, png_bytes(mode="RGB", fmt="JPEG"), "photo.jpg", "image/jpeg")
    assert r.status_code == 201
    body = guest.get(f"/api/v1/assets/{r.json()['id']}/content").content
    assert body.startswith(b"\x89PNG")


def test_other_session_cannot_fetch(guest, upload, new_client):
    a = upload()
    other = new_client()
    other.post("/api/v1/auth/guest")
    assert other.get(f"/api/v1/assets/{a['id']}/content").status_code == 404


def test_upload_requires_session(new_client):
    assert post(new_client(), png_bytes()).status_code == 401


def test_svg_is_rejected(guest):
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    r = post(guest, svg, "logo.svg", "image/svg+xml")
    assert r.status_code == 422 and r.json()["detail"] == "unsupported_format"


def test_renamed_non_image_is_rejected(guest):
    r = post(guest, b"MZ\x90\x00 this is not an image", "logo.png", "image/png")
    assert r.status_code == 422


def test_gif_is_rejected(guest):
    r = post(guest, png_bytes(mode="P", fmt="GIF"), "anim.gif", "image/png")
    assert r.status_code == 422


def test_too_large_file_is_rejected(guest):
    r = post(guest, b"\x89PNG" + b"0" * (5 * 1024 * 1024 + 10))
    assert r.status_code == 413


def test_decompression_bomb_is_rejected(guest):
    # 10000x10000 1-bit image compresses to a few KB but would decode to 100M pixels.
    bomb = io.BytesIO()
    Image.new("1", (10000, 10000)).save(bomb, format="PNG")
    assert len(bomb.getvalue()) < 100_000
    r = post(guest, bomb.getvalue())
    assert r.status_code == 422 and r.json()["detail"] == "image_too_large"


def test_metadata_and_trailing_payload_are_stripped(guest):
    payload = png_bytes() + b"<script>alert(1)</script>"
    r = post(guest, payload)
    assert r.status_code == 201
    body = guest.get(f"/api/v1/assets/{r.json()['id']}/content").content
    assert b"<script>" not in body


def test_filename_is_sanitized(guest):
    r = post(guest, png_bytes(), "..\\..\\etc/pass\x00wd.png")
    assert r.status_code == 201
    name = r.json()["original_filename"]
    assert "/" not in name and "\\" not in name and "\x00" not in name
    assert name.endswith("wd.png")
