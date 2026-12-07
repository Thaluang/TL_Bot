// จอแนวตั้ง (screen_v.html): สคริปต์เชื่อมที่โหลดหลัง screen.js / news.js / extras.js / osk.js
// - สลับมุมมอง หน้าแรก (body.view-home) ↔ แชท (body.view-chat) และเปิด/ปิดแผงของหน้านี้ (#pvInfo #pvMore #pvQr)
// - ปุ่มระบบภายนอก (data-pv-sys): เปิดเว็บเต็มจอด้วย openTour เดิม หรือขึ้น QR ถ้าเว็บห้ามเปิดซ้อน (เซิร์ฟเวอร์เช็กให้ที่ /pv/systems)
// - ลบอีโมจิทุกข้อความบนจอ (ข้อความเดิมใน screen.js / คำตอบ AI มีอีโมจิ — หน้านี้ต้องดูทางการ)
// ใช้ฟังก์ชันส่วนกลางของ screen.js: newChat, openTour, closeTour, cancelMic, stopAnswer, applyLang, T, lang
(() => {
  const $ = (id) => document.getElementById(id);
  const body = document.body;
  const ICON = (id) => `<svg class="i"><use href="#${id}"/></svg>`;

  // ---------- ลบอีโมจิ ----------
  // ตารางข้อความของ screen.js (ทักทาย, ดูรูปทางซ้าย ฯลฯ) — ลบตั้งแต่ต้น แล้ววาดแชทเริ่มต้นใหม่
  (function cleanTable(o) {
    for (const k in o) {
      if (typeof o[k] === "string") o[k] = stripEmoji(o[k]);
      else if (o[k] && typeof o[k] === "object") cleanTable(o[k]);
    }
  })(T);
  T.th.seeLeft = "ดูรูปใหญ่ด้านบน";   // จอแนวตั้งรูปขึ้นด้านบนแชท ไม่ใช่ทางซ้าย
  T.th.intro = "สวัสดีครับ วันนี้มาติดต่อเรื่องอะไรครับ แตะปุ่มด้านล่างแล้วพูดได้เลย หรือพิมพ์คำถามก็ได้ครับ";
  T.th.mapMsg = "นี่คือแผนผังวิทยาลัยครับ ดูด้านบนได้เลย แตะที่รูปเพื่อขยาย\n\nเยี่ยมชมวิทยาลัยแบบ 3 มิติได้ด้วยนะครับ แตะปุ่มด้านล่างได้เลย";
  T.th.overviewMsg = "นี่คือภาพรวมการทำงานของผมครับ แตะรูปเพื่อขยายเต็มจอได้เลยครับ";
  T.th.guideMsg = "นี่คือคู่มือการใช้งานหุ่นครับ แตะรูปเพื่อขยายเต็มจอได้เลยครับ";
  T.en.seeLeft = "See the large picture above";
  T.en.intro = "Hi! How can I help you today? Tap the button below and speak, or type your question.";
  T.en.mapMsg = "Here is the campus map. It is shown above, tap it to zoom in.\n\nYou can also visit the campus in 3D, just tap the button below.";
  T.en.overviewMsg = "Here is how I work. Tap the picture to view it full screen.";
  T.en.guideMsg = "Here is my user guide. Tap the picture to view it full screen.";

  // ไอคอนเมนูย่อย (screen.js ใส่อีโมจิในกล่องไอคอน .menu-btn em / .m-icon) → แปลงเป็นไอคอนเส้นก่อนโดนลบ ไม่งั้นกล่องว่าง
  const EMOJI_ICON = {
    "🏯": "i-temple", "🛕": "i-temple", "🏨": "i-bed", "🍜": "i-food", "🍲": "i-food", "☕": "i-coffee",
    "🛒": "i-store", "🍯": "i-gift", "🧺": "i-gift", "🌿": "i-leaf", "💧": "i-drop", "🌻": "i-mount",
    "📍": "i-pin", "🗺": "i-map", "👔": "i-tie",
  };
  function boxIcon(box) {
    const raw = box.textContent.replace(/️/g, "").trim();
    const btn = box.closest("button");
    const label = btn ? btn.textContent : "";
    const act = btn && btn.dataset.action;
    let ic = EMOJI_ICON[raw];
    if (act === "showDirectors") ic = /รัฐมนตรี/.test(label) ? "i-gov" : /สอศ/.test(label) ? "i-school" : "i-pin";
    else if (act === "showStaff") ic = /ผู้บริหาร/.test(label) ? "i-tie" : /แผนก/.test(label) ? "i-layers" : "i-users";
    box.innerHTML = ICON(ic || "i-grid");
  }
  function iconize(root) {
    const boxes = root.matches && root.matches(".menu-btn em, .m-icon") ? [root] : root.querySelectorAll(".menu-btn em, .m-icon");
    boxes.forEach((b) => { if (!b.querySelector("svg") && b.textContent.trim()) boxIcon(b); });
  }

  function cleanNode(root) {
    if (root.nodeType === 3) { fix(root); return; }
    if (root.nodeType !== 1 || root.closest(".stars")) return;
    iconize(root);
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) fix(n);
  }
  function fix(n) {
    if (n.parentElement && n.parentElement.closest(".stars")) return;
    const t = stripEmojiInline(n.data);
    if (t !== n.data) n.data = t;
  }
  new MutationObserver((list) => {
    for (const m of list) {
      if (m.type === "characterData") fix(m.target);
      else m.addedNodes.forEach(cleanNode);
    }
  }).observe($("app"), { childList: true, subtree: true, characterData: true });

  // ---------- มุมมอง ----------
  const layers = ["pvInfo", "pvMore", "pvQr"];
  function closeLayers() { layers.forEach((id) => $(id).classList.remove("on")); }
  function view(name) {
    body.classList.toggle("view-chat", name === "chat");
    body.classList.toggle("view-home", name !== "chat");
    closeLayers();
    if (name === "chat") requestAnimationFrame(() => { const s = $("scroll"); s.scrollTop = s.scrollHeight; });
  }
  // กลับหน้าแรก: ปิดเว็บ/แผงทั้งหมด หยุดฟัง/พูด — ไม่ล้างแชท (ล้างตอนหมดเวลาว่าง หรือกด "คุยใหม่")
  function home() {
    closeLayers();
    if (window.Board) Board.home();
    closeTour();
    if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    view("home");
  }

  // มีข้อความฝั่งผู้ใช้ใหม่ (พิมพ์ พูด แตะคำถาม แตะข่าว สแกน QR) → ไปหน้าแชทเอง
  new MutationObserver((list) => {
    for (const m of list) for (const n of m.addedNodes) {
      if (n.nodeType === 1 && n.classList.contains("msg") && n.classList.contains("user")) { view("chat"); return; }
    }
  }).observe($("chat"), { childList: true });

  // ล้างแชทตอนว่างนาน (screen.js เรียก newChat) / กด "คุยใหม่" → กลับหน้าแรกด้วย
  // ยกเว้นกดปุ่ม "คุยใหม่" ในหน้าแชทเอง → ล้างแชทแต่ยังอยู่หน้าแชท (ดักแบบ capture ก่อนตัวจัดการของ screen.js)
  let keepChat = false;
  document.addEventListener("click", (e) => { if (e.target.closest('#pvChat [data-action="newChat"]')) keepChat = true; }, true);
  const origNewChat = newChat;
  newChat = function () {
    origNewChat();
    if (keepChat) { keepChat = false; view("chat"); } else home();
  };

  // ---------- ระบบภายนอก (ปุ่ม 2–5) ----------
  let systems = {};
  const loadSystems = () => fetch("/pv/systems").then((r) => (r.ok ? r.json() : [])).then((rows) => {
    systems = {}; (rows || []).forEach((s) => { systems[s.key] = s; });
  }).catch(() => {});
  loadSystems(); setInterval(loadSystems, 5 * 60 * 1000);

  function setBar(title, sub, color, icon, qrUrl) {
    $("pvWebTitle").textContent = title; $("pvWebSub").textContent = sub;
    $("pvWebIcon").setAttribute("href", "#" + icon);
    $("tourView").style.setProperty("--c", color);
    const q = $("pvWebQr");
    q.classList.toggle("on", !!qrUrl);
    q.querySelector("i").innerHTML = qrUrl ? qrSvg(qrUrl) : "";
  }
  // แถบบนของหน้าเว็บเต็มจอ: ระบบของวิทยาลัย / ทัวร์ 3 มิติ / ลิงก์จากคำตอบ AI
  const origOpenTour = openTour;
  openTour = function (src) {
    // ตรงลิงก์ปุ่มเป๊ะ ๆ ก่อน ไม่งั้นดูว่าอยู่ใต้ที่อยู่ของระบบไหน (เช่น สแกนบัตรเข้าระบบคนดี = .../TLDee/#/q/...)
    const all = Object.values(systems);
    const sys = src && (all.find((s) => s.url === src) || all.find((s) => src.startsWith(s.url.split("#")[0])));
    if (sys) setBar(sys.title, sys.sub, sys.color, sys.icon, sys.url);
    else if (!src || /campus_tour/.test(src)) setBar("ทัวร์วิทยาลัย 3 มิติ", "ชมวิทยาลัยแบบเสมือนจริง", "#d0356c", "i-cube");
    else { let host = src; try { host = new URL(src).host; } catch (e) {} setBar("เว็บไซต์", host, "#1d5fd6", "i-globe"); }
    closeLayers();
    return origOpenTour.apply(this, arguments);
  };

  // เว็บที่ใช้กล้อง (Photobooth): ขอให้หุ่นปล่อยกล้องจับหน้าคนระหว่างเปิด แล้วคืนเมื่อปิด
  // ส่งซ้ำทุก 60 วิ (ขอครั้งละ 90 วิ) — จอค้าง/ปิดเบราว์เซอร์ หุ่นได้กล้องคืนเองไม่เกิน 90 วิ
  const CAMERA_SYS = ["photo"];
  let camHeld = false, camSent = 0, camPending = false;   // camPending = กำลังรอหุ่นปิดกล้องก่อนเปิดเว็บ
  const holdCamera = (seconds) => fetch("/camera/hold", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ seconds }) }).catch(() => {});
  setInterval(() => {
    if (camPending) return;
    const src = tourOpen && tourFrame.src;
    const want = !!src && CAMERA_SYS.some((k) => systems[k] && src.startsWith(systems[k].url.split("#")[0]));
    if (want && (!camHeld || Date.now() - camSent > 60000)) { holdCamera(90); camHeld = true; camSent = Date.now(); }
    else if (!want && camHeld) { holdCamera(0); camHeld = false; }
  }, 1000);

  function showQr(s) {
    const box = $("pvQr");
    box.style.setProperty("--c", s.color);
    $("pvQrTitle").textContent = s.title; $("pvQrSub").textContent = s.sub; $("pvQrUrl").textContent = s.url;
    $("pvQrBox").innerHTML = qrSvg(s.url);
    closeLayers(); box.classList.add("on");
  }
  function openSystem(key) {
    const go = () => {
      const s = systems[key]; if (!s) return;
      if (!s.embed) { showQr(s); return; }
      if (!CAMERA_SYS.includes(key)) { openTour(s.url); return; }
      // เว็บที่ใช้กล้อง: ให้หุ่นปิดกล้องให้เสร็จก่อน แล้วค่อยเปิดเว็บ (เปิดก่อน = เว็บขอกล้องไม่ได้ ไม่ขึ้นภาพ)
      camHeld = true; camSent = Date.now(); camPending = true;
      Promise.race([holdCamera(90), new Promise((r) => setTimeout(r, 4000))])
        .then(() => openTour(s.url)).finally(() => { camPending = false; });
    };
    if (systems[key]) go(); else loadSystems().then(go);
  }
  function qrSvg(url) {
    try { const q = qrcode(0, "M"); q.addData(url); q.make(); return q.createSvgTag({ cellSize: 4, margin: 1, scalable: true }); } catch (e) { return ""; }
  }

  // ---------- เมนูอื่นๆ (ใช้ทั้งแผงหน้าแรก และ "เมนูทั้งหมด" ที่ screen.js เปิดตอนกดย้อนกลับจากเมนูที่เที่ยว) ----------
  // [คีย์, ไอคอน, ชื่อ, คำอธิบาย, คำถาม] — ภาษาไทย / ภาษาอังกฤษ
  const MORE = [
    ["trips", "i-mount", "ที่เที่ยวสระบุรี", "วัด น้ำตก ธรรมชาติ", "สระบุรีมีที่เที่ยวที่ไหนบ้าง",
      "Places to visit", "Temples, waterfalls, nature", "What are the places to visit in Saraburi?"],
    ["food", "i-food", "ร้านอาหาร", "ก๋วยเตี๋ยว หมูกระทะ ตามสั่ง", "ร้านอาหารใกล้วิทยาลัยมีที่ไหนบ้าง",
      "Places to eat", "Noodles, mookata, made-to-order", "Where can I eat near the college?"],
    ["cafe", "i-coffee", "คาเฟ่แนะนำ", "กาแฟ ระบายสี", "คาเฟ่ใกล้วิทยาลัยมีที่ไหนบ้าง",
      "Cafés", "Coffee and painting", "Are there cafés near the college?"],
    ["stay", "i-bed", "ที่พักสระบุรี", "ใกล้วิทยาลัย · ทั่วสระบุรี", "ที่พักใกล้วิทยาลัยมีที่ไหนบ้าง",
      "Places to stay", "Near the college · Around Saraburi", "Where can I stay near the college?"],
    ["market", "i-store", "ตลาด", "ตลาดนัด ตลาดสด", "ตลาดใกล้วิทยาลัยมีที่ไหนบ้าง",
      "Markets", "Evening and fresh markets", "Are there markets near the college?"],
    ["souvenirs", "i-gift", "ของฝากสระบุรี", "OTOP ของกินขึ้นชื่อ", "ของฝากขึ้นชื่อของสระบุรีมีอะไรบ้าง",
      "Local souvenirs", "OTOP and local food", "What are the famous souvenirs from Saraburi?"],
    ["ayutthaya", "i-land", "เที่ยวอยุธยา", "วัด ที่เที่ยว ที่พัก ร้านอาหาร", "อยุธยามีที่เที่ยวที่ไหนบ้าง",
      "Visit Ayutthaya", "Temples, sights, stays, food", "What are the places to visit in Ayutthaya?"],
  ];
  function drawMore() {
    const en = lang === "en";
    $("pvMoreTiles").innerHTML = MORE.map(([k, ic, name, , q, nameEn, , qEn]) =>
      `<button type="button" class="tile" data-menu="${k}" data-q="${q}" data-q-en="${qEn}"><span class="ti">${ICON(ic)}</span>${en ? nameEn : name}</button>`).join("");
    $("allMenuTpl").innerHTML = '<div class="menu-grid">' + MORE.map(([k, ic, name, sub, q, nameEn, subEn, qEn]) =>
      `<button type="button" class="menu-btn" data-menu="${k}" data-q="${q}" data-q-en="${qEn}"><em>${ICON(ic)}</em><span>${en ? nameEn : name}<small>${en ? subEn : sub}</small></span></button>`).join("") + "</div>";
  }
  drawMore();

  // ---------- ภาษา ไทย/EN ----------
  // ข้อความที่เขียนไว้ในหน้า (data-en) สลับตามภาษา, ข้อความจาก screen.js (T.en) สลับเองใน applyLang
  // AI ตอบ/พูด/ฟังเสียงเป็นภาษาที่เลือก (screen.js ส่ง lang ไปเซิร์ฟเวอร์)
  function drawLang() {
    const en = lang === "en";
    document.querySelectorAll("[data-en]").forEach((e) => {
      if (e.dataset.th === undefined) e.dataset.th = e.innerHTML;
      e.innerHTML = en ? e.dataset.en : e.dataset.th;
    });
    document.querySelectorAll(".lang-tg button").forEach((b) => b.classList.toggle("on", b.dataset.lang === lang));
    drawMore();
  }
  window.addEventListener("lang-change", drawLang);
  document.addEventListener("click", (e) => {
    const b = e.target.closest(".lang-tg button");
    if (!b || b.dataset.lang === lang) return;
    applyLang(b.dataset.lang);
    // ยังไม่ได้คุยกัน → วาดคำทักทายใหม่เป็นภาษาที่เลือก (คุยไปแล้วไม่ล้าง)
    if (!$("chat").querySelector(".msg.user")) { keepChat = body.classList.contains("view-chat"); newChat(); }
  });
  // คนใหม่มา (หน้ารอเปิด) → กลับเป็นภาษาไทย
  const origStartAttract = startAttract;
  startAttract = function () {
    if (lang !== "th") applyLang("th");
    return origStartAttract.apply(this, arguments);
  };

  // ---------- ปุ่มของหน้านี้ ----------
  // ฟังหลังตัวจัดการของ screen.js (ลงทะเบียนทีหลัง) — ปุ่ม data-q / data-action / data-menu ให้ screen.js ทำงานไปก่อน แล้วค่อยปิดแผงของหน้านี้
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-pv], [data-pv-sys], .layer .tile, #newsGrid [data-news]");
    if (!b) return;
    const pv = b.dataset.pv;
    if (pv === "home") { if (typeof stopAnswer === "function") stopAnswer(); cancelMic(); home(); return; }
    if (pv === "close") { closeLayers(); return; }
    if (pv === "chat") { view("chat"); return; }
    if (pv === "info" || pv === "more") { closeLayers(); $(pv === "info" ? "pvInfo" : "pvMore").classList.add("on"); return; }
    if (b.dataset.pvSys) { openSystem(b.dataset.pvSys); return; }
    closeLayers();   // แตะปุ่มย่อยในแผง / การ์ดข่าว → screen.js จัดการแล้ว ปิดแผงให้เห็นผล
  });

  // ---------- QR เว็บวิทยาลัยท้ายจอ ----------
  $("siteQr").innerHTML = qrSvg("https://www.tl.ac.th");

  // วาดแชทเริ่มต้นใหม่ด้วยข้อความที่ลบอีโมจิแล้ว + ตั้งป้ายสถานะตามตารางใหม่
  applyLang("th");   // เปิดจอใหม่ = เริ่มภาษาไทยเสมอ (ไม่ใช้ภาษาที่คนก่อนเลือกค้างไว้)
  newChat();

  // ---------- บันทึกเวลาช่วงพูดคุยลง log ของหุ่น (/pv/log → /dev/shm/tlbot.log บรรทัด [เสียง]) ----------
  // ใช้หาว่า "พูดแล้วรอนาน / ตัวหนังสือไม่ครบ" ช้าหรือหายตรงช่วงไหน — ห่อฟังก์ชันส่วนกลางของ screen.js ไม่แก้ screen.js
  if (!PREVIEW) {
    const vlog = (ev, data) => { try { origFetch("/pv/log", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ev, ms: Math.round(performance.now()), data: data == null ? "" : String(data) }) }).catch(() => {}); } catch (e) {} };
    const origFetch = window.fetch.bind(window);
    window.fetch = function (url, opts) {
      const u = String(url), t0 = performance.now();
      const p = origFetch(url, opts);
      if (/^\/(stt|ask\/stream|tts)/.test(u)) {
        const name = u.split("?")[0];
        vlog("req", name + (/partial=1/.test(u) ? " (สด)" : ""));
        p.then((r) => vlog("res", `${name} ${r.status} ${Math.round(performance.now() - t0)}ms`)).catch(() => vlog("res", name + " ล้ม"));
      }
      return p;
    };
    const wrap = (name, fn) => { const o = window[name]; if (typeof o === "function") window[name] = function () { fn.apply(this, arguments); return o.apply(this, arguments); }; };
    // ปุ่มไมค์ผูก toggleMic ตัวเดิมไว้ตอนโหลด (ห่อไม่ได้) → ดักคลิกเอง ก่อนตัวจัดการของ screen.js
    $("mic").addEventListener("click", () => vlog("mic", (listening ? "หยุด" : "เริ่ม") + " ทาง=" + (useServerStt ? "เซิร์ฟเวอร์" : "เบราว์เซอร์")), true);
    wrap("liveUpdate", (t) => vlog("live", t));
    wrap("ask", (q, o) => vlog("ask", (o && o.voice ? "[พูด] " : "") + q));
    wrap("setState", (s) => vlog("state", s));
    wrap("noHear", () => vlog("nohear"));
    if (recog) {
      recog.addEventListener("result", (e) => { const r = e.results[e.results.length - 1]; vlog(r.isFinal ? "sr-final" : "sr-interim", r[0].transcript); });
      ["speechstart", "speechend", "end"].forEach((n) => recog.addEventListener(n, () => vlog("sr-" + n)));
      recog.addEventListener("error", (e) => vlog("sr-error", e.error));
    }
    const play = HTMLMediaElement.prototype.play;
    HTMLMediaElement.prototype.play = function () { if (!(this.closest && this.closest("#attract"))) vlog("audio-play", (this.src || "").slice(0, 60)); return play.apply(this, arguments); };   // ไม่นับคลิปหน้ารอ
    if (window.speechSynthesis) { const sp = speechSynthesis.speak.bind(speechSynthesis); speechSynthesis.speak = (u) => { vlog("local-tts", (u.text || "").slice(0, 40)); return sp(u); }; }
    // คำตอบตัวแรกขึ้นจอ
    let lastBot = null;
    new MutationObserver(() => {
      const b = [...$("chat").querySelectorAll(".msg.bot:not(.typing)")].pop();
      if (b && b !== lastBot && b.textContent.trim()) { lastBot = b; vlog("first-text", b.textContent.trim().slice(0, 40)); }
    }).observe($("chat"), { childList: true, subtree: true, characterData: true });
  }

  window.Portrait = { view, home, openSystem };
  body.dataset.pvReady = "1";   // บอกว่าสคริปต์รันจบ (เทสต์ web/test_portrait.py เช็ก)

  // ?pv=chat|info|more|map|homemap|newchat|speaking|attract|en|sys:<key> — เปิดมุมมองนั้นทันที (ใช้จับภาพตรวจหน้าจอ)
  const want = (location.search.match(/[?&]pv=([\w:]+)/) || [])[1];
  if (want === "chat") view("chat");
  else if (want === "info" || want === "more") $(want === "info" ? "pvInfo" : "pvMore").classList.add("on");
  else if (want && want.startsWith("sys:")) openSystem(want.slice(4));
  else if (want === "map") { view("chat"); addMsg("user", "แผนผังวิทยาลัย"); showMap(); }
  else if (want === "homemap") showMap();
  else if (want === "speaking") { view("chat"); addMsg("user", "สมัครเรียนทำอย่างไร"); addMsg("bot", "สมัครออนไลน์ได้เลยครับ (ตัวอย่างคำตอบ)", { rateQ: "สมัครเรียนทำอย่างไร" }); body.classList.add("speaking"); }
  else if (want === "attract") { $("attract").classList.add("open"); fetch("/attract").then((r) => r.json()).then((d) => { const v = $("attract").querySelector("video"); if (d.videos && d.videos[0]) { v.src = d.videos[0]; v.muted = true; v.currentTime = 5; } }).catch(() => {}); }
  else if (want === "en") applyLang("en");
  else if (want === "programs") showPrograms();
  else if (want === "program") showProgram(PROGRAMS[0]);
  else if (want === "newchat") { view("chat"); document.querySelector('#pvChat [data-action="newChat"]').click(); }
})();
