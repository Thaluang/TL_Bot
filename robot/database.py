import json
from pathlib import Path

import config
from config import COLLEGE_DATA_PATH


def load_college_data() -> dict:
    with open(COLLEGE_DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_saraburi_data() -> dict:
    # อ่าน path ตอนเรียก (ไม่ผูกตอน import) — ไม่มีไฟล์ก็คืน {} ให้ระบบรันต่อได้
    path = Path(config.SARABURI_DATA_PATH)
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def format_for_prompt(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def _without_photos(data):
    """สำเนาข้อมูลที่ตัดฟิลด์ "รูป" ออก — ชื่อไฟล์รูปมีไว้ให้หน้าจอ AI ไม่ต้องรู้"""
    if isinstance(data, dict):
        return {k: _without_photos(v) for k, v in data.items() if k != "รูป"}
    if isinstance(data, list):
        return [_without_photos(v) for v in data]
    return data


def load_sar_text() -> str:
    """ข้อมูลจากรายงาน SAR 2568 (ข้อความ markdown) — ไม่มีไฟล์ก็คืน "" ให้ระบบรันต่อได้"""
    path = Path(config.SAR_DATA_PATH)
    return path.read_text(encoding="utf-8") if path.exists() else ""


def format_all_data(college_data: dict, saraburi_data: dict, sar_text: str = None, question: str = None) -> str:
    """รวมข้อมูลทั้งหมดให้ AI — ถ้าให้ question มา จะแนบ SAR เฉพาะส่วนที่เกี่ยวกับคำถาม (ตอบเร็วขึ้นมาก)"""
    parts = ["ข้อมูลวิทยาลัย:\n" + format_for_prompt(college_data)]
    sar = load_sar_text() if sar_text is None else sar_text
    if sar and question:
        import retrieval
        sar = retrieval.select(sar, question, budget=config.SAR_BUDGET_CHARS)
    if sar:
        parts.append("ข้อมูลวิทยาลัยเพิ่มเติมจากรายงาน SAR ปีการศึกษา 2568:\n" + sar)
    if saraburi_data:
        parts.append("ข้อมูลจังหวัดสระบุรี:\n" + format_for_prompt(_without_photos(_focus(saraburi_data, question))))
    return "\n\n".join(parts)


# หมวดรายละเอียดเยอะ (ที่อยู่ โทร ราคา เช็กอิน — จากเอกสารที่พัก/ร้าน/วัด/ที่เที่ยว สระบุรี+อยุธยา ธ.ค. 2569)
# ส่งรายละเอียดเต็มให้ AI เฉพาะเมื่อคำถามเกี่ยวกับหมวดนั้น ไม่งั้นส่งแค่ชื่อ/ประเภท/อำเภอ — prompt ไม่บวมทุกคำถาม (ตอบช้า)
_TOPICS = {
    "stay": ("ที่พัก", "พัก", "โรงแรม", "รีสอร์", "โฮม", "เกสต์", "โฮสเทล", "ค้างคืน", "นอน", "hotel", "resort", "stay"),
    "food": ("กิน", "อาหาร", "ร้าน", "ก๋วยเตี๋ยว", "หิว", "อร่อย", "ขนม", "กุ้ง", "เมนู", "food", "eat", "restaurant"),
    "trip": ("เที่ยว", "วัด", "ไหว้", "ทำบุญ", "พระ", "น้ำตก", "ถ้ำ", "ธรรมชาติ", "พิพิธภัณฑ์", "ตลาด", "สวน", "วัง",
             "travel", "visit", "temple", "trip"),
}
_DETAILED = {   # (ส่วน, หมวด) → หัวข้อ
    ("ที่พักใกล้วิทยาลัย", "ทั่วจังหวัดสระบุรี"): "stay",
    ("ร้านอาหารใกล้วิทยาลัย", "ร้านดังทั่วสระบุรี"): "food",
    ("ท่องเที่ยวสระบุรี", "ที่เที่ยวทั่วสระบุรี"): "trip",
    ("เที่ยวอยุธยา", "ที่เที่ยวอยุธยา"): "trip", ("เที่ยวอยุธยา", "วัดอยุธยา"): "trip",
    ("เที่ยวอยุธยา", "ที่พักอยุธยา"): "stay", ("เที่ยวอยุธยา", "ร้านอาหารอยุธยา"): "food",
}


def _brief(e: dict) -> str:
    """รายการย่อเป็นข้อความบรรทัดเดียว (JSON ทั้งก้อนเปลืองที่กว่ามาก) เช่น "วัดตะโก (อ.อุทัย จ.พระนครศรีอยุธยา)" """
    where = " ".join(x for x in (e.get("ประเภท"), e.get("อำเภอ") and "อ." + e["อำเภอ"],
                                 e.get("จังหวัด") and "จ." + e["จังหวัด"]) if x)
    return f"{e.get('ชื่อ', '')} ({where})" if where else e.get("ชื่อ", "")


def _named_in(e: dict, q: str) -> bool:
    names = [e.get("ชื่อ", "")] + list(e.get("ชื่อเรียกอื่น") or [])
    return any(n and n.lower() in q for n in names)


def _focus(data: dict, question) -> dict:
    """ย่อหมวดรายละเอียดเยอะที่ไม่เกี่ยวกับคำถามเหลือแค่ชื่อ (ไม่มี question = ส่งเต็ม)
    รายการที่ชื่ออยู่ในคำถามได้รายละเอียดเต็มเสมอ"""
    if not question or not isinstance(data, dict):
        return data
    q = question.lower()
    want = {t for t, words in _TOPICS.items() if any(w in q for w in words)}
    out = {}
    for sec, cats in data.items():
        if not isinstance(cats, dict):
            out[sec] = cats
            continue
        out[sec] = {}
        for cat, items in cats.items():
            topic = _DETAILED.get((sec, cat))
            if topic and topic not in want and isinstance(items, list):
                items = [e if _named_in(e, q) else _brief(e) for e in items]
            out[sec][cat] = items
    return out
