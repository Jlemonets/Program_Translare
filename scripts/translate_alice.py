# -*- coding: utf-8 -*-
"""Translate Alice's Adventures in Wonderland (EN -> RO) with MarianMT.

Usage:
  py scripts/translate_alice.py --limit 20   # quick test
  py scripts/translate_alice.py              # whole book
"""
import argparse, csv, datetime as dt, json, re, time, warnings
from pathlib import Path
import torch
from transformers import MarianMTModel, MarianTokenizer

warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")

ROOT = Path(__file__).resolve().parents[1]
OUTDIR = ROOT / "story" / "alice"
RAW = OUTDIR / "alice_en_raw.txt"
MODEL_NAME = "Helsinki-NLP/opus-mt-en-ro"
BATCH = 16
MAX_LEN = 160
BEAMS = 2
ABBR = ["Mr.", "Mrs.", "Ms.", "Dr.", "St.", "Jr.", "Sr.", "etc.", "e.g.", "i.e.", "No.", "vs."]

def split_sentences(text):
    protected = text
    for a in ABBR:
        protected = protected.replace(a, a.replace(".", "◆"))
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\'“])', protected)
    out = []
    for p in parts:
        p = p.replace("◆", ".").strip()
        if len(p) >= 2 and re.search(r"[^\W\d_]", p, re.UNICODE):
            out.append(p)
    return out

def load_blocks():
    raw = RAW.read_text(encoding="utf-8")
    start = raw.index("*** START OF")
    end = raw.index("*** END OF")
    text = raw[start:end]
    marker = "CHAPTER I.\nDown the Rabbit-Hole"
    text = text[text.index(marker):]
    text = text.replace("\r", "").replace("_", "")
    text = re.sub(r"\[Illustration:[^\]]*\]", "", text)
    blocks = []
    for block in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        t = re.sub(r"\s+", " ", " ".join(lines)).strip()
        if t:
            blocks.append(t)
    return blocks

def roman_to_int(s):
    vals = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    n = 0
    for i, ch in enumerate(s):
        if i + 1 < len(s) and vals[s[i]] < vals[s[i + 1]]:
            n -= vals[ch]
        else:
            n += vals[ch]
    return n

def build_items(blocks):
    items = []
    chapter = 0
    para = 0
    for block in blocks:
        m = re.match(r"^CHAPTER\s+([IVXLC]+)\.\s*(.*)$", block)
        if m:
            chapter = roman_to_int(m.group(1))
            para = 0
            title = m.group(2).strip()
            heading = f"CHAPTER {m.group(1)}. {title}".strip()
            items.append({"chapter": chapter, "para": 0, "type": "heading", "en": heading})
        else:
            para += 1
            for s in split_sentences(block):
                items.append({"chapter": chapter, "para": para, "type": "body", "en": s})
    return items

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    items = build_items(load_blocks())
    if args.limit:
        items = items[:args.limit]
    print(f"Segments: {len(items)}; chapters: {max(i['chapter'] for i in items)}", flush=True)

    tok = MarianTokenizer.from_pretrained(MODEL_NAME)
    model = MarianMTModel.from_pretrained(MODEL_NAME)
    model.eval()
    torch.set_num_threads(min(8, torch.get_num_threads()))

    t0 = time.time()
    for i in range(0, len(items), BATCH):
        batch = items[i:i + BATCH]
        src = [x["en"] for x in batch]
        inputs = tok(src, return_tensors="pt", padding=True, truncation=True, max_length=MAX_LEN)
        with torch.no_grad():
            generated = model.generate(**inputs, max_length=MAX_LEN, num_beams=BEAMS, early_stopping=True)
        for item, hyp in zip(batch, tok.batch_decode(generated, skip_special_tokens=True)):
            item["ro"] = hyp
        print(f"{min(i + BATCH, len(items))}/{len(items)}", flush=True)

    OUTDIR.mkdir(parents=True, exist_ok=True)
    # sentence-level files
    (OUTDIR / "alice_en_sentences.txt").write_text("\n".join(x["en"] for x in items) + "\n", encoding="utf-8")
    (OUTDIR / "alice_ro_sentences.txt").write_text("\n".join(x["ro"] for x in items) + "\n", encoding="utf-8")

    with open(OUTDIR / "alice_bilingual.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writerow(["id", "chapter", "para", "type", "en", "ro"])
        for i, x in enumerate(items, 1):
            w.writerow([f"a{i:04d}", x["chapter"], x["para"], x["type"], x["en"], x["ro"]])

    # readable reconstruction
    def readable(lang):
        lines = []
        current = None
        buf = []
        for x in items:
            key = (x["chapter"], x["para"], x["type"])
            if key != current:
                if buf:
                    lines.append(" ".join(buf))
                    buf = []
                if x["type"] == "heading":
                    lines.append("")
                    lines.append(x[lang])
                    lines.append("")
                current = key
            if x["type"] == "body":
                buf.append(x[lang])
        if buf:
            lines.append(" ".join(buf))
        return "\n".join(lines).strip() + "\n"

    (OUTDIR / "alice_en.txt").write_text(readable("en"), encoding="utf-8")
    (OUTDIR / "alice_ro.txt").write_text(readable("ro"), encoding="utf-8")

    info = {
        "title": "Alice's Adventures in Wonderland",
        "author": "Lewis Carroll",
        "source": "Project Gutenberg eBook #11",
        "source_url": "https://www.gutenberg.org/ebooks/11",
        "license": "Public domain in the United States; Project Gutenberg License",
        "direction": "en-ro",
        "model": MODEL_NAME,
        "segments": len(items),
        "chapters": max(i["chapter"] for i in items),
        "seconds": round(time.time() - t0, 1),
        "created": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "decode": {"batch_size": BATCH, "max_length": MAX_LEN, "num_beams": BEAMS},
        "limit": args.limit or None,
    }
    (OUTDIR / "alice_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
