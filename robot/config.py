import os
from dotenv import load_dotenv

load_dotenv()

# --- สวิตช์หลัก: True = จำลองบนคอม, False = ฮาร์ดแวร์จริงบน Pi ---
SIMULATOR_MODE = True

# --- API Keys (เก็บใน .env ไม่ hardcode) ---
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
# รหัสเข้าหน้าครู (ลงข่าวประชาสัมพันธ์ใน /stats) — ว่าง = ปิดการแก้ข่าว
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "").strip()


def _key_list(*raw: str) -> list:
    """รวม key จากหลายตัวแปร (คั่นด้วย , ได้) ตัดช่องว่าง ตัดตัวซ้ำ ตัดค่าตัวอย่าง xxxx"""
    keys = []
    for r in raw:
        for k in (r or "").split(","):
            k = k.strip()
            if k and "xxxx" not in k and k not in keys:
                keys.append(k)
    return keys


# Gemini ใส่ได้หลาย key: GEMINI_API_KEYS = key1, key2, key3 (ควรเป็นคนละโปรเจกต์ — โควตาฟรีนับต่อโปรเจกต์)
# โควตา key ไหนหมด หุ่นสลับไปใช้ key ถัดไปให้เอง
GEMINI_API_KEYS = _key_list(os.environ.get("GEMINI_API_KEYS", ""), os.environ.get("GEMINI_API_KEY", ""))
GEMINI_API_KEY = GEMINI_API_KEYS[0] if GEMINI_API_KEYS else ""
GOOGLE_APPLICATION_CREDENTIALS = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "")

# --- ตั้งค่า AI ---
# เลือกเจ้าผู้ให้บริการ AI: "gemini" (ฟรี) หรือ "claude" (ต้องเติมเครดิต)
# สลับกลับไปใช้ Claude ได้โดยแก้บรรทัดเดียวนี้
AI_PROVIDER = "claude"   # ฟังเสียง (STT) ยังใช้ Gemini — ต้องมี GEMINI_API_KEYS ใน .env ด้วย
AI_MAX_TOKENS = 800

# โมเดลของแต่ละเจ้า
CLAUDE_MODEL = "claude-haiku-5-5"
GEMINI_MODEL = "gemini-3.5-flash"
# โมเดลหลักล่ม/คนใช้เยอะ → ลองโมเดลสำรองตามลำดับ (gemini-2.5-flash ปิดสำหรับ key ใหม่แล้ว)
GEMINI_FALLBACK_MODELS = ["gemini-3.1-flash-lite", "gemini-3.8-flash"]
AI_TIMEOUT_SECONDS = 20   # รอโมเดลหนึ่งนานสุดเท่านี้ แล้วข้ามไปโมเดลสำรอง

# --- เสียงพูดของหุ่น: Gemini TTS (เสียงผู้ชายเป็นธรรมชาติ) ---
# False = ใช้เสียงในเครื่อง (Web Speech) อย่างเดียว / สร้างเสียงไม่ทันหรือโควตาหมด หุ่นใช้เสียงในเครื่องแทนเอง
AI_VOICE = True
VOICE_ENGINE = "edge"   # "edge" = Microsoft Niwat (เร็ว 2–3 วิ ฟรี) / "gemini" = Gemini TTS (ธรรมชาติกว่า แต่ช้า 6–19 วิ กินโควตา)
EDGE_TTS_VOICE = "th-TH-NiwatNeural"   # เสียงผู้ชายไทย (ภาษาอังกฤษใช้ EDGE_TTS_VOICE_EN)
EDGE_TTS_VOICE_EN = "en-US-GuyNeural"
EDGE_TTS_RATE = "+0%"   # ความเร็วพูด: "+0%" = ปกติ, "+20%" = เร็วขึ้น, "-10%" = ช้าลง
GEMINI_TTS_MODELS = ["gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview"]   # วัด 3 ธ.ค. 69: lite ก้อนแรก 1.2 วิ หยุดน้อยสุด
GEMINI_TTS_VOICE = "Puck"   # เสียงผู้ชาย ร่าเริง (อื่น ๆ: Charon, Fenrir, Orus)
TTS_CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tts_cache")   # เสียงที่เคยสร้าง เก็บไว้ใช้ซ้ำ

# --- ตั้งค่าเสียง (เฟส 2) ---
RECORD_SECONDS = 5
SAMPLE_RATE = 16000
AUDIO_IN = "question.wav"
AUDIO_OUT = "answer.wav"

# --- ไฟล์ฐานข้อมูล ---
COLLEGE_DATA_PATH = "college_data.json"
SARABURI_DATA_PATH = "saraburi_data.json"
# ข้อมูลจากรายงาน SAR ปีการศึกษา 2569 (สรุป + คำถาม-คำตอบ 266 ข้อ) — ตัดส่วนข้อมูลภายในออกแล้ว
# ส่ง SAR ให้ AI เฉพาะส่วนที่เกี่ยวกับคำถาม ไม่เกินเท่านี้ตัวอักษร (ทั้งไฟล์ ~64,000 — ส่งหมดทุกครั้งตอบช้าเท่าตัว)
SAR_BUDGET_CHARS = 9000
# คำถามเดิมที่เคยตอบแล้ว ตอบซ้ำจากที่จำไว้ได้ทันที ไม่ต้องถาม AI ใหม่ (วินาที, 0 = ปิด)
ANSWER_CACHE_SECONDS = 6 * 60 * 60
SAR_DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sar_2568.md")

# --- ตั้งค่าเว็บ (เฟสกล่องพูดได้) ---
# "0.0.0.0" = มือถือ/คอมเครื่องอื่นที่ต่อ Wi-Fi เดียวกันเปิดได้ (เช่น ดูหน้า /stats)
# "127.0.0.1" = เปิดได้เฉพาะเครื่องที่รันหุ่นเอง (ปลอดภัยกว่า ถ้าไม่ต้องดูจากเครื่องอื่น)
WEB_HOST = "0.0.0.0"
WEB_PORT = 5000
# หน้าจอสัมผัสหลัก (/ และ /screen): "landscape" = หน้าเดิมแนวนอน 1920×1080 / "portrait" = หน้าแนวตั้ง 1080×1920
# หน้าแนวตั้งเปิดดูได้ตลอดที่ /screen-v — แก้ค่านี้แล้วรีสตาร์ตเซิร์ฟเวอร์ (หน้าใหม่มีปัญหา สลับกลับได้ทันที)
SCREEN_LAYOUT = "portrait"
# ตอน "portrait": pi/start.sh หมุนจอสัมผัส (HDMI-A-1) ตามค่านี้ตอนเปิดหุ่น — ภาพกลับหัว เปลี่ยน "90" ↔ "270"
SCREEN_ROTATE = "270"
# จอหน้าหุ่น (HDMI-A-2, 1024x600): pi/start.sh หมุนตามค่านี้ตอนเปิดหุ่น — "normal" / "180" (ติดกลับหัว) / "90" / "270"
FACE_ROTATE = "180"
SPEECH_LANG = "th-TH"      # ภาษาเสียงฟัง/พูดในเบราว์เซอร์

# --- ตั้งค่า GPIO (เฟส 2) ---
GPIO_BUTTON_PIN = 18  # BCM pin สำหรับปุ่มกายภาพ (เปลี่ยนได้)

# --- ทักทาย ---
GREET_IDLE_SECONDS = 60   # ไม่มีใครใช้นานเท่านี้ (วินาที) แล้วมีคนแตะจอ → หุ่นพูดทักก่อน 1 ครั้ง (ไม่โบกแขน — แขนโบกตอนกล้องเห็นคน)

# --- กล้องทักทาย (web/presence.py): เห็นหน้าคนหันมาทางหุ่นในระยะ → โบกแขน + หน้ายิ้ม + พูด ---
CAMERA_GREET = True          # False = ปิดกล้องทักทาย (กลับไปทักตอนแตะจอแบบพูดอย่างเดียว)
CAMERA_INDEX = 0             # /dev/video0 = กล้อง USB
CAMERA_FACE_MIN_FRAC = 0.07  # หน้าต้องกว้างอย่างน้อยกี่ส่วนของภาพถึงนับว่า "ใกล้" (0.07 ≈ 1.5–2 ม.; มากขึ้น = ต้องเข้ามาใกล้กว่า)
CAMERA_EMPTY_SECONDS = 15    # หน้ากล้องว่างนานเท่านี้ (วินาที) แล้วมีคนมาใหม่ → ทักใหม่

# --- โหมดรอ: เปิดวิดีโอวนตอนไม่มีคน ---
# วางไฟล์วิดีโอ (.mp4/.webm) ไว้ที่ robot/web/static/videos/ — มีหลายไฟล์จะเล่นต่อกันวนไปเรื่อยๆ
IDLE_VIDEO_SECONDS = 60   # ไม่มีใครแตะจอนานเท่านี้ (วินาที) → แทรกวิดีโอ 1 คลิป แล้วกลับหน้าข่าว (เท่ากับ GREET_IDLE_SECONDS: แตะออกจากคลิปแล้วแขนโบกทักทุกครั้ง)

# --- สถิติ (คำถาม + ดาว 1–5) และประกาศตามเวลา ---
# สถิติ (stats.db) เก็บในโฟลเดอร์ข้อมูลถาวร — ดู datadir.py
QR_CODES_PATH = "qr_codes.json"               # รหัส QR → คำถาม/คำตอบ แก้ไฟล์นี้แล้วมีผลเลย
ANNOUNCEMENTS_PATH = "announcements.json"     # รายการประกาศ แก้ไฟล์นี้แล้วมีผลเลย

# --- แขนโบกมือ: เซอร์โว MG996R ต่อบอร์ด PCA9685 (I2C) ---
# ประกอบจริงแล้วแขนเอียงผิดมุม → แก้ตัวเลของศาตรงนี้ที่เดียว (0–180)
ARM_I2C_ADDRESS = 0x40    # ค่าเริ่มต้นของ PCA9685
ARM_SHOULDER_CH = 0       # ช่องบน PCA9685 ที่เสียบเซอร์โวหัวไหล่
ARM_ELBOW_CH = 1          # ช่องของเซอร์โวข้อศอก
ARM_NECK_CH = 2           # ช่องของเซอร์โวคอ (ยังไม่ใช้ในรอบนี้ ตั้งให้หันตรงตอนเปิดเครื่อง)
ARM_SHOULDER_REST = 10    # แขนห้อยลง
ARM_SHOULDER_UP = 160     # แขนยกขึ้น
ARM_ELBOW_REST = 90
ARM_ELBOW_WAVE_A = 60     # โบกไปทางหนึ่ง
ARM_ELBOW_WAVE_B = 120    # โบกกลับอีกทาง
ARM_NECK_CENTER = 90
ARM_WAVE_TIMES = 3        # โบกไป-กลับกี่ครั้ง
ARM_STEP_DEG = 5          # ขยับทีละกี่องศา (น้อย = นุ่มนวล ไม่กระชากไฟ)
ARM_STEP_SECONDS = 0.015  # เว้นระหว่างแต่ละก้าว (มาก = ช้าลง)
