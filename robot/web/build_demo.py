"""
สร้างเดโมหน้าจอแบบหน้าเว็บนิ่ง ไว้เปิดบน GitHub Pages (ไม่มีเซิร์ฟเวอร์ ไม่มี AI ไม่มี API key)
รัน:  & $py web/build_demo.py <โฟลเดอร์ปลายทาง>
ได้ index.html (= จอเนื้อหา) + demo.js (แทน fetch) + menu.json + static/ ที่ใช้ path แบบ relative
"""
import json
import shutil
import sys
from pathlib import Path

from places import menu_tree
import portrait_systems
import directors
import staff

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))   # robot/ — ให้ import database ได้ เหมือน server.py
from database import load_college_data   # noqa: E402

WEB_DIR = Path(__file__).resolve().parent
STATIC = WEB_DIR / "static"
SARABURI_DATA = WEB_DIR.parent / "saraburi_data.json"
VIDEO_EXTS = (".mp4", ".webm", ".ogv")   # เหมือนใน server.py


def _relative(text: str) -> str:
    # GitHub Pages เปิดใต้ /<ชื่อ repo>/ — path /static/... ต้องเป็น static/...
    for q in ('"', "'", "`", "("):
        text = text.replace(q + "/static/", q + "static/")
    return text


def build(out: Path) -> None:
    out = Path(out)
    (out / "static").mkdir(parents=True, exist_ok=True)
    for f in ("logo.jpg", "map.jpg", "campus_tour.html"):
        shutil.copy2(STATIC / f, out / "static" / f)
    for d in ("places", "programs", "directors", "staff"):   # รูปที่เที่ยว / ป้ายสาขา / ผู้บริหาร / บุคลากร
        shutil.copytree(STATIC / d, out / "static" / d, dirs_exist_ok=True)
    shutil.copytree(STATIC / "vendor", out / "static" / "vendor", dirs_exist_ok=True)   # qrcode.js (QR ของลิงก์ในคำตอบ)
    (out / "static" / "guides").mkdir(exist_ok=True)
    shutil.copy2(STATIC / "guides" / "user-guide.jpg", out / "static" / "guides" / "user-guide.jpg")   # ปุ่มคู่มือของจอแนวตั้ง
    for js in ("screen.js", "face.js", "news.js", "osk.js", "extras.js", "portrait.js", "portrait_util.js"):
        (out / "static" / js).write_text(_relative((STATIC / js).read_text(encoding="utf-8")), encoding="utf-8")

    # 4 หน้า: จอแนวตั้ง (index.html = หน้าหลักของหุ่นตอนนี้), จอแนวนอนเดิม (landscape.html), หน้าหุ่น, สถิติ
    # ทุกหน้าโหลด demo.js ก่อน (แทน fetch ไปเซิร์ฟเวอร์)
    for src, dest, first_script in (("screen_v.html", "index.html", "<script>"),
                                    ("screen.html", "landscape.html", "<script>"),
                                    ("face.html", "face.html", '<script src="static/face.js"></script>'),
                                    ("stats.html", "stats.html", "<script>")):
        html = _relative((STATIC / src).read_text(encoding="utf-8"))
        assert first_script in html, f"{src}: หา {first_script} ไม่เจอ"
        html = html.replace(first_script, '<script src="demo.js"></script>\n' + first_script, 1)
        (out / dest).write_text(html, encoding="utf-8")
    # วิดีโอโหมดรอ: ก๊อปไฟล์ใน static/videos/ ไปด้วย แล้วให้ /attract ในเดโมคืนรายการนี้
    vids = sorted(f for f in (STATIC / "videos").iterdir() if f.suffix.lower() in VIDEO_EXTS)         if (STATIC / "videos").is_dir() else []
    if vids:
        (out / "static" / "videos").mkdir(exist_ok=True)
        for f in vids:
            shutil.copy2(f, out / "static" / "videos" / f.name)
    demo_js = (WEB_DIR / "demo" / "demo.js").read_text(encoding="utf-8")
    assert "videos: []" in demo_js, "demo.js: หา videos: [] ไม่เจอ"
    demo_js = demo_js.replace("videos: []", "videos: " + json.dumps([f"static/videos/{f.name}" for f in vids]), 1)
    # ระบบภายนอกของปุ่ม 2–5 (รายการเดียวกับหุ่นจริง) — เดโมเปิดบน https จึงฝังได้ทุกเว็บที่ยอม https: (ไม่เช็กตอนสร้าง)
    assert "PV_SYSTEMS = []" in demo_js, "demo.js: หา PV_SYSTEMS = [] ไม่เจอ"
    pv = [{**s, "embed": True} for s in portrait_systems.SYSTEMS]
    demo_js = demo_js.replace("PV_SYSTEMS = []", "PV_SYSTEMS = " + json.dumps(pv, ensure_ascii=False), 1)
    (out / "demo.js").write_text(demo_js, encoding="utf-8")

    data = json.loads(SARABURI_DATA.read_text(encoding="utf-8"))
    people = staff.load(load_college_data())
    # เหมือน /menu ใน server.py — รวมเมนูผู้บริหารและบุคลากร
    menu = _relative(json.dumps(dict(**menu_tree(data), directors=directors.menu_list(),
                                     director_groups=directors.menu_groups(),
                                     staff_groups=staff.groups(people)), ensure_ascii=False))
    (out / "menu.json").write_text(menu, encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")   # ให้ Pages เสิร์ฟไฟล์ตรง ๆ ไม่ผ่าน Jekyll


if __name__ == "__main__":
    build(Path(sys.argv[1] if len(sys.argv) > 1 else "site"))
    print("built demo")
