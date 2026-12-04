"""
เทสต์ตัวสร้างเดโมหน้าจอสำหรับ GitHub Pages (หน้าเว็บนิ่ง ไม่มีเซิร์ฟเวอร์/AI)
รันจากโฟลเดอร์ robot/:  & $py -m pytest web/test_demo.py -v
"""
import json
import re

from build_demo import build


def test_demo_has_all_files(tmp_path):
    build(tmp_path)
    for f in ("index.html", "demo.js", "menu.json", ".nojekyll",
              "face.html", "stats.html", "static/face.js",
              "static/screen.js", "static/logo.jpg", "static/map.jpg", "static/places/CREDITS.md",
              "static/campus_tour.html", "static/vendor/qrcode.js"):
        assert (tmp_path / f).is_file(), f


def test_demo_uses_relative_paths(tmp_path):
    # GitHub Pages เปิดที่ /robot-briefing/ — path ที่ขึ้นต้นด้วย /static/ จะหาไฟล์ไม่เจอ
    build(tmp_path)
    for f in ("index.html", "face.html", "stats.html", "static/screen.js", "static/face.js", "menu.json"):
        assert not re.search(r"[\"'`(]/static/", (tmp_path / f).read_text(encoding="utf-8")), f


def test_demo_shim_loads_before_screen_js(tmp_path):
    build(tmp_path)
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert html.index('src="demo.js"') < html.index('src="static/screen.js"')


def test_demo_menu_photos_exist(tmp_path):
    build(tmp_path)
    menu = json.loads((tmp_path / "menu.json").read_text(encoding="utf-8"))
    photos = [it["photo"] for sec in menu.values() if isinstance(sec, dict) and "categories" in sec   # ข้ามรายชื่อผู้บริหาร/บุคลากร
              for c in sec["categories"] for it in c["items"] if it["photo"]]
    assert photos
    for p in photos:
        assert p.startswith("static/places/") and (tmp_path / p).is_file(), p


def test_demo_never_contains_api_key(tmp_path):
    build(tmp_path)
    for p in tmp_path.rglob("*"):
        if p.is_file() and p.suffix in (".html", ".js", ".json", ".md"):
            text = p.read_text(encoding="utf-8")
            assert "GEMINI_API_KEY" not in text and not re.search(r"AIza[0-9A-Za-z_-]{20,}", text), p.name


def test_demo_shim_loads_first_on_face_and_stats(tmp_path):
    build(tmp_path)
    face = (tmp_path / "face.html").read_text(encoding="utf-8")
    assert face.index('src="demo.js"') < face.index('src="static/face.js"')
    stats = (tmp_path / "stats.html").read_text(encoding="utf-8")
    assert stats.index('src="demo.js"') < stats.index("fetch(\"/stats.json\")")


def test_demo_includes_idle_videos(tmp_path):
    # วิดีโอโหมดรอใน static/videos/ ต้องไปอยู่ในเดโมด้วย และ /attract ต้องคืนรายการวิดีโอนั้น
    from build_demo import STATIC, VIDEO_EXTS
    vids = sorted(p.name for p in (STATIC / "videos").iterdir() if p.suffix.lower() in VIDEO_EXTS)
    assert vids
    build(tmp_path)
    js = (tmp_path / "demo.js").read_text(encoding="utf-8")
    for name in vids:
        assert (tmp_path / "static" / "videos" / name).is_file(), name
        assert f'"static/videos/{name}"' in js, name
    assert "videos: []" not in js


def test_demo_shim_loads_before_news_js(tmp_path):
    # news.js ดึง /news กับ /weather ทันทีที่โหลด — demo.js ต้องมาก่อน ไม่งั้นยิงไปเซิร์ฟเวอร์ที่ไม่มีจริง
    build(tmp_path)
    html = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert html.index('src="demo.js"') < html.index('src="static/news.js"')
    assert (tmp_path / "static" / "news.js").is_file() and (tmp_path / "static" / "osk.js").is_file()


# ---- จอแนวตั้ง: หน้าแรกของเดโม = หน้าแนวตั้ง (ตรงกับหุ่นตอนนี้) หน้าเดิมย้ายไป landscape.html ----
def test_demo_index_is_portrait_page(tmp_path):
    build(tmp_path)
    index = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert 'data-layout="portrait"' in index
    land = (tmp_path / "landscape.html").read_text(encoding="utf-8")
    assert 'data-layout="portrait"' not in land and 'id="mic"' in land
    for f in ("static/portrait.js", "static/portrait_util.js", "static/extras.js", "static/guides/user-guide.jpg"):
        assert (tmp_path / f).is_file(), f
    assert index.index('src="demo.js"') < index.index('src="static/news.js"')
    assert not re.search(r"[\"'`(]/static/", index + land + (tmp_path / "static/portrait.js").read_text(encoding="utf-8"))


def test_demo_answers_pv_systems(tmp_path):
    """ปุ่มระบบ 2–5 บนเดโม: demo.js ตอบ /pv/systems เอง (ไม่มีเซิร์ฟเวอร์) — ลิงก์เดียวกับหุ่นจริง"""
    import portrait_systems
    build(tmp_path)
    js = (tmp_path / "demo.js").read_text(encoding="utf-8")
    assert '"/pv/systems"' in js
    for s in portrait_systems.SYSTEMS:
        assert s["url"] in js
