#!/bin/bash
# เปิดหุ่นตอนบูต (การ์ด SD ปกติ) — โค้ดอยู่ที่ /home/pi/robot-briefing, ค่าตั้ง/คีย์อยู่ใน robot/.env
# ถูกเรียกจาก ~/.config/autostart/robot.desktop · log อยู่ที่ /dev/shm/tlbot.log (RAM ไม่กินการ์ด)
# (การ์ดเสีย/ปลอม → ใช้ robot/pi_ram/start.sh ที่รันจาก RAM แทน)
APP=/home/pi/robot-briefing
LOG=/dev/shm/tlbot.log
URL="http://localhost:5000"

exec >>"$LOG" 2>&1
# เริ่มจากโฮมเสมอ — ถ้าถูกสั่งจากโฟลเดอร์ที่ถูกลบไปแล้ว Chromium โหลดค่าฟอนต์ไม่ได้ (อีโมจิกลายเป็นกล่องสี่เหลี่ยม)
cd "$HOME" || cd /
echo "=== start $(date) ==="

# ตอนบูต autostart บางทีเรียกสคริปต์นี้ 2 ครั้งพร้อมกัน → ต่างตัวต่างฆ่ากันเองจนหุ่นไม่ขึ้นเลย
# ตัวที่เปิดตามมาภายใน 20 วิ ให้ออกไปเฉย ๆ (ถ้ารันซ้ำทีหลัง = ตั้งใจรีสตาร์ท → ปิดตัวเก่าตามปกติด้านล่าง)
STAMP=/dev/shm/tlbot-start.stamp
exec 9>"$STAMP.lock"
flock 9
if [ -f "$STAMP" ] && [ $(( $(date +%s) - $(cat "$STAMP") )) -lt 20 ]; then
  echo "มีตัวอื่นเพิ่งเปิด — ออก"
  exit 0
fi
date +%s >"$STAMP"
flock -u 9
exec 9>&-

[ -f "$APP/robot/web/server.py" ] || { echo "ไม่เจอโค้ดที่ $APP"; exit 1; }

# ข้อมูลที่ต้องอยู่รอดหลังรีบูต (ข่าว รูปข่าว สถิติ) เก็บบนแฟลชไดรฟ์ USB
# desktop เมานต์ให้เองที่ /media/<user>/<ชื่อไดรฟ์> แต่อาจช้ากว่าสคริปต์นี้ — รอไม่เกิน 30 วินาที
# ไม่เจอ = เก็บที่ robot/data บนการ์ด SD
ME="$(id -un)"
for _ in $(seq 1 30); do
  for d in /media/"$ME"/*/; do
    [ -d "$d" ] && [ -w "$d" ] && export TLBOT_DATA_DIR="${d}tlbot-data" && break 2
  done
  sleep 1
done
# การ์ดปกติเก็บถาวรได้ → ไม่มีแฟลชไดรฟ์ก็ใช้โฟลเดอร์บนการ์ด (หน้าครูไม่ขึ้นเตือนว่า "หายเมื่อรีบูต")
if [ -z "$TLBOT_DATA_DIR" ]; then
  export TLBOT_DATA_DIR="$APP/robot/data"
  mkdir -p "$TLBOT_DATA_DIR"
fi
echo "data: $TLBOT_DATA_DIR"

# เซิร์ฟเวอร์ (ล้มเมื่อไรเปิดใหม่เอง)
# ปิดตัวเก่าที่ค้างอยู่ (กรณีรันซ้ำ)
for p in $(pgrep -f "[r]obot/pi/start.sh"); do [ "$p" != "$$" ] && kill "$p" 2>/dev/null; done
pkill -f "[p]ython3 server.py" 2>/dev/null
pkill -f "[k]iosk-screen|[k]iosk-face" 2>/dev/null
sleep 1
# PYTHONUNBUFFERED: log ของเซิร์ฟเวอร์ (เช่น [แขน] ...) ลงไฟล์ทันที ไม่ค้างในบัฟเฟอร์
( cd "$APP/robot/web" && while true; do PYTHONUNBUFFERED=1 python3 server.py; echo "server exited $?"; sleep 3; done ) &

for _ in $(seq 1 60); do
  curl -s -o /dev/null "$URL/state" && break
  sleep 1
done

BROWSER="$(command -v chromium-browser || command -v chromium)"
# WebRtcPipeWireCamera: Chromium 154 ขอกล้องผ่าน PipeWire + xdg-desktop-portal ซึ่ง Pi ไม่มี portal → getUserMedia ค้างเงียบ
# (Photobooth จอดำ ไม่มีข้อความผิดพลาด) ปิดไว้ให้เปิดกล้องตรงผ่าน V4L2
FLAGS="--kiosk --noerrdialogs --disable-infobars --disable-session-crashed-bubble \
  --autoplay-policy=no-user-gesture-required --use-fake-ui-for-media-stream \
  --disk-cache-dir=/dev/shm/kiosk-cache --password-store=basic --ozone-platform=wayland --lang=th --disable-features=Translate,TranslateUI,WebRtcPipeWireCamera"

# รอ desktop (แถบ panel) ขึ้นก่อน — เปิดเร็วเกินไปหน้าต่างไม่โผล่
for _ in $(seq 1 60); do
  pgrep -x wf-panel-pi >/dev/null && break
  sleep 1
done
sleep 4

# ตัววาดเดสก์ท็อป (pcmanfm --desktop) ค้างกิน CPU ~100% ทำให้เครื่องช้า/ร้อน — labwc รัน autostart ของระบบด้วย
# (/etc/xdg/labwc/autostart สั่ง lwrespawn pcmanfm-pi) ไฟล์ ~/.config/labwc/autostart จึงกันไม่อยู่ → ปิดตัวคุมก่อน แล้วฆ่าแรง (สั่งปิดธรรมดาไม่ตาย)
pkill -f "[l]wrespawn /usr/bin/pcmanfm-pi" 2>/dev/null
pkill -f "[b]in/pcmanfm-pi" 2>/dev/null
pkill -9 -f "[p]cmanfm --desktop" 2>/dev/null

# จอสัมผัสแนวตั้ง: config.py ตั้ง SCREEN_LAYOUT = "portrait" → หมุน HDMI-A-1 ตาม SCREEN_ROTATE (90/270)
# การแตะหมุนตามเอง (labwc แมปทัช ILITEK กับ HDMI-A-1 ไว้ใน ~/.config/labwc/rc.xml) — ตั้งกลับ "landscape" = จอแนวนอนเหมือนเดิม
read -r SCREEN_LAYOUT SCREEN_ROTATE <<<"$(cd "$APP/robot" && python3 -c 'import config; print(getattr(config, "SCREEN_LAYOUT", "landscape"), getattr(config, "SCREEN_ROTATE", "90"))' 2>/dev/null)"
if [ "$SCREEN_LAYOUT" = "portrait" ]; then
  wlr-randr --output HDMI-A-1 --transform "${SCREEN_ROTATE:-90}" && echo "จอสัมผัส: แนวตั้ง (หมุน $SCREEN_ROTATE)"
else
  wlr-randr --output HDMI-A-1 --transform normal 2>/dev/null
fi

# คีย์บอร์ดบนจอ: ใช้ของในหน้าเว็บ (static/osk.js) — squeekboard ของระบบโดนหน้าต่าง kiosk เต็มจอบัง

# Wayland ไม่ฟัง --window-position → ใช้ --class เป็น app_id แล้วให้ labwc ย้ายจอ
# (กฎอยู่ใน /boot/firmware/tlbot/labwc/rc.xml: tlbot-screen → HDMI-A-2 จอสัมผัส 1920, tlbot-face → HDMI-A-1)
# รอจอหน้าหุ่นพร้อม (สูงสุด 30 วิ) — นับจอเร็วไปเจอจอเดียว หน้า face จะไม่ถูกเปิดเลย
for _ in $(seq 1 30); do
  OUTS=$(wlr-randr 2>/dev/null | grep -c '^[A-Z]')
  [ "${OUTS:-0}" -ge 2 ] && break
  sleep 1
done
echo "จอ: ${OUTS:-0}"
# จอหน้าหุ่น (HDMI-A-2): หมุนตาม config.FACE_ROTATE (จอติดกลับหัว = "180") — ไม่มีจอหน้าก็ข้ามเงียบ ๆ
FACE_ROTATE="$(cd "$APP/robot" && python3 -c 'import config; print(getattr(config, "FACE_ROTATE", "normal"))' 2>/dev/null)"
wlr-randr --output HDMI-A-2 --transform "${FACE_ROTATE:-normal}" 2>/dev/null && echo "จอหน้า: หมุน ${FACE_ROTATE:-normal}"
# --kiosk-printing: ปุ่มพิมพ์ในเว็บ (เช่น เกียรติบัตรระบบคนดี) ส่งเข้าเครื่องพิมพ์ค่าเริ่มต้นเลย ไม่ขึ้นหน้าต่างตั้งค่าพิมพ์
# --load-extension: ส่วนขยาย robot/pi/kiosk-ext ใส่ CSS ให้เว็บภายนอกในจอ (Photobooth เห็นภาพกล้องเต็ม ไม่ซูม)
"$BROWSER" $FLAGS --kiosk-printing --load-extension="$APP/robot/pi/kiosk-ext" --class=tlbot-screen --user-data-dir=/dev/shm/kiosk-screen "$URL/screen" &
if [ "${OUTS:-1}" -ge 2 ]; then
  sleep 3
  "$BROWSER" $FLAGS --class=tlbot-face --user-data-dir=/dev/shm/kiosk-face "$URL/face" &
fi
wait
