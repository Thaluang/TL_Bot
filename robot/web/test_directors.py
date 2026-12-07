"""รูป ผอ.สอจ.สระบุรี — ถาม/ตอบถึงใคร ขึ้นรูปท่านนั้นทางซ้าย"""
from pathlib import Path

import directors

STATIC = Path(__file__).resolve().parent / "static"


def names(photos):
    return [p["name"] for p in photos]


def test_every_director_has_photo_file():
    assert len(directors.DIRECTORS) == 7
    for d in directors.DIRECTORS:
        assert (STATIC / d["photo"].removeprefix("/static/")).is_file(), d["photo"]


def test_question_names_director():
    got = directors.photos_for("ขอประวัติ ผอ.เจนวิทย์ หน่อย", "")
    assert names(got) == ["นายเจนวิทย์ ตั้งเจริญวรคุณ"]
    assert got[0]["person"] is True and "วิทยาลัยเทคนิคสระบุรี" in got[0]["caption"]


def test_answer_names_director():
    """ถามตามวิทยาลัย ไม่มีชื่อในคำถาม → ใช้ชื่อในคำตอบ"""
    got = directors.photos_for("ผอ.วิทยาลัยเทคนิคมวกเหล็กชื่ออะไร", "ผู้อำนวยการคือ นางปราณี ต่อมดวงแก้ว ครับ")
    assert names(got) == ["นางปราณี ต่อมดวงแก้ว"]


def test_question_wins_over_answer():
    got = directors.photos_for("ประวัติ นายณรงค์ องศากิจบริบูรณ์",
                               "ท่านเคยทำงานร่วมกับ นายเจนวิทย์ ตั้งเจริญวรคุณ")
    assert names(got) == ["นายณรงค์ องศากิจบริบูรณ์"]


def test_many_directors_in_order():
    ans = "นายเฉลิมชนม์ เวทสรากุล ... นางสาวภัทรวรรณ ตันสกุล ... ดร.ทิฐินันท์ ทุมมา"
    assert names(directors.photos_for("ผอ.ในสระบุรีมีใครบ้าง", ans)) == [
        "นายเฉลิมชนม์ เวทสรากุล", "นางสาวภัทรวรรณ ตันสกุล", "ดร.ทิฐินันท์ ทุมมา"]


def test_unrelated_text_no_photos():
    assert directors.photos_for("สมัครเรียนยังไง", "สมัครออนไลน์ได้เลยครับ") == []


def test_short_name_in_question():
    """ถามแค่ชื่อเล่นแบบชื่อต้น ไม่มีคำนำหน้า/นามสกุล ก็เจอ"""
    assert names(directors.photos_for("ทิฐินันท์ เป็นใคร", "")) == ["ดร.ทิฐินันท์ ทุมมา"]


def test_menu_list_has_questions():
    items = directors.menu_list()
    assert len(items) == 7 and items[0]["name"]["th"] == "นายเจนวิทย์ ตั้งเจริญวรคุณ"   # ผอ.สอจ. ขึ้นก่อน
    assert items[1]["name"]["th"] == "นายเฉลิมชนม์ เวทสรากุล"                          # ผอ.วิทยาลัยเราตามมา
    for it in items:
        assert it["photo"].startswith("/static/directors/") and it["q"]["th"] and it["q"]["en"]
        assert it["name"]["th"] in it["q"]["th"]


def test_central_directors_grouped_by_province():
    groups = [g for g in directors.menu_groups() if not g.get("title")]   # กลุ่ม ศธ./สอศ. (มี title) อยู่หน้าสุด
    assert groups[0]["province"] == "สระบุรี" and len(groups[0]["items"]) == 7
    assert len(groups) == 14 and sum(len(g["items"]) for g in groups) == 78
    static = Path(directors.__file__).resolve().parent / "static"
    for g in groups:
        for it in g["items"]:
            assert (static / it["photo"].removeprefix("/static/")).is_file(), it["photo"]


def test_central_director_needs_full_name():
    # ชื่อต้นซ้ำกันได้ (ประสงค์ 2 ท่าน) → จังหวัดอื่นจับเฉพาะชื่อ+นามสกุล
    assert directors.photos_for("ประสงค์ เป็นใคร", "") == []
    got = directors.photos_for("ผอ.วิทยาลัยเทคนิคลพบุรีคือใคร", "ผู้อำนวยการคือ นายประสงค์ อุบลวัตร ครับ")
    assert names(got) == ["นายประสงค์ อุบลวัตร"] and got[0]["caption"] == "ผอ.วิทยาลัยเทคนิคลพบุรี"


def test_moe_leaders_photo_and_menu():
    got = directors.photos_for("เลขาธิการ กอศ. คือใคร", "เลขาธิการ กอศ. คือ นายวิทวัต ปัญจมะวัต ครับ")
    assert [p["name"] for p in got] == ["นายวิทวัต ปัญจมะวัต"] and got[0]["src"] == "/static/directors/moe03.jpg"
    assert directors.photos_for("ประเสริฐ เป็นใคร", "") == []          # ชื่อต้นอย่างเดียวไม่นับ (ซ้ำคนอื่น)
    groups = directors.menu_groups()
    assert [g.get("title") for g in groups[:3]] == ["รัฐมนตรีกระทรวงศึกษาธิการ", "ผู้บริหาร สอศ.", "ผอ.สำนัก ศูนย์ และกลุ่ม สอศ."]
    assert sum(len(g["items"]) for g in groups[:3]) == 31 and groups[3]["province"] == "สระบุรี"


def test_moe_photo_files_exist():
    from pathlib import Path
    static = Path(directors.__file__).resolve().parent
    for d in directors.MOE_DIRECTORS:
        assert (static / d["photo"].lstrip("/")).is_file(), d["photo"]


def test_moe_section_in_ai_data():
    import sys
    sys.path.insert(0, str(Path_root()))
    from database import format_all_data, load_college_data
    import directors_moe
    cd = load_college_data()
    cd[directors_moe.SECTION] = directors_moe.data_section()
    text = format_all_data(cd, {}, sar_text="", question="เลขาธิการ สอศ. คือใคร")
    assert "นายวิทวัต ปัญจมะวัต" in text and "นายราตรีสวัสดิ์ ธนานันต์" in text


def Path_root():
    from pathlib import Path
    return Path(__file__).resolve().parent.parent
