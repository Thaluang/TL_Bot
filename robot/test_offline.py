"""โหมดออฟไลน์: เน็ตล่มแล้วตอบจากคลังคำถาม-คำตอบในเครื่อง"""
import offline


def test_bank_loaded_from_sar():
    assert len(offline._bank()) == 266


def test_exact_bank_question_answers_from_bank():
    a = offline.answer("วิทยาลัยชื่อเต็มว่าอะไร")
    assert a.startswith("[พูด] วิทยาลัยเทคนิคท่าหลวงซิเมนต์ไทยอนุสรณ์")
    assert offline.NOTE["th"] in a


def test_common_topics_answered_from_college_data():
    assert "0-3628-1295" in offline.answer("เบอร์โทรวิทยาลัย")
    assert "เฉลิมชนม์" in offline.answer("ผอ.ชื่ออะไร")
    assert "ม.3" in offline.answer("สมัครเรียนยังไง")
    assert "26 สาขา" in offline.answer("เปิดสอนสาขาอะไรบ้าง")   # ไม่ใช่ข้อ "ปีแรกเปิดสอนสาขาอะไร"


def test_spoken_line_has_no_list_marks():
    say = offline.answer("ค่าเทอมเท่าไหร่").split("\n")[0]
    assert say.startswith("[พูด] ") and "*" not in say


def test_unknown_question_says_offline():
    assert offline.answer("ราคาทองวันนี้") == offline.NO_MATCH["th"]
    assert offline.answer("What programs do you offer?", "en") == offline.NO_MATCH["en"]


def test_offline_error_detection():
    class APIConnectionError(Exception):
        pass
    assert offline.is_offline_error(APIConnectionError("Connection error."))
    assert offline.is_offline_error(OSError("[Errno 11001] getaddrinfo failed"))
    assert not offline.is_offline_error(RuntimeError("429 RESOURCE_EXHAUSTED quota"))
