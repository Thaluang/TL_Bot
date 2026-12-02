"""
โหมดออฟไลน์: เน็ตล่ม/AI ต่อไม่ได้ → ตอบจากคลังคำถาม-คำตอบ SAR 2569 (266 ข้อ ใน sar_2568.md) บนเครื่องเลย

จับคู่คำถามแบบเดียวกับ retrieval.py (ตัวอักษรติดกัน 3 ตัว) แต่เทียบกับ "คำถาม" ในคลังเท่านั้น
แล้วนับว่าคำถามของผู้ใช้ครอบคลุมคำถามในคลังได้กี่ส่วน — ตรงพอ (>= MIN_COVER) ถึงตอบ ไม่งั้นบอกว่าออฟไลน์
คำตอบขึ้นต้นด้วยบรรทัด [พูด] เหมือนคำตอบจาก AI — เซิร์ฟเวอร์/จอใช้ทางเดิมได้เลย
"""
import re
from functools import lru_cache
from pathlib import Path

from retrieval import _FILLER, _grams

SAR_PATH = Path(__file__).resolve().parent / "sar_2568.md"
MIN_COVER = 0.75  # คะแนนขั้นต่ำที่นับว่าเป็นคำถามเดียวกัน (ต่ำไป = ตอบผิดข้อ, สูงไป = ไม่ค่อยตอบ แล้วไปใช้หัวข้อหลักแทน)
EXACT = 0.9       # คะแนนนี้ขึ้นไป = คำถามเดียวกับข้อในคลัง ใช้ข้อนั้นก่อนหัวข้อหลัก
_QA = re.compile(r"^(\d{1,3})\.\s+(.*)$")

NOTE = {
    "th": "(ตอนนี้หุ่นต่ออินเทอร์เน็ตไม่ได้ จึงตอบจากคลังคำถามที่พบบ่อยในเครื่อง)",
    "en": "(I am offline right now, so this answer comes from my built-in FAQ.)",
}
NO_MATCH = {
    "th": "[พูด] ขออภัยครับ ตอนนี้หุ่นต่ออินเทอร์เน็ตไม่ได้ ลองแตะเมนูบนจอ หรือโทรสอบถามวิทยาลัยที่ 0-3628-1295 ได้เลยครับ\n"
          "ขออภัยครับ ตอนนี้หุ่นต่ออินเทอร์เน็ตไม่ได้ และยังไม่มีคำตอบของคำถามนี้ในคลังคำถามที่พบบ่อยในเครื่อง\n\n"
          "**ยังใช้ได้ตอนออฟไลน์:**\n* เมนูที่เที่ยว ร้านอาหาร ที่พัก ของฝาก\n* แผนผังวิทยาลัย\n"
          "* คำถามทั่วไป เช่น สาขาที่เปิดสอน การสมัครเรียน ช่องทางติดต่อ\n\nหรือโทรสอบถามวิทยาลัยได้ที่ 0-3628-1295 ครับ",
    "en": "[พูด] Sorry, I am offline right now. Please use the menus on screen, or call the college at 0-3628-1295.\n"
          "Sorry, I cannot reach the internet right now, and my built-in FAQ (in Thai) has no answer for this.\n\n"
          "**Still available offline:**\n* Places to visit, food, stays and souvenirs menus\n* Campus map\n\n"
          "You can also call the college at 0-3628-1295.",
}


@lru_cache(maxsize=2)
def _bank(path: str = str(SAR_PATH)) -> list:
    """[(คำถาม, คำตอบ, trigram ของคำถาม)] จากหัวข้อ 'คลังคำถาม-คำตอบ'"""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.startswith("### คลังคำถาม-คำตอบ"))
    except StopIteration:
        return []
    items, cur = [], None
    for l in lines[start + 1:]:
        if l.startswith("### "):
            break
        if l.startswith("#### "):
            continue
        m = _QA.match(l)
        if m:
            cur = [m[2].strip(), []]
            items.append(cur)
        elif cur and l.strip():
            cur[1].append(l.strip())
    return [(q, "\n".join(a), _grams(_FILLER.sub(" ", q))) for q, a in items if a]


# หัวข้อที่คนถามบ่อยแต่ไม่มีในคลัง SAR — สร้างคำตอบจาก college_data.json (ข้อมูลชุดเดียวกับที่ AI ใช้)
# (คำที่ต้องเจอในคำถาม, ฟังก์ชันสร้างคำตอบจากข้อมูล)
def _contact(d):
    c = d.get("ช่องทางติดต่อ") or {}
    rows = "\n".join(f"* {k}: {v}" for k, v in c.items() if not k.startswith("_"))
    return "ติดต่อวิทยาลัยได้ที่โทร " + c.get("โทรศัพท์", "0-3628-1295") + "\n\n**ช่องทางติดต่อ:**\n" + rows


def _address(d):
    a = d.get("ที่อยู่") or {}
    return "วิทยาลัยตั้งอยู่ที่ " + a.get("ที่ตั้ง", "")


def _programs(d):
    h = d.get("หลักสูตรที่เปิดสอน") or {}
    out = ["วิทยาลัยเปิดสอน 26 สาขาวิชา (ปวช. 13 / ปวส. 13) ตามรายงาน SAR ปีการศึกษา 2569"]
    for lv in ("ปวช", "ปวส"):
        names = [k for k in (h.get(lv) or {}) if not k.startswith("_")]
        if names:
            out.append(f"\n**{lv}.:**\n" + "\n".join(f"* {n}" for n in names))
    return "\n".join(out)


def _admission(d):
    a = d.get("การรับสมัคร") or {}
    return ("สมัครเรียนได้ทางระบบรับสมัครออนไลน์ (ปุ่ม 2 ที่หน้าแรก) หรือที่งานทะเบียนวิทยาลัย\n\n**คุณสมบัติ:**\n"
            f"* ปวช.: {a.get('คุณสมบัติผู้สมัครระดับ ปวช', '-')}\n* ปวส.: {a.get('คุณสมบัติผู้สมัครระดับ ปวส', '-')}\n\n"
            f"สอบถามเพิ่มเติม {a.get('สอบถามเพิ่มเติม', 'โทร 0-3628-1295')}")


def _cost(d):
    c = d.get("ค่าใช้จ่าย") or {}
    return "\n".join(f"* {k}.: {v}" for k, v in c.items() if not k.startswith("_"))


def _director(d):
    b = d.get("ผู้บริหารสถานศึกษา") or {}
    head = (b.get("ผู้อำนวยการ") or {}).get("ชื่อ", "")
    deps = "\n".join(f"* {r.get('ชื่อ')} {r.get('ตำแหน่ง')}" for r in b.get("รองผู้อำนวยการ") or [])
    return f"ผู้อำนวยการวิทยาลัยคือ {head}" + (f"\n\n**รองผู้อำนวยการ:**\n{deps}" if deps else "")


def _history(d):
    return d.get("ประวัติโดยย่อ", "")


TOPICS = [
    (("ผอ", "ผู้อำนวยการ"), _director),
    (("สมัคร",), _admission),
    (("ค่าเทอม", "ค่าใช้จ่าย", "ค่าเรียน", "เรียนฟรี", "ค่าบำรุง"), _cost),
    (("สาขา", "หลักสูตร", "เรียนอะไร"), _programs),
    (("ติดต่อ", "เบอร์", "โทร", "อีเมล", "เฟซบุ๊ก", "เฟสบุ๊ค"), _contact),
    (("ที่อยู่", "ตั้งอยู่", "อยู่ที่ไหน", "ไปยังไง", "อยู่ตรงไหน"), _address),
    (("ประวัติ",), _history),
]
COLLEGE_PATH = Path(__file__).resolve().parent / "college_data.json"


@lru_cache(maxsize=1)
def _college() -> dict:
    import json
    try:
        return json.loads(COLLEGE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _topic_answer(question: str):
    for words, make in TOPICS:
        if any(w in question for w in words):
            text = make(_college()).strip()
            if text:
                return text
    return None


def best_match(question: str):
    """คืน (คำถามในคลัง, คำตอบ, คะแนน 0–1) ของข้อที่ตรงที่สุด หรือ None ถ้าไม่ตรงพอ
    คะแนน = ค่าเฉลี่ยฮาร์มอนิกของ "คำถามผู้ใช้ครอบคลุมข้อในคลัง" กับ "ข้อในคลังครอบคลุมคำถามผู้ใช้" — ตรงกันทั้งสองทาง"""
    q = _grams(_FILLER.sub(" ", question))
    if not q:
        return None
    best = None
    for bq, ba, g in _bank():
        hit = len(q & g)
        if not hit or not g:
            continue
        a, b = hit / len(g), hit / len(q)
        score = 2 * a * b / (a + b)
        if best is None or score > best[2]:
            best = (bq, ba, score)
    return best if best and best[2] >= MIN_COVER else None


def _first_sentence(text: str, limit: int = 150) -> str:
    lines = [l.strip().lstrip("*").strip() for l in text.split("\n")]
    s = next((l for l in lines if l and not l.startswith("**")), "")   # ข้ามหัวข้อ ตัดเครื่องหมายรายการ
    return s if len(s) <= limit else s[:limit].rsplit(" ", 1)[0] + " …"


def answer(question: str, lang: str = "th") -> str:
    """คำตอบตอนออฟไลน์ (มีบรรทัด [พูด] นำ) — คลังเป็นภาษาไทย ถามภาษาอังกฤษจึงได้คำแนะนำแทน"""
    if lang != "th":
        return NO_MATCH.get(lang, NO_MATCH["th"])
    hit = best_match(question)
    # ตรงข้อในคลังเกือบเป๊ะ → ใช้ข้อนั้น / ไม่งั้นหัวข้อหลัก (สมัคร ติดต่อ สาขา ...) ก่อน แล้วค่อยข้อในคลังที่ตรงพอ
    if hit and hit[2] >= EXACT:
        ans = hit[1]
    else:
        ans = _topic_answer(question) or (hit[1] if hit else None)
    if not ans:
        return NO_MATCH["th"]
    return f"[พูด] {_first_sentence(ans)}\n{ans}\n\n{NOTE['th']}"


def is_offline_error(e: Exception) -> bool:
    """error ที่แปลว่าต่อเน็ต/ต่อ AI ไม่ได้ (ไม่ใช่โควตาหมดหรือคำขอผิด)"""
    name = type(e).__name__
    msg = str(e).lower()
    return (name in ("APIConnectionError", "APITimeoutError", "ConnectError", "ConnectTimeout", "ConnectionError",
                     "gaierror", "TimeoutError", "ReadTimeout")
            or any(s in msg for s in ("connection error", "name or service not known", "getaddrinfo failed",
                                      "temporary failure in name resolution", "network is unreachable",
                                      "failed to establish a new connection", "nodename nor servname")))
