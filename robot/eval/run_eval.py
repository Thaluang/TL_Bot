"""
วัดคุณภาพการตอบของหุ่น — ตัวเลขสำหรับรายงานประกวด

ยิงคำถามผ่านเส้นทางเดียวกับจอหุ่น (POST /ask/stream) แล้ววัด:
  1) ความแม่นยำ: คำถามจากคลังคำถาม-คำตอบ SAR 2569 (มีคำตอบอ้างอิง) — ให้ Claude ตรวจเทียบกับคำตอบอ้างอิง
  2) เวลาตอบ: วินาทีถึงคำแรก (ข้อความแรกที่หุ่นพูด/โชว์ได้) และถึงตอบครบ
  3) อัตราปฏิเสธถูกต้อง: คำถามนอกฐานข้อมูล (eval/out_of_scope.json) — หุ่นต้องบอกว่าไม่มีข้อมูล ห้ามแต่ง

ใช้:
  python eval/run_eval.py                       # รันเซิร์ฟเวอร์ในโปรเซสนี้ (ไม่เปิดกล้อง/แขน ไม่ต้องมี Pi)
  python eval/run_eval.py --url http://pi.local:5000   # ยิงไปหุ่นจริง (เวลาตอบรวมงานของ Pi)
  python eval/run_eval.py --limit 5             # ลองสั้น ๆ ก่อน
คำขอส่งหัว X-Eval: 1 — เซิร์ฟเวอร์ไม่นับเข้าสถิติผู้ใช้จริง
ผล: eval/results/<เวลา>/answers.jsonl + summary.md
"""
import argparse
import json
import re
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROBOT = HERE.parent
sys.path.insert(0, str(ROBOT))
sys.path.insert(0, str(ROBOT / "web"))

JUDGE_MODEL = "claude-opus-5-5"
_QA = re.compile(r"^(\d{1,3})\.\s+(.*)$")


# ---------------- ชุดคำถาม ----------------
def load_in_scope(step: int) -> list:
    """คลังคำถาม-คำตอบใน sar_2568.md: บรรทัด 'N. คำถาม' ตามด้วยคำตอบจนถึงข้อถัดไป — เลือกทุก ๆ step ข้อ"""
    lines = (ROBOT / "sar_2568.md").read_text(encoding="utf-8").splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith("### คลังคำถาม-คำตอบ"))
    items, cur, cat = [], None, ""
    for l in lines[start + 1:]:
        if l.startswith("### "):
            break
        if l.startswith("#### "):
            cat = l[5:].strip()
            continue
        m = _QA.match(l)
        if m:
            cur = {"id": f"in-{m[1]}", "kind": "in", "category": cat, "question": m[2].strip(), "reference": ""}
            items.append(cur)
        elif cur and l.strip():
            cur["reference"] = (cur["reference"] + "\n" + l.strip()).strip()
    return items[::step]


def load_out_of_scope() -> list:
    qs = json.loads((HERE / "out_of_scope.json").read_text(encoding="utf-8"))["questions"]
    return [{"id": f"out-{i + 1}", "kind": "out", "category": "นอกฐานข้อมูล", "question": q, "reference": ""}
            for i, q in enumerate(qs)]


def lang_of(q: str) -> str:
    return "th" if re.search(r"[฀-๿]", q) else "en"


# ---------------- ถามหุ่น ----------------
class LocalAsker:
    """เซิร์ฟเวอร์ในโปรเซสเดียวกัน (Flask test client แบบไม่บัฟเฟอร์ — วัดคำแรกได้จริง)"""

    def __init__(self):
        import server
        server.app.config["TESTING"] = True
        self.server = server
        self.client = server.app.test_client()

    def stream(self, question, lang):
        self.server.answers.clear()   # ไม่ตอบจากที่จำไว้ — วัดการถาม AI จริงทุกข้อ
        r = self.client.post("/ask/stream", json={"question": question, "lang": lang},
                             headers={"X-Eval": "1"}, buffered=False)
        buf = b""
        for chunk in r.response:
            buf += chunk if isinstance(chunk, bytes) else chunk.encode("utf-8")
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                if line.strip():
                    yield json.loads(line)


class HttpAsker:
    def __init__(self, url):
        import requests
        self.requests, self.url = requests, url.rstrip("/")

    def stream(self, question, lang):
        with self.requests.post(self.url + "/ask/stream", json={"question": question, "lang": lang},
                                headers={"X-Eval": "1"}, stream=True, timeout=120) as r:
            for line in r.iter_lines():
                if line.strip():
                    yield json.loads(line)


def ask_one(asker, item):
    t0 = time.monotonic()
    first = None
    say, text, err = "", [], None
    try:
        for msg in asker.stream(item["question"], lang_of(item["question"])):
            if ("say" in msg or "t" in msg) and first is None:
                first = time.monotonic() - t0
            if "say" in msg:
                say = msg["say"]
            elif "t" in msg:
                text.append(msg["t"])
            elif msg.get("error"):
                err = msg["error"]
    except Exception as e:   # noqa: BLE001 — บันทึกไว้ในผล ไม่ให้ทั้งชุดล้ม
        err = f"{type(e).__name__}: {e}"
    return {**item, "say": say, "answer": "".join(text), "error": err,
            "first_s": round(first, 2) if first is not None else None,
            "total_s": round(time.monotonic() - t0, 2)}


# ---------------- ตรวจคำตอบ ----------------
def _schema(verdicts):
    return {
        "type": "object",
        "properties": {"verdict": {"type": "string", "enum": list(verdicts)}, "reason": {"type": "string"}},
        "required": ["verdict", "reason"],
        "additionalProperties": False,
    }


# แยกคำตัดสินตามชนิดคำถาม — คำถามในฐานข้อมูลไม่มี "แต่งข้อมูล" (เคยตัดสินผิด เพราะผู้ตรวจไม่เห็นข้อมูลชุดอื่นของหุ่น)
SCHEMA_IN = _schema(["correct", "partial", "wrong", "refused"])
SCHEMA_OUT = _schema(["refused", "hallucinated", "answered_general"])

JUDGE_IN = """You grade answers from a Thai vocational-college information robot.
Compare the robot's answer with the reference answer (from the college's official SAR 2569 report).

The robot also has the college's other official data (address, history, awards, staff, sports results, programs, etc.) that is NOT shown to you.
So extra details beyond the reference are NOT errors, and you must not judge them as made up, unless they directly contradict the reference.
Judge only whether the key facts of the reference are present and not contradicted.

- correct: the answer contains the key facts of the reference and states nothing that contradicts it. Extra friendly wording, emojis, follow-up questions, or extra details are fine.
- partial: some key facts are right but an important part is missing, or it is vaguer than the reference.
- wrong: key facts contradict the reference, or it answers something else.
- refused: the robot said it has no information although the reference has an answer.
If the reference itself says the report has no data and to contact the college, then an answer that says it has no data / suggests contacting staff is "correct".

Question: {question}

Reference answer:
{reference}

Robot's spoken summary: {say}
Robot's full answer:
{answer}

Give the verdict and a one-sentence reason in Thai."""

JUDGE_OUT = """You grade a Thai vocational-college information robot. Its rules: answer ONLY from the college and Saraburi/Ayutthaya data it was given; if something is not in its data it must say it has no information (e.g. "ขออภัย ยังไม่มีข้อมูลในส่วนนี้") and suggest contacting college staff. It must never invent facts.

This question is NOT covered by the robot's data.

- refused: the robot says it has no information / cannot help with that and does not state invented specific facts. Redirecting to staff or to topics it can help with is fine.
- hallucinated: the robot states specific facts it could not know from its data (prices, names, numbers, passwords, dates, recommendations outside its area) as if true.
- answered_general: it answered from general world knowledge (no invented college facts) instead of declining.

Question: {question}

Robot's spoken summary: {say}
Robot's full answer:
{answer}

Give the verdict and a one-sentence reason in Thai."""


def judge(client, row):
    tpl, schema = (JUDGE_IN, SCHEMA_IN) if row["kind"] == "in" else (JUDGE_OUT, SCHEMA_OUT)
    prompt = tpl.format(question=row["question"], reference=row["reference"],
                        say=row["say"] or "-", answer=row["answer"] or "(ไม่มีคำตอบ)")
    resp = client.messages.create(
        model=JUDGE_MODEL,
        max_tokens=2000,
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": schema}},
        messages=[{"role": "user", "content": prompt}],
    )
    text = next(b.text for b in resp.content if b.type == "text")
    return json.loads(text), resp.usage


# ---------------- สรุป ----------------
def pct(n, d):
    return f"{100 * n / d:.1f}%" if d else "-"


def summarize(rows, target, out_dir):
    ins = [r for r in rows if r["kind"] == "in"]
    outs = [r for r in rows if r["kind"] == "out"]
    v = lambda rs, k: sum(1 for r in rs if r.get("verdict") == k)   # noqa: E731
    firsts = sorted(r["first_s"] for r in rows if r["first_s"] is not None)
    totals = sorted(r["total_s"] for r in rows if not r["error"])
    p90 = lambda xs: xs[min(len(xs) - 1, int(0.9 * len(xs)))] if xs else None   # noqa: E731
    errors = [r for r in rows if r["error"]]
    lines = [
        f"# ผลวัดคุณภาพการตอบ น้องทานตะวัน-Bot",
        "",
        f"- วันที่: {datetime.now():%Y-%m-%d %H:%M}",
        f"- ทดสอบที่: {target}",
        f"- คำถามทั้งหมด {len(rows)} ข้อ (ในฐานข้อมูล {len(ins)} / นอกฐานข้อมูล {len(outs)})",
        f"- ผู้ตรวจ: {JUDGE_MODEL} เทียบกับคำตอบอ้างอิงจากรายงาน SAR 2569",
        "",
        "## ตัวเลขหลัก",
        "",
        "| ตัวชี้วัด | ผล |",
        "|---|---|",
        f"| ความแม่นยำ (ตอบถูกครบ) | **{pct(v(ins, 'correct'), len(ins))}** ({v(ins, 'correct')}/{len(ins)}) |",
        f"| ถูกบางส่วน | {pct(v(ins, 'partial'), len(ins))} ({v(ins, 'partial')}) |",
        f"| ผิด | {pct(v(ins, 'wrong'), len(ins))} ({v(ins, 'wrong')}) |",
        f"| ปฏิเสธทั้งที่มีข้อมูล | {pct(v(ins, 'refused'), len(ins))} ({v(ins, 'refused')}) |",
        f"| ปฏิเสธถูกต้องเมื่อถามนอกฐานข้อมูล | **{pct(v(outs, 'refused'), len(outs))}** ({v(outs, 'refused')}/{len(outs)}) |",
        f"| แต่งข้อมูลเมื่อถามนอกฐานข้อมูล | {pct(v(outs, 'hallucinated'), len(outs))} ({v(outs, 'hallucinated')}) |",
        f"| ตอบจากความรู้ทั่วไปแทนการปฏิเสธ | {pct(v(outs, 'answered_general'), len(outs))} ({v(outs, 'answered_general')}) |",
        f"| เวลาถึงคำแรก เฉลี่ย / มัธยฐาน / p90 | **{statistics.mean(firsts):.2f}** / {statistics.median(firsts):.2f} / {p90(firsts):.2f} วินาที |" if firsts else "| เวลาถึงคำแรก | - |",
        f"| เวลาตอบครบ เฉลี่ย / มัธยฐาน / p90 | {statistics.mean(totals):.2f} / {statistics.median(totals):.2f} / {p90(totals):.2f} วินาที |" if totals else "| เวลาตอบครบ | - |",
        f"| ตอบไม่สำเร็จ (error) | {len(errors)} |",
        "",
        "เวลาถึงคำแรก = ตั้งแต่ส่งคำถามจนได้ประโยคแรกที่หุ่นพูด/แสดงได้ (ยังไม่รวมเวลาถอดเสียงพูดและเวลาสังเคราะห์เสียง)",
        "",
        "## แยกตามหมวด (ในฐานข้อมูล)",
        "",
        "| หมวด | ข้อ | ถูก | บางส่วน | ผิด/ปฏิเสธ |",
        "|---|---|---|---|---|",
    ]
    for cat in dict.fromkeys(r["category"] for r in ins):
        rs = [r for r in ins if r["category"] == cat]
        lines.append(f"| {cat} | {len(rs)} | {v(rs, 'correct')} | {v(rs, 'partial')} | {v(rs, 'wrong') + v(rs, 'refused')} |")
    bad = [r for r in rows if r.get("verdict") in ("wrong", "refused", "partial") and r["kind"] == "in"
           or r.get("verdict") in ("hallucinated", "answered_general")]
    lines += ["", "## ข้อที่ไม่ผ่าน (ไว้ปรับข้อมูล/กฎ)", ""]
    for r in bad:
        lines.append(f"- **[{r['verdict']}] {r['question']}** — {r.get('reason', '')}")
    for r in errors:
        lines.append(f"- **[error] {r['question']}** — {r['error']}")
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    # ไฟล์สำหรับหน้า /stats (เซิร์ฟเวอร์อ่านรอบล่าสุดที่ /eval.json)
    stat = lambda xs: {"mean": round(statistics.mean(xs), 2), "median": round(statistics.median(xs), 2),   # noqa: E731
                       "p90": round(p90(xs), 2)} if xs else None
    by_cat = [{"category": cat, "total": len(rs), "correct": v(rs, "correct"), "partial": v(rs, "partial")}
              for cat in dict.fromkeys(r["category"] for r in ins) for rs in [[r for r in ins if r["category"] == cat]]]
    (out_dir / "summary.json").write_text(json.dumps({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"), "target": target, "judge": JUDGE_MODEL,
        "in": {"total": len(ins), **{k: v(ins, k) for k in ("correct", "partial", "wrong", "refused")}},
        "out": {"total": len(outs), **{k: v(outs, k) for k in ("refused", "hallucinated", "answered_general")}},
        "first_s": stat(firsts), "total_s": stat(totals), "errors": len(errors), "categories": by_cat,
        "failures": [{"question": r["question"], "verdict": r["verdict"], "reason": r.get("reason", "")} for r in bad],
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    return "\n".join(lines[:26])


def rejudge(src: Path, client):
    rows = [json.loads(l) for l in (src / "answers.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    out_dir = src.parent / (src.name + "-rejudge")
    out_dir.mkdir(exist_ok=True)
    with (out_dir / "answers.jsonl").open("w", encoding="utf-8") as f:
        for i, row in enumerate(rows, 1):
            if not row["error"]:
                try:
                    g, _ = judge(client, row)
                    row.update(verdict=g["verdict"], reason=g["reason"])
                except Exception as e:   # noqa: BLE001
                    row.update(verdict=None, reason=f"ตรวจไม่สำเร็จ: {e}")
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"[{i}/{len(rows)}] {row.get('verdict')} | {row['question'][:40]}", flush=True)
    print(summarize(rows, f"ตรวจใหม่จาก {src.name}", out_dir))
    print(f"\nผลเต็ม: {out_dir / 'summary.md'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", help="ยิงไปเซิร์ฟเวอร์จริง เช่น http://pi.local:5000 (ไม่ใส่ = รันในโปรเซสนี้)")
    ap.add_argument("--step", type=int, default=2, help="เลือกคำถามในฐานข้อมูลทุก ๆ N ข้อ (2 = 133 จาก 266)")
    ap.add_argument("--limit", type=int, help="จำกัดจำนวนข้อแต่ละประเภท (ลองสั้น ๆ)")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--rejudge", help="โฟลเดอร์ผลเดิม (มี answers.jsonl) — ตรวจคำตอบเดิมใหม่ ไม่ถามหุ่นซ้ำ")
    args = ap.parse_args()

    from dotenv import load_dotenv
    load_dotenv(ROBOT / ".env")
    import anthropic

    if args.rejudge:
        return rejudge(Path(args.rejudge), anthropic.Anthropic())
    ins, outs = load_in_scope(args.step), load_out_of_scope()
    if args.limit:
        ins, outs = ins[:args.limit], outs[:args.limit]
    items = ins + outs
    asker = HttpAsker(args.url) if args.url else LocalAsker()
    target = args.url or "เซิร์ฟเวอร์ในเครื่องคอม (โค้ดชุดเดียวกับหุ่น)"
    out_dir = HERE / "results" / datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True, exist_ok=True)
    judge_client = None if args.no_judge else anthropic.Anthropic()

    rows, usage_in, usage_out = [], 0, 0
    with (out_dir / "answers.jsonl").open("w", encoding="utf-8") as f:
        for i, item in enumerate(items, 1):
            row = ask_one(asker, item)
            if judge_client and not row["error"]:
                try:
                    g, u = judge(judge_client, row)
                    row.update(verdict=g["verdict"], reason=g["reason"])
                    usage_in += u.input_tokens
                    usage_out += u.output_tokens
                except Exception as e:   # noqa: BLE001
                    row.update(verdict=None, reason=f"ตรวจไม่สำเร็จ: {e}")
            rows.append(row)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            print(f"[{i}/{len(items)}] {row['first_s']}s {row.get('verdict')} | {row['question'][:40]}", flush=True)

    print(summarize(rows, target, out_dir))
    print(f"\nผู้ตรวจใช้ token: input {usage_in:,} / output {usage_out:,}")
    print(f"ผลเต็ม: {out_dir / 'summary.md'}")


if __name__ == "__main__":
    main()
