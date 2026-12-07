"""
เซิร์ฟเวอร์เว็บของหุ่น "กล่องพูดได้"
รัน:  & $py web/server.py   (หรือดับเบิลคลิก web/run_web.bat)
หน้าที่: เสิร์ฟ 2 หน้า (จอใบหน้า + จอเนื้อหา), รับคำถามแล้วเรียกสมองเดิม (ask_ai),
และเก็บ/แจกสถานะกลางให้ 2 จอ sync กัน
"""
import os
import sys
from pathlib import Path

ROBOT_DIR = Path(__file__).resolve().parent.parent   # โฟลเดอร์ robot/
sys.path.insert(0, str(ROBOT_DIR))                   # ให้ import ai/database/config ได้
os.chdir(ROBOT_DIR)                                  # ให้ .env + college_data.json (path relative) ทำงาน

# คอนโซล Windows ที่ไม่ใช่ UTF-8 (cp1252) จะ crash ตอน print ภาษาไทย
# ถ้ารันตรงๆ โดยไม่ผ่าน run_web.bat — บังคับ UTF-8 ที่นี่เลยให้รันได้ทุกทาง
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")

from flask import Flask, request, jsonify, send_from_directory, Response  # noqa: E402
import config                                                   # noqa: E402
from database import load_college_data, load_saraburi_data      # noqa: E402
from ai import ask_ai, ask_ai_stream, is_quota_error, speak_wav, transcribe                # noqa: E402
from wayfinding import wants_map                               # noqa: E402
from places import photos_for, menu_tree                       # noqa: E402
import directors                                               # noqa: E402
import directors_moe                                           # noqa: E402
import staff                                                   # noqa: E402
import offline                                                 # noqa: E402
import portrait_systems                                        # noqa: E402
import json                                                    # noqa: E402
import queue                                                   # noqa: E402
from gpio_btn import GpioButton                                # noqa: E402
from stepper import StepperArms                                # noqa: E402
from stats import Stats                                        # noqa: E402
from announce import load_announcements, due_announcements    # noqa: E402
from qr import load_qr_codes, resolve as resolve_qr            # noqa: E402
from answer_cache import AnswerCache, replay_pieces, normalize  # noqa: E402
from datetime import datetime                                  # noqa: E402
from datadir import DataDir, resolve_data_dir, _writable       # noqa: E402
from news import NewsStore, NewsError                           # noqa: E402
from tts_text import thai_pauses                               # noqa: E402
from content import GuidanceStore, GalleryStore, TeacherAnswerStore   # noqa: E402
from stats import SURVEY_ITEMS, SURVEY_ROLES, SURVEY_GENDERS, SURVEY_USAGES, SURVEY_TEXT_MAX   # noqa: E402
from urllib.request import urlopen                              # noqa: E402
import secrets                                                  # noqa: E402
import time                                                     # noqa: E402
import ai                                                       # noqa: E402

STATIC_DIR = Path(__file__).resolve().parent / "static"
VIDEO_DIR = STATIC_DIR / "videos"          # วิดีโอโหมดรอ — วางไฟล์ .mp4/.webm ในนี้
VIDEO_EXTS = (".mp4", ".webm", ".ogv")
app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="/static")

college_data = load_college_data()
college_data[directors_moe.SECTION] = directors_moe.data_section()   # ผู้บริหาร ศธ./สอศ. ให้ AI ตอบได้
saraburi_data = load_saraburi_data()
staff_people = staff.load(college_data)   # บุคลากร 122 คน + รูป (เมนูบุคลากร / รูปตามชื่อในคำตอบ)
state = {"value": "idle", "lang": "th"}   # value: idle | greeting | listening | thinking | answering | error
LANGS = ("th", "en")                    # ภาษาที่จอเนื้อหาเลือก — จอใบหน้าใช้ตามนี้

button_queue: queue.Queue = queue.Queue()
_gpio = GpioButton(button_queue)
# แขน 2 ข้าง + คอ (สเต็ปเปอร์ผ่าน ESP32 ทางสาย USB) — ไม่เจอบอร์ด = โหมดจำลอง (พิมพ์บอก ไม่ขยับ)
arm = StepperArms.connect()
# ข้อมูลที่ต้องอยู่รอดหลังรีบูต (ข่าว รูป สถิติ) — บน Pi อยู่บนแฟลชไดรฟ์ (ดู datadir.py)
DATA = DataDir(*resolve_data_dir(os.environ, [Path("/media")], ROBOT_DIR / "data"))
print(f"[data] เก็บข้อมูลที่ {DATA.folder}" + ("" if DATA.persistent else " (ชั่วคราว — รีบูตแล้วหาย)"))
stats = Stats(DATA.path("stats.db"))
# คำถามที่เคยตอบแล้ว ตอบซ้ำได้ทันที (แก้ไฟล์ข้อมูลเมื่อไหร่ คำตอบเก่าใช้ไม่ได้เอง)
news = NewsStore(DATA.folder)   # ข่าวประชาสัมพันธ์ที่ครูลงผ่านหน้า /stats
guidance = GuidanceStore(DATA.folder)   # ปฏิทินแนะแนวการศึกษา (ครูลงผ่านหน้า /stats)
gallery = GalleryStore(DATA.folder)     # คลังภาพกิจกรรม (ครูลงผ่านหน้า /stats)
teacher_answers = TeacherAnswerStore(DATA.folder)   # คำตอบที่ครูแก้ให้ (จากคำถามที่ได้ 1–2 ดาว ในหน้า /stats)
# คำตอบที่จำไว้ใช้ไม่ได้เมื่อข่าว/ปฏิทินแนะแนว/คำตอบของครูเปลี่ยน หรือข้ามวัน (ข่าวเริ่ม/หมดอายุตามวันที่)
answers = AnswerCache(config.ANSWER_CACHE_SECONDS, data_files=[
    ROBOT_DIR / config.COLLEGE_DATA_PATH, ROBOT_DIR / config.SARABURI_DATA_PATH, config.SAR_DATA_PATH],
    version_fn=lambda: (news.version, guidance.version, teacher_answers.version, _now().date().isoformat()))
# หุ่นรู้ข่าวที่ขึ้นจออยู่ + กำหนดการแนะแนว + คำตอบที่ครูแก้ให้ (ต่อท้ายข้อมูลวิทยาลัยที่ส่งให้ AI)
ai.extra_context = lambda: "\n\n".join(t for t in (news.ai_text(_now().date()), guidance.ai_text(_now().date()),
                                                    teacher_answers.ai_text()) if t)
# โหลดไลบรารี AI ไว้ก่อนตั้งแต่เปิดเซิร์ฟเวอร์ (บน Pi ช้า ~5 วิ) — คนแรกหลังเปิดเครื่องไม่ต้องรอ
# (ทั้ง Claude ที่ตอบคำถาม และ Gemini ที่ฟังเสียง — เดิมอุ่นแค่ Gemini คำถามแรกหลังเปิดเครื่องจึงรอ 9–16 วิ)
import threading as _threading                                 # noqa: E402
_threading.Thread(target=ai.warm_up, daemon=True).start()
_now = datetime.now   # แยกไว้ให้เทสต์แกล้งเปลี่ยนเวลาได้


def request_greet():
    """ให้หุ่นทักทาย (โบก + หน้ายิ้ม + พูด) — จอเนื้อหาได้สัญญาณ แล้วเรียก /greet กลับมาโบกแขน
    เซนเซอร์จับคน (เช่น อัลตราโซนิก) ในอนาคตให้เรียกฟังก์ชันนี้"""
    button_queue.put("greet")


def _make_sse_stream():
    yield "data: connected\n\n"
    while True:
        try:
            evt = button_queue.get(timeout=15)
            yield f"data: {evt}\n\n"
        except queue.Empty:
            yield ": heartbeat\n\n"


@app.get("/events")
def events():
    return Response(
        _make_sse_stream(),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def missing_key_error():
    """เช็กว่า key ของเจ้า AI ที่เลือกใน config พร้อมใช้หรือยัง
    คืนข้อความวิธีแก้ (ภาษาไทย) ถ้ายังไม่พร้อม / คืน None ถ้าพร้อม"""
    if config.AI_PROVIDER == "claude":
        key, name, url = config.ANTHROPIC_API_KEY, "ANTHROPIC_API_KEY", "https://console.anthropic.com"
    else:
        key, name, url = config.GEMINI_API_KEY, "GEMINI_API_KEY", "https://aistudio.google.com/apikey"
    if not key.strip() or "xxxx" in key:   # ว่าง หรือยังเป็นค่าตัวอย่างจาก .env.example
        return (
            f"ยังไม่ได้ตั้งค่า {name} — เปิดไฟล์ robot/.env "
            f"(ถ้ายังไม่มี ให้คัดลอก .env.example เป็น .env) แล้วใส่ {name}=คีย์จริง "
            f"ขอคีย์ได้ที่ {url} จากนั้นปิดแล้วเปิดเซิร์ฟเวอร์ใหม่"
        )
    return None


@app.get("/")
@app.get("/screen")
def screen_page():
    # อ่านค่าตอนเรียก (ไม่ใช่ตอน import) — แก้ config แล้วรีสตาร์ตก็สลับหน้า
    portrait = getattr(config, "SCREEN_LAYOUT", "landscape") == "portrait"
    return send_from_directory(STATIC_DIR, "screen_v.html" if portrait else "screen.html")


@app.get("/screen-v")
def screen_portrait_page():
    return send_from_directory(STATIC_DIR, "screen_v.html")


@app.get("/screen-layout")
def screen_layout():
    """แนวของจอหลักตอนนี้ — หน้าครู (/stats) ใช้จัดกรอบจอตัวอย่างข่าว"""
    return jsonify(layout=getattr(config, "SCREEN_LAYOUT", "landscape"))


@app.post("/pv/log")
def portrait_voice_log():
    """จอแนวตั้งส่งเวลาแต่ละช่วงของการพูดคุยมาลง log (ดู /dev/shm/tlbot.log บน Pi) — ใช้หาว่าช้า/ตกหล่นตรงไหน"""
    d = request.get_json(silent=True) or {}
    if isinstance(d, dict) and d.get("ev"):
        data = str(d.get("data", ""))[:200].replace("\n", " ")
        print(f"[เสียง] {datetime.now():%H:%M:%S} +{d.get('ms', '')}ms {str(d['ev'])[:30]} {data}", flush=True)
    return "", 204


@app.get("/pv/systems")
def portrait_systems_list():
    """ระบบภายนอกของปุ่ม 2–5 บนจอแนวตั้ง + embed = เปิดซ้อนในจอนี้ได้ไหม (ไม่ได้ → จอขึ้น QR)"""
    return jsonify(portrait_systems.systems(request.host_url.rstrip("/")))


@app.get("/face")
def face_page():
    return send_from_directory(STATIC_DIR, "face.html")


@app.route("/state", methods=["GET", "POST"])
def state_endpoint():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        new = data.get("state")
        if new:
            state["value"] = new
        if data.get("lang") in LANGS:
            state["lang"] = data["lang"]
        return jsonify(ok=True, state=state["value"], lang=state["lang"])
    return jsonify(state=state["value"], lang=state["lang"])


def answer_photos(question: str, answer: str, lang: str) -> list:
    """รูปทางซ้ายของคำตอบ: ถามถึง ผอ. → รูปท่าน, ไม่งั้น → รูปสถานที่/ของฝาก"""
    return (directors.photos_for(question, answer, lang=lang)
            or staff.photos_for(staff_people, question, answer)
            or photos_for(question, answer, saraburi_data, lang=lang))


# ---- สรุปสำหรับพูด: AI เขียนบรรทัดแรกเป็น "[พูด] สรุปสั้น ๆ ทั้งคำตอบ" (ดูกฎใน ai.py) ----
# บรรทัดนี้ไม่โชว์บนจอ — หุ่นเอาไปพูดแทนการอ่านคำตอบบนจอ และพูดได้ทันทีที่บรรทัดนี้มาครบ
SAY_TAG = "[พูด]"
SAY_ALIASES = ("[Speak]", "[speak]", "[Speech]", "[Say]")
SAY_MAX_WAIT = 800   # ตัวอักษร — ยังไม่ขึ้นบรรทัดใหม่เกินนี้ ถือว่าไม่ได้เขียนสรุปมา (โชว์ทั้งหมดบนจอ)


def split_spoken(chunks, live=False):
    """แยกบรรทัด [พูด] ออกจากคำตอบที่ไหลมา → yield ("say", สรุป) ครั้งเดียว แล้ว ("t", ท่อนที่โชว์บนจอ)
    AI ไม่ได้เขียนป้ายมา → ทุกอย่างเป็น ("t", ...) เหมือนเดิม (จอใช้วิธีย่อเสียงแบบเก่า)
    live=True: ระหว่าง AI ยังเขียนบรรทัดสรุปไม่จบ ส่ง ("sp", ท่อนใหม่) ให้จอโชว์สรุปทีละคำ ไม่ต้องรอทั้งบรรทัด"""
    buf, decided, sent = "", False, 0   # sent = ส่งบรรทัดสรุปเป็นท่อนสดไปแล้วกี่ตัวอักษร

    def fresh(say_text):   # ส่วนของบรรทัดสรุปที่ยังไม่ได้ส่งเป็นท่อนสด
        nonlocal sent
        part = say_text[sent:]
        sent = max(sent, len(say_text))
        return part
    for c in chunks:
        if decided:
            if c:
                yield "t", c
            continue
        buf += c
        s = buf.lstrip()
        if not s:
            continue
        for alias in SAY_ALIASES:   # AI ตอบภาษาอังกฤษบางทีแปลป้ายไปด้วย → ถือเป็นป้ายเดียวกัน
            if s.startswith(alias):
                s = SAY_TAG + s[len(alias):]
        if not any(s.startswith(t) if len(s) >= len(t) else t.startswith(s) for t in (SAY_TAG, *SAY_ALIASES)):
            decided = True
            yield "t", buf
            continue
        if not s.startswith(SAY_TAG):   # ยังมาไม่ครบป้าย รอท่อนถัดไป
            continue
        nl = s.find("\n")
        if nl < 0:
            if len(s) > SAY_MAX_WAIT:
                decided = True
                yield "t", s[len(SAY_TAG):].lstrip()
                continue
            if live:
                part = fresh(s[len(SAY_TAG):].strip())   # ไม่ส่งช่องว่างท้าย (อาจแค่รอคำถัดไป)
                if part:
                    yield "sp", part
            continue
        decided = True
        say, rest = s[len(SAY_TAG):nl].strip(), s[nl + 1:].lstrip("\n")
        if live:
            part = fresh(say)
            if part:
                yield "sp", part
        if say:
            yield "say", say
        if rest:
            yield "t", rest
    if not decided:
        s = buf.lstrip()
        for alias in SAY_ALIASES:
            if s.startswith(alias):
                s = SAY_TAG + s[len(alias):]
        text = s[len(SAY_TAG):].strip() if s.startswith(SAY_TAG) else buf
        if s.startswith(SAY_TAG) and text:
            yield "say", text   # มีแต่สรุป ไม่มีคำตอบเต็ม → โชว์สรุปบนจอด้วย
        if text.strip():
            yield "t", text


def strip_spoken(answer: str):
    """คำตอบทั้งก้อน → (สรุปสำหรับพูด หรือ None, ข้อความที่โชว์บนจอ)"""
    say, body = None, []
    for kind, text in split_spoken([answer]):
        if kind == "say":
            say = text
        else:
            body.append(text)
    return say, "".join(body)


@app.post("/ask")
def ask():
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    lang = data.get("lang") if data.get("lang") in LANGS else "th"
    problem = missing_key_error()
    if problem:
        state["value"] = "error"
        return jsonify(error=problem), 500
    qid = None
    if request.headers.get("X-Eval") != "1":   # สคริปต์วัดผล (eval/run_eval.py) ไม่นับเข้าสถิติผู้ใช้จริง
        qid = stats.log_question(question, lang)
    state["value"] = "thinking"
    try:
        answer, source = answers.get(question, lang), "cache"
        if answer is None:
            try:
                answer, source = ask_ai(question, college_data, saraburi_data, lang=lang), "ai"   # สมองเดิม — กฎกันตอบมั่วอยู่ในนี้
                answers.put(question, lang, answer)
            except Exception as e:
                if not offline.is_offline_error(e):
                    raise
                answer, source = offline.answer(question, lang), "offline"   # เน็ตล่ม → ตอบจากคลังคำถามในเครื่อง (ไม่จำไว้)
        state["value"] = "answering"
        say, answer = strip_spoken(answer)
        stats.set_answer(qid, answer or say, source)   # ประวัติคำถาม: เก็บคำตอบที่โชว์บนจอ
        result = {"answer": answer, "photos": []}
        if say:
            result["say"] = say
        if wants_map(question):
            result["image"] = "/static/map.jpg"   # ถามทางในวิทยาลัย → แผนผัง ไม่ต้องหารูปที่เที่ยว
        else:
            result["photos"] = answer_photos(question, answer, lang)
        return jsonify(**result)
    except Exception as e:
        state["value"] = "error"
        stats.set_answer(qid, str(e), "error")
        return jsonify(error=str(e)), 500


_FRIENDLY = {
    "quota": {
        "th": "วันนี้มีคนถามเยอะจนโควตา AI หมดแล้วครับ 😅 ลองใหม่พรุ่งนี้ หรือติดต่อเจ้าหน้าที่ได้ที่ 0-3628-1295 นะครับ",
        "en": "So many questions today that the AI quota ran out 😅 Please try again tomorrow, or call our staff at 0-3628-1295.",
    },
    "busy": {
        "th": "ตอนนี้ระบบ AI ยุ่งมากครับ ⏳ รอสักครู่แล้วถามใหม่อีกครั้งนะครับ",
        "en": "The AI service is very busy right now ⏳ Please wait a moment and ask again.",
    },
}


def friendly_error(e: Exception, lang: str) -> str:
    """แปลง error ที่เจอบ่อยจาก AI ให้คนหน้าจออ่านเข้าใจ (อันอื่นโชว์ตามจริงไว้แก้ปัญหา)"""
    msg = str(e)
    if is_quota_error(e):
        return _FRIENDLY["quota"][lang]
    if "UNAVAILABLE" in msg or "503" in msg or "overloaded" in msg.lower() or "529" in msg:
        return _FRIENDLY["busy"][lang]
    return msg


@app.post("/ask/stream")
def ask_stream():
    """เหมือน /ask แต่ทยอยส่งคำตอบ — ส่งเป็น JSON บรรทัดละก้อน (NDJSON):
    {"t": "ข้อความท่อนใหม่"} ... แล้วจบด้วย {"done": true, "image": ..., "photos": [...]} หรือ {"error": "..."}"""
    data = request.get_json(silent=True) or {}
    question = (data.get("question") or "").strip()
    lang = data.get("lang") if data.get("lang") in LANGS else "th"
    problem = missing_key_error()
    if problem:
        state["value"] = "error"
        return jsonify(error=problem), 500
    qid = None
    if request.headers.get("X-Eval") != "1":   # สคริปต์วัดผล (eval/run_eval.py) ไม่นับเข้าสถิติผู้ใช้จริง
        qid = stats.log_question(question, lang)
    state["value"] = "thinking"
    image = "/static/map.jpg" if wants_map(question) else None
    fresh = request.headers.get("X-Eval") == "1"   # สคริปต์วัดผล: ถาม AI จริงทุกครั้ง ไม่ใช้/ไม่เก็บคำตอบที่จำไว้

    def generate():
        line = lambda obj: json.dumps(obj, ensure_ascii=False) + "\n"   # noqa: E731
        pieces, raw, said = [], [], []   # pieces = ที่โชว์บนจอ / raw = ทั้งหมดที่ AI ส่งมา (รวมบรรทัด [พูด]) ไว้จำตอบซ้ำ
        t0 = time.monotonic()
        ai.timing.prep = ai.timing.first = None   # ไม่ให้เวลาของคำถามก่อนหน้าติดมา
        try:
            cached = None if fresh else answers.get(question, lang)
            offline_now = not cached and _net["level"] == "down"   # จอเพิ่งเห็นว่าไม่มีเน็ต → ไม่ต้องรอ AI ล้มก่อน
            if offline_now:
                source = replay_pieces(offline.answer(question, lang))
            else:
                source = replay_pieces(cached) if cached else ask_ai_stream(question, college_data, saraburi_data, lang=lang)

            def tap(src):
                for piece in src:
                    if not raw and not cached and not offline_now:
                        note_ai_latency(time.monotonic() - t0)   # ป้ายเน็ตช้า/เน็ตดี บนจอ
                    raw.append(piece)
                    yield piece
            for kind, piece in split_spoken(tap(source), live=True):
                if kind == "sp":   # บรรทัดสรุปทีละท่อน → จอโชว์เป็นหัวคำตอบทันที
                    yield line({"sp": piece})
                    continue
                state["value"] = "answering"
                if kind == "say":
                    said.append(piece)
                    yield line({"say": piece})
                    continue
                pieces.append(piece)
                yield line({"t": piece})
            state["value"] = "answering"
            if not cached and not offline_now and not fresh:
                answers.put(question, lang, "".join(raw))   # ตอบครบแล้วค่อยจำ (ขาดกลางทางไม่จำ)
            # หารูปจากคำตอบที่ต่อครบแล้ว (ชื่อสถานที่อาจถูกตัดคร่อมสองท่อน)
            photos = [] if image else answer_photos(question, "".join(pieces), lang)
            how = "cache" if cached else "offline" if offline_now else "ai"
            took = answer_timing(how, t0)
            stats.set_answer(qid, "".join(pieces) or "".join(said), how, took)
            if qid:
                print(f"[เวลา] {took} | {question[:60]}", flush=True)
            yield line({"done": True, "image": image, "photos": photos})
        except Exception as e:
            print(f"[ask/stream] {e}")   # ข้อความเต็มไว้ดูในหน้าต่างเซิร์ฟเวอร์
            if not raw and offline.is_offline_error(e):
                # ต่อ AI ไม่ได้ก่อนได้สักคำ → ตอบจากคลังคำถามในเครื่องแทน (โหมดออฟไลน์)
                state["value"] = "answering"
                stats.set_answer(qid, strip_spoken(offline.answer(question, lang))[1], "offline")
                for kind, piece in split_spoken([offline.answer(question, lang)]):
                    yield line({"say": piece} if kind == "say" else {"t": piece})
                yield line({"done": True, "image": image, "photos": [], "offline": True})
                return
            state["value"] = "error"
            stats.set_answer(qid, ("".join(pieces) + "\n[ขาดกลางทาง] " if pieces else "") + friendly_error(e, lang), "error")
            yield line({"error": friendly_error(e, lang)})

    return Response(generate(), mimetype="application/x-ndjson",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.post("/greet")
def greet():
    """โบกมือ 1 รอบ (จอเนื้อหาเป็นคนเรียก พร้อมกับพูดคำทักทายเอง) — โบกใน thread แยก ตอบจอทันที
    waving=False: กำลังโบกอยู่แล้ว (ไม่โบกซ้อน)"""
    return jsonify(ok=True, waving=arm.wave_async())


# ---- เสียงพูด AI: GET /tts?lang=th&text=… → ไฟล์เสียง (หน้าจอใช้ <audio src> เล่นได้ทันทีที่ท่อนแรกมาถึง) ----
# edge  : MP3 ทยอยส่งระหว่างสร้าง (ท่อนแรกราว 1–2 วิ)
# gemini: WAV ทั้งไฟล์ (ต้องรอสร้างเสร็จ)
# ทุกเสียงที่สร้างแล้วเก็บไฟล์ไว้ใช้ซ้ำ เช่น คำทักทาย/ประกาศ ไม่ต้องสร้างใหม่ทุกครั้ง
TTS_MAX_CHARS = 600
TTS_CACHE_FILES = 300                  # เก็บเสียงล่าสุดไม่เกินเท่านี้ไฟล์
TTS_QUOTA_COOLDOWN = 10 * 60           # (gemini) โควตาเสียงหมด → พัก 10 นาที ระหว่างนั้นหน้าจอใช้เสียงในเครื่อง
_tts_off_until = 0.0


def _tts_cache_path(text: str, lang: str) -> Path:
    import hashlib
    if config.VOICE_ENGINE == "gemini":
        voice, ext = config.GEMINI_TTS_VOICE, "wav"
    else:
        voice = config.EDGE_TTS_VOICE_EN if lang == "en" else config.EDGE_TTS_VOICE
        voice, ext = f"{voice}{config.EDGE_TTS_RATE}", "mp3"
    h = hashlib.sha1(f"v6|{config.VOICE_ENGINE}|{voice}|{lang}|{text}".encode("utf-8")).hexdigest()
    return Path(config.TTS_CACHE_DIR) / f"{h}.{ext}"


def _prune_tts_cache() -> None:
    files = sorted(Path(config.TTS_CACHE_DIR).glob("*.*"), key=lambda f: f.stat().st_mtime)
    for f in files[:-TTS_CACHE_FILES]:
        f.unlink(missing_ok=True)


def _save_tts(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    tmp.write_bytes(data)
    tmp.replace(path)
    _prune_tts_cache()


def edge_mp3_stream(text: str, lang: str):
    """ข้อความ → MP3 ทยอยเป็นท่อน (edge-tts เป็น async — วน event loop เองทีละท่อน)"""
    import asyncio
    import edge_tts
    voice = config.EDGE_TTS_VOICE_EN if lang == "en" else config.EDGE_TTS_VOICE
    if lang == "th":
        text = thai_pauses(text)   # เว้นจังหวะตามช่องว่าง/บรรทัด ไม่อ่านรวดเดียว
    agen = edge_tts.Communicate(text, voice, rate=config.EDGE_TTS_RATE).stream()
    loop = asyncio.new_event_loop()
    try:
        while True:
            try:
                chunk = loop.run_until_complete(agen.__anext__())
            except StopAsyncIteration:
                break
            if chunk.get("type") == "audio" and chunk.get("data"):
                yield chunk["data"]
    finally:
        loop.run_until_complete(agen.aclose())
        loop.close()


@app.get("/tts")
def tts():
    global _tts_off_until
    import time
    text = (request.args.get("text") or "").strip()
    lang = request.args.get("lang") if request.args.get("lang") in LANGS else "th"
    if not config.AI_VOICE:
        return jsonify(error="ปิดเสียง AI อยู่ (AI_VOICE = False)"), 404
    if not text or len(text) > TTS_MAX_CHARS:
        return jsonify(error=f"ข้อความต้องยาว 1–{TTS_MAX_CHARS} ตัวอักษร"), 400
    path = _tts_cache_path(text, lang)
    mime = "audio/wav" if path.suffix == ".wav" else "audio/mpeg"
    if path.exists():
        path.touch()
        return send_from_directory(path.parent, path.name, mimetype=mime)

    if config.VOICE_ENGINE == "gemini":
        if time.time() < _tts_off_until or missing_key_error():
            return jsonify(error="เสียง AI ใช้ไม่ได้ชั่วคราว"), 503
        try:
            wav = speak_wav(text, lang)
        except Exception as e:
            if is_quota_error(e):
                _tts_off_until = time.time() + TTS_QUOTA_COOLDOWN
            print("TTS error:", str(e)[:200])
            return jsonify(error="สร้างเสียงไม่สำเร็จ"), 503
        _save_tts(path, wav)
        return Response(wav, mimetype=mime)

    # edge: ขอท่อนแรกก่อนตอบ — ถ้าเชื่อมต่อไม่ได้ จะได้ตอบ 503 ให้หน้าจอใช้เสียงในเครื่องแทน
    stream = edge_mp3_stream(text, lang)
    try:
        first = next(stream)
    except Exception as e:
        print("TTS error:", str(e)[:200])
        return jsonify(error="สร้างเสียงไม่สำเร็จ"), 503

    def gen():
        got = [first]
        yield first
        try:
            for piece in stream:
                got.append(piece)
                yield piece
        except Exception as e:
            print("TTS error:", str(e)[:200])
            return
        _save_tts(path, b"".join(got))

    return Response(gen(), mimetype=mime, headers={"Cache-Control": "no-store"})



# ---- ฟังเสียง: POST /stt?lang=th (body = ไฟล์เสียงที่จออัด) → {"text": "..."} ----
# Chromium บน Pi ใช้ Web Speech API ของ Google ไม่ได้ (ไม่มีคีย์) จอเลยอัดเสียงส่งมาให้ Gemini ถอดแทน
STT_MAX_BYTES = 2 * 1024 * 1024   # ~2 นาทีของ opus — ยาวกว่านี้ไม่ใช่คำถามแล้ว


@app.post("/stt")
def stt():
    lang = request.args.get("lang") if request.args.get("lang") in LANGS else "th"
    if (request.content_length or 0) > STT_MAX_BYTES:
        return jsonify(error="ไฟล์เสียงยาวเกินไป"), 413
    audio = request.get_data()
    if not audio:
        return jsonify(error="ไม่มีเสียง"), 400
    if len(audio) > STT_MAX_BYTES:
        return jsonify(error="ไฟล์เสียงยาวเกินไป"), 413
    problem = missing_key_error()
    if problem:
        return jsonify(error=problem), 500
    mime = (request.mimetype or "audio/webm").split(";")[0]
    try:
        return jsonify(text=transcribe(audio, mime, lang))
    except Exception as e:
        print("STT error:", str(e)[:200])
        return jsonify(error=friendly_error(e, lang)), 503

# ---- ข่าวประชาสัมพันธ์ (จอ 1920 อ่าน /news, ครูแก้ผ่าน /admin/* จากหน้า /stats) ----
NEWS_UPLOAD_MAX = 4 * 1024 * 1024   # รูปไม่เกิน 3 MB + ข้อความในฟอร์ม
_admin_tokens: set = set()          # token ของเบราว์เซอร์ที่ใส่รหัสถูกแล้ว (รีสตาร์ทเซิร์ฟเวอร์ = ต้องใส่ใหม่)


def _public_news(item: dict) -> dict:
    out = {k: item.get(k, "") for k in ("id", "category", "title", "subtitle", "detail", "link")}
    out["layout"] = item.get("layout") or "landscape"
    out["image_url"] = f"/news/img/{item['image']}" if item.get("image") else ""
    return out


@app.get("/news")
def news_list():
    items = [_public_news(d) for d in news.active(_now().date())]
    # วันเปลี่ยน = รายการเปลี่ยนได้ (ข่าวเริ่ม/หมดอายุตามวัน) → จอวาดใหม่ แม้ไม่มีใครแก้ข่าว
    return jsonify(version=f"{news.version}-{_now().date().isoformat()}", items=items)


@app.get("/news/img/<name>")
def news_image(name):
    p = news.image_path(name)
    if not p:
        return jsonify(error="ไม่พบรูป"), 404
    return send_from_directory(p.parent, p.name, max_age=7 * 24 * 3600)


def _is_admin() -> bool:
    return bool(config.ADMIN_PASSWORD) and request.cookies.get("tlbot_admin") in _admin_tokens


def _need_admin():
    if not config.ADMIN_PASSWORD:
        return jsonify(error="ยังไม่ได้ตั้งรหัสหน้าครู (ADMIN_PASSWORD ในไฟล์ .env)"), 403
    if not _is_admin():
        return jsonify(error="กรุณาใส่รหัสก่อน"), 401
    return None


@app.post("/admin/login")
def admin_login():
    if not config.ADMIN_PASSWORD:
        return jsonify(error="ยังไม่ได้ตั้งรหัสหน้าครู (ADMIN_PASSWORD ในไฟล์ .env)"), 403
    pw = str((request.get_json(silent=True) or {}).get("password", ""))
    if not secrets.compare_digest(pw.encode(), config.ADMIN_PASSWORD.encode()):
        time.sleep(0.5)   # กันเดารหัสรัว ๆ
        return jsonify(error="รหัสไม่ถูกต้อง"), 401
    token = secrets.token_urlsafe(24)
    _admin_tokens.add(token)
    r = jsonify(ok=True)
    r.set_cookie("tlbot_admin", token, httponly=True, samesite="Strict", max_age=30 * 24 * 3600)
    return r


@app.post("/admin/logout")
def admin_logout():
    _admin_tokens.discard(request.cookies.get("tlbot_admin"))
    r = jsonify(ok=True)
    r.delete_cookie("tlbot_admin")
    return r


@app.get("/admin/news")
def admin_news():
    bad = _need_admin()
    if bad:
        return bad
    items = [{**d, "image_url": f"/news/img/{d['image']}" if d.get("image") else ""} for d in news.all()]
    return jsonify(items=items, today=_now().date().isoformat(),
                   storage={"persistent": DATA.persistent and _writable(DATA.folder), "path": str(DATA.folder)})


def _news_upload():
    """อ่านฟอร์มข่าว: คืน (fields, รูป bytes|None) หรือ response error"""
    if (request.content_length or 0) > NEWS_UPLOAD_MAX:
        return None, (jsonify(error="รูปใหญ่เกินไป (ไม่เกิน 3 MB)"), 413)
    f = request.files.get("image")
    image = f.read() if f and f.filename else None
    if image and len(image) > 3 * 1024 * 1024:
        return None, (jsonify(error="รูปใหญ่เกินไป (ไม่เกิน 3 MB)"), 413)
    return (request.form.to_dict(), image), None


def _save_failed(e):
    print("news save error:", str(e)[:120])
    return jsonify(error="บันทึกลงแฟลชไดรฟ์ไม่ได้ — เช็กว่าแฟลชไดรฟ์ยังเสียบอยู่ แล้วลองใหม่"), 503


@app.post("/admin/news")
def admin_news_add():
    bad = _need_admin()
    if bad:
        return bad
    got, err = _news_upload()
    if err:
        return err
    try:
        return jsonify(news.add(*got)), 201
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.post("/admin/news/order")
def admin_news_order():
    bad = _need_admin()
    if bad:
        return bad
    ids = (request.get_json(silent=True) or {}).get("ids")
    if not isinstance(ids, list):
        return jsonify(error="ต้องส่ง ids เป็นรายการ"), 400
    news.reorder([str(i) for i in ids])
    return jsonify(ok=True)


@app.post("/admin/news/<news_id>")
def admin_news_edit(news_id):
    bad = _need_admin()
    if bad:
        return bad
    got, err = _news_upload()
    if err:
        return err
    fields, image = got
    try:
        return jsonify(news.update(news_id, fields, image, remove_image=fields.get("remove_image") == "1"))
    except KeyError:
        return jsonify(error="ไม่พบข่าวนี้"), 404
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.delete("/admin/news/<news_id>")
def admin_news_delete(news_id):
    bad = _need_admin()
    if bad:
        return bad
    return (jsonify(ok=True), 200) if news.delete(news_id) else (jsonify(error="ไม่พบข่าวนี้"), 404)


# ---- ปฏิทินแนะแนวการศึกษา (จอหุ่นอ่าน /guidance, ครูแก้ผ่าน /admin/guidance จากหน้า /stats) ----
@app.get("/guidance")
def guidance_list():
    return jsonify(version=guidance.version, today=_now().date().isoformat(), items=guidance.all())


@app.get("/admin/guidance")
def admin_guidance():
    bad = _need_admin()
    if bad:
        return bad
    return jsonify(items=guidance.all(), today=_now().date().isoformat())


@app.post("/admin/guidance")
def admin_guidance_add():
    bad = _need_admin()
    if bad:
        return bad
    try:
        return jsonify(guidance.add(request.get_json(silent=True) or {})), 201
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.post("/admin/guidance/<item_id>")
def admin_guidance_edit(item_id):
    bad = _need_admin()
    if bad:
        return bad
    try:
        return jsonify(guidance.update(item_id, request.get_json(silent=True) or {}))
    except KeyError:
        return jsonify(error="ไม่พบกำหนดการนี้"), 404
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.delete("/admin/guidance/<item_id>")
def admin_guidance_delete(item_id):
    bad = _need_admin()
    if bad:
        return bad
    return (jsonify(ok=True), 200) if guidance.delete(item_id) else (jsonify(error="ไม่พบกำหนดการนี้"), 404)


# ---- คลังภาพกิจกรรม (จอหุ่นอ่าน /gallery, ครูเพิ่มรูปผ่าน /admin/gallery จากหน้า /stats) ----
def _public_photo(d: dict) -> dict:
    return {"id": d["id"], "title": d.get("title", ""), "date": d.get("date", ""), "image_url": f"/gallery/img/{d['image']}"}


@app.get("/gallery")
def gallery_list():
    return jsonify(version=gallery.version, items=[_public_photo(d) for d in gallery.all()])


@app.get("/gallery/img/<name>")
def gallery_image(name):
    p = gallery.image_path(name)
    if not p:
        return jsonify(error="ไม่พบรูป"), 404
    return send_from_directory(p.parent, p.name, max_age=7 * 24 * 3600)


@app.get("/admin/gallery")
def admin_gallery():
    bad = _need_admin()
    if bad:
        return bad
    return jsonify(items=[_public_photo(d) for d in gallery.all()])


@app.post("/admin/gallery")
def admin_gallery_add():
    """เพิ่มรูปทีละรูป (หน้าครูเลือกหลายรูปได้ แล้วส่งมาทีละรูป)"""
    bad = _need_admin()
    if bad:
        return bad
    got, err = _news_upload()
    if err:
        return err
    fields, image = got
    try:
        return jsonify(_public_photo(gallery.add(fields, image))), 201
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.post("/admin/gallery/<item_id>")
def admin_gallery_edit(item_id):
    bad = _need_admin()
    if bad:
        return bad
    try:
        return jsonify(_public_photo(gallery.update(item_id, request.get_json(silent=True) or {})))
    except KeyError:
        return jsonify(error="ไม่พบรูปนี้"), 404
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.delete("/admin/gallery/<item_id>")
def admin_gallery_delete(item_id):
    bad = _need_admin()
    if bad:
        return bad
    return (jsonify(ok=True), 200) if gallery.delete(item_id) else (jsonify(error="ไม่พบรูปนี้"), 404)


# ---- แบบประเมินความพึงพอใจ (ตอบบนจอหุ่น, ดูผล/ดาวน์โหลดที่หน้า /stats) ----
@app.get("/survey")
def survey_form():
    opts = lambda d: [{"key": k, "name": v} for k, v in d.items()]   # noqa: E731
    return jsonify(items=[{"stage": s, "text": q} for s, q in SURVEY_ITEMS],
                   genders=opts(SURVEY_GENDERS), roles=opts(SURVEY_ROLES), usages=opts(SURVEY_USAGES),
                   text_max=SURVEY_TEXT_MAX)


@app.post("/survey")
def survey_submit():
    try:
        stats.add_survey(request.get_json(silent=True) or {})
    except ValueError as e:
        return jsonify(ok=False, error=str(e)), 400
    return jsonify(ok=True)


@app.get("/survey.json")
def survey_json():
    return jsonify(stats.survey_summary(now=_now()))


@app.get("/survey.csv")
def survey_csv():
    """ผลแบบประเมินทั้งหมด — เปิดใน Excel ได้ (มี BOM ให้ภาษาไทยไม่เพี้ยน)"""
    import csv
    import io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["ลำดับ", "วันเวลา", "เพศ", "สถานะ", "สิ่งที่ใช้งาน",
                *[f"ข้อ {i + 1} {q}" for i, (_, q) in enumerate(SURVEY_ITEMS)], "เฉลี่ย", "สิ่งที่ชอบมากที่สุด", "สิ่งที่ควรปรับปรุง"])
    for k, r in enumerate(stats.survey_rows(), 1):
        w.writerow([k, r["ts"], SURVEY_GENDERS.get(r["gender"], r["gender"]), SURVEY_ROLES.get(r["role"], r["role"]),
                    " / ".join(SURVEY_USAGES.get(u, u) for u in r["usage"]),
                    *r["scores"], round(sum(r["scores"]) / len(r["scores"]), 2), r["liked"], r["improve"]])
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=survey.csv"})


# ---- อากาศ (Open-Meteo ฟรี ไม่ต้องสมัคร) — จอ 1920 ถามทุก 30 นาที ----
WEATHER_URL = ("https://api.open-meteo.com/v1/forecast?latitude=14.53&longitude=100.93"
               "&current=temperature_2m,weather_code"
               "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
               "&forecast_days=1&timezone=Asia%2FBangkok")
WEATHER_TTL, WEATHER_STALE = 30 * 60, 3 * 3600   # ดึงใหม่ทุก 30 นาที / เน็ตหลุดใช้ค่าเก่าได้ไม่เกิน 3 ชม.
_weather_cache = {"at": 0, "data": None}
# รหัสอากาศ WMO → ข้อความ (ไทย, อังกฤษ)
WMO_TEXT = {0: ("ฟ้าใส", "Clear sky"), 1: ("แดดจัด มีเมฆบางส่วน", "Mainly clear"), 2: ("แดดสลับเมฆ", "Partly cloudy"),
            3: ("เมฆมาก", "Overcast"), 45: ("มีหมอก", "Fog"), 48: ("มีหมอก", "Fog"),
            51: ("ฝนปรอย ๆ", "Light drizzle"), 53: ("ฝนปรอย ๆ", "Drizzle"), 55: ("ฝนปรอย ๆ", "Drizzle"),
            61: ("ฝนตกเล็กน้อย", "Light rain"), 63: ("ฝนตก", "Rain"), 65: ("ฝนตกหนัก", "Heavy rain"),
            80: ("ฝนตกเป็นช่วง ๆ", "Rain showers"), 81: ("ฝนตกเป็นช่วง ๆ", "Rain showers"),
            82: ("ฝนตกหนักเป็นช่วง ๆ", "Heavy showers"), 95: ("พายุฝนฟ้าคะนอง", "Thunderstorm"),
            96: ("พายุฝนฟ้าคะนอง", "Thunderstorm"), 99: ("พายุฝนฟ้าคะนอง", "Thunderstorm")}


def _fetch_weather() -> dict:
    with urlopen(WEATHER_URL, timeout=5) as r:
        d = json.loads(r.read())
    cur, day = d["current"], d.get("daily", {})
    code = int(cur.get("weather_code", 0))
    th, en = WMO_TEXT.get(code, ("", ""))
    first = lambda k: (day.get(k) or [None])[0]   # noqa: E731
    rnd = lambda v: round(v) if isinstance(v, (int, float)) else None   # noqa: E731
    return {"temp": rnd(cur.get("temperature_2m")), "code": code, "text_th": th, "text_en": en,
            "high": rnd(first("temperature_2m_max")), "low": rnd(first("temperature_2m_min")),
            "rain": rnd(first("precipitation_probability_max"))}


@app.get("/weather")
def weather():
    now = time.time()
    c = _weather_cache
    if c["data"] and now - c["at"] < WEATHER_TTL:
        return jsonify(c["data"])
    try:
        c["data"], c["at"] = _fetch_weather(), now
    except Exception as e:
        print("weather error:", str(e)[:120])
        if not (c["data"] and now - c["at"] < WEATHER_STALE):
            return jsonify(error="ดึงข้อมูลอากาศไม่ได้"), 503
    return jsonify(c["data"])


# ---- สถานะเน็ต: GET /net → {"level": "good"|"slow"|"down", "ms": เวลาต่อเน็ตเป็นมิลลิวินาที}
# จอขึ้นป้าย "เน็ตดี / เน็ตช้า / ไม่มีเน็ต" — วัดจากเครื่องหุ่นออกไปหา Google (ที่ AI อยู่)
# + ดูเวลาที่ AI เริ่มตอบจริงล่าสุด (เน็ตปิงไวแต่ AI ตอบช้า ก็นับว่าช้า คนรอจะได้เข้าใจ)
NET_PROBE_URL = "https://generativelanguage.googleapis.com/"
NET_TTL = 10              # วัดซ้ำได้ทุก 10 วิ (จอถามบ่อยกว่านั้นได้ ใช้ค่าเดิม)
NET_GOOD_MS = 1200        # ต่อเน็ตได้ภายในเท่านี้ (ค่ากลาง 3 ครั้งล่าสุด — รวมจับมือ HTTPS แล้ว) = เน็ตดี
NET_TIMEOUT = 5           # เกินนี้ = ไม่มีเน็ต
NET_AI_SLOW = 6.0         # AI เริ่มตอบช้ากว่านี้ (วินาที) = เน็ตช้า
NET_AI_MEMORY = 120       # จำความช้าของ AI ไว้ 2 นาที
_mono = time.monotonic
_net = {"at": -1e9, "level": None, "ms": None, "ai_ms": None, "ai_at": -1e9, "hist": []}
_net_lock = __import__("threading").Lock()


def answer_timing(source: str, t0: float) -> str:
    """ข้อความเวลาแต่ละช่วงของคำตอบหนึ่งข้อ (เก็บในประวัติคำถาม + log) — ไว้ดูว่าตอบช้าเพราะช่วงไหน"""
    total = time.monotonic() - t0
    if source != "ai":
        return f"ตอบครบ {total:.1f} วิ"
    prep, first = getattr(ai.timing, "prep", None), getattr(ai.timing, "first", None)
    parts = []
    if prep is not None:
        parts.append(f"เตรียมข้อมูล {prep:.1f}")
    if first is not None:
        parts.append(f"AI เริ่มตอบ {first:.1f}")
    parts.append(f"ตอบครบ {total:.1f} วิ")
    return " · ".join(parts)


def note_ai_latency(seconds: float) -> None:
    """เวลาตั้งแต่ถามจนได้คำตอบท่อนแรก — ask/stream เรียกทุกครั้ง"""
    _net["ai_ms"], _net["ai_at"] = round(seconds * 1000), _mono()


def _probe_net():
    import urllib.error
    from urllib.request import Request
    t0 = _mono()
    try:
        with urlopen(Request(NET_PROBE_URL, method="HEAD"), timeout=NET_TIMEOUT):
            pass
    except urllib.error.HTTPError:
        pass                      # Google ตอบกลับมา (แม้เป็น 404) = เน็ตใช้ได้
    except Exception:
        return None
    return round((_mono() - t0) * 1000)


@app.get("/net")
def net_status():
    with _net_lock:
        now = _mono()
        if now - _net["at"] >= NET_TTL:
            _net["ms"], _net["at"] = _probe_net(), _mono()
            _net["hist"] = (_net.get("hist") or [])[-2:] + [_net["ms"]]
        ms, hist = _net["ms"], _net.get("hist") or [_net["ms"]]
        # เน็ตแกว่งเป็นพัก ๆ — ใช้ค่ากลาง 3 ครั้งล่าสุด ป้ายจะได้ไม่กระพริบสลับไปมา / ไม่มีเน็ต = ต่อไม่ได้ 2 ครั้งติด
        ok = sorted(m for m in hist if m is not None)
        typical = ok[(len(ok) - 1) // 2] if ok else None   # วัดได้ 2 ครั้ง ใช้ค่าที่ดีกว่า (ครั้งเดียวช้า ยังไม่นับ)
        ai_slow = (_net["ai_ms"] or 0) > NET_AI_SLOW * 1000 and now - _net["ai_at"] < NET_AI_MEMORY
        down = all(m is None for m in hist[-2:])
        level = "down" if down else "good" if typical <= NET_GOOD_MS and not ai_slow else "slow"
        _net["level"] = level
        return jsonify(level=level, ms=ms, ai_ms=_net["ai_ms"] if ai_slow else None)


@app.post("/rate")
def rate():
    """ให้ดาว 1–5 กับคำตอบ (จอเนื้อหาส่งมาพร้อมคำถามของคำตอบนั้น)"""
    data = request.get_json(silent=True) or {}
    lang = data.get("lang") if data.get("lang") in LANGS else "th"
    try:
        stats.add_rating(data.get("stars"), data.get("question"), lang)
    except ValueError as e:
        return jsonify(ok=False, error=str(e)), 400
    return jsonify(ok=True)


@app.get("/stats")
def stats_page():
    """หน้าสถิติ (เปิดจากคอม/มือถือ เช่น http://<ip ของ Pi>:5000/stats)"""
    return send_from_directory(STATIC_DIR, "stats.html")


EVAL_RESULTS = Path(__file__).resolve().parent.parent / "eval" / "results"


@app.get("/eval.json")
def eval_json():
    """ผลวัดคุณภาพการตอบรอบล่าสุด (eval/run_eval.py เขียน summary.json) — หน้า /stats แสดง, ไม่มีผล = {}"""
    found = sorted(EVAL_RESULTS.glob("*/summary.json"), key=lambda p: p.stat().st_mtime) if EVAL_RESULTS.is_dir() else []
    if not found:
        return jsonify({})
    try:
        return jsonify(json.loads(found[-1].read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return jsonify({})


@app.get("/stats.json")
def stats_json():
    d = stats.summary(now=_now())
    # ข้อที่ครูเพิ่มคำตอบแล้ว ไม่ต้องโชว์ในรายการดาวน้อยอีก (ยังอยู่ในไฟล์ดาวน์โหลด)
    todo = [x for x in d["low"] if not teacher_answers.has(x["question"])]
    d["low_answered"] = len(d["low"]) - len(todo)
    d["low"] = todo[:20]
    return jsonify(d)


# ---- ประวัติคำถามทั้งหมด (หน้า /stats แท็บ ประวัติคำถาม) — มีคำตอบของคนอื่น จึงต้องใส่รหัสครู ----
QUESTION_PAGE = 50
SOURCE_NAMES = {"ai": "AI ตอบ", "cache": "คำตอบที่จำไว้", "offline": "โหมดออฟไลน์", "qr": "สแกน QR", "error": "ผิดพลาด", "": "-"}


@app.get("/admin/questions")
def admin_questions():
    bad = _need_admin()
    if bad:
        return bad
    q = (request.args.get("q") or "").strip()
    page = max(1, request.args.get("page", 1, type=int))
    return jsonify(total=stats.question_count(q), page=page, per_page=QUESTION_PAGE,
                   items=stats.question_log(q, limit=QUESTION_PAGE, offset=(page - 1) * QUESTION_PAGE))


@app.get("/questions.csv")
def questions_csv():
    """ประวัติคำถามทั้งหมด (คำถาม + คำตอบ) — เปิดใน Excel ได้"""
    bad = _need_admin()
    if bad:
        return bad
    import csv
    import io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["ลำดับ", "วันเวลา", "ภาษา", "คำถาม", "คำตอบ", "ที่มาของคำตอบ", "เวลาที่ใช้"])
    for r in reversed(stats.question_log()):
        w.writerow([r["id"], r["ts"], r["lang"], r["question"], r["answer"], SOURCE_NAMES.get(r["source"], r["source"]), r["timing"]])
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=questions.csv"})


@app.get("/low_ratings.doc")
def low_ratings_doc():
    """คำถามที่ได้ 1–2 ดาวทั้งหมด เป็นไฟล์ Word (HTML ที่ Word เปิดได้ ไม่ต้องลงไลบรารีเพิ่มบน Pi)
    มีช่องคำตอบที่ครูเพิ่มแล้ว — ข้อที่ยังว่างไว้ให้ครูเขียนคำตอบ"""
    from html import escape
    rows = stats.low_questions()
    given = {normalize(d["question"]): d["answer"] for d in teacher_answers.all()}
    trs = "".join(
        f"<tr><td>{i}</td><td>{escape(r['question'])}</td><td>{'★' * r['stars']}{'☆' * (5 - r['stars'])}</td>"
        f"<td>{r['count']}</td><td>{escape(r['ts'][:16])}</td><td>{escape(given.get(normalize(r['question']), ''))}</td></tr>"
        for i, r in enumerate(rows, 1))
    now = _now()
    when = f"{now.day}/{now.month}/{now.year + 543}"
    html = ('<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word">'
            '<head><meta charset="utf-8"><title>คำถามที่ได้ 1–2 ดาว</title><style>'
            'body{font-family:"TH Sarabun New",Tahoma,sans-serif;font-size:16pt}'
            'table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:4pt;vertical-align:top}'
            'th{background:#ede9fe}</style></head><body>'
            '<h2>คำถามที่หุ่นยนต์น้องทานตะวัน-Bot ตอบแล้วได้ 1–2 ดาว</h2>'
            f'<p>วิทยาลัยเทคนิคท่าหลวงซิเมนต์ไทยอนุสรณ์ · ข้อมูล ณ {when} · ทั้งหมด {len(rows)} ข้อ<br>'
            'ข้อที่ช่อง "คำตอบที่ถูกต้อง" ยังว่าง ใส่คำตอบได้ที่หน้าสถิติ (ปุ่ม ✏️ เพิ่มคำตอบ) หุ่นจะใช้ตอบทันที</p>'
            '<table><tr><th>ลำดับ</th><th>คำถาม</th><th>ดาว</th><th>จำนวนครั้ง</th><th>ล่าสุด</th><th>คำตอบที่ถูกต้อง</th></tr>'
            + (trs or '<tr><td colspan="6">ยังไม่มีคำถามที่ได้ดาวน้อย</td></tr>') + "</table></body></html>")
    return Response("﻿" + html, mimetype="application/msword",
                    headers={"Content-Disposition": "attachment; filename=low_ratings.doc"})


# ---- คำตอบที่ครูเพิ่ม (หน้า /stats แท็บสถิติ: ปุ่ม ✏️ ข้างคำถามที่ได้ 1–2 ดาว) ----
@app.get("/admin/answers")
def admin_answers():
    bad = _need_admin()
    if bad:
        return bad
    return jsonify(items=teacher_answers.all())


@app.post("/admin/answers")
def admin_answers_add():
    bad = _need_admin()
    if bad:
        return bad
    try:
        return jsonify(teacher_answers.add(request.get_json(silent=True) or {})), 201
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.post("/admin/answers/<item_id>")
def admin_answers_edit(item_id):
    bad = _need_admin()
    if bad:
        return bad
    try:
        return jsonify(teacher_answers.update(item_id, request.get_json(silent=True) or {}))
    except KeyError:
        return jsonify(error="ไม่พบคำตอบนี้"), 404
    except NewsError as e:
        return jsonify(error=str(e)), 400
    except OSError as e:
        return _save_failed(e)


@app.delete("/admin/answers/<item_id>")
def admin_answers_delete(item_id):
    bad = _need_admin()
    if bad:
        return bad
    return (jsonify(ok=True), 200) if teacher_answers.delete(item_id) else (jsonify(error="ไม่พบคำตอบนี้"), 404)


@app.get("/attract")
def attract():
    """รายชื่อวิดีโอโหมดรอ + ว่างกี่วินาทีถึงเริ่มเล่น"""
    videos = []
    if VIDEO_DIR.is_dir():
        videos = [f"/static/videos/{f.name}" for f in sorted(VIDEO_DIR.iterdir())
                  if f.is_file() and f.suffix.lower() in VIDEO_EXTS]
    return jsonify(videos=videos, after=config.IDLE_VIDEO_SECONDS)


@app.get("/announcements/due")
def announcements_due():
    """ประกาศที่ถึงเวลาในนาทีนี้ — จอเนื้อหาถามทุก ~15 วินาที แล้วจำ id ที่พูดไปแล้ว"""
    items = load_announcements(ROBOT_DIR / config.ANNOUNCEMENTS_PATH)
    return jsonify(due=due_announcements(items, _now()))


@app.get("/qr")
def qr():
    """รหัสจากเครื่องสแกน QR → {"label", "question"} (จอส่งต่อให้ /ask/stream) หรือ {"label", "answer"} (พูดเลย)
    ไม่รู้จักรหัส → 404 — อ่านไฟล์ใหม่ทุกครั้ง แก้ qr_codes.json แล้วมีผลเลย"""
    lang = request.args.get("lang") if request.args.get("lang") in LANGS else "th"
    code = request.args.get("code", "")
    hit = resolve_qr(code, load_qr_codes(ROBOT_DIR / config.QR_CODES_PATH), lang)
    if not hit:
        print(f"[qr] ไม่รู้จักรหัส {code!r}", flush=True)   # ไว้ดูว่า QR ไหนยังไม่ได้ใส่ในไฟล์
        return jsonify(error="unknown"), 404
    if "answer" in hit:   # คำตอบตายตัวไม่ผ่าน /ask จึงนับสถิติที่นี่
        stats.set_answer(stats.log_question(f"[QR] {hit['label']}", lang), hit["answer"], "qr")
    return jsonify(**hit)


@app.get("/menu")
def menu():
    """โครงเมนูที่เที่ยว/ของฝาก — หน้าจอโหลดครั้งเดียว ไม่เรียก AI"""
    return jsonify(**menu_tree(saraburi_data), directors=directors.menu_list(), director_groups=directors.menu_groups(),
                   staff_groups=staff.groups(staff_people))


def lan_ips():
    """IP ของเครื่องนี้ในวง Wi-Fi/LAN (ไว้บอกว่าเครื่องอื่นต้องพิมพ์อะไร)"""
    import socket
    ips = set()
    try:   # วิธีนี้ไม่ส่งข้อมูลออกจริง แค่ถามระบบว่าจะออกเน็ตทางการ์ดไหน
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ips.add(s.getsockname()[0])
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except OSError:
        pass
    return sorted(ip for ip in ips if not ip.startswith("127."))


camera_watcher = None   # กล้องทักทาย (main() ตั้งให้เมื่อ config.CAMERA_GREET เปิด)
CAMERA_HOLD_MAX = 600


@app.post("/camera/hold")
def camera_hold():
    """จอขอให้หุ่นปล่อยกล้องชั่วคราว (เว็บ Photobooth ต้องใช้กล้องตัวเดียวกัน) — seconds=0 คือคืนกล้องให้หุ่น"""
    try:
        seconds = float((request.get_json(silent=True) or {}).get("seconds", 0))
    except (TypeError, ValueError):
        return jsonify(error="seconds ต้องเป็นตัวเลข"), 400
    seconds = min(max(seconds, 0.0), CAMERA_HOLD_MAX)
    released = True
    if camera_watcher is not None:
        camera_watcher.hold(seconds)
        if seconds > 0:                      # ตอบหลังกล้องว่างจริง — จอรอคำตอบนี้ก่อนเปิดเว็บที่ใช้กล้อง
            released = camera_watcher.wait_released(3.0)
    return jsonify(ok=True, camera=camera_watcher is not None, seconds=seconds, released=released)

def main():
    problem = missing_key_error()
    if problem:
        print("!" * 70)
        print("⚠  " + problem)
        print("!" * 70)
    port = config.WEB_PORT
    if getattr(config, "CAMERA_GREET", False):   # กล้องทักทาย — เริ่มตอนเปิดเซิร์ฟเวอร์จริงเท่านั้น (เทสต์ import ไม่เปิดกล้อง)
        global camera_watcher
        from presence import CameraWatcher
        camera_watcher = CameraWatcher(request_greet, index=config.CAMERA_INDEX, min_frac=config.CAMERA_FACE_MIN_FRAC,
                                       empty_seconds=config.CAMERA_EMPTY_SECONDS, log=lambda m: print(m, flush=True))
        camera_watcher.start()
    print(f"เปิดหุ่นที่  http://127.0.0.1:{port}/screen  และ  /face")
    if config.WEB_HOST == "0.0.0.0":
        for ip in lan_ips():
            print(f"มือถือ/คอมเครื่องอื่น (Wi-Fi เดียวกัน) ดูสถิติที่  http://{ip}:{port}/stats")
    app.run(host=config.WEB_HOST, port=config.WEB_PORT, threaded=True)


if __name__ == "__main__":
    main()
