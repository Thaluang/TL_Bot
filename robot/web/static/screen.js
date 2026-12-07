// จอ 1920 ฝั่งขวา (แชท): คุมไมค์ (STT) + พิมพ์ → เรียก /ask → แสดงคำตอบ + พูด (TTS) + แจ้ง /state
// ฝั่งซ้าย (ข่าว/แผนผัง/รูป/เมนู) อยู่ใน news.js — ส่งของไปโชว์ด้วย Board.show(...)
// รองรับ 2 ภาษา (th/en) — ภาษาที่เลือกส่งไปเซิร์ฟเวอร์ด้วย ให้จอใบหน้าและ AI ใช้ตาม
// ?preview=1 = จอตัวอย่างในหน้าครู: ไม่พูด ไม่ทัก ไม่ส่งสถานะไปหุ่น ไม่เล่นวิดีโอ
const PREVIEW = /[?&]preview=1/.test(location.search);
if (PREVIEW) document.body.classList.add("preview");

// แอนิเมชันตกแต่งเล่นเป็นช่วง: 4 วิ ทุก 12 วิ (CSS body.anim-on) — วนตลอดทำให้ Pi วาดจอใหม่ไม่หยุด
setInterval(() => {
  if (document.hidden) return;
  document.body.classList.add("anim-on");
  setTimeout(() => document.body.classList.remove("anim-on"), 4100);
}, 12000);

// ---- ข้อความทุกภาษา ----
const T = {
  th: {
    brand: "ผู้ช่วยท่าหลวงฯ", college: "วิทยาลัยเทคนิคท่าหลวงซิเมนต์ไทยอนุสรณ์",
    newChat: "เริ่มคุยใหม่", newShort: "คุยใหม่",
    popular: "คำถามยอดนิยม", popularHint: "คำถามยอดนิยม — แตะถามได้เลย",
    phone: "โทร 0-3628-1295", phoneNote: "ข้อมูลไม่ครบ ติดต่อเจ้าหน้าที่ได้เลยครับ",
    hello: "อยากรู้อะไรเกี่ยวกับ<em>ท่าหลวงฯ</em>ดี?",
    sub: "แตะไมค์เพื่อพูด หรือพิมพ์ถามได้เลยครับ 😊", subNoMic: "พิมพ์คำถามด้านล่างได้เลยครับ 😊",
    placeholder: "แตะเพื่อพิมพ์คำถาม…", listening: "กำลังฟัง… พูดได้เลยครับ (แตะไมค์เพื่อหยุด)",
    send: "ส่ง", mic: "กดเพื่อพูด", replay: "ฟังอีกครั้ง", theme: "สลับโหมดมืด/สว่าง",
    cMap: "แผนผังวิทยาลัย", cPrograms: "หลักสูตร", cApply: "สมัครเรียน",
    cContact: "ช่องทางติดต่อ", cTrips: "ที่เที่ยวสระบุรี", cSouvenir: "ของฝากสระบุรี",
    programsTitle: "แนะนำสาขาวิชา", programsSub: "แตะแผนกวิชาเพื่อดูป้ายแนะนำ",
    programMsg: "นี่คือป้ายแนะนำแผนกวิชา{name}ครับ แตะรูปเพื่อขยายเต็มจอ อยากรู้เรื่องไหนของสาขานี้ ถามต่อได้เลยครับ",
    cDirectors: "ผู้บริหารอาชีวศึกษา", cDirectorsShort: "ผู้บริหารอาชีวศึกษา", cDirectorsSub: "ศธ. สอศ. และผู้อำนวยการวิทยาลัย 14 จังหวัด",
    directorsTitle: "ผู้บริหารอาชีวศึกษา", directorsSub: "แตะที่ท่านเพื่อดูประวัติและผลงาน", directorsPick: "เลือกกลุ่มผู้บริหาร หรือจังหวัด", directorsProv: "ผู้อำนวยการ จ.", dirCount: "ท่าน",
    staffTitle: "บุคลากรวิทยาลัย", staffPick: "เลือกผู้บริหาร แผนกวิชา หรืองานสนับสนุน", staffSub: "แตะที่รายชื่อเพื่อดูหน้าที่", staffDept: "แผนกวิชา",
    cMapShort: "แผนผัง", cTripsShort: "สถานที่ท่องเที่ยว", cApplySub: "คุณสมบัติ วิธีสมัคร", cProgramsSub: "สาขาที่เปิดสอน",
    cMapSub: "อาคาร ห้องต่าง ๆ", cTourSub: "เดินชมวิทยาลัยเสมือนจริง", cTripsSub: "วัด น้ำตก ธรรมชาติ",
    cSouvenirSub: "OTOP ของกินขึ้นชื่อ", cStay: "ที่พักสระบุรี", cStaySub: "ใกล้วิทยาลัย · ทั่วสระบุรี", cAyut: "เที่ยวอยุธยา", cAyutSub: "วัด ที่เที่ยว ที่พัก ร้านอาหาร",
    cFood: "ร้านอาหาร", cFoodSub: "ก๋วยเตี๋ยว หมูกระทะ ตามสั่ง", cCafe: "คาเฟ่แนะนำ", cCafeSub: "กาแฟ ระบายสี 5 ร้าน",
    cMarket: "ตลาด", cMarketSub: "ตลาดนัด ตลาดสด", cAwards: "ผลงานรางวัล", cAwardsSub: "รางวัลพระราชทาน เหรียญทอง",
    cCalendar: "ปฏิทินแนะแนว", cGallery: "คลังภาพกิจกรรม", cSurvey: "แบบประเมิน",
    cGuide: "คู่มือการใช้งาน", cGuideSub: "วิธีใช้หุ่นทีละขั้น", cOverview: "ภาพรวมการทำงาน", cOverviewSub: "หุ่นทำงานอย่างไร",
    guideMsg: "นี่คือคู่มือการใช้งานหุ่นครับ 📖 ดูรูปทางซ้ายได้เลย แตะรูปเพื่อขยายเต็มจอครับ",
    overviewMsg: "นี่คือภาพรวมการทำงานของผมครับ ⚙️ ดูรูปทางซ้ายได้เลย แตะรูปเพื่อขยายเต็มจอครับ", openHours: "เวลาเปิด", tel: "โทร", price: "ราคา", cContactSub: "โทร 0-3628-1295", newChatSub: "ล้างบทสนทนา",
    botName: "น้องทานตะวัน-Bot", botSub: "ถามอะไรก็ได้ ยินดีช่วยเสมอครับ", place: "📍 ท่าหลวง สระบุรี", newsHead: "ข่าวเด่นวันนี้",
    backNews: "กลับหน้าข่าว", allMenu: "เมนูทั้งหมด", allMenuTitle: "เมนูทั้งหมด", allMenuSub: "แตะเลือกได้เลยครับ",
    talk: "แตะเพื่อพูด", talkSub: "หุ่นฟังจนคุณพูดจบเอง", listenTalk: "กำลังฟัง…", listenSub: "แตะอีกครั้งเมื่อพูดจบ",
    intro: "สวัสดีครับ 👋 วันนี้มาติดต่อเรื่องอะไรครับ แตะปุ่มด้านล่างแล้วพูดได้เลย หรือแตะข่าวทางซ้ายให้ผมอ่านให้ฟังก็ได้ครับ",
    seeLeft: "ดูรูปใหญ่ทางซ้าย 👈", photosTitle: "รูปสถานที่", newsTag: "📰 ข่าว",
    cTour: "ทัวร์ 3 มิติ", openLink: "แตะเพื่อเปิด", scanQr: "📱 สแกนเปิดในโทรศัพท์", closeTour: "ปิด กลับหน้าถามตอบ",
    hint: "หุ่นยนต์ตอบจากข้อมูลของวิทยาลัย ถ้าไม่แน่ใจ สอบถามเจ้าหน้าที่ได้นะครับ",
    spoken: "🎤 พูด", mapAlt: "แผนผังวิทยาลัย",
    mapMsg: "นี่คือแผนผังวิทยาลัยครับ 🗺️ ดูทางซ้ายได้เลย แตะที่รูปเพื่อขยาย\n\nสามารถเยี่ยมชมวิทยาลัยในรูปแบบ 3D ได้ด้วยนะครับ แตะปุ่มด้านล่างได้เลย 👇",
    tour3d: "🏫 เยี่ยมชมแบบ 3D",
    fromCollege: "ระยะทางจากวิทยาลัย", scanMap: "📍 สแกนเปิดแผนที่ นำทางไปได้เลย", scanMapSub: "เปิดใน Google Maps แล้วกด \"เส้นทาง\"",
    scanMapSay: "สแกนคิวอาร์โค้ดบนจอ เพื่อเปิดแผนที่นำทางในมือถือได้เลยครับ",
    sysErr: "ขออภัยครับ ระบบขัดข้อง ลองใหม่อีกครั้งนะครับ",
    noHear: "ไม่ได้ยินครับ ลองพูดใหม่ หรือพิมพ์คำถามดูนะครับ 🙏",
    netGood: "เน็ตดี", netSlow: "เน็ตช้า", netDown: "ไม่มีเน็ต",
    liveHint: "🎤 กำลังฟัง…", liveWait: "พูดได้เลยครับ…",
    thinkSlow: "เน็ตช้านิดนึง รอสักครู่นะครับ…", thinkLong: "ขอคิดแป๊บนึงนะครับ…",
    menuPick: "เลือกหมวดได้เลยครับ 👇", menuItems: "แตะดูรายละเอียดได้เลยครับ 👇",
    back: "ย้อนกลับ", home: "หน้าแรก", districtPre: "อ.",
    // ใช้พูดอย่างเดียว: "บอท" ภาษาไทย (เขียน -Bot เสียงสลับไปอ่านอังกฤษ สะดุด) + ไม่เว้นวรรคช่วงแนะนำตัว ให้พูดต่อกันลื่น ๆ
    greet: "สวัสดีครับผมชื่อน้องทานตะวันบอท มีอะไรให้ช่วยไหมครับ",
    rateAsk: "คำตอบนี้ช่วยได้ไหมครับ?", rateThanks: "ขอบคุณที่ให้คะแนนครับ 🙏", starUnit: "ดาว",
    attractSub: "สวัสดีครับ ผมชื่อน้องทานตะวัน-Bot ผู้ช่วยตอบคำถามของวิทยาลัย", attractTap: "👆 แตะจอเพื่อถามหุ่นยนต์",
    announceTag: "ประกาศ",
    scanned: "📷 สแกน QR", qrUnknown: "ยังไม่รู้จัก QR นี้ครับ 🙏 ลองถามด้วยเสียงหรือพิมพ์ดูนะครับ",
    stopTalk: "⏹ หยุดพูด", seeScreen: "รายละเอียดเพิ่มเติมดูบนจอได้เลยครับ",
    states: { idle: "พร้อมคุย", greeting: "สวัสดีครับ 👋", listening: "กำลังฟัง…", thinking: "กำลังคิด…", answering: "กำลังตอบ", error: "เกิดข้อผิดพลาด" },
    speech: "th-TH",
  },
  en: {
    brand: "Tha Luang Assistant", college: "Tha Luang Cement Thai Anusorn Technical College",
    newChat: "New chat", newShort: "New chat",
    popular: "Popular questions", popularHint: "Popular questions — tap to ask",
    phone: "Tel. 0-3628-1295", phoneNote: "Need more info? Our staff are happy to help.",
    hello: "What would you like to know about <em>Tha Luang</em>?",
    sub: "Tap the mic to speak, or type your question 😊", subNoMic: "Type your question below 😊",
    placeholder: "Tap to type a question…", listening: "Listening… go ahead (tap the mic to stop)",
    send: "Send", mic: "Tap to speak", replay: "Play again", theme: "Switch dark/light mode",
    cMap: "Campus map", cPrograms: "Programs", cApply: "Apply",
    cContact: "Contact us", cTrips: "Places to visit", cSouvenir: "Local souvenirs",
    programsTitle: "Our programs", programsSub: "Tap a department to see its poster",
    programMsg: "Here is the poster for {name}. Tap it to view full screen, and feel free to ask me more about this program.",
    cDirectors: "Central region college directors", cDirectorsShort: "Directors", cDirectorsSub: "Vocational college directors in the central region",
    directorsTitle: "Vocational education leaders", directorsSub: "Tap a director to see their profile", directorsPick: "Pick a group or a province", directorsProv: "Directors · ", dirCount: "people",
    staffTitle: "College staff", staffPick: "Pick executives, a department or support staff", staffSub: "Tap a name to see their duties", staffDept: "Dept. ",
    cMapShort: "Map", cTripsShort: "Places to visit", cApplySub: "Requirements, how to apply", cProgramsSub: "Programs offered",
    cMapSub: "Buildings and rooms", cTourSub: "Virtual campus walk", cTripsSub: "Temples, waterfalls, nature",
    cSouvenirSub: "OTOP and local food", cStay: "Places to stay", cStaySub: "Near the college and around Saraburi", cAyut: "Visit Ayutthaya", cAyutSub: "Temples, sights, stays, food",
    cFood: "Places to eat", cFoodSub: "Noodles, mookata, made-to-order", cCafe: "Cafés", cCafeSub: "Coffee and painting, 5 spots",
    cMarket: "Markets", cMarketSub: "Evening and fresh markets", cAwards: "Awards", cAwardsSub: "Royal awards, gold medals",
    cCalendar: "Guidance calendar", cGallery: "Photo gallery", cSurvey: "Survey",
    cGuide: "User guide", cGuideSub: "How to use me, step by step", cOverview: "How I work", cOverviewSub: "System overview",
    guideMsg: "Here is my user guide 📖 See the picture on the left — tap it to view full screen.",
    overviewMsg: "Here is how I work ⚙️ See the picture on the left — tap it to view full screen.", openHours: "Open", tel: "Tel.", price: "Price", cContactSub: "Tel. 0-3628-1295", newChatSub: "Clear the conversation",
    botName: "Nong Tantawan-Bot", botSub: "Ask me anything, happy to help", place: "📍 Tha Luang, Saraburi", newsHead: "Today's highlights",
    backNews: "Back to news", allMenu: "All menus", allMenuTitle: "All menus", allMenuSub: "Tap to choose",
    talk: "Tap to speak", talkSub: "I'll listen until you finish", listenTalk: "Listening…", listenSub: "Tap again when done",
    intro: "Hi! 👋 How can I help you today? Tap the button below and speak, or tap a news card on the left and I'll read it to you.",
    seeLeft: "See the large picture on the left 👈", photosTitle: "Photos", newsTag: "📰 News",
    cTour: "3D campus tour", openLink: "Tap to open", scanQr: "📱 Scan to open on your phone", closeTour: "Close",
    hint: "Answers come from the college's own information. When in doubt, please ask our staff.",
    spoken: "🎤 Spoken", mapAlt: "Campus map",
    mapMsg: "Here's the campus map 🗺️ It's on the left — tap it to zoom in.\n\nYou can also visit the campus in 3D — tap the button below 👇",
    tour3d: "🏫 Visit in 3D",
    fromCollege: "Distance from the college:", scanMap: "📍 Scan to open the map", scanMapSub: "Opens Google Maps — tap \"Directions\"",
    scanMapSay: "Scan the QR code on the screen to get directions on your phone.",
    sysErr: "Sorry, something went wrong. Please try again.",
    noHear: "Sorry, I didn't catch that. Try speaking again or type your question 🙏",
    netGood: "Good net", netSlow: "Slow net", netDown: "Offline",
    liveHint: "🎤 Listening…", liveWait: "Go ahead…",
    thinkSlow: "The internet is slow — one moment please…", thinkLong: "Just a moment…",
    menuPick: "Pick a category 👇", menuItems: "Tap one to see more 👇",
    back: "Back", home: "Home", districtPre: "",
    greet: "Hi! I'm Nong Tantawan-Bot. How can I help you today?",
    rateAsk: "Was this answer helpful?", rateThanks: "Thanks for rating! 🙏", starUnit: "stars",
    attractSub: "Hi! I'm Nong Tantawan-Bot, the college's question assistant.", attractTap: "👆 Tap the screen to ask the robot",
    announceTag: "Announcement",
    scanned: "📷 QR scan", qrUnknown: "Sorry, I don't recognise this QR code 🙏 Try asking by voice or typing.",
    stopTalk: "⏹ Stop", seeScreen: "More details are on the screen.",
    states: { idle: "Ready", greeting: "Hello! 👋", listening: "Listening…", thinking: "Thinking…", answering: "Answering", error: "Error" },
    speech: "en-US",
  },
};

const $ = (id) => document.getElementById(id);
const body = document.body, root = document.documentElement;
const chat = $("chat"), scroller = $("scroll"), composer = $("composer"), input = $("q"), mic = $("mic");
const ledText = document.querySelector(".led-text");
const store = {
  get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
};

let lang = "th";   // จอหน้าวิทยาลัยใช้ภาษาไทยอย่างเดียว (ตาราง T.en เก็บไว้เผื่อเปิดใช้ภายหลัง)
let convo = 0;   // เพิ่มทุกครั้งที่กด "คุยใหม่" — คำตอบของบทสนทนาเก่าที่ยังไหลอยู่จะหยุดเอง
let state = "idle";
const t = () => T[lang];

// ---- สถานะ: อัปเดต UI ตัวเอง + แจ้งเซิร์ฟเวอร์ (ให้จอใบหน้า sync) ----
let idleSince = Date.now();   // เวลาที่มีความเคลื่อนไหวล่าสุด (แตะจอ/เปลี่ยนสถานะ) — ใช้นับเข้าโหมดรอ
function setState(s) {
  state = s; idleSince = Date.now();
  body.className = body.className.replace(/\bstate-\S+/, "state-" + s);
  if (ledText) ledText.textContent = t().states[s] || s;
  if (PREVIEW) return;   // จอตัวอย่างในหน้าครู ไม่บังคับหน้าหุ่น
  fetch("/state", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ state: s, lang }),
  }).catch(() => {});
}
// กำลังอ่านคำตอบออกเสียง (ไม่ใช่กำลังพิมพ์คำตอบ) ไม่นับว่ายุ่ง — ถามข้อใหม่/กดไมค์แล้วเสียงเก่าหยุดเอง
const busy = () => state === "thinking" || (state === "answering" && !answerTalking);

// ---- ภาษา ----
function applyLang(l) {
  lang = l; store.set("lang", l);
  root.lang = l;
  document.querySelectorAll("[data-t]").forEach((e) => { if (t()[e.dataset.t]) e.innerHTML = t()[e.dataset.t]; });
  document.querySelectorAll("[data-ph]").forEach((e) => { e.placeholder = t()[e.dataset.ph]; });
  document.querySelectorAll("[data-title]").forEach((e) => { e.title = t()[e.dataset.title]; });
  document.querySelectorAll("#langSeg button").forEach((b) => b.classList.toggle("on", b.dataset.lang === l));
  if (recog) recog.lang = t().speech;
  setState(state);   // อัปเดตป้ายสถานะ + บอกเซิร์ฟเวอร์ว่าเปลี่ยนภาษา
  showNet(netLevel);
  window.dispatchEvent(new Event("lang-change"));   // news.js วาดฝั่งซ้ายใหม่ตามภาษา
}

// ---- ข้อความ ----
function escapeHtml(s) { const d = document.createElement("div"); d.textContent = s; return d.innerHTML; }

// AI ตอบเป็น markdown (**หัวข้อ**, * รายการ) — แปลงเป็นหัวข้อ/รายการสวย ๆ แทนการโชว์ดอกจัน
// ลิงก์: [ข้อความ](https://...) → ปุ่มข้อความให้แตะ (ไม่โชว์ URL) / URL เปล่า ๆ → ปุ่ม "แตะเพื่อเปิด"
// แตะแล้วเปิดเต็มจอในหน้าหุ่นเอง (openTour(url)) ไม่ออกจากหน้าถามตอบ
const MD_LINK_RE = /\[([^\]\n]+)\]\((https?:\/\/[^\s<>"')]+)\)/g;
const BARE_URL_RE = /(^|\s)(https?:\/\/[^\s<>"')]+?)([.,]?)(?=\s|$)/g;
// ทุกลิงก์มี QR ให้สแกนเปิดในโทรศัพท์ด้วย (static/vendor/qrcode.js สร้างในเครื่อง ไม่ต้องต่อเน็ต — ไม่มีไลบรารี = โชว์แค่ปุ่ม)
function qrSvg(url) {
  if (typeof qrcode !== "function") return "";
  try {
    const q = qrcode(0, "M"); q.addData(url.replace(/&amp;/g, "&")); q.make();
    return q.createSvgTag({ cellSize: 4, margin: 8, scalable: true });
  } catch (e) { return ""; }
}
function linkHtml(url, label) {
  const btn = '<a class="md-link" href="' + url + '" data-open-url="' + url + '">🔗 ' + label + "</a>";
  const qr = qrSvg(url);
  return qr ? '<span class="link-card">' + btn + '<span class="link-qr">' + qr + "<small>" + t().scanQr + "</small></span></span>" : btn;
}
function inlineMd(s) {
  return s
    .replace(MD_LINK_RE, (_, label, url) => linkHtml(url, label))
    .replace(BARE_URL_RE, (_, pre, url, dot) => pre + linkHtml(url, t().openLink) + dot)
    .replace(/\*\*(.+?)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^*])\*(?!\s)([^*]+?)\*(?!\*)/g, "$1$2")   // *ตัวเอียง* → ข้อความธรรมดา
    .replace(/\*/g, "");
}
function formatAnswer(text) {
  let s = escapeHtml(text).replace(/\r/g, "");
  // บางทีมาเป็นบรรทัดเดียวยาว ๆ — แยกบรรทัดก่อนรายการ " * " และก่อนหัวข้อ "**...:**"
  // (ไม่แยกหัวข้อที่อยู่หลัง "* " เพราะนั่นคือชื่อในรายการ เช่น "* **น้ำตก:** ...")
  if (!s.includes("\n")) {
    s = s.replace(/\s+\*\s+(?=\S)/g, "\n* ").replace(/(?<=[^\s*])\s+(\*\*[^*\n]+?:\s*\*\*)/g, "\n$1");
  }
  let html = "", inList = false;
  for (let line of s.split("\n")) {
    line = line.trim();
    const li = line.match(/^(?:[*\-•]|\d+[.)])\s+(.*)$/);
    if (li) {
      if (!inList) { html += '<ul class="md-list">'; inList = true; }
      html += "<li>" + inlineMd(li[1]) + "</li>";
      continue;
    }
    if (inList) { html += "</ul>"; inList = false; }
    if (!line) continue;
    const h = line.match(/^#{1,6}\s+(.*)$/) || line.match(/^\*\*([^*]+?)\*\*:?$/);
    html += h ? '<div class="md-h">' + inlineMd(h[1]) + "</div>" : '<p class="md-p">' + inlineMd(line) + "</p>";
  }
  if (inList) html += "</ul>";
  return html;
}
// เวลาพูด ไม่ต้องอ่านเครื่องหมาย markdown และอีโมจิ
function plainForSpeech(text) {
  return text.replace(/[\p{Extended_Pictographic}\u{1F1E6}-\u{1F1FF}\u{1F3FB}-\u{1F3FF}\u{FE0F}\u{200D}\u{20E3}]/gu, "")
    .replace(MD_LINK_RE, "$1").replace(/https?:\/\/\S+/g, "")   // ไม่อ่าน URL ออกเสียง
    .replace(/^#{1,6}\s+/gm, "").replace(/\s\*\s+/g, " ").replace(/[*#•]/g, "").replace(/\s+/g, " ").trim();
}

// ---- เสียงอ่านแบบย่อ: จอโชว์คำตอบเต็ม แต่เสียงอ่านแค่ช่วงต้น (ไม่เกิน SPEAK_MAX_CHARS ตัวอักษร) ----
const SPEAK_MAX_CHARS = 200;   // ภาษาไทยราว 12–15 วินาที — อยากให้อ่านยาวขึ้น/สั้นลงแก้ตรงนี้
function speechSummary(text, lng) {
  const lines = text.split("\n").map((l) => l.trim()).filter(Boolean);
  const structural = (l) => /^(#{1,6}\s|[*•-]\s|\d+\.\s)/.test(l) || /^\*\*[^*]+\*\*:?[\s\p{Extended_Pictographic}️]*$/u.test(l);
  const out = []; let len = 0, cut = false, listMode = false;
  for (const line of lines) {
    const st = structural(line);
    if (out.length && st && !listMode) { cut = true; break; }    // อ่านบทนำจบแล้ว เจอหัวข้อ/รายการ → พอ
    if (!out.length && st) listMode = true;                      // คำตอบเริ่มด้วยรายการเลย → อ่านรายการต้น ๆ
    const p = plainForSpeech(line);
    if (!p) continue;
    if (out.length && len + p.length > SPEAK_MAX_CHARS) { cut = true; break; }
    out.push(p); len += p.length;
  }
  let say = out.join("\n");                                      // ขึ้นบรรทัด = จบประโยค เสียงหยุดตรงนี้ (เซิร์ฟเวอร์ใส่จุดให้)
  if (say.length > SPEAK_MAX_CHARS * 1.5) {                      // ย่อหน้าแรกยาวมาก → ตัดที่ช่องว่างก่อนถึงขีดจำกัด
    const sp = Math.max(say.lastIndexOf(" ", SPEAK_MAX_CHARS), say.lastIndexOf("\n", SPEAK_MAX_CHARS));
    say = say.slice(0, sp > 40 ? sp : SPEAK_MAX_CHARS); cut = true;
  }
  return cut ? say + "\n" + T[lng].seeScreen : say;
}

// เริ่มพูดได้ก่อนคำตอบไหลจบ: ใช้เฉพาะบรรทัดที่มาครบแล้ว — ถ้าตัวย่อเสียงตัดจบในนั้นแล้ว (เจอหัวข้อ/รายการ
// หรือยาวพอ) ส่วนที่จะอ่านก็ครบแล้ว คืนข้อความช่วงนั้นให้ speakAnswer เลย ไม่ต้องรออีก 1–3 วิ / ยังไม่ครบ คืน null
function earlySpeech(text, lng) {
  const nl = text.lastIndexOf("\n");
  if (nl < 0) return null;
  const done = text.slice(0, nl);
  return speechSummary(done, lng).endsWith(T[lng].seeScreen) ? done : null;
}

const AVA = '<div class="ava"><div class="face"><i></i><i></i></div></div>';
const REPLAY_ICON = '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/></svg>';

function scrollDown() { requestAnimationFrame(() => { scroller.scrollTop = scroller.scrollHeight; }); }
// ตอนคำตอบกำลังไหล เลื่อนตามเฉพาะถ้าผู้ใช้ยังอยู่ท้ายแชท (ถ้าเลื่อนขึ้นไปอ่านอยู่ ไม่ดึงกลับ)
function nearBottom() { return scroller.scrollHeight - scroller.scrollTop - scroller.clientHeight < 80; }
// ผู้ใช้เอานิ้วเลื่อนแชทเองเมื่อไร — คำตอบที่กำลังไหลเลิกดึงจอลง (ไม่งั้นเลื่อนตามคำตอบตลอด)
let userScrollAt = 0;
["touchstart", "wheel", "pointerdown"].forEach((ev) => scroller.addEventListener(ev, () => { userScrollAt = Date.now(); }, { passive: true }));

function addMsg(role, text, opts = {}) {
  const m = document.createElement("div");
  m.className = "msg " + role;
  if (role === "user") {
    const tag = opts.qr ? t().scanned : opts.voice ? t().spoken : "";
    m.innerHTML = (tag ? '<span class="mic-tag">' + tag + "</span>" : "") + escapeHtml(text);
  } else {
    m.innerHTML = AVA + '<div class="a-body"></div>';
    renderBot(m, text, { ...opts, done: true });
  }
  chat.appendChild(m); scrollDown();
  return m;
}
// วาดเนื้อหาคำตอบ — ระหว่างไหลมีจุดกะพริบท้ายข้อความ, จบแล้วค่อยใส่รูป + ปุ่มฟังซ้ำ
function renderBot(m, text, opts = {}) {
  const box = m.querySelector(".a-body");
  box.classList.toggle("warn", !!opts.warn);
  let html = formatAnswer(text);
  if (!opts.done) {
    const caret = '<span class="caret"></span>';
    html = /<\/(p|li|div)>(<\/ul>)?$/.test(html) ? html.replace(/(<\/(?:p|li|div)>)(<\/ul>)?$/, caret + "$1$2") : html + caret;
    box.innerHTML = html;
    return;
  }
  // แผนผัง/รูปสถานที่ขึ้นใหญ่ทางซ้าย (Board) — ในแชทเหลือรูปย่อไว้แตะเปิดซ้ำ
  const pics = opts.image ? [{ src: opts.image, name: opts.imageName || t().mapAlt, map: true, ...(opts.noTour ? { tour: false } : {}) }] : (opts.photos || []);
  if (pics.length) showPictures(pics);
  const img = pics.length ? `<button type="button" class="see-left" data-pics="${escapeHtml(JSON.stringify(pics)).replace(/"/g, "&quot;")}">` +
    `<img src="${pics[0].src}" alt="">${t().seeLeft}</button>` : "";
  const tools = opts.warn ? "" :
    `<div class="tools"><button type="button" class="replay" title="${t().replay}">${REPLAY_ICON}</button></div>`;
  const follow = nearBottom();
  box.innerHTML = html + img + tools + (opts.rateQ ? rateHtml(opts.rateQ) : "");
  // รูปโหลดเสร็จทีหลัง ความสูงเพิ่ม — เลื่อนตามถ้าผู้ใช้อยู่ท้ายแชท ไม่งั้นรูปโดนตัดขอบล่าง
  if (follow) box.querySelectorAll("img").forEach((i) => i.addEventListener("load", scrollDown, { once: true }));
  const r = box.querySelector(".replay");
  if (r) {
    const sayLang = lang;
    const say = opts.say;   // มีสรุปสำหรับพูด → ปุ่มฟังซ้ำพูดสรุปเดิม
    r.addEventListener("click", () => { if (busy()) return; setState("answering"); say ? speakAnswer(say, sayLang, true) : speakAnswer(text, sayLang); });
  }
}

// ---- ให้ดาว 1–5 ใต้คำตอบจาก AI (เก็บที่เซิร์ฟเวอร์ไว้ดูหน้า /stats) ----
function rateHtml(question) {
  const stars = [5, 4, 3, 2, 1].map((n) =>   // เรียงกลับ เพราะ CSS ใช้ row-reverse
    `<button type="button" data-stars="${n}" title="${n} ${t().starUnit}" aria-label="${n} ${t().starUnit}">★</button>`).join("");
  return `<div class="rate" data-question="${escapeHtml(question).replace(/"/g, "&quot;")}" data-lang="${lang}">` +
    `<span>${t().rateAsk}</span><div class="stars">${stars}</div></div>`;
}
function sendRating(btn) {
  const row = btn.closest(".rate");
  if (!row || row.classList.contains("done")) return;
  row.classList.add("done");
  btn.classList.add("on");
  fetch("/rate", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ stars: Number(btn.dataset.stars), question: row.dataset.question, lang: row.dataset.lang }),
  }).catch(() => {});
  row.querySelector("span").outerHTML = `<span class="thanks">${t().rateThanks}</span>`;
}

// รูปสถานที่/แผนผังขึ้นเต็มฝั่งซ้าย: แผนผัง = รูปเดียวเต็มกรอบ, รูปสถานที่ = แกลเลอรี (แตะขยายได้)
function showPictures(pics) {
  if (pics[0].map) {
    Board.show("map", `<img class="board-img" src="${pics[0].src}" alt="${escapeHtml(pics[0].name)}">` +
      (pics[0].tour === false ? "" : `<button type="button" class="tour3d" data-action="campusTour">${t().tour3d}</button>`),   // คู่มือ/ภาพรวมไม่มีปุ่ม 3D
      pics[0].tour === false ? pics[0].name : t().cMap, "", pics[0].tour === false ? "📖" : "🗺️");
    return;
  }
  const fig = (p) => `<figure><img class="place-photo${p.person ? " person" : ""}" src="${p.src}" alt="${escapeHtml(p.name)}">` +
    `<figcaption>${escapeHtml(p.name)}${p.caption ? ` <small>· ${p.person ? "" : t().districtPre}${escapeHtml(p.caption)}</small>` : ""}</figcaption></figure>`;
  Board.show("photos", `<div class="gallery${pics.length === 1 ? " one" : ""}">${pics.map(fig).join("")}</div>`,
    pics.length === 1 ? pics[0].name : t().photosTitle, pics.length > 1 ? pics.map((p) => p.name).join(" · ") : "", "📷");
}

// ---- พิมพ์คำตอบแบบค่อย ๆ ไหล: รับข้อความเข้ามาเป็นก้อน แต่โชว์ไล่ตามทีละนิดให้ลื่น ----
function typewriter(m) {
  let full = "", shown = 0, finished = false, finalOpts = null, onDone = null, raf = 0;
  // lead = ประโยคสรุป (บรรทัด [พูด]) ที่ขึ้นทีละคำระหว่าง AI เขียน — โชว์ตัวหนาเป็นหัวคำตอบ
  let lead = "", leadShown = "";
  const leadMd = () => (lead ? "**" + lead + "**\n\n" : "");
  const startedAt = Date.now();
  function frame() {
    const follow = userScrollAt < startedAt;   // เลื่อนตามคำตอบตลอด จนกว่าผู้ใช้จะเลื่อนจอเอง
    const backlog = full.length - shown;
    if (backlog > 0 || lead !== leadShown) {
      if (backlog > 0) shown += Math.max(1, Math.ceil(backlog / 14));   // ค้างเยอะ = เร่ง, ค้างน้อย = ช้าลง
      leadShown = lead;
      renderBot(m, leadMd() + full.slice(0, shown));
    }
    if (follow) scroller.scrollTop = scroller.scrollHeight;
    if (finished && shown >= full.length) {
      renderBot(m, leadMd() + full, { ...finalOpts, done: true });
      if (follow) scrollDown();
      raf = 0; if (onDone) onDone();
      return;
    }
    raf = requestAnimationFrame(frame);
  }
  return {
    push(piece) { full += piece; if (!raf) raf = requestAnimationFrame(frame); },
    setLead(text) { lead = text || ""; if (!raf) raf = requestAnimationFrame(frame); },
    finish(opts, cb) { finished = true; finalOpts = opts; onDone = cb; if (!raf) raf = requestAnimationFrame(frame); },
    get text() { return full; },
  };
}
// ---- โชว์แผนผังทันที (ไม่เรียก /ask) ----
function showMap() {
  const m = addMsg("bot", t().mapMsg, { image: "/static/map.jpg" });   // renderBot ส่งแผนผังขึ้นฝั่งซ้ายให้
  // ชวนเยี่ยมชมแบบ 3D: ปุ่มเปิดทัวร์ 3 มิติต่อท้ายคำตอบ
  const b = document.createElement("button");
  b.type = "button"; b.className = "tour-btn"; b.dataset.action = "campusTour"; b.textContent = t().tour3d;
  const box = m.querySelector(".a-body");
  box.insertBefore(b, box.querySelector(".tools"));
}

const THINK_NOTE_MS = 5000;
function typing(on) {
  let el = $("typing");
  if (on && !el) {
    el = document.createElement("div"); el.id = "typing"; el.className = "msg bot typing";
    el.innerHTML = AVA + '<div class="a-body"><i></i><i></i><i></i></div>';
    chat.appendChild(el); scrollDown();
    // รอนานเกิน 5 วิ → บอกคนรอว่าทำไมช้า (เน็ตช้า หรือแค่คิดนาน)
    setTimeout(() => {
      if (!el.isConnected) return;
      checkNet();
      const note = document.createElement("small"); note.className = "think-note";
      note.textContent = netLevel === "good" ? t().thinkLong : t().thinkSlow;
      el.querySelector(".a-body").appendChild(note); scrollDown();
    }, THINK_NOTE_MS);
  } else if (!on && el) { el.remove(); }
}

// ---- พูดออกเสียง ----
// หลัก: เสียง AI จากเซิร์ฟเวอร์ (/tts — Gemini เสียงผู้ชายเป็นธรรมชาติ)
// สำรอง: เสียงในเครื่อง (Web Speech) — ใช้เมื่อสร้างเสียงไม่ทัน / โควตาหมด / ไม่มีเน็ต
const SPEECH_RATE = 0.95;      // ความเร็วพูดของเสียงในเครื่อง (1 = ปกติ) — เสียง AI ตั้งที่ EDGE_TTS_RATE ใน config.py
const TTS_TIMEOUT_MS = 6000;   // รอเสียง AI เริ่มดังนานสุดเท่านี้ ไม่ทันก็ใช้เสียงในเครื่อง
let ttsJob = null;             // เสียงที่กำลังพูดอยู่ (มีได้ทีละอัน)

const ttsUrl = (text, lng) => "/tts?lang=" + lng + "&text=" + encodeURIComponent(text);
// ให้เซิร์ฟเวอร์สร้างเสียงเก็บไว้ล่วงหน้า (คำทักทาย/ประกาศ) ตอนพูดจริงจะได้ทันที
const warmed = new Set();
function warmTts(text, lng) {
  if (PREVIEW) return;
  const url = ttsUrl(text, lng);
  if (warmed.has(url) || !window.fetch) return;
  warmed.add(url);
  fetch(url).then((r) => r.blob()).catch(() => warmed.delete(url));
}

// รายชื่อเสียงในเครื่องโหลดช้า — จำไว้ตั้งแต่โหลดเสร็จ จะได้ไม่พลาดเสียงผู้ชายตอนพูดครั้งแรก
let localVoices = [];
function loadVoices() { if ("speechSynthesis" in window) localVoices = window.speechSynthesis.getVoices(); }
loadVoices();
if ("speechSynthesis" in window) window.speechSynthesis.addEventListener("voiceschanged", loadVoices);

function speak(text, speakLang, onEnd) {
  if (PREVIEW) { if (onEnd) setTimeout(onEnd, 0); return; }
  stopSpeech();   // พูดได้ทีละอัน — อันเก่าจบ (เรียก onEnd ของมัน) ก่อนเริ่มอันใหม่
  const job = { ended: false, audio: null };
  job.finish = () => {
    if (job.ended) return;
    job.ended = true;
    if (ttsJob === job) ttsJob = null;
    if (onEnd) onEnd();
  };
  ttsJob = job;
  const local = () => {
    if (job.ended || job.local) return;   // กันเรียกซ้ำ (ถอดเสียง AI ออกแล้วอาจมี error ตามมาอีกรอบ)
    job.local = true;
    if (job.audio) { job.audio.pause(); job.audio.removeAttribute("src"); job.audio = null; }
    localSpeak(text, speakLang, job);
  };
  if (!window.Audio) { local(); return; }
  // เบราว์เซอร์เล่น MP3 ได้ตั้งแต่ท่อนแรกมาถึง ไม่ต้องรอเซิร์ฟเวอร์สร้างเสร็จทั้งประโยค
  const a = new Audio(ttsUrl(text, speakLang));
  job.audio = a;
  let started = false;
  const timer = setTimeout(() => { if (!started) local(); }, TTS_TIMEOUT_MS);
  a.addEventListener("playing", () => { started = true; clearTimeout(timer); });
  a.addEventListener("ended", () => { clearTimeout(timer); job.finish(); });
  a.addEventListener("error", () => { clearTimeout(timer); if (!started) local(); else job.finish(); });
  a.play().catch(() => { clearTimeout(timer); if (!started) local(); });   // บล็อกเสียงอัตโนมัติ → เสียงในเครื่อง
}

// เว้นวรรคเหมือนคนพูด (เหมือน tts_text.py ฝั่งเซิร์ฟเวอร์): หายใจตรงจบประโยค/ระหว่างวลียาว ๆ
// คำสั้น ๆ ที่ถูกเว้นวรรคแยกออกมา ต่อติดกันไป ไม่หยุดกลางวลี
const PHRASE_MIN = 8;
const IS_THAI = /[฀-๿]/;
function humanGaps(text) {
  return text.split("\n").map((l) => l.replace(/\s+/g, " ").trim()).filter(Boolean).map((line) =>
    line.replace(/\s+ๆ/g, "ๆ").replace(/(ครับ|นะ|จ้า|จ้ะ) (?=[฀-๿])/g, "$1|BR|").split("|BR|").map((part) => {
      let out = "", phrase = "";
      for (const tok of part.split(" ")) {
        if (!out) { out = phrase = tok; continue; }
        const end = out[out.length - 1];
        const join = IS_THAI.test(end) && end !== "ๆ" && IS_THAI.test(tok[0] || "");
        if (join && (phrase.length < PHRASE_MIN || tok.length < PHRASE_MIN)) { out += tok; phrase += tok; }
        else { out += " " + tok; phrase = tok; }
      }
      return out;
    }).join(" ")).join(" ");
}

function localSpeak(text, speakLang, job) {
  if (!("speechSynthesis" in window)) { job.finish(); return; }
  const code = T[speakLang].speech;
  const u = new SpeechSynthesisUtterance(speakLang === "th" ? humanGaps(text) : text);
  u.lang = code;
  const voices = (localVoices.length ? localVoices : window.speechSynthesis.getVoices())
    .filter((v) => v.lang && v.lang.toLowerCase().startsWith(code.slice(0, 2)));
  // หุ่นเป็นผู้ชาย: หาเสียงผู้ชายก่อน (Windows: Pattara / Edge: Niwat) — \bmale ไม่ติดคำว่า female
  const male = voices.find((v) => /ชาย|\bmale|\bman\b|pattara|niwat|david|guy|mark|ryan|christopher/i.test(v.name));
  if (male || voices[0]) u.voice = male || voices[0];
  u.rate = SPEECH_RATE;
  u.onend = job.finish;
  u.onerror = job.finish;
  window.speechSynthesis.speak(u);
}

// หยุดเสียงที่กำลังพูด/กำลังรอสร้าง ทันที (onEnd ของเสียงนั้นถูกเรียกตามปกติ)
function stopSpeech() {
  const job = ttsJob;
  ttsJob = null;
  if (job && job.audio) { job.audio.pause(); job.audio.removeAttribute("src"); job.audio.load(); }
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  if (job) job.finish();
}

// อ่านคำตอบ (แบบย่อ) + โชว์ปุ่มหยุดพูด — ถามข้อใหม่/กดไมค์/กดหยุด แล้วเสียงหยุดทันที
let answerTalking = false, answerGen = 0;
// exact = ข้อความนี้เป็นสรุปสำหรับพูดจาก AI แล้ว → พูดทั้งหมด ไม่ต้องย่อ/ตัด
function speakAnswer(text, lng, exact = false) {
  const g = ++answerGen;
  answerTalking = true; body.classList.add("speaking");
  speak(exact ? plainForSpeech(text) : speechSummary(text, lng), lng, () => {
    if (g !== answerGen) return;   // เสียงนี้ถูกเสียงใหม่แทนที่ไปแล้ว
    answerTalking = false; body.classList.remove("speaking");
    lastActive = Date.now();
    if (state === "answering") setState("idle");
  });
}
function stopAnswer() {
  if (answerTalking) stopSpeech();
}
$("stopTalk").addEventListener("click", stopAnswer);

// ---- ถาม-ตอบหลัก ----
const isEnglishText = (s) => !/[฀-๿]/.test(s) && (s.match(/[A-Za-z]/g) || []).length >= 3;
async function ask(question, opts = {}) {
  question = (question || "").trim();
  if (!question) { setState("idle"); return; }
  stopAnswer();   // ยังอ่านคำตอบเก่าอยู่ → หยุดก่อนถามข้อใหม่
  clearLive();    // ฟองตัวหนังสือสดระหว่างพูด → แทนด้วยคำถามจริง
  // ถามเป็นภาษาอังกฤษล้วน (ไม่มีตัวอักษรไทย) → ตอบและพูดเป็นภาษาอังกฤษ แม้ปุ่มภาษาอยู่ที่ไทย
  const askLang = isEnglishText(question) ? "en" : lang, myConvo = convo;
  const stale = () => myConvo !== convo;
  addMsg("user", question, { voice: !!opts.voice, qr: !!opts.qr });
  setState("thinking"); typing(true);
  const fail = (msg) => {
    if (stale()) return;
    typing(false);
    addMsg("bot", msg || t().sysErr, { warn: true });
    setState("error");
    setTimeout(() => setState("idle"), 2500);
  };
  try {
    const r = await fetch("/ask/stream", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, lang: askLang }),
    });
    if (!r.ok) {
      // โชว์สาเหตุจริงจากเซิร์ฟเวอร์ (เช่น ยังไม่ได้ตั้งค่า API key) จะได้แก้ถูกจุด
      const d = await r.json().catch(() => ({}));
      fail(d.error);
      return;
    }
    // อ่านคำตอบทีละบรรทัด JSON: {"t": ท่อนใหม่} … {"done": true, "image": …} หรือ {"error": …}
    const reader = r.body.getReader(), dec = new TextDecoder();
    let buf = "", tw = null, end = null, spokeEarly = false, say = "", lead = "";
    const bubble = () => {   // ท่อนแรกมาถึง (สรุปหรือคำตอบ): เลิกโชว์ shimmer เริ่มพิมพ์คำตอบ
      if (tw) return;
      typing(false); setState("answering"); checkNet();
      const m = document.createElement("div");
      m.className = "msg bot"; m.innerHTML = AVA + '<div class="a-body"></div>';
      chat.appendChild(m); tw = typewriter(m);
    };
    while (!end) {
      const { value, done } = await reader.read();
      if (stale()) { reader.cancel().catch(() => {}); return; }
      if (done) break;
      buf += dec.decode(value, { stream: true });
      let nl;
      while ((nl = buf.indexOf("\n")) >= 0) {
        const line = buf.slice(0, nl).trim(); buf = buf.slice(nl + 1);
        if (!line) continue;
        const msg = JSON.parse(line);
        if (msg.sp) {   // ประโยคสรุปทีละท่อนระหว่าง AI เขียน → ขึ้นจอทันที (เสียงรอสรุปครบ)
          bubble();
          lead += msg.sp; tw.setLead(lead);
        } else if (msg.t) {
          bubble();
          if (lead && !say) { lead = ""; tw.setLead(""); }   // สรุปยาวจนกลายเป็นคำตอบ (ไม่มีบรรทัดแยก) → ไม่โชว์ซ้ำ
          tw.push(msg.t);
          if (!spokeEarly) {   // ได้ช่วงต้นที่จะอ่านครบแล้ว → พูดเลยระหว่างตัวหนังสือยังไหล
            const early = earlySpeech(tw.text, askLang);
            if (early) { spokeEarly = true; speakAnswer(early, askLang); }
          }
        } else if (msg.say) {   // สรุปสำหรับพูด (ไม่โชว์บนจอ) มาก่อนคำตอบ → พูดเลย ไม่ต้องรอตัวหนังสือ
          say = msg.say;
          if (tw) { lead = say; tw.setLead(say); }   // ให้หัวคำตอบตรงกับประโยคที่พูดเป๊ะ
          if (!spokeEarly) { spokeEarly = true; speakAnswer(say, askLang, true); }
        } else if (msg.done || msg.error) { end = msg; break; }
      }
    }
    if (!tw) { fail(end && end.error); return; }          // พังก่อนได้สักคำ
    if (!(end && end.error) && !spokeEarly) speakAnswer(tw.text, askLang);
    const ok = !(end && end.error);   // ตอบไม่จบ ไม่ต้องขอดาว
    tw.finish({ image: (end && end.image) || null, photos: (end && end.photos) || [], rateQ: ok ? question : "", say }, () => {
      if (stale()) return;
      if (end && end.error) { addMsg("bot", t().sysErr, { warn: true }); if (!spokeEarly) speakAnswer(tw.text, askLang); }   // ขาดกลางทาง: อ่านส่วนที่ได้
    });
  } catch (e) {
    fail();
  }
}

// ---- ทักทาย: หน้าหุ่นยิ้ม (state greeting) + พูดคำทักทาย (+ แขนโบก ที่เซิร์ฟเวอร์) ----
// กล้องเห็นคนเดินมา → เซิร์ฟเวอร์ส่ง "greet" ทาง /events → ทักเต็ม (โบกแขนด้วย)
// ไม่มีใครแตะจอนานเกิน GREET_IDLE_MS แล้วมีคนแตะครั้งแรก → พูดทักอย่างเดียว ไม่ขยับแขน
// (กล้องเพิ่งทักไป = lastActive ใหม่ → แตะตามมาไม่ทักซ้ำ)
const GREET_IDLE_MS = 60 * 1000;   // ให้ตรงกับ GREET_IDLE_SECONDS ใน config.py
const GREET_MIN_MS = 3000;         // หน้ายิ้มค้างอย่างน้อยเท่ากับเวลาแขนโบก
let lastActive = -Infinity;        // เปิดเครื่องมา คนแรกที่แตะได้รับการทักเลย
let greeting = null;               // Promise ระหว่างกำลังทัก (ไมค์รอให้ทักเสร็จก่อน ไม่งั้นได้ยินเสียงตัวเอง)

// เตรียมเสียงคำทักทายไว้ตั้งแต่เปิดจอ (เซิร์ฟเวอร์เก็บไฟล์ไว้ ครั้งต่อไปได้ทันที)
setTimeout(() => warmTts(T.th.greet, "th"), 2000);

function greet(withArm = true) {
  if (PREVIEW || greeting || busy() || listening) return;
  lastActive = Date.now();
  setState("greeting");
  if (withArm) fetch("/greet", { method: "POST" }).catch(() => {});
  const spoken = new Promise((res) => speak(t().greet, lang, res));
  const minTime = new Promise((res) => setTimeout(res, GREET_MIN_MS));
  greeting = Promise.all([spoken, minTime]).then(() => {
    greeting = null;
    lastActive = Date.now();
    if (state === "greeting") setState("idle");
  });
}
function onActivity(e) {
  const quiet = Date.now() - lastActive > GREET_IDLE_MS;
  lastActive = Date.now();
  if (e && e.target.closest && e.target.closest('[data-action="newChat"]')) return;
  // แตะคลิปหน้ารอ ("แตะจอเพื่อถามหุ่นยนต์") = มีคนมาใหม่ → โบกทักเสมอ
  // (ดักแบบ capture จึงทำงานก่อน stopAttract — attractOn ยังเป็น true ตอนนี้)
  if (quiet || attractOn) greet(false);   // แตะจอ: พูดทักอย่างเดียว (แขนโบกเฉพาะตอนกล้องเห็นคน)
}
document.addEventListener("pointerdown", onActivity, true);
document.addEventListener("keydown", onActivity, true);

// ---- ไมค์ (STT) ----
// ใช้ Web Speech API ของเบราว์เซอร์ก่อน (Chrome/Edge บน Windows ใช้ได้)
// Chromium บน Pi ไม่มีคีย์บริการเสียงของ Google → error "network" ทุกครั้ง
// เจอแล้วสลับไปอัดเสียงเอง ส่งให้เซิร์ฟเวอร์ถอดเป็นข้อความ (POST /stt) แล้วใช้ทางนั้นตลอด
const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
const CAN_RECORD = !!(window.MediaRecorder && navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
let recog = null, listening = false, rec = null;
let useServerStt = !SR || store.get("serverStt") === "1";
// ---- ตัวหนังสือขึ้นสดระหว่างพูด: ฟองข้อความฝั่งผู้ใช้ (ขอบประ) อัปเดตตามที่ได้ยิน ----
let liveEl = null;
function liveStart() {
  if (PREVIEW) return;
  clearLive();
  liveEl = document.createElement("div");
  liveEl.className = "msg user live";
  liveEl.innerHTML = '<span class="mic-tag">' + t().liveHint + '</span><span class="live-text wait"></span>';
  liveEl.querySelector(".live-text").textContent = t().liveWait;
  chat.appendChild(liveEl); scrollDown();
}
function liveUpdate(text) {   // อัปเดตเฉพาะตอนฟองยังอยู่ (กดยกเลิก/คุยใหม่แล้ว ไม่สร้างขึ้นมาใหม่)
  if (!liveEl || !liveEl.isConnected || !text) return;
  const box = liveEl.querySelector(".live-text");
  box.textContent = text; box.classList.remove("wait");
  scrollDown();
}
function clearLive() { if (liveEl) liveEl.remove(); liveEl = null; }

function cancelMic() {   // เลิกฟัง ไม่ส่งเสียงที่อัดไว้
  clearLive();
  if (!listening) return;
  listening = false;
  if (rec) rec.finish(); else if (recog) recog.stop();
}
function noHear() { listening = false; clearLive(); addMsg("bot", t().noHear, { warn: true }); setState("idle"); }
function toggleMic() {
  if (listening) {   // กดซ้ำระหว่างฟัง = พูดจบแล้ว
    if (rec) rec.finish(); else { recog.stop(); listening = false; setState("idle"); }
    return;
  }
  if (busy()) return;
  if (greeting) { greeting.then(toggleMic); return; }   // ทักให้จบก่อน แล้วเริ่มฟังเอง
  stopSpeech();
  setState("listening"); listening = true;
  liveStart();
  if (useServerStt) { serverListen(); return; }
  recog.lang = t().speech;
  try { recog.start(); } catch (e) { listening = false; clearLive(); setState("idle"); }
}

// อัดเสียงจนคนพูดจบ (เงียบ ~1.2 วิ หลังเริ่มพูด) แล้วส่งให้เซิร์ฟเวอร์ถอดเป็นข้อความ
// ระหว่างพูด: ส่งเสียงช่วงที่พูดไปแล้วให้ถอดเป็นระยะ → ตัวหนังสือขึ้นตามที่พูด (ช้ากว่าเสียงจริง ~1–2 วิ ตามความเร็วเน็ต)
// พอหยุดพูด ถอดอีกรอบทันที — รอบนั้นได้ครบประโยคแล้ว ใช้ถามต่อได้เลย ไม่ต้องรอถอดใหม่ทั้งก้อน (ตอบไวขึ้น)
const STT_SILENCE_MS = 1200, STT_NO_SPEECH_MS = 6000, STT_MAX_MS = 12000;
const STT_LIVE = true;            // false = ปิดตัวหนังสือสด (ประหยัดโควตา Gemini — ถอดครั้งเดียวตอนพูดจบ)
const STT_LIVE_EVERY_MS = 1200;   // ถอดสดห่างกันอย่างน้อยเท่านี้ (ทีละคำขอ อันเก่ายังไม่เสร็จไม่ส่งใหม่)
const STT_TAIL_MS = 450;          // ผลถอดสดนับว่า "ครบประโยค" ถ้าเสียงที่ส่งไปเลยจุดพูดคำสุดท้ายไปอย่างน้อยเท่านี้
const STT_CHUNK_MS = 250;
async function serverListen() {
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia(
      { audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
  } catch (e) { console.warn("mic:", e); noHear(); return; }
  if (!listening) { stream.getTracks().forEach((tr) => tr.stop()); return; }
  const type = ["audio/webm;codecs=opus", "audio/ogg;codecs=opus", "audio/webm"]
    .find((m) => MediaRecorder.isTypeSupported(m)) || "";
  const mr = new MediaRecorder(stream, type ? { mimeType: type } : {});
  const chunks = [];
  let heard = false, done = false;
  const ctx = new (window.AudioContext || window.webkitAudioContext)();
  const an = ctx.createAnalyser(); an.fftSize = 1024;
  ctx.createMediaStreamSource(stream).connect(an);
  const buf = new Float32Array(an.fftSize);
  const t0 = performance.now();
  let floor = 0, lastLoud = t0;
  let mrT0 = t0, partial = null, lastPartialAt = 0;   // partial = ผลถอดสดล่าสุด {n, covers, text, promise}
  const mime = () => mr.mimeType || type || "audio/webm";
  const sendPartial = (now) => {
    const n = chunks.length;
    const p = { n, covers: mrT0 + n * STT_CHUNK_MS, text: null };
    p.promise = fetch("/stt?partial=1&lang=" + lang,
      { method: "POST", headers: { "Content-Type": mime() }, body: new Blob(chunks.slice(0, n), { type: mime() }) })
      .then((r) => (r.ok ? r.json() : {})).then((d) => (d && d.text) || "").catch(() => "")
      .then((txt) => { p.text = txt; if (partial === p) liveUpdate(txt); return txt; });
    partial = p; lastPartialAt = now;
  };
  const level = () => {
    an.getFloatTimeDomainData(buf);
    let s = 0; for (const v of buf) s += v * v;
    return Math.sqrt(s / buf.length);
  };
  const timer = setInterval(() => {
    const now = performance.now(), v = level();
    if (now - t0 < 300) { floor = Math.max(floor, v); return; }   // 0.3 วิแรก = วัดเสียงรบกวนในห้อง
    if (v > Math.max(0.02, floor * 2.5)) { heard = true; lastLoud = now; }
    if ((heard && now - lastLoud > STT_SILENCE_MS) || (!heard && now - t0 > STT_NO_SPEECH_MS) || now - t0 > STT_MAX_MS) { finish(); return; }
    if (STT_LIVE && heard && chunks.length && !(partial && partial.text === null)) {
      const fresh = !partial || chunks.length > partial.n + 1;
      const pausedNow = now - lastLoud > STT_TAIL_MS && (!partial || partial.covers < lastLoud + STT_TAIL_MS);
      if (fresh && (now - lastPartialAt > STT_LIVE_EVERY_MS || pausedNow)) sendPartial(now);
    }
  }, 50);
  function finish() {
    if (done) return; done = true;
    clearInterval(timer);
    if (mr.state !== "inactive") mr.stop(); else onStop();
  }
  function onStop() {
    stream.getTracks().forEach((tr) => tr.stop());
    ctx.close().catch(() => {});
    rec = null;
    if (!listening) return;            // ผู้ใช้กดยกเลิก/คุยใหม่ระหว่างฟัง
    listening = false;
    if (!heard) { noHear(); return; }
    const all = new Blob(chunks, { type: mime() });
    // ผลถอดสดรอบล่าสุดครอบคลุมจนพูดจบแล้ว → ใช้เลย (ยังไม่เสร็จก็รอมัน) ไม่ต้องถอดใหม่ทั้งก้อน
    if (partial && partial.covers >= lastLoud + STT_TAIL_MS) {
      setState("thinking");
      partial.promise.then((txt) => { if (state !== "thinking") return; if (txt) ask(txt, { voice: true }); else sendStt(all); });
      return;
    }
    sendStt(all);
  }
  mr.ondataavailable = (e) => { if (e.data && e.data.size) chunks.push(e.data); };
  mr.onstop = onStop;
  rec = { finish: () => { heard = true; finish(); } };   // กดไมค์ซ้ำ = พูดจบ ส่งเลย
  mrT0 = performance.now();
  mr.start(STT_CHUNK_MS);
}
async function sendStt(blob) {
  setState("thinking");
  try {
    const r = await fetch("/stt?lang=" + lang, { method: "POST", headers: { "Content-Type": blob.type }, body: blob });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) { clearLive(); addMsg("bot", d.error || t().sysErr, { warn: true }); setState("idle"); return; }
    if (!d.text) { noHear(); return; }
    ask(d.text, { voice: true });
  } catch (e) { clearLive(); addMsg("bot", t().sysErr, { warn: true }); setState("idle"); }
}

if (SR) {
  recog = new SR();
  recog.lang = t().speech; recog.interimResults = true; recog.maxAlternatives = 1;   // interim = ตัวหนังสือขึ้นสดระหว่างพูด
  recog.onresult = (e) => {
    let txt = "", final = false;
    for (const r of e.results) { txt += r[0].transcript; if (r.isFinal) final = true; }
    if (!final) { liveUpdate(txt); return; }
    listening = false; ask(txt, { voice: true });
  };
  recog.onerror = (e) => {
    // บริการเสียงของเบราว์เซอร์ใช้ไม่ได้ → สลับไปฟังผ่านเซิร์ฟเวอร์ แล้วฟังต่อเลยไม่ต้องกดใหม่
    if (CAN_RECORD && (e.error === "network" || e.error === "service-not-allowed")) {
      useServerStt = true; store.set("serverStt", "1");
      if (listening) serverListen();
      return;
    }
    noHear();
  };
  recog.onend = () => { if (!useServerStt) { listening = false; if (state === "listening") { clearLive(); setState("idle"); } } };
}
if ((SR || CAN_RECORD) && !PREVIEW) mic.addEventListener("click", toggleMic);
else if (!PREVIEW) mic.style.display = "none";

// ---- ป้ายสถานะเน็ต (มุมขวาบน): เน็ตดี / เน็ตช้า / ไม่มีเน็ต ----
// เซิร์ฟเวอร์วัดจากเครื่องหุ่นออกไปหา Google + เวลาที่ AI เริ่มตอบจริง (GET /net)
const NET_EVERY_MS = 15000;
var netEl = document.getElementById("net");   // var: applyLang ตอนเปิดจอเรียก showNet ก่อนบรรทัดนี้
var netLevel = "good", netBusy = false;
function showNet(level, ms) {
  if (!level) return;
  netLevel = level;
  if (!netEl) return;
  netEl.className = "net net-" + level;
  netEl.querySelector(".net-text").textContent = t()[{ good: "netGood", slow: "netSlow", down: "netDown" }[level]];
  if (ms !== undefined) netEl.title = ms == null ? "" : ms + " ms";
}
async function checkNet() {
  if (netBusy || document.hidden) return;
  netBusy = true;
  try {
    const r = await fetch("/net", { cache: "no-store" });
    const d = await r.json();
    showNet(["good", "slow", "down"].includes(d.level) ? d.level : "down", d.ms);
  } catch (e) { showNet("down", null); }   // ต่อเครื่องหุ่นไม่ได้เลย
  netBusy = false;
}
checkNet();
setInterval(checkNet, NET_EVERY_MS);
window.addEventListener("online", checkNet);
window.addEventListener("offline", () => showNet("down", null));

// ---- พิมพ์ ----
composer.addEventListener("submit", (e) => {
  e.preventDefault();
  if (busy()) return;
  const q = input.value; input.value = ""; composer.classList.remove("has-text");
  ask(q, { voice: false });
});
input.addEventListener("input", () => composer.classList.toggle("has-text", input.value.trim() !== ""));

// ---- เครื่องสแกน QR (USB แบบคีย์บอร์ด) ----
// เครื่องสแกน "พิมพ์" รหัสรัวมาก แล้วกด Enter เอง — คนพิมพ์ไม่เร็วขนาดนี้ จึงแยกออกจากการพิมพ์ปกติได้
// อ่านจากปุ่มจริงที่กด (e.code) ไม่ใช่ตัวอักษร (e.key) → เครื่องตั้งคีย์บอร์ดเป็นภาษาไทยอยู่ก็อ่านรหัสถูก
const SCAN_GAP_MS = 60, SCAN_MIN_LEN = 3;   // ห่างกันเกิน 60ms = ไม่ใช่เครื่องสแกน
const SCAN_PUNCT = { Minus: "-_", Equal: "=+", BracketLeft: "[{", BracketRight: "]}", Backslash: "\\|",
  Semicolon: ";:", Quote: "'\"", Backquote: "`~", Comma: ",<", Period: ".>", Slash: "/?", Space: "  ",
  NumpadSubtract: "--", NumpadAdd: "++", NumpadMultiply: "**", NumpadDivide: "//", NumpadDecimal: ".." };
function scanChar(code, shift, caps) {
  let m;
  if ((m = /^Key([A-Z])$/.exec(code))) return shift !== caps ? m[1] : m[1].toLowerCase();
  if ((m = /^Digit(\d)$/.exec(code))) return shift ? ")!@#$%^&*("[m[1]] : m[1];
  if ((m = /^Numpad(\d)$/.exec(code))) return m[1];
  const p = SCAN_PUNCT[code];
  return p ? p[shift ? 1 : 0] : "";
}
let scanBuf = "", scanLast = 0, scanSnap = null;
document.addEventListener("keydown", (e) => {
  const now = performance.now();
  if (now - scanLast > SCAN_GAP_MS || e.repeat) {   // เริ่มชุดใหม่: จำข้อความในช่องพิมพ์ไว้ก่อนรหัสจะไหลเข้าไป
    scanBuf = "";
    scanSnap = document.activeElement === input ? input.value : null;
  }
  scanLast = now;
  if (e.code === "Enter" || e.code === "NumpadEnter" || e.key === "Enter") {
    const code = scanBuf; scanBuf = "";
    if (code.length < SCAN_MIN_LEN) return;   // Enter ของคนพิมพ์ → ส่งคำถามตามปกติ
    e.preventDefault(); e.stopImmediatePropagation();
    if (scanSnap !== null) { input.value = scanSnap; composer.classList.toggle("has-text", scanSnap.trim() !== ""); }
    onScan(code.trim());
    return;
  }
  if (e.ctrlKey || e.altKey || e.metaKey || e.isComposing) { scanBuf = ""; return; }
  scanBuf += scanChar(e.code, e.shiftKey, !!(e.getModifierState && e.getModifierState("CapsLock")));
}, true);

// รหัสใน qr_codes.json → ส่งเป็นคำถามให้ AI (ได้รูป/แผนผังเหมือนถามเอง) หรือพูดคำตอบตายตัวเลย
function onScan(code) {
  if (openLoginQr(code)) return;   // บัตร QR เข้าระบบคนดี → เปิดระบบเข้าบัญชีคนนั้น
  if (attractOn) stopAttract();
  closeTour();
  if (busy() || announcing) return;
  cancelMic();
  fetch("/qr?code=" + encodeURIComponent(code) + "&lang=" + lang)
    .then((r) => (r.ok ? r.json() : null))
    .then((d) => {
      // ไม่รู้จักรหัส: โชว์รหัสเป็นข้อความผู้ใช้ด้วย — จอแนวตั้งสลับไปหน้าแชทเมื่อมีข้อความผู้ใช้ (สแกนจากหน้าแรกจะได้เห็นผล)
      if (!d) { stopAnswer(); addMsg("user", code, { qr: true }); addMsg("bot", t().qrUnknown, { warn: true }); return; }
      if (d.question) { ask(d.question, { qr: true }); return; }
      stopAnswer();
      addMsg("user", d.label, { qr: true });
      addMsg("bot", d.answer);
      setState("answering"); speakAnswer(d.answer, lang);
    })
    .catch(() => addMsg("bot", t().sysErr, { warn: true }));
}

// เริ่มคุยใหม่: ล้างแชท (คนต่อไปไม่เห็นบทสนทนาคนก่อน) ฝั่งซ้ายกลับหน้าข่าว แล้วขึ้นคำทักทายของหุ่น (ไม่พูด)
function newChat() {
  cancelMic();
  stopSpeech();
  convo++;
  chat.innerHTML = "";
  Board.home();
  const intro = addMsg("bot", t().intro);
  const tools = intro.querySelector(".tools");
  if (tools) tools.remove();
  setState("idle");
}

// ---- เมนูที่เที่ยว/ของฝาก: กดไล่ หมวด → รายชื่อ → รายละเอียด (ข้อมูลจาก /menu โหลดครั้งเดียว ไม่เรียก AI) ----
let menuData = null;
const loadMenu = () => fetch("/menu").then((r) => (r.ok ? r.json() : null)).then((d) => { menuData = d; }).catch(() => {});
loadMenu();
const pick = (o) => (o && (o[lang] || o.th)) || "";   // ชื่อตามภาษา (ไม่มีอังกฤษ → ไทย)
const L = (o) => escapeHtml(pick(o));

// เมนูขึ้นที่แผงซ้าย: หมวด → รายชื่อ → รายละเอียด (ปุ่มย้อนกลับอยู่ท้ายแผง)
function menuStep(label, html, back, sub) {
  Board.show("menu", html + (back ? `<div class="menu-nav"><button type="button" class="back" ${back}>← ${t().back}</button></div>` : ""),
    label, sub || "", "☰");
}
const district = (d) => (d ? `📍 ${t().districtPre}${escapeHtml(d)}` : "");

// หุ่นพูดแนะนำสถานที่ (เปิดรายละเอียดในเมนู / กด 🔊 ฟังอีกครั้ง)
let lastPlace = null;
function speakPlace(it) {
  lastPlace = it || lastPlace;
  if (!lastPlace) return;
  const p = lastPlace;
  const text = [pick(p.name), p.district ? `อำเภอ${p.district}` : "", p.highlight,
    p.hours ? `เปิด ${p.hours}` : "",
    p.distance ? `${t().fromCollege} ${p.distance}` : "", p.map ? t().scanMapSay : ""].filter(Boolean).join(" ");
  setState("answering");
  speakAnswer(text, "th");
}
function openMenu(b) {
  let [sec, i, j] = (b.dataset.menu || b.dataset.menuCat || b.dataset.menuItem).split(":");
  const s = menuData && menuData[sec];
  if (!s || !s.categories.length) return false;
  const single = s.categories.length === 1;   // หมวดเดียว (เช่น ที่พัก) → ข้ามหน้าเลือกหมวด ไปรายชื่อเลย
  if (i === undefined && single) i = "0";
  if (i === undefined) {
    menuStep(pick(s.label), '<div class="menu-grid">' +
      s.categories.map((c, k) => `<button type="button" class="menu-btn" data-menu-cat="${sec}:${k}"><em>${c.icon}</em><span>${L(c.label)}</span></button>`).join("") +
      "</div>", 'data-action="allMenu"', t().menuPick);
    return true;
  }
  const c = s.categories[i];
  if (j === undefined) {
    menuStep(`${c.icon} ${pick(single ? s.label : c.label)}`, '<div class="menu-list">' +
      c.items.map((it, k) => `<button type="button" class="menu-item" data-menu-item="${sec}:${i}:${k}">` +
        (it.photo ? `<img src="${it.photo}" alt="">` : `<span class="m-icon">${c.icon}</span>`) +
        `<span><b>${L(it.name)}</b><small>${district(it.district)}</small></span></button>`).join("") +
      "</div>", single ? 'data-action="allMenu"' : `data-menu="${sec}"`, t().menuItems);
    return true;
  }
  const it = c.items[j];
  // ที่เที่ยว/วัด: QR เปิด Google Maps (สแกนแล้วกดนำทางในมือถือ) + หุ่นพูดชื่อ จุดเด่น ระยะทาง
  const code = it.map ? qrSvg(it.map) : "";
  menuStep(pick(it.name), '<div class="place-card">' +
    (it.photo ? `<img class="place-photo" src="${it.photo}" alt="${L(it.name)}">` : `<div class="m-icon">${c.icon}</div>`) +
    `<div><h3>${L(it.name)}</h3><small>${district(it.district)}</small>` +
    (it.highlight ? `<p>${escapeHtml(it.highlight)}</p>` : "") +
    (it.distance ? `<p class="dist">🚗 ${t().fromCollege} ${escapeHtml(it.distance)}</p>` : "") +
    // ร้านอาหาร/ตลาด: เวลาเปิด โทร ที่อยู่ (มีเท่าไหร่โชว์เท่านั้น)
    (it.hours ? `<p class="dist">⏰ ${t().openHours} ${escapeHtml(it.hours)}</p>` : "") +
    (it.checkin ? `<p class="dist">🔑 ${escapeHtml(it.checkin)}</p>` : "") +
    (it.price ? `<p class="dist">💰 ${t().price} ${escapeHtml(it.price)}</p>` : "") +
    (it.phone ? `<p class="dist">📞 ${t().tel} ${escapeHtml(it.phone)}</p>` : "") +
    (it.address ? `<p class="dist">🏠 ${escapeHtml(it.address)}</p>` : "") +
    (code ? `<div class="place-qr">${code}<span><b>${t().scanMap}</b><small>${t().scanMapSub}</small></span></div>` : "") +
    `<button type="button" class="tour-btn" data-action="placeSpeak">🔊 ${t().replay}</button>` +
    "</div></div>", `data-menu-cat="${sec}:${i}"`, pick(c.label));
  speakPlace(it);
  return true;
}

document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-q], [data-action], [data-menu], [data-menu-cat], [data-menu-item]");
  if (!b) return;
  const action = b.dataset.action;
  if (action === "newChat") { newChat(); return; }
  if (action === "closeTour") { closeTour(); return; }
  if (action === "boardHome") { Board.home(); return; }
  if (action === "allMenu") { showAllMenu(); return; }
  if (action === "placeSpeak") { if (!busy()) speakPlace(); return; }
  if (busy()) return;   // กันแตะรัวระหว่างหุ่นกำลังคิด/พูด
  if (b.dataset.menu || b.dataset.menuCat || b.dataset.menuItem) {
    // เมนูยังไม่มา (โหลดไม่ทัน/เคยพัง) → ลองโหลดใหม่ก่อน ถ้ายังไม่ได้จริง ๆ ชิปค่อยตกไปถาม AI แบบเดิม
    (menuData ? Promise.resolve() : loadMenu()).then(() => {
      if (!openMenu(b) && b.dataset.q && !busy()) askChip(b);
    });
    return;
  }
  if (action === "showMap") { showMap(); return; }
  if (action === "showPrograms") { showPrograms(); return; }
  if (action === "showProgram") { showProgram(PROGRAMS[+b.dataset.i]); return; }
  if (action === "showStaff") { (menuData ? Promise.resolve() : loadMenu()).then(() => showStaff(b.dataset.g)); return; }
  if (action === "showDirectors") { (menuData ? Promise.resolve() : loadMenu()).then(() => showDirectors(b.dataset.prov)); return; }
  if (action === "showGuide") { addMsg("bot", t()[b.dataset.msg] || "", { image: b.dataset.img, noTour: true, imageName: b.textContent.trim() }); return; }   // คู่มือเป็นรูป → ขึ้นแผงซ้ายเหมือนแผนผัง
  if (action === "campusTour") { openTour(); return; }
  // ปฏิทินแนะแนว / คลังภาพ / แบบประเมิน และปุ่มข้างในแผง (extras.js)
  if (action && window.Extras && Extras[action]) { Extras[action](b); return; }
  if (action) return;   // ปุ่มคำสั่งที่ไม่รู้จัก ไม่ส่งชื่อปุ่มไปถาม AI
  askChip(b);
});
function showAllMenu() {
  Board.show("menu", $("allMenuTpl").innerHTML, t().allMenuTitle, t().allMenuSub, "☰");
  $("boardBody").querySelectorAll("[data-t]").forEach((e) => { if (t()[e.dataset.t]) e.innerHTML = t()[e.dataset.t]; });
}
// ข้อมูลผู้บริหารอาชีวศึกษาภาคกลาง: เลือกจังหวัด → รายชื่อพร้อมรูป → แตะท่านไหน ถาม AI (คำตอบขึ้นรูปท่านทางซ้ายเอง)
function showDirectors(prov) {
  const groups = (menuData && menuData.director_groups) || [];
  if (!groups.length) {   // เซิร์ฟเวอร์รุ่นเก่า: มีแต่สระบุรี
    const list = (menuData && menuData.directors) || [];
    if (list.length) dirList(list, t().directorsTitle, "");
    return;
  }
  const g = prov !== undefined && groups[+prov];
  if (!g) {
    menuStep(t().directorsTitle, '<div class="menu-grid">' + groups.map((x, k) =>
      `<button type="button" class="menu-btn" data-action="showDirectors" data-prov="${k}"><em>👔</em>` +
      `<span>${escapeHtml(x.province)}<small>${x.items.length} ${t().dirCount}</small></span></button>`).join("") +
      "</div>", "", t().directorsPick);
    return;
  }
  dirList(g.items, g.title || `${t().directorsProv}${g.province}`, 'data-action="showDirectors"');
}
// บุคลากรวิทยาลัย: เลือกกลุ่ม (ผู้บริหาร / แผนกวิชา / เจ้าหน้าที่) → รายชื่อพร้อมรูป → แตะคน ถาม AI (คำตอบขึ้นรูปคนนั้นทางซ้ายเอง)
function showStaff(gi) {
  const groups = (menuData && menuData.staff_groups) || [];
  if (!groups.length) return;
  const g = gi !== undefined && groups[+gi];
  const label = (x) => (x.is_dept ? t().staffDept : "") + x.name;
  if (!g) {
    menuStep(t().staffTitle, '<div class="menu-grid">' + groups.map((x, k) =>
      `<button type="button" class="menu-btn" data-action="showStaff" data-g="${k}"><em>${x.items.length}</em>` +
      `<span>${escapeHtml(label(x))}<small>${x.items.length} ${t().dirCount}</small></span></button>`).join("") +
      "</div>", "", t().staffPick);
    return;
  }
  menuStep(label(g), '<div class="menu-list">' + g.items.map((d) =>
    `<button type="button" class="menu-item" data-q="${escapeHtml(d.q.th)}" data-q-en="${escapeHtml(d.q.en)}">` +
    `<img class="person" src="${d.photo}" alt=""><span><b>${L(d.name)}</b><small>${L(d.role)}</small></span></button>`).join("") +
    "</div>", 'data-action="showStaff"', t().staffSub);
}
// ---- แนะนำสาขาวิชา: ป้ายแนะนำแผนกวิชา (static/programs/<slug>.jpg, รูปย่อ <slug>_s.jpg) ----
// [slug, ชื่อไทย, ชื่ออังกฤษ, สาขาแต่ละระดับ (ตาม หลักสูตรที่เปิดสอน ใน college_data.json)]
const PROGRAMS = [
  ["auto", "ช่างยนต์", "Automotive Mechanics", "ปวช. ช่างยนต์ · ปวส. เทคนิคเครื่องกล"],
  ["ev", "ยานยนต์ไฟฟ้า", "Electric Vehicle Technology", "ปวช. ยานยนต์ไฟฟ้า · ปวส. เทคนิคยานยนต์ไฟฟ้า"],
  ["machine", "ช่างกลโรงงาน", "Factory Mechanics & Production", "ปวช. ช่างกลโรงงาน · ปวส. เทคนิคการผลิต"],
  ["welding", "ช่างเชื่อมโลหะ", "Welding", "ปวช. ช่างเชื่อมโลหะ · ปวส. เทคนิคโลหะ"],
  ["electrical", "ช่างไฟฟ้ากำลัง", "Electrical Power", "ปวช. ช่างไฟฟ้ากำลัง · ปวส. ไฟฟ้า"],
  ["electronics", "เทคโนโลยีอิเล็กทรอนิกส์", "Electronics Technology", "ปวช. ช่างอิเล็กทรอนิกส์ · ปวส. อิเล็กทรอนิกส์"],
  ["mecha", "เมคคาทรอนิกส์และหุ่นยนต์", "Mechatronics & Robotics", "ปวช. เมคคาทรอนิกส์ · ปวส. เมคคาทรอนิกส์และหุ่นยนต์"],
  ["industrial", "เทคนิคอุตสาหกรรม", "Industrial Technician", "ปวช. ช่างซ่อมบำรุง · ปวส. เทคนิคอุตสาหกรรม"],
  ["computer", "เทคโนโลยีคอมพิวเตอร์", "Computer Technology", "ปวช. ช่างเทคนิคคอมพิวเตอร์ · ปวส. เทคโนโลยีคอมพิวเตอร์"],
  ["it", "เทคโนโลยีสารสนเทศ", "Information Technology", "ปวช. · ปวส. เทคโนโลยีสารสนเทศ"],
  ["dbt", "เทคโนโลยีธุรกิจดิจิทัล", "Digital Business Technology", "ปวช. คอมพิวเตอร์ธุรกิจ · ปวส. เทคโนโลยีธุรกิจดิจิทัล"],
  ["accounting", "การบัญชี", "Accounting", "ปวช. · ปวส. การบัญชี"],
  ["marketing", "การตลาด", "Marketing", "ปวช. · ปวส. การตลาด"],
];
function showPrograms() {
  const en = lang === "en";
  menuStep(t().programsTitle, '<div class="menu-list programs">' + PROGRAMS.map(([slug, th, eng, lv], i) =>
    `<button type="button" class="menu-item" data-action="showProgram" data-i="${i}">` +
    `<img class="sign" src="/static/programs/${slug}_s.jpg" alt=""><span><b>${escapeHtml(en ? eng : th)}</b><small>${escapeHtml(en ? "Vocational Certificate · Diploma" : lv)}</small></span></button>`).join("") +
    "</div>", "", t().programsSub);
}
function showProgram(p) {
  if (!p) return;
  const name = lang === "en" ? p[2] : p[1];
  const msg = t().programMsg.replace("{name}", name);
  addMsg("user", (lang === "en" ? "" : "แผนกวิชา") + name);
  addMsg("bot", msg, { image: `/static/programs/${p[0]}.jpg`, noTour: true, imageName: name });
  if (!busy()) { setState("answering"); speakAnswer(msg, lang, true); }
}
function dirList(list, title, back) {
  menuStep(title, '<div class="menu-list">' + list.map((d) =>
    `<button type="button" class="menu-item" data-q="${escapeHtml(d.q.th)}" data-q-en="${escapeHtml(d.q.en)}">` +
    `<img class="person" src="${d.photo}" alt=""><span><b>${L(d.name)}</b><small>${L(d.role)}</small></span></button>`).join("") +
    "</div>", back, t().directorsSub);
}
function askChip(b) {
  const q = (lang === "en" && b.dataset.qEn) || b.dataset.q || b.textContent.trim();
  ask(q, { voice: false });   // data-q = คำถามเต็ม, ป้ายบนปุ่มย่อให้สั้น
}


// ---- แนะนำสถานที่วิทยาลัย: ทัวร์ 3 มิติ (static/campus_tour.html) เต็มจอ — โหลดตอนเปิด ปิดแล้วทิ้ง (คืนหน่วยความจำ WebGL) ----
const TOUR_SRC = "/static/campus_tour.html", TOUR_IDLE_MS = 5 * 60 * 1000;
const tourEl = $("tourView"), tourFrame = tourEl.querySelector("iframe");
// ใช้เปิดลิงก์ในคำตอบด้วย (เช่น ฟอร์มสมัครเรียนออนไลน์) — เว็บนอกดักการแตะใน iframe ไม่ได้ (คนละ origin)
// เลยให้เวลานานกว่าก่อนกลับโหมดรอ จะได้กรอกฟอร์มทัน
const EXTERNAL_IDLE_MS = 15 * 60 * 1000;
// ระบบที่นักเรียนเข้าด้วยบัตร QR ที่หุ่น (QR = ลิงก์เข้าระบบ) — ใช้เครื่องร่วมกัน จึงต้อง:
// เปิดจากปุ่มหน้าแรก = ออกจากระบบคนก่อนก่อน, ปิดหน้า = สั่งออกจากระบบ, ไม่มีใครแตะสั้น ๆ ก็ปิดเอง
const LOGIN_SITES = [{
  base: "https://thaluangcementhaianusorn.github.io/TLDee/",   // ระบบคนดี (TLDee)
  qr: /#\/q\/[^\/\s?#]+\/[0-9a-fA-F]{12}/,                     // แบบเดียวกับ parseQrLogin ของ TLDee
  out: "#/out",                                                  // หน้าออกจากระบบของ TLDee
  idleMs: 2 * 60 * 1000,
}];
const loginSite = (url) => LOGIN_SITES.find((s) => String(url || "").startsWith(s.base));
let tourOpen = false, tourIdleMs = TOUR_IDLE_MS;
function openTour(src = TOUR_SRC) {
  if (tourOpen) return;
  cancelMic();
  stopSpeech();
  tourOpen = true; idleSince = Date.now();
  const site = loginSite(src);
  if (site && !site.qr.test(src)) src = site.base + site.out;   // ปุ่มหน้าแรก → เริ่มจากยังไม่เข้าระบบเสมอ
  tourIdleMs = src === TOUR_SRC ? TOUR_IDLE_MS : site ? site.idleMs : EXTERNAL_IDLE_MS;
  tourFrame.src = src;
  tourEl.classList.add("open");
}
// สแกนบัตร QR เข้าระบบ: เปิดหน้าระบบ (หรือสลับคน ถ้าเปิดอยู่แล้ว) — ใช้แค่ส่วน #/q/... กับที่อยู่ที่รู้จัก ไม่เปิดเว็บอื่นตาม QR
function openLoginQr(code) {
  const site = LOGIN_SITES.find((s) => s.qr.test(code));
  if (!site) return false;
  const url = site.base + code.match(site.qr)[0];
  if (attractOn) stopAttract();
  if (tourOpen && loginSite(tourFrame.src) === site) { tourFrame.src = url; idleSince = Date.now(); return true; }
  closeTour();
  openTour(url);
  return true;
}
// แตะในเว็บระบบ (คนละ origin) หน้านี้มองไม่เห็น แต่โฟกัสย้ายเข้า iframe → นับว่ามีคนใช้ แล้วดึงโฟกัสกลับ
// ไม่งั้นเครื่องสแกนจะ "พิมพ์" รหัสคนถัดไปลงเว็บนั้นแทนหน้าหุ่น (คีย์บอร์ดบนจอก็พิมพ์ลงเว็บที่ฝังไม่ได้อยู่แล้ว)
window.addEventListener("blur", () => {
  if (!tourOpen || !loginSite(tourFrame.src)) return;
  idleSince = Date.now();
  setTimeout(() => { if (document.activeElement === tourFrame) tourEl.focus({ preventScroll: true }); }, 50);
});
tourEl.tabIndex = -1;
function closeTour() {
  if (!tourOpen) return;
  tourOpen = false; idleSince = Date.now();
  tourEl.classList.remove("open");
  const site = loginSite(tourFrame.src);
  if (site) {   // ออกจากระบบให้ก่อน (โหลดหน้า #/out ซ่อนไว้) แล้วค่อยทิ้งหน้า
    tourFrame.src = site.base + site.out;
    setTimeout(() => { if (!tourOpen) tourFrame.src = "about:blank"; }, 8000);
  } else tourFrame.src = "about:blank";
  stopSpeech();   // ปิดทัวร์ตอนหุ่นยังพูดชื่อสถานที่อยู่ → หยุดด้วย
}
// แตะ/ลากในทัวร์ไม่ถึง document หน้านี้ → ดักใน iframe เองเพื่อนับว่ายังมีคนใช้อยู่ (ไฟล์เดียวกัน origin เดียวกัน)
tourFrame.addEventListener("load", () => {
  try {
    const d = tourFrame.contentDocument;
    if (d) ["pointerdown", "wheel", "keydown"].forEach((ev) => d.addEventListener(ev, () => { idleSince = Date.now(); }, { capture: true, passive: true }));
  } catch (e) {}
});

// ---- lightbox ----
const lightbox = $("lightbox");
lightbox.addEventListener("click", () => lightbox.classList.remove("open"));
chat.addEventListener("click", (e) => {
  const link = e.target.closest("[data-open-url]");
  if (link) { e.preventDefault(); openTour(link.dataset.openUrl); return; }
  const star = e.target.closest("[data-stars]");
  if (star) { sendRating(star); return; }
  const see = e.target.closest("[data-pics]");
  if (see) { try { showPictures(JSON.parse(see.dataset.pics)); } catch (err) {} }
});
$("boardBody").addEventListener("click", (e) => {
  if (e.target.matches(".board-img, .place-photo")) {
    lightbox.querySelector("img").src = e.target.src;
    lightbox.classList.add("open");
  }
});

// แตะการ์ดข่าว (news.js) → หุ่นอ่านหัวข้อ + รายละเอียด และขึ้นในแชทด้วย
window.addEventListener("news-read", (e) => {
  const n = e.detail;
  if (!n || busy() || announcing) return;
  cancelMic();
  stopAnswer();
  const text = `**${n.title}**` + (n.subtitle ? "\n" + n.subtitle : "") + (n.detail ? "\n" + n.detail : "") +
    (n.link ? "\n[" + t().openLink + "](" + n.link + ")" : "");
  addMsg("user", t().newsTag + " " + n.title);
  addMsg("bot", text);
  if (n.image_url) showPictures([{ src: n.image_url, name: n.title, caption: "" }]);   // รูป/โปสเตอร์ขึ้นใหญ่ฝั่งซ้าย แตะอีกทีขยายเต็มจอ
  setState("answering");
  speakAnswer(text, "th");   // ครูเขียนข่าวเป็นภาษาไทย — อ่านด้วยเสียงไทยเสมอ (จออังกฤษก็ตาม)
});

applyLang(lang);   // ตั้งภาษา + ส่งสถานะ idle ไปเซิร์ฟเวอร์

// ---- GPIO button via SSE ----
const evtSrc = PREVIEW ? {} : new EventSource("/events");
evtSrc.onmessage = (e) => {
  if (e.data === "mic-start" && !listening && !busy()) { stopAttract(); closeTour(); onActivity(); toggleMic(); }
  if (e.data === "greet") {   // กล้องเห็นคนเดินมา → ทักพร้อมโบกแขน
    stopAttract();
    // กำลังพูดทักจากการแตะจออยู่ (แตะพร้อมเดินเข้ามา) → โบกแขนตามอย่างเดียว ไม่พูดซ้ำ
    if (greeting && !PREVIEW) fetch("/greet", { method: "POST" }).catch(() => {});
    else greet(true);
  }
};

// ---- โหมดรอ: ไม่มีใครใช้นาน → เปิดวิดีโอวนเต็มจอ, แตะจอ/เซนเซอร์เจอคน → กลับหน้าถามตอบ (เริ่มคุยใหม่) ----
// วิดีโอมาจาก /attract (ไฟล์ใน web/static/videos/) ไม่มีวิดีโอ = โชว์ตราวิทยาลัยแทน
const attractEl = $("attract"), video = attractEl.querySelector("video");
let attractCfg = { videos: [], after: 60 }, attractOn = false, vidIdx = 0, vidFails = 0;
fetch("/attract").then((r) => (r.ok ? r.json() : null)).then((d) => { if (d) attractCfg = d; }).catch(() => {});

// จอว่างนาน → วิดีโอหน้ารอเล่นวน (หลายคลิปเล่นต่อกัน) จนกว่าจะมีคนแตะจอ
const ATTRACT_VOLUME = 0.35;   // เสียงวิดีโอหน้ารอ (0–1) — เบากว่าเสียงหุ่นพูด
function playVideo() {
  const list = attractCfg.videos || [];
  if (!list.length || vidFails >= list.length) { stopAttract(); return; }
  video.src = list[vidIdx % list.length];
  video.loop = list.length === 1;
  video.muted = false;
  video.volume = ATTRACT_VOLUME;
  // เบราว์เซอร์บางตัวห้ามเล่นมีเสียงเอง (บน Pi ตั้ง kiosk ให้เล่นได้แล้ว) → ลองแบบเงียบแทน
  video.play().catch(() => { video.muted = true; video.play().catch(() => {}); });
}
video.addEventListener("ended", () => { vidIdx++; playVideo(); });
video.addEventListener("timeupdate", () => {
  if (video.duration) $("vidProg").style.transform = `scaleX(${video.currentTime / video.duration})`;   // transform ไม่ต้องจัดหน้าใหม่
});
video.addEventListener("error", () => { if (!attractOn) return; vidFails++; vidIdx++; playVideo(); });
video.addEventListener("playing", () => { vidFails = 0; });

function startAttract() {
  if (attractOn || PREVIEW || !(attractCfg.videos || []).length) return;
  attractOn = true; vidFails = 0;
  attractEl.classList.add("open");
  playVideo();
}
function stopAttract() {
  if (!attractOn) return;
  attractOn = false;
  attractEl.classList.remove("open");
  video.pause();
  idleSince = Date.now();
}
// แตะจอ: ปิดวิดีโอ (onActivity ที่ดักไว้ข้างบนจะทักทายให้เอง ถ้าเงียบมานานพอ)
attractEl.addEventListener("click", stopAttract);
document.addEventListener("pointerdown", () => { idleSince = Date.now(); }, true);
document.addEventListener("keydown", () => { idleSince = Date.now(); }, true);
let cleared = true;   // คุยแล้วว่างนาน → ล้างแชทครั้งเดียว (ไม่ล้างซ้ำทุก 2 วิ)
document.addEventListener("pointerdown", () => { cleared = false; }, true);
setInterval(() => {
  if (attractOn || state !== "idle" || listening || greeting || announcing) return;
  // เปิดทัวร์ทิ้งไว้: ให้เวลานานกว่าปกติ (ทัวร์อัตโนมัติยาว ~3-4 นาที) แล้วค่อยปิด
  const after = (attractCfg.after || 60) * 1000, limit = tourOpen ? Math.max(after, tourIdleMs) : after;
  if (Date.now() - idleSince > limit) {
    closeTour();
    if (!cleared) { newChat(); cleared = true; }   // คนต่อไปเริ่มหน้าใหม่ ไม่เห็นบทสนทนาของคนก่อน
    startAttract();
  }
}, 2000);

// ---- ประกาศตามเวลา: ถามเซิร์ฟเวอร์ทุก 15 วิ ว่ามีประกาศถึงเวลาไหม (ตั้งใน robot/announcements.json) ----
// ถ้าหุ่นกำลังคุยกับคนอยู่ รอให้ตอบจบก่อนค่อยประกาศ (รอเกิน 5 นาทีแล้วข้ามไป)
const ANN_STALE_MS = 5 * 60 * 1000, ANN_MIN_MS = 6000;
const annEl = $("announce");
let annDone;
try { annDone = new Set(JSON.parse(store.get("annDone") || "[]")); } catch (e) { annDone = new Set(); }
const annQueue = [];
let announcing = false;

function pollAnnouncements() {
  if (PREVIEW) return;
  fetch("/announcements/due").then((r) => (r.ok ? r.json() : null)).then((d) => {
    for (const a of (d && d.due) || []) {
      if (annDone.has(a.id) || annQueue.some((q) => q.id === a.id)) continue;
      annQueue.push({ ...a, at: Date.now() });
      warmTts(plainForSpeech(a.text), "th");   // เตรียมเสียงประกาศไว้ก่อน
    }
    runAnnouncements();
  }).catch(() => {});
}
function runAnnouncements() {
  if (announcing || !annQueue.length) return;
  if (busy() || listening || greeting) { setTimeout(runAnnouncements, 3000); return; }
  const a = annQueue.shift();
  annDone.add(a.id);
  store.set("annDone", JSON.stringify([...annDone].slice(-50)));
  if (Date.now() - a.at > ANN_STALE_MS) { runAnnouncements(); return; }
  const useEn = lang === "en" && a.text_en;
  const text = useEn ? a.text_en : a.text;
  announcing = true;
  if (attractOn) video.pause();
  $("announceText").textContent = text;
  annEl.classList.add("open");
  setState("answering");   // หน้าหุ่นขยับปากตอนประกาศ
  const spoken = new Promise((res) => speak(plainForSpeech(text), useEn ? "en" : "th", res));
  const minTime = new Promise((res) => setTimeout(res, ANN_MIN_MS));
  Promise.all([spoken, minTime]).then(() => {
    annEl.classList.remove("open");
    announcing = false;
    setState("idle");
    if (attractOn) video.play().catch(() => {});
    runAnnouncements();
  });
}
pollAnnouncements();
setInterval(pollAnnouncements, 15000);

newChat();   // เปิดหน้ามา: แชทมีคำทักทาย ฝั่งซ้ายเป็นหน้าข่าว

// ---- แตะ QR ที่ไหนก็ได้บนจอ → ขยายใหญ่กลางจอ ให้สแกนจากโทรศัพท์ง่าย (แตะอีกครั้งเพื่อปิด) ----
// QR ในคำตอบ (.link-qr) · QR เว็บวิทยาลัยท้ายจอ (#siteQr) · QR บนแถบหน้าเว็บ (#pvWebQr) · QR เว็บที่เปิดซ้อนไม่ได้ (#pvQrBox)
const QR_ZOOM_SEL = ".link-qr, #siteQr, #pvWebQr, #pvQrBox";
(function setupQrZoom() {
  const css = document.createElement("style");
  css.textContent =
    "#qrZoom{position:fixed;inset:0;z-index:9999;display:none;align-items:center;justify-content:center;flex-direction:column;gap:28px;" +
    "background:rgba(6,14,38,.9);cursor:pointer}" +
    "#qrZoom.on{display:flex;animation:qrz-in .22s cubic-bezier(.2,.8,.2,1)}" +
    "#qrZoom .box{background:#fff;border-radius:32px;padding:28px;box-shadow:0 30px 80px -20px rgba(0,0,0,.6)}" +
    "#qrZoom .box svg{display:block;width:min(78vw,78vh,860px);height:auto;aspect-ratio:1}" +
    "#qrZoom p{color:#fff;font-size:34px;text-align:center;max-width:80vw;line-height:1.35}" +
    "#qrZoom p small{display:block;font-size:24px;opacity:.75;margin-top:8px}" +
    "@keyframes qrz-in{from{opacity:0;transform:scale(.96)}to{opacity:1;transform:none}}" +
    QR_ZOOM_SEL.split(", ").map((s) => s + " svg").join(",") + "{cursor:zoom-in}";
  document.head.append(css);
  const el = document.createElement("div");
  el.id = "qrZoom"; el.setAttribute("role", "dialog"); el.setAttribute("aria-label", "QR code");
  document.body.append(el);
  const close = () => el.classList.remove("on");
  el.addEventListener("click", close);
  document.addEventListener("click", (e) => {
    const host = e.target.closest && e.target.closest(QR_ZOOM_SEL);
    if (!host || el.contains(host)) return;
    const svg = host.querySelector("svg");
    if (!svg) return;
    e.preventDefault(); e.stopPropagation();
    const card = host.closest(".link-card"), link = card && card.querySelector("a.md-link");
    const label = link ? link.textContent.trim() : host.id === "siteQr" ? "www.tl.ac.th" : "";
    const en = typeof lang !== "undefined" && lang === "en";
    el.innerHTML = '<div class="box">' + svg.outerHTML + "</div><p>" + escapeHtml(label) +
      "<small>" + (en ? "Scan with your phone camera · tap anywhere to close" : "สแกนด้วยกล้องโทรศัพท์ · แตะที่ไหนก็ได้เพื่อปิด") + "</small></p>";
    el.classList.add("on");
    clearTimeout(el._t); el._t = setTimeout(close, 60000);   // ลืมปิด → ปิดเองใน 1 นาที
  }, true);
})();