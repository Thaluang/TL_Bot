"""
รูปสถานที่/ของฝากสระบุรี — จับชื่อในคำถาม/คำตอบเป็นรายการรูป และสร้างโครงเมนูกดแตกหมวด
ทั้งหมดอ่านจาก saraburi_data.json + ไฟล์รูปใน static/places/ (ไม่เรียก AI)
"""
from pathlib import Path
from urllib.parse import quote_plus

PLACES_DIR = Path(__file__).resolve().parent / "static" / "places"
MAX_PHOTOS = 3
_REFUSALS = ("ยังไม่มีข้อมูล", "don't have that information")   # ประโยคปฏิเสธตามกฎใน ai.py

_SECTIONS = {   # คีย์ในเมนู → (ส่วนในไฟล์ข้อมูล, ป้ายชื่อ)
    "trips": ("ท่องเที่ยวสระบุรี", {"th": "ที่เที่ยวสระบุรี", "en": "Places to visit"}),
    "souvenirs": ("OTOP_สระบุรี", {"th": "ของฝากสระบุรี", "en": "Souvenirs"}),
    "stay": ("ที่พักใกล้วิทยาลัย", {"th": "ที่พักสระบุรี", "en": "Places to stay"}),
    "food": ("ร้านอาหารใกล้วิทยาลัย", {"th": "ร้านอาหารใกล้วิทยาลัย", "en": "Places to eat"}),
    "cafe": ("คาเฟ่แนะนำ", {"th": "คาเฟ่แนะนำ", "en": "Cafés"}),
    "market": ("ตลาดใกล้วิทยาลัย", {"th": "ตลาดใกล้วิทยาลัย", "en": "Markets"}),
    "ayutthaya": ("เที่ยวอยุธยา", {"th": "เที่ยวอยุธยา", "en": "Ayutthaya"}),
}
_LOCATED = ("trips", "stay", "food", "cafe", "market", "ayutthaya")   # เมนูที่เป็นสถานที่จริง → มี QR นำทาง + ระยะทาง
# ช่องข้อมูลติดต่อ (มีเฉพาะบางร้าน) → ส่งให้การ์ดรายละเอียดเท่าที่มี
_CONTACT = {"address": "ที่อยู่", "phone": "โทร", "hours": "เวลาเปิด", "price": "ราคา", "checkin": "เช็กอิน-เช็กเอาต์"}

# ป้ายหมวดแบบสั้นให้พอดีปุ่มบนจอ (หมวดที่ไม่อยู่ในนี้ใช้ชื่อคีย์เดิม)
_CATEGORIES = {
    "น้ำตก": ("น้ำตก", "Waterfalls", "💧"),
    "วัดและสถานที่ศักดิ์สิทธิ์": ("วัด", "Temples", "🛕"),
    "ธรรมชาติและสวน": ("ธรรมชาติ", "Nature", "🌻"),
    "ตลาดและแหล่งช้อป": ("ตลาด", "Markets", "🛒"),
    "ใกล้วิทยาลัย_อำเภอบ้านหมอ": ("ใกล้วิทยาลัย", "Near the college", "📍"),
    "อาหารและขนม": ("อาหาร-ขนม", "Food & snacks", "🍯"),
    "งานหัตถกรรม": ("หัตถกรรม", "Handicrafts", "🧺"),
    "สมุนไพรและสุขภาพ": ("สมุนไพร", "Herbal", "🌿"),
    "ใกล้วิทยาลัย": ("ใกล้วิทยาลัย", "Near the college", "🏨"),
    "ทั่วจังหวัดสระบุรี": ("ทั่วสระบุรี", "Around Saraburi", "🏨"),
    "ร้านดังทั่วสระบุรี": ("ร้านดังสระบุรี", "Famous in Saraburi", "🍲"),
    "ที่เที่ยวทั่วสระบุรี": ("ที่เที่ยวอื่นๆ", "More places", "🗺️"),
    "ที่เที่ยวอยุธยา": ("ที่เที่ยว", "Attractions", "🏯"),
    "วัดอยุธยา": ("วัด", "Temples", "🛕"),
    "ที่พักอยุธยา": ("ที่พัก", "Places to stay", "🏨"),
    "ร้านอาหารอยุธยา": ("ร้านอาหาร", "Places to eat", "🍜"),
    "ร้านอาหาร": ("ใกล้วิทยาลัย", "Near the college", "🍜"),
    "คาเฟ่": ("คาเฟ่", "Cafés", "☕"),
    "ตลาด": ("ตลาด", "Markets", "🛒"),
}


def _entries(saraburi_data: dict) -> list[dict]:
    """ทุกรายการจากทั้งสองส่วน ตัดตัวซ้ำ (บางที่อยู่หลายหมวด) ด้วยชื่อไทย"""
    seen, out = set(), []
    for section, _ in _SECTIONS.values():
        for items in (saraburi_data.get(section) or {}).values():
            for e in items:
                if e.get("ชื่อ") and e["ชื่อ"] not in seen:
                    seen.add(e["ชื่อ"])
                    out.append(e)
    return out


def _photo_src(entry: dict, places_dir: Path):
    f = entry.get("รูป")
    return f"/static/places/{f}" if f and (Path(places_dir) / f).is_file() else None


def _name(entry: dict, lang: str) -> str:
    return (lang == "en" and entry.get("ชื่ออังกฤษ")) or entry["ชื่อ"]


def _find(text: str, entries: list[dict]) -> list[dict]:
    """รายการที่ชื่อ (ไทย/อังกฤษ/ชื่อเรียกอื่น) ปรากฏในข้อความ เรียงตามตำแหน่งที่เจอ
    ภาษาไทยไม่มีช่องว่างคั่นคำ จึงจับชื่อยาวก่อน แล้วไม่ให้ชื่อสั้นจับซ้อนในช่วงเดียวกัน"""
    low = text.lower()
    names = []
    for e in entries:
        for n in [e["ชื่อ"], e.get("ชื่ออังกฤษ"), *(e.get("ชื่อเรียกอื่น") or [])]:
            if n:
                names.append((n.lower(), e))
    names.sort(key=lambda x: -len(x[0]))
    taken, hits = [], []   # ช่วงที่ถูกจับแล้ว, (ตำแหน่ง, รายการ)
    for n, e in names:
        start = low.find(n)
        while start >= 0:
            end = start + len(n)
            if not any(start < b and a < end for a, b in taken):
                taken.append((start, end))
                hits.append((start, e))
            start = low.find(n, start + 1)
    out = []
    for _, e in sorted(hits, key=lambda h: h[0]):
        if e not in out:
            out.append(e)
    return out


def photos_for(question: str, answer: str, saraburi_data: dict, lang: str = "th",
               places_dir: Path = PLACES_DIR) -> list[dict]:
    """รูปที่จะต่อท้ายคำตอบ: ชื่อในคำถามก่อน ถ้าไม่มีค่อยใช้ชื่อในคำตอบ — เฉพาะที่มีไฟล์รูปจริง"""
    entries = _entries(saraburi_data)
    found = _find(question, entries)
    # คำตอบที่ปฏิเสธ (ไม่มีข้อมูลที่ถาม) แล้วแนะนำที่อื่น — รูปที่อื่นจะทำให้เข้าใจผิดว่าเป็นที่ที่ถาม
    if not found and not any(r in answer.lower() for r in _REFUSALS):
        found = _find(answer, entries)
    out = []
    for e in found:
        src = _photo_src(e, places_dir)
        if src:
            out.append({"src": src, "name": _name(e, lang), "caption": e.get("อำเภอ", "")})
    return out[:MAX_PHOTOS]


MAPS_URL = "https://www.google.com/maps/search/?api=1&query="


def map_link(entry: dict) -> str:
    """ลิงก์ Google Maps ของสถานที่ (หน้าจอทำเป็น QR ให้สแกนแล้วกดนำทางในมือถือ)
    มีช่อง "พิกัด" ("ละติจูด, ลองจิจูด") = ปักหมุดตรงจุด / ไม่มี = ค้นจาก ชื่อเต็ม + อำเภอ + จังหวัด
    (ไม่ใส่ "จังหวัด" = สระบุรี — ที่เที่ยวนอกจังหวัด เช่น อยุธยา ต้องใส่ ไม่งั้นแผนที่ค้นผิดที่)"""
    coords = str(entry.get("พิกัด") or "").replace(" ", "")
    if coords:
        return MAPS_URL + quote_plus(coords)
    name = entry.get("ชื่อเต็ม") or entry["ชื่อ"]
    district = entry.get("อำเภอ", "")
    province = entry.get("จังหวัด") or "สระบุรี"
    return MAPS_URL + quote_plus(" ".join(x for x in (name, f"อำเภอ{district}" if district else "", province) if x))


def menu_tree(saraburi_data: dict, places_dir: Path = PLACES_DIR) -> dict:
    """โครงเมนู ที่เที่ยว/ของฝาก/ที่พัก/ร้านอาหาร/คาเฟ่/ตลาด → หมวด → รายการ ให้หน้าจอโหลดครั้งเดียว"""
    tree = {}
    for key, (section, label) in _SECTIONS.items():
        cats = []
        for cat, items in (saraburi_data.get(section) or {}).items():
            th, en, icon = _CATEGORIES.get(cat, (cat.replace("_", " "), cat.replace("_", " "), "📌"))
            cats.append({
                "key": cat, "label": {"th": th, "en": en}, "icon": icon,
                "items": [{
                    "name": {"th": e["ชื่อ"], "en": _name(e, "en")},
                    "district": e.get("อำเภอ", ""),
                    "highlight": e.get("จุดเด่น", ""),
                    "photo": _photo_src(e, places_dir),
                    # ที่เที่ยว/ที่พัก: QR นำทาง + ระยะทาง (หุ่นพูดตอนเปิดรายละเอียด) — ของฝากไม่ใช่สถานที่ ไม่มี
                    **({"map": map_link(e), "distance": e.get("ระยะทางจากวิทยาลัย", "")} if key in _LOCATED else {}),
                    **{k: e[f] for k, f in _CONTACT.items() if e.get(f)},
                } for e in items if e.get("ชื่อ")],
            })
        tree[key] = {"label": label, "categories": cats}
    return tree
