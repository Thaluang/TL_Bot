"""ภาษาอังกฤษ: คำสั่งให้ตอบเป็นภาษาอังกฤษต้องอยู่หลังข้อมูลภาษาไทยก้อนใหญ่ และติดกับคำถามด้วย
(เคยวางไว้แค่ต้นข้อความระบบ แล้ว AI ตอบเป็นภาษาไทยตามข้อมูล)"""
import json

import ai
from database import load_college_data, load_saraburi_data

COLLEGE, SARABURI = load_college_data(), load_saraburi_data()


def _args(lang):
    ai._claude_client = object()   # ไม่ต่อเน็ต — ดูแค่สิ่งที่จะส่ง
    return ai._claude_args("Where are you from?", COLLEGE, SARABURI, lang)[1]


def test_english_reminder_after_thai_data_and_with_question():
    a = _args("en")
    assert "English" in a["system"][-1]["text"]          # ท้ายสุดของข้อความระบบ (หลังข้อมูล)
    assert "English" in json.dumps(a["messages"], ensure_ascii=False)
    assert a["messages"][0]["content"].startswith("Where are you from?")


def test_thai_unchanged():
    a = _args("th")
    assert a["messages"] == [{"role": "user", "content": "Where are you from?"}]
    assert "English" not in a["system"][-1]["text"]


def test_gemini_system_text_ends_with_english_reminder():
    assert "English" in ai._system_text(COLLEGE, SARABURI, "en")[-400:]
