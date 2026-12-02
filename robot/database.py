import json
import re
from functools import lru_cache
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
    # ไม่เว้นย่อหน้า — ช่องว่างย่อหน้าใน JSON ก้อนใหญ่กิน token เปล่า ๆ (AI อ่านแบบนี้ได้เหมือนกัน)
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def _without_photos(data):
    """สำเนาข้อมูลที่ตัดฟิลด์ "รูป" ออก — ชื่อไฟล์รูปมีไว้ให้หน้าจอ AI ไม่ต้องรู้"""
    if isinstance(data, dict):
        return {k: _without_photos(v) for k, v in data.items() if k != "รูป"}
    if isinstance(data, list):
        return [_without_photos(v) for v in data]
    return data


def load_sar_text() -> str:
    """ข้อมูลจากรายงาน SAR 2569 (ข้อความ markdown) — ไม่มีไฟล์ก็คืน "" ให้ระบบรันต่อได้"""
    path = Path(config.SAR_DATA_PATH)
    return path.read_text(encoding="utf-8") if path.exists() else ""


def format_all_data(college_data: dict, saraburi_data: dict, sar_text: str = None, question: str = None) -> str:
    """รวมข้อมูลทั้งหมดให้ AI — ถ้าให้ question มา จะแนบ SAR เฉพาะส่วนที่เกี่ยวกับคำถาม (ตอบเร็วขึ้นมาก)"""
    parts = ["ข้อมูลวิทยาลัย:\n" + format_for_prompt(_focus_college(college_data, question))]
    sar = load_sar_text() if sar_text is None else sar_text
    if sar and question:
        import retrieval
        sar = retrieval.select(sar, question, budget=config.SAR_BUDGET_CHARS)
    if sar:
        parts.append("ข้อมูลวิทยาลัยเพิ่มเติมจากรายงาน SAR ปีการศึกษา 2569:\n" + sar)
    if saraburi_data:
        parts.append("ข้อมูลจังหวัดสระบุรี:\n" + format_for_prompt(_without_photos(_focus(saraburi_data, question))))
    return "\n\n".join(parts)


# หมวดรายละเอียดเยอะ (ที่อยู่ โทร ราคา เช็กอิน — จากเอกสารที่พัก/ร้าน/วัด/ที่เที่ยว สระบุรี+อยุธยา ธ.ค. 2569)
# ส่งรายละเอียดเต็มให้ AI เฉพาะเมื่อคำถามเกี่ยวกับหมวดนั้น ไม่งั้นส่งแค่ชื่อ/ประเภท/อำเภอ — prompt ไม่บวมทุกคำถาม (ตอบช้า)
_TOPICS = {
    "stay": ("ที่พัก", "พัก", "โรงแรม", "รีสอร์", "โฮม", "เกสต์", "โฮสเทล", "ค้างคืน", "นอน", "hotel", "resort", "stay"),
    "food": ("กิน", "อาหาร", "ร้าน", "ก๋วยเตี๋ยว", "หิว", "อร่อย", "ขนม", "กุ้ง", "เมนู", "food", "eat", "restaurant"),
    "trip": ("เที่ยว", "วัด", "ไหว้", "ทำบุญ", "พระ", "น้ำตก", "ถ้ำ", "ธรรมชาติ", "พิพิธภัณฑ์", "ตลาด", "สวน", "วัง",
             "travel", "visit", "temple", "trip", "place", "sight"),
    "souvenir": ("ของฝาก", "otop", "โอทอป", "ของขึ้นชื่อ", "สินค้า", "ของดี", "souvenir", "gift"),
    "cafe": ("คาเฟ่", "กาแฟ", "ชา", "เครื่องดื่ม", "นั่งชิล", "cafe", "café", "coffee", "drink"),
    "market": ("ตลาด", "ช้อป", "ซื้อของ", "market", "shop"),
}
# ส่วนอื่นของข้อมูลจังหวัด → หัวข้อ (ย่อเหลือชื่อเมื่อคำถามไม่เกี่ยว — ส่วนที่ไม่อยู่ในนี้และใน _DETAILED ส่งเต็มเสมอ)
_SECTION_TOPIC = {
    "ท่องเที่ยวสระบุรี": "trip", "OTOP_สระบุรี": "souvenir", "ที่พักใกล้วิทยาลัย": "stay",
    "ร้านอาหารใกล้วิทยาลัย": "food", "คาเฟ่แนะนำ": "cafe", "ตลาดใกล้วิทยาลัย": "market",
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
            topic = _DETAILED.get((sec, cat)) or _SECTION_TOPIC.get(sec)
            if topic and topic not in want and isinstance(items, list):
                items = [e if not isinstance(e, dict) or _named_in(e, q) else _brief(e) for e in items]
            out[sec][cat] = items
    return out


# ---- ข้อมูลวิทยาลัย: ก้อนใหญ่ที่ใช้ตอบเฉพาะบางคำถาม ----
# ส่งเต็มเมื่อคำถามมีคำในรายการ หรือมีชื่อคน/ชื่อวิทยาลัยที่อยู่ในก้อนนั้น — ไม่งั้นแทนด้วยบรรทัดเดียวบอกว่ามีข้อมูลเรื่องนี้
# (เดิมส่งทุกก้อนทุกคำถาม ~67,000 ตัวอักษร ทำให้ AI อ่านนานและเปลือง)
_COLLEGE_HEAVY = {
    "คณะกรรมการประกวดสิ่งประดิษฐ์ของคนรุ่นใหม่ 2569": ("กรรมการ", "สิ่งประดิษฐ์", "ประกวด", "คนรุ่นใหม่", "คำสั่ง"),
    "ผลงานที่ส่งประกวดสิ่งประดิษฐ์ของคนรุ่นใหม่ 2569 ระดับจังหวัดสระบุรี":
        ("สิ่งประดิษฐ์", "ประกวด", "นวัตกรรม", "คนรุ่นใหม่", "concept", "ผลงาน", "invention"),
    "สมุดโทรศัพท์และบุคลากร": ("เบอร์", "โทร", "ติดต่อ", "ภายใน", "ครู", "อาจารย์", "บุคลากร", "แผนก", "หัวหน้า",
                               "เจ้าหน้าที่", "phone", "call", "contact", "teacher", "staff"),
    "บุคลากรวิทยาลัย (ทำเนียบ 122 คน)": ("ครู", "อาจารย์", "บุคลากร", "หัวหน้า", "แผนก", "เจ้าหน้าที่", "รอง", "ผอ",
                                         "ผู้อำนวยการ", "ผู้บริหาร", "ใครดูแล", "ใครรับผิดชอบ", "ใครสอน", "งานทะเบียน",
                                         "งานการเงิน", "staff", "teacher", "head of"),
    "ผู้อำนวยการวิทยาลัยในจังหวัดสระบุรี": ("ผอ", "ผู้อำนวยการ", "ผู้บริหาร", "director"),
    "ผู้อำนวยการวิทยาลัยอาชีวศึกษาภาคกลาง": ("ผอ", "ผู้อำนวยการ", "ผู้บริหาร", "director"),
}
_PERSON = re.compile(r"(?:นางสาว|นาย|นาง|ว่าที่ร้อยตรี|ว่าที่ ร\.ต\.|ดร\.)\s*([^\s\"'(),:]{2,})\s+([^\s\"'(),:]{2,})")
_COLLEGE_NAME = re.compile(r"วิทยาลัย([^\s\"'(),:]{3,})")


@lru_cache(maxsize=16)
def _keys_of(text: str) -> frozenset:
    """ชื่อต้น นามสกุล และชื่อวิทยาลัย (ไม่มีคำว่าวิทยาลัย) ที่อยู่ในก้อนข้อมูล — ใช้ดูว่าคำถามพูดถึงคนในก้อนนี้ไหม"""
    keys = set()
    for a, b in _PERSON.findall(text):
        keys.update((a, b))
    keys.update(_COLLEGE_NAME.findall(text))
    return frozenset(k for k in keys if len(k) >= 3)


def _focus_college(data: dict, question) -> dict:
    if not question or not isinstance(data, dict):
        return data
    q = question.lower()
    out = {}
    for k, v in data.items():
        words = _COLLEGE_HEAVY.get(k)
        if words is None or any(w in q for w in words):
            out[k] = v
            continue
        text = json.dumps(v, ensure_ascii=False)
        if any(key in question for key in _keys_of(text)):
            out[k] = v
        else:
            out[k] = "(มีข้อมูลเรื่องนี้ แต่ไม่เกี่ยวกับคำถามนี้จึงไม่ได้แนบมา)"
    return out
