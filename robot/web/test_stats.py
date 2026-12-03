"""
เทสต์ที่เก็บสถิติ (คำถาม + ดาว) — ใช้ไฟล์ SQLite ชั่วคราว
รันจากโฟลเดอร์ robot/:  python -m pytest web/test_stats.py -v
"""
from datetime import datetime

import pytest

from stats import Stats


@pytest.fixture
def st(tmp_path):
    return Stats(tmp_path / "stats.db")


def test_empty_summary(st):
    s = st.summary()
    assert s["questions_total"] == 0
    assert s["ratings_total"] == 0
    assert s["average"] is None
    assert s["distribution"] == {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}


def test_rating_summary(st):
    for n in (5, 5, 4, 1):
        st.add_rating(n, "สาขาอะไรบ้าง", "th")
    s = st.summary()
    assert s["ratings_total"] == 4
    assert s["average"] == 3.75
    assert s["distribution"] == {1: 1, 2: 0, 3: 0, 4: 1, 5: 2}


def test_rating_must_be_1_to_5(st):
    for bad in (0, 6, -1, "5", None, 2.5):
        with pytest.raises(ValueError):
            st.add_rating(bad, "q", "th")


def test_low_ratings_listed_newest_first(st):
    st.add_rating(1, "หอพักมีไหม", "th")
    st.add_rating(5, "ดีมาก", "th")
    st.add_rating(2, "ค่าเทอมเท่าไหร่", "th")
    low = [r["question"] for r in st.summary()["low"]]
    assert low == ["ค่าเทอมเท่าไหร่", "หอพักมีไหม"]


def test_top_questions_counted(st):
    for q in ("สาขาอะไรบ้าง", "สาขาอะไรบ้าง", "ติดต่อยังไง", " สาขาอะไรบ้าง "):
        st.log_question(q, "th")
    s = st.summary()
    assert s["questions_total"] == 4
    assert s["top"][0] == {"question": "สาขาอะไรบ้าง", "count": 3}


def test_today_counts(st):
    st.log_question("วันนี้", "th")
    st.add_rating(4, "วันนี้", "th")
    st._db().execute("INSERT INTO questions(ts, question, lang) VALUES ('2020-01-01 10:00:00', 'เก่า', 'th')")
    s = st.summary(now=datetime.now())
    assert s["questions_total"] == 2
    assert s["questions_today"] == 1
    assert s["ratings_today"] == 1


def test_long_question_trimmed(st):
    st.log_question("ก" * 5000, "th")
    assert len(st.summary()["top"][0]["question"]) <= 500



# ---- ประวัติคำถามทั้งหมด (คำถาม + คำตอบ + ที่มาของคำตอบ) ----
def test_log_question_keeps_answer_and_source(st):
    qid = st.log_question("สมัครเรียนยังไง", "th")
    st.set_answer(qid, "สมัครออนไลน์ได้ครับ", "ai")
    rows = st.question_log()
    assert rows == [{"id": qid, "ts": rows[0]["ts"], "question": "สมัครเรียนยังไง", "lang": "th",
                     "answer": "สมัครออนไลน์ได้ครับ", "source": "ai", "timing": ""}]


def test_question_without_answer_yet(st):
    st.log_question("ห้องสมุดอยู่ไหน")
    assert st.question_log()[0]["answer"] == "" and st.question_log()[0]["source"] == ""


def test_question_log_newest_first_search_and_limit(st):
    for q in ("สาขาอะไรบ้าง", "ค่าเทอมเท่าไร", "สาขาไฟฟ้ามีไหม"):
        st.log_question(q)
    assert [r["question"] for r in st.question_log()] == ["สาขาไฟฟ้ามีไหม", "ค่าเทอมเท่าไร", "สาขาอะไรบ้าง"]
    assert [r["question"] for r in st.question_log(search="สาขา")] == ["สาขาไฟฟ้ามีไหม", "สาขาอะไรบ้าง"]
    assert len(st.question_log(limit=1)) == 1
    assert st.question_count() == 3 and st.question_count(search="สาขา") == 2


def test_old_database_gets_new_columns(tmp_path):
    """ฐานข้อมูลบนหุ่นสร้างก่อนมีช่องคำตอบ — เปิดแล้วต้องเพิ่มช่องให้เอง คำถามเดิมไม่หาย"""
    import sqlite3
    p = tmp_path / "old.db"
    c = sqlite3.connect(p)
    c.execute("CREATE TABLE questions (id INTEGER PRIMARY KEY, ts TEXT NOT NULL, question TEXT NOT NULL, lang TEXT NOT NULL)")
    c.execute("INSERT INTO questions(ts, question, lang) VALUES ('2026-11-12 10:00:00', 'คำถามเก่า', 'th')")
    c.commit(); c.close()
    st = Stats(p)
    assert st.question_log()[0]["question"] == "คำถามเก่า"
    qid = st.log_question("คำถามใหม่")
    st.set_answer(qid, "ตอบแล้ว", "cache")
    assert st.question_log()[0]["answer"] == "ตอบแล้ว"


def test_question_log_sorted_by_time_not_insert_order(st):
    """คำถามเก่าที่นำเข้าทีหลัง (id ใหม่กว่า) ต้องอยู่ตามวันที่ถาม ไม่ขึ้นบนสุด"""
    st.log_question("คำถามวันนี้")
    st._conn.execute("INSERT INTO questions(ts, question, lang) VALUES ('2026-11-06 18:47:56', 'คำถามเก่า', 'th')")
    assert [r["question"] for r in st.question_log()] == ["คำถามวันนี้", "คำถามเก่า"]


def test_answer_timing_saved(st):
    qid = st.log_question("ห้องน้ำอยู่ไหน")
    st.set_answer(qid, "ชั้น 1 ครับ", "ai", "เตรียมข้อมูล 0.1 · AI เริ่มตอบ 1.2 · ตอบครบ 2.5 วิ")
    assert st.question_log()[0]["timing"] == "เตรียมข้อมูล 0.1 · AI เริ่มตอบ 1.2 · ตอบครบ 2.5 วิ"
