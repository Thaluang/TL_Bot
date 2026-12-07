"""
ข้อมูล ผอ.สอจ.สระบุรี — รูปผู้อำนวยการวิทยาลัยอาชีวศึกษาในจังหวัดสระบุรี 7 ท่าน
ถาม/ตอบถึงท่านไหน หน้าจอขึ้นรูปท่านนั้นทางซ้าย (ประวัติ/ผลงานให้ AI ตอบจาก college_data.json)
รูปอยู่ static/directors/ (จากไฟล์ เอกสาร/ข้อมูล ผู้บริหาร อาชีวศึกษา จังหวัดสระบุรี.docx)
"""

# ลำดับ = ลำดับในเมนู: ผอ.สอจ. ก่อน แล้ว ผอ.วิทยาลัยเรา แล้ววิทยาลัยอื่น
DIRECTORS = [
    {"name": "นายเจนวิทย์ ตั้งเจริญวรคุณ", "first": "เจนวิทย์", "photo": "/static/directors/jenwit.jpg",
     "role": "ผอ.วิทยาลัยเทคนิคสระบุรี · ปฏิบัติหน้าที่ ผอ.สอจ.สระบุรี",
     "role_en": "Director, Saraburi Technical College · Acting Director, Saraburi Provincial Vocational Education Office"},
    {"name": "นายเฉลิมชนม์ เวทสรากุล", "first": "เฉลิมชนม์", "photo": "/static/directors/chalermchon.jpg",
     "role": "ผอ.วิทยาลัยเทคนิคท่าหลวงซิเมนต์ไทยอนุสรณ์",
     "role_en": "Director, Tha Luang Cement Thai Anusorn Technical College"},
    {"name": "นางสาวภัทรวรรณ ตันสกุล", "first": "ภัทรวรรณ", "photo": "/static/directors/phattarawan.jpg",
     "role": "ผอ.วิทยาลัยอาชีวศึกษาสระบุรี", "role_en": "Director, Saraburi Vocational College"},
    {"name": "นายชัยวัฒน์ พรแสน", "first": "ชัยวัฒน์", "photo": "/static/directors/chaiwat.jpg",
     "role": "ผอ.วิทยาลัยสารพัดช่างสระบุรี", "role_en": "Director, Saraburi Polytechnic College"},
    {"name": "นายณรงค์ องศากิจบริบูรณ์", "first": "ณรงค์", "photo": "/static/directors/narong.jpg",
     "role": "ผอ.วิทยาลัยการอาชีพสระบุรี", "role_en": "Director, Saraburi Industrial and Community Education College"},
    {"name": "ดร.ทิฐินันท์ ทุมมา", "first": "ทิฐินันท์", "photo": "/static/directors/thitinan.jpg",
     "role": "ผอ.วิทยาลัยการอาชีพหนองแค", "role_en": "Director, Nong Khae Industrial and Community Education College"},
    {"name": "นางปราณี ต่อมดวงแก้ว", "first": "ปราณี", "photo": "/static/directors/pranee.jpg",
     "role": "ผอ.วิทยาลัยเทคนิคมวกเหล็ก", "role_en": "Director, Muak Lek Technical College"},
]
MAX_PHOTOS = len(DIRECTORS)

# ผู้อำนวยการภาคกลางจังหวัดอื่น (directors_central.py) — ชื่อซ้ำกันได้ (เช่น ประสงค์ 2 ท่าน) จึงจับเฉพาะชื่อ+นามสกุล
from directors_central import CENTRAL   # noqa: E402

CENTRAL_DIRECTORS = [{
    "name": r[1], "first": r[1].split()[0], "photo": f"/static/directors/c{r[0]}.jpg",
    "role": f"{r[4]} {r[2]}" if len(r) > 4 else f"ผอ.{r[2]}",   # ช่องที่ 5 = ตำแหน่งพิเศษ (เช่น รักษาการ)
    "role_en": r[2], "college": r[2], "province": r[3], "central": True,
} for r in CENTRAL]
for _d in CENTRAL_DIRECTORS:   # ชื่อต้นตัดคำนำหน้าออก (ใช้จับ "ชื่อ นามสกุล" ในข้อความ)
    for _pre in ("ว่าที่ร้อยตรี", "นางสาว", "ดร.", "นาย", "นาง"):
        if _d["first"].startswith(_pre):
            _d["first"] = _d["first"][len(_pre):]
            break

# ผู้บริหาร ศธ. + สอศ. (directors_moe.py) — จับชื่อ+นามสกุลเท่านั้น ชื่อต้นอย่าง "ประเสริฐ" ซ้ำกับคนอื่นเยอะ
import directors_moe   # noqa: E402

MOE_DIRECTORS = [dict(d, moe=True) for d in directors_moe.people()]


def _surname(d: dict) -> str:
    return d["name"].split()[-1]


def _find(text: str, short: bool) -> list[dict]:
    """ท่านที่ชื่อปรากฏในข้อความ เรียงตามตำแหน่งที่เจอ
    คำถาม (short=True): ชื่อต้นอย่างเดียวก็นับ — คนถามมักพิมพ์สั้น ๆ
    คำตอบ (short=False): ต้องมีชื่อ+นามสกุล — ชื่อต้นสั้น ๆ อย่าง 'ณรงค์' อาจเป็นคนอื่นในรายชื่อกรรมการ"""
    hits = []
    for d in DIRECTORS + CENTRAL_DIRECTORS + MOE_DIRECTORS:
        keys = [f"{d['first']} {_surname(d)}", f"{d['first']}{_surname(d)}"] + (
            [d["first"]] if short and not d.get("central") and not d.get("moe") else [])
        pos = [i for i in (text.find(k) for k in keys) if i >= 0]
        if pos:
            hits.append((min(pos), d))
    return [d for _, d in sorted(hits, key=lambda h: h[0])]


def _photo(d: dict, lang: str) -> dict:
    return {"src": d["photo"], "name": d["name"], "caption": d["role_en"] if lang == "en" else d["role"], "person": True}


def photos_for(question: str, answer: str, lang: str = "th") -> list[dict]:
    """รูป ผอ. ที่จะขึ้นทางซ้าย: ชื่อในคำถามก่อน ถ้าไม่มีค่อยดูชื่อในคำตอบ"""
    found = _find(question, short=True) or _find(answer, short=False)
    return [_photo(d, lang) for d in found][:MAX_PHOTOS]


def _item(d: dict) -> dict:
    if d.get("moe"):
        return {"name": {"th": d["name"], "en": d["name"]}, "role": {"th": d["role"], "en": d["role_en"]},
                "photo": d["photo"],
                "q": {"th": f"{d['name']} {d['role']} คือใคร",
                      "en": f"Who is {d['name']}, {d['role_en']}?"}}
    if d.get("central"):
        return {"name": {"th": d["name"], "en": d["name"]}, "role": {"th": d["role"], "en": d["role_en"]},
                "photo": d["photo"],
                "q": {"th": f"ผู้อำนวยการ{d['college']} จังหวัด{d['province']} คือใคร",
                      "en": f"Who is the director of {d['college']} in {d['province']}?"}}
    return {
        "name": {"th": d["name"], "en": d["name"]},
        "role": {"th": d["role"], "en": d["role_en"]},
        "photo": d["photo"],
        "q": {"th": f"ขอประวัติและผลงานของ {d['name']} {d['role'].split(' · ')[0]}",
              "en": f"Tell me about {d['name']}, {d['role_en'].split(' · ')[0]}"},
    }


def menu_groups() -> list[dict]:
    """เมนูผู้บริหาร: ศธ./สอศ. 3 กลุ่ม (มี title) ก่อน แล้วจังหวัด → รายชื่อ (สระบุรี แล้วจังหวัดอื่นเรียงตามตัวอักษร)"""
    groups = [{"province": g, "title": g, "items": [_item(d) for d in MOE_DIRECTORS if d["group"] == g]}
              for g in (directors_moe.GROUP_MIN, directors_moe.GROUP_OVEC, directors_moe.GROUP_OFFICE)]
    groups.append({"province": "สระบุรี", "items": [_item(d) for d in DIRECTORS]})
    for prov in sorted({d["province"] for d in CENTRAL_DIRECTORS}, key=lambda p: p.lstrip("เแโใไ")):   # ไม่นับสระหน้า
        groups.append({"province": prov, "items": [_item(d) for d in CENTRAL_DIRECTORS if d["province"] == prov]})
    return groups


def menu_list() -> list[dict]:
    """รายชื่อในเมนู ข้อมูล ผอ.สอจ.สระบุรี — แตะท่านไหนถาม AI ประวัติท่านนั้น (คำตอบได้รูปท่านกลับมาเอง)"""
    return [{
        "name": {"th": d["name"], "en": d["name"]},
        "role": {"th": d["role"], "en": d["role_en"]},
        "photo": d["photo"],
        "q": {"th": f"ขอประวัติและผลงานของ {d['name']} {d['role'].split(' · ')[0]}",
              "en": f"Tell me about {d['name']}, {d['role_en'].split(' · ')[0]}"},
    } for d in DIRECTORS]
