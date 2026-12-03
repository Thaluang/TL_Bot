"""
บุคลากรวิทยาลัย 122 คน (ทำเนียบใน college_data.json) + รูปจาก PDF ทำเนียบหน้าเว็บวิทยาลัย
- เมนู "บุคลากรวิทยาลัย" บนจอ: เลือกกลุ่ม (ผู้บริหาร / แผนกวิชา / เจ้าหน้าที่) → รายชื่อพร้อมรูป → แตะคน ถาม AI
- ถาม/ตอบถึงใคร (ชื่อ+นามสกุล) ขึ้นรูปคนนั้นทางซ้ายแบบเดียวกับ directors.py
รูปอยู่ static/staff/sNNN.jpg — ชื่อ→ไฟล์ใน static/staff/photos.json (คนที่ไม่มีรูปในทำเนียบไม่มีในไฟล์นี้)
"""
import json
import re
from pathlib import Path

STATIC = Path(__file__).resolve().parent / "static"
SECTION = "บุคลากรวิทยาลัย (ทำเนียบ 122 คน)"
EXEC_GROUPS = ("ผู้อำนวยการ", "รองผู้อำนวยการ")
EXEC = "ผู้บริหารวิทยาลัย"
SUPPORT = "เจ้าหน้าที่และงานสนับสนุน"
PREFIXES = ("ว่าที่ ร.ต.", "ว่าที่ร้อยตรี", "นางสาว", "น.ส.", "นาย", "นาง", "Miss ", "ดร.")
MAX_PHOTOS = 6


def _strip_prefix(name: str) -> str:
    for p in PREFIXES:
        if name.startswith(p):
            return name[len(p):].strip()
    return name


def _dept(duties: list[str]) -> str | None:
    for h in duties:
        m = re.search(r"แผนกวิชา\s*(.+)$", h)
        if m:
            return m.group(1).replace("แผนกวิชา", "").strip()
    return None


def load(college_data: dict) -> list[dict]:
    """รายชื่อทุกคน เรียงตามทำเนียบ พร้อมกลุ่ม หน้าที่หลัก และรูป (ถ้ามี)"""
    sec = (college_data or {}).get(SECTION) or {}
    photos = json.loads((STATIC / "staff" / "photos.json").read_text(encoding="utf-8"))
    people = []
    for grp, rows in (sec.get("รายชื่อ") or {}).items():
        for r in rows:
            duties = r.get("หน้าที่") or []
            group = EXEC if grp in EXEC_GROUPS else (_dept(duties) or SUPPORT)
            name = r["ชื่อ"]
            short = _strip_prefix(name)
            people.append({
                "name": name, "group": group, "rank": r.get("วิทยฐานะ/ตำแหน่ง", ""),
                "role": duties[0] if duties else r.get("วิทยฐานะ/ตำแหน่ง", ""),
                "photo": f"/static/staff/{photos[name]}" if name in photos else "",
                "keys": [short, short.replace(" ", "")],
            })
    return people


def groups(people: list[dict]) -> list[dict]:
    """ผู้บริหารก่อน แล้วแผนกวิชาเรียงตามตัวอักษร (ไม่นับสระหน้า) แล้วเจ้าหน้าที่"""
    names = []
    for p in people:
        if p["group"] not in names:
            names.append(p["group"])
    depts = sorted((g for g in names if g not in (EXEC, SUPPORT)), key=lambda g: g.lstrip("เแโใไ"))
    order = [EXEC] + depts + [SUPPORT]
    return [{"name": g, "is_dept": g not in (EXEC, SUPPORT),
             "items": [_item(p) for p in people if p["group"] == g]} for g in order if g in names]


def _item(p: dict) -> dict:
    where = p["group"] if p["group"] in (EXEC, SUPPORT) else f"แผนกวิชา{p['group']}"
    return {
        "name": {"th": p["name"], "en": p["name"]},
        "role": {"th": p["role"], "en": p["role"]},
        "photo": p["photo"] or "/static/staff/none.svg",
        "q": {"th": f"{p['name']} ({where}) มีหน้าที่อะไรบ้าง",
              "en": f"What are the duties of {p['name']} ({where})?"},
    }


def photos_for(people: list[dict], question: str, answer: str) -> list[dict]:
    """รูปบุคลากรที่ชื่อ+นามสกุลอยู่ในคำถาม (ก่อน) หรือคำตอบ — เฉพาะคนที่มีรูป เรียงตามที่เจอ"""
    for text in (question, answer):
        hits = []
        for p in people:
            if not p["photo"]:
                continue
            pos = [i for i in (text.find(k) for k in p["keys"]) if i >= 0]
            if pos:
                hits.append((min(pos), p))
        if hits:
            hits.sort(key=lambda h: h[0])
            return [{"src": p["photo"], "name": p["name"], "caption": p["role"], "person": True}
                    for _, p in hits][:MAX_PHOTOS]
    return []
