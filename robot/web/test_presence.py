"""กล้องทักทาย — ตัวตัดสินใจว่าควรทักไหม (ไม่ต้องมีกล้อง/OpenCV)"""
from pathlib import Path

from presence import MODEL, PresenceTracker

NEAR, FAR = [0.12], [0.03]   # ความกว้างหน้าเป็นสัดส่วนของภาพ


def tracker():
    return PresenceTracker(min_frac=0.07, empty_seconds=15, confirm_frames=2)


def test_greets_once_when_someone_walks_up():
    t = tracker()
    assert t.update(0.0, NEAR) is False        # เฟรมเดียวยังไม่ทัก (กันภาพหลอก)
    assert t.update(0.2, NEAR) is True         # เห็นติดกัน 2 เฟรม → ทัก
    assert not any(t.update(0.2 + i * 0.2, NEAR) for i in range(1, 50))   # ยืนคุยต่อ ไม่ทักซ้ำ


def test_far_or_no_face_never_greets():
    t = tracker()
    assert not any(t.update(i * 0.2, FAR) for i in range(20))   # อยู่ไกล/เดินผ่าน
    assert not any(t.update(10 + i * 0.2, []) for i in range(20))


def test_next_person_after_empty_gets_greeted():
    t = tracker()
    t.update(0.0, NEAR); assert t.update(0.2, NEAR)
    for i in range(1, 70):                     # หน้ากล้องว่าง ~14 วิ — ยังนับเป็นคนเดิม
        t.update(0.2 + i * 0.2, [])
    t.update(14.2, NEAR); assert t.update(14.4, NEAR) is False
    for i in range(1, 90):                     # ว่างเกิน 15 วิ
        t.update(14.4 + i * 0.2, [])
    t.update(40.0, NEAR)
    assert t.update(40.2, NEAR) is True        # คนถัดไปได้รับการทัก


def test_single_flicker_does_not_greet():
    t = tracker()
    for i in range(10):                        # เห็นสลับไม่เห็น (เงา/ภาพหลอก)
        assert t.update(i * 0.2, NEAR if i % 2 else []) is False


def test_model_file_shipped():
    assert MODEL.is_file() and MODEL.stat().st_size > 100_000


def test_touch_greets_without_arm_camera_with_arm():
    js = (Path(__file__).resolve().parent / "static" / "screen.js").read_text(encoding="utf-8")
    assert "if (quiet || attractOn) greet(false);" in js
    assert "else greet(true);" in js and 'if (greeting && !PREVIEW) fetch("/greet"' in js   # ทักอยู่แล้ว → โบกตาม
    assert 'if (withArm) fetch("/greet"' in js
