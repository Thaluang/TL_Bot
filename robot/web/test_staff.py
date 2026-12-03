"""บุคลากรวิทยาลัย 122 คน — กลุ่มเมนู รูป และรูปตามชื่อในคำถาม/คำตอบ"""
import json
from pathlib import Path

import staff

ROBOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROBOT / "college_data.json").read_text(encoding="utf-8"))
PEOPLE = staff.load(DATA)


def test_everyone_loaded_and_grouped():
    assert len(PEOPLE) == 122
    gs = staff.groups(PEOPLE)
    assert gs[0]["name"] == staff.EXEC and len(gs[0]["items"]) == 5
    assert gs[-1]["name"] == staff.SUPPORT and len(gs[-1]["items"]) == 34
    assert sum(len(g["items"]) for g in gs) == 122
    # จำนวนครูแต่ละแผนกตรงกับสรุปในทำเนียบ
    want = DATA[staff.SECTION]["สรุปจำนวน"]["ตามแผนกวิชา"]
    assert {g["name"]: len(g["items"]) for g in gs if g["is_dept"]} == want


def test_photo_files_exist_and_only_one_missing():
    no_photo = [p["name"] for p in PEOPLE if not p["photo"]]
    assert no_photo == ["Miss WU GUIXIAN"]
    for p in PEOPLE:
        if p["photo"]:
            assert (staff.STATIC / p["photo"].removeprefix("/static/")).is_file(), p["photo"]
    assert (staff.STATIC / "staff" / "none.svg").is_file()


def test_photo_from_question_then_answer():
    got = staff.photos_for(PEOPLE, "ครูวิศรุต ไวโสภา สอนแผนกไหน", "")
    assert [p["name"] for p in got] == ["นายวิศรุต ไวโสภา"] and got[0]["person"]
    got = staff.photos_for(PEOPLE, "หัวหน้าแผนกบัญชีคือใคร", "หัวหน้าแผนกคือ นางสาวกชรัตน์ แหวนทับทิม ครับ")
    assert [p["name"] for p in got] == ["นางสาวกชรัตน์ แหวนทับทิม"]
    assert staff.photos_for(PEOPLE, "ห้องสมุดเปิดกี่โมง", "เปิด 8 โมงครับ") == []
