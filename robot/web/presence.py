"""
กล้องจับคนเดินมาหาหุ่น → ทักทายเอง (โบกแขน + หน้ายิ้ม + พูด ผ่าน request_greet → /events "greet")

- จับ "หน้าคนหันมาทางหุ่น" ด้วยโมเดล YuNet (robot/models/face_detection_yunet_2023mar.onnx) ใน OpenCV
  คนเดินผ่านด้านข้าง/หันหลังไม่ถูกทัก · หน้าต้องใหญ่พอ (= ยืนใกล้พอ ~1.5–2 ม.) ตาม CAMERA_FACE_MIN_FRAC
- ทักครั้งเดียวต่อ "การมา" — ทักใหม่เมื่อหน้ากล้องว่างเกิน CAMERA_EMPTY_SECONDS (คนต่อแถวไม่โดนทักทุกคน)
- ภาพประมวลในหน่วยความจำเท่านั้น ไม่บันทึกรูป/วิดีโอ
- ไม่มีกล้อง/ไม่มี OpenCV → พิมพ์เตือนแล้วลองใหม่เรื่อย ๆ หุ่นส่วนอื่นทำงานปกติ
"""
import threading
import time
from pathlib import Path

MODEL = Path(__file__).resolve().parent.parent / "models" / "face_detection_yunet_2023mar.onnx"


class PresenceTracker:
    """ตัดสินว่าควรทักไหม จากผลจับหน้าทีละเฟรม (แยกจากกล้อง — เทสต์ได้โดยไม่ต้องมีกล้อง)

    update(now, faces) — faces = รายการความกว้างหน้า เป็นสัดส่วนของความกว้างภาพ (0–1)
    คืน True เมื่อควรทักตอนนี้"""

    def __init__(self, min_frac: float, empty_seconds: float, confirm_frames: int = 2):
        self.min_frac = min_frac
        self.empty_seconds = empty_seconds
        self.confirm_frames = confirm_frames   # ต้องเห็นติดกันกี่เฟรม (กันภาพหลอกเฟรมเดียว)
        self.streak = 0
        self.last_seen = None                  # เวลาที่เห็นคนใกล้ล่าสุด
        self.present = False                   # ทักไปแล้ว และคนยังไม่ไป

    def update(self, now: float, faces) -> bool:
        near = any(f >= self.min_frac for f in faces)
        if not near:
            self.streak = 0
            if self.present and self.last_seen is not None and now - self.last_seen > self.empty_seconds:
                self.present = False           # หน้ากล้องว่างนานพอ → คนถัดไปได้รับการทักใหม่
            return False
        self.streak += 1
        self.last_seen = now
        if self.present or self.streak < self.confirm_frames:
            return False
        self.present = True
        return True


class CameraWatcher:
    """อ่านกล้องในเธรดพื้นหลัง (~5 ภาพ/วินาที ที่ 320x240 พอสำหรับจับหน้า ไม่กิน CPU มาก)"""

    def __init__(self, on_greet, index: int = 0, min_frac: float = 0.07, empty_seconds: float = 15,
                 fps: float = 5, log=print):
        self.on_greet = on_greet
        self.index = index
        self.tracker = PresenceTracker(min_frac, empty_seconds)
        self.period = 1.0 / fps
        self.log = log
        self.faces_seen = 0                    # ไว้ดูใน log ว่ากล้องเห็นอะไรบ้าง
        self.hold_until = 0.0                  # ปล่อยกล้องให้หน้าเว็บใช้ (เช่น Photobooth) จนถึงเวลานี้
        self.cam_open = False                  # หุ่นเปิดกล้องค้างอยู่ไหม — หน้าเว็บต้องรอจน False ก่อนขอกล้อง

    def hold(self, seconds: float):
        """ปล่อยกล้อง seconds วินาที (0 = กลับมาจับหน้าคนทันที) — จอส่งซ้ำเรื่อย ๆ ระหว่างเปิดเว็บที่ใช้กล้อง"""
        self.hold_until = time.time() + max(0.0, seconds)

    def wait_released(self, timeout: float = 3.0) -> bool:
        """รอจนหุ่นปิดกล้องจริง (สูงสุด timeout วิ) — เปิดเว็บก่อนกล้องว่าง เว็บจะขอกล้องไม่ได้ (ไม่ขึ้นภาพ)"""
        end = time.time() + timeout
        while self.cam_open and time.time() < end:
            time.sleep(0.05)
        return not self.cam_open

    def held(self) -> bool:
        return time.time() < self.hold_until

    def start(self):
        threading.Thread(target=self._run, daemon=True, name="camera-greet").start()

    def _run(self):
        while True:
            if self.held():                    # หน้าเว็บใช้กล้องอยู่ → ไม่เปิดกล้องแย่ง
                time.sleep(0.5)
                continue
            try:
                self._loop()                   # คืนค่าปกติ = ถูกสั่งปล่อยกล้อง → วนรอข้างบน
            except Exception as e:             # กล้องหลุด/ยังไม่เสียบ → รอแล้วลองใหม่
                self.log(f"[กล้อง] ใช้ไม่ได้: {e} — ลองใหม่ใน 10 วิ")
                time.sleep(10)

    def _loop(self):
        import cv2                             # มีแค่บน Pi (apt python3-opencv)
        cv2.setNumThreads(1)                   # ไม่แย่ง CPU กับเบราว์เซอร์/เสียง
        cam = cv2.VideoCapture(self.index, cv2.CAP_V4L2)
        if not cam.isOpened():
            raise RuntimeError(f"เปิดกล้อง /dev/video{self.index} ไม่ได้")
        cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        cam.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cam.set(cv2.CAP_PROP_BUFFERSIZE, 1)    # เอาภาพล่าสุด ไม่ใช่ภาพค้างในคิว
        w, h = 320, 240
        det = cv2.FaceDetectorYN.create(str(MODEL), "", (w, h), score_threshold=0.8)
        self.cam_open = True
        self.log(f"[กล้อง] พร้อมจับหน้าคน (/dev/video{self.index})")
        try:
            while True:
                if self.held():
                    self.log("[กล้อง] ปล่อยกล้องให้หน้าเว็บใช้ (Photobooth)")
                    return
                t0 = time.time()
                ok, frame = cam.read()
                if not ok:
                    raise RuntimeError("อ่านภาพจากกล้องไม่ได้")
                small = cv2.resize(frame, (w, h))
                _, found = det.detect(small)
                faces = [float(f[2]) / w for f in found] if found is not None else []
                if faces:
                    self.faces_seen += 1
                if self.tracker.update(t0, faces):
                    self.log(f"[กล้อง] เจอคนเดินมา (หน้ากว้าง {max(faces):.0%} ของภาพ) → ทักทาย")
                    self.on_greet()
                time.sleep(max(0.0, self.period - (time.time() - t0)))
        finally:
            cam.release()
            self.cam_open = False
