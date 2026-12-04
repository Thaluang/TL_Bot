"""ปล่อยกล้องชั่วคราวให้หน้าเว็บ Photobooth ใช้ (/camera/hold + CameraWatcher.hold)"""
import time

import presence
import server


def test_hold_and_release():
    w = presence.CameraWatcher(lambda: None, log=lambda m: None)
    assert not w.held()
    w.hold(30)
    assert w.held()
    w.hold(0)
    assert not w.held()


def test_hold_negative_means_release():
    w = presence.CameraWatcher(lambda: None, log=lambda m: None)
    w.hold(-5)
    assert not w.held()


def test_endpoint_without_camera_is_ok(monkeypatch):
    monkeypatch.setattr(server, "camera_watcher", None)
    r = server.app.test_client().post("/camera/hold", json={"seconds": 90})
    assert r.status_code == 200
    assert r.get_json() == {"ok": True, "camera": False, "seconds": 90.0}


def test_endpoint_holds_and_clamps(monkeypatch):
    w = presence.CameraWatcher(lambda: None, log=lambda m: None)
    monkeypatch.setattr(server, "camera_watcher", w)
    c = server.app.test_client()
    d = c.post("/camera/hold", json={"seconds": 99999}).get_json()
    assert d["seconds"] == server.CAMERA_HOLD_MAX and w.held()
    assert w.hold_until <= time.time() + server.CAMERA_HOLD_MAX + 1
    c.post("/camera/hold", json={"seconds": 0})
    assert not w.held()


def test_endpoint_rejects_bad_seconds(monkeypatch):
    monkeypatch.setattr(server, "camera_watcher", None)
    r = server.app.test_client().post("/camera/hold", json={"seconds": "abc"})
    assert r.status_code == 400


def test_photobooth_is_a_camera_system():
    import portrait_systems as ps
    photo = next(s for s in ps.SYSTEMS if s["key"] == "photo")
    assert photo["url"] == "https://tcta-ai-photobooth.onrender.com/"
    js = (server.STATIC_DIR / "portrait.js").read_text(encoding="utf-8")
    assert 'CAMERA_SYS = ["photo"]' in js and "/camera/hold" in js
    html = (server.STATIC_DIR / "screen_v.html").read_text(encoding="utf-8")
    assert 'data-pv-sys="photo"' in html and 'allow="fullscreen; camera; microphone"' in html
