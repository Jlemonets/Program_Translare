# -*- coding: utf-8 -*-
"""Clean and translate an English story into Romanian with MarianMT.

Usage:
  py scripts/translate_story.py                # whole story
  py scripts/translate_story.py --limit 30     # first 30 segments (test)
"""
import argparse, csv, datetime as dt, json, re, time, warnings
from pathlib import Path
import torch
from transformers import MarianMTModel, MarianTokenizer

warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "story"
RAW = STORY / "a_christmas_carol_en_raw.txt"
MODEL_NAME = "Helsinki-NLP/opus-mt-en-ro"
BATCH = 8
MAX_LEN = 256
ABBR = ["Mr.", "Mrs.", "Ms.", "Dr.", "St.", "Jr.", "Sr.", "etc.", "e.g.", "i.e.", "No.", "vs."]

def clean_paragraphs(raw: str):
    start = raw.index("*** START OF")
    end = raw.index("*** END OF")
    text = raw[start:end]
    text = text[text.index("STAVE I:"):]
    text = text.replace("\ufeff", "").replace("\r", "")
    text = re.sub(r"\[Illustration:[^\]]*\]", "", text)
    text = text.replace("_", "")
    paras = []
    for block in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        para = re.sub(r"\s+", " ", " ".join(lines)).strip()
        if para:
            paras.append(para)
    return paras

def split_sentences(paras):
    sentences = []
    for para in paras:
        if para.startswith("STAVE "):
            sentences.append(para)
            continue
        protected = para
        for a in ABBR:
            protected = protected.replace(a, a.replace(".", "◆"))
        parts = re.split(r'(?<=[.!?])\s+(?=[A-Z"\'“])', protected)
        for p in parts:
            p = p.replace("◆", ".").strip()
            if len(p) >= 3 and re.search(r"[^\W\d_]", p, re.UNICODE):
                sentences.append(p)
    return sentences

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0, help="translate only the first N segments")
    ap.add_argument("--batch", type=int, default=BATCH)
    ap.add_argument("--beams", type=int, default=4)
    ap.add_argument("--max-len", type=int, default=MAX_LEN)
    ap.add_argument("--fast", action="store_true", help="batch 16, 2 beams, max_len 160")
    args = ap.parse_args()
    if args.fast:
        args.batch, args.beams, args.max_len = 16, 2, 160

    raw = RAW.read_text(encoding="utf-8")
    sentences = split_sentences(clean_paragraphs(raw))
    if args.limit:
        sentences = sentences[:args.limit]

    print(f"Segmente de tradus: {len(sentences)}", flush=True)
    print(f"Model: {MODEL_NAME}", flush=True)
    tok = MarianTokenizer.from_pretrained(MODEL_NAME)
    model = MarianMTModel.from_pretrained(MODEL_NAME)
    model.eval()
    torch.set_num_threads(min(8, torch.get_num_threads()))

    hyps = []
    t0 = time.time()
    for i in range(0, len(sentences), args.batch):
        batch = sentences[i:i + args.batch]
        inputs = tok(batch, return_tensors="pt", padding=True, truncation=True, max_length=args.max_len)
        with torch.no_grad():
            generated = model.generate(
                **inputs, max_length=args.max_len, num_beams=args.beams, early_stopping=True
            )
        hyps.extend(tok.batch_decode(generated, skip_special_tokens=True))
        print(f"{min(i + args.batch, len(sentences))}/{len(sentences)}", flush=True)

    STORY.mkdir(parents=True, exist_ok=True)
    (STORY / "a_christmas_carol_en.txt").write_text("\n".join(sentences) + "\n", encoding="utf-8")
    (STORY / "a_christmas_carol_ro.txt").write_text("\n".join(hyps) + "\n", encoding="utf-8")
    with open(STORY / "a_christmas_carol_bilingual.tsv", "w", encoding="utf-8", newline="\n") as f:
        f.write("id\ten\tro\n")
        for i, (en, ro) in enumerate(zip(sentences, hyps), 1):
            f.write(f"s{i:04d}\t{en}\t{ro}\n")

    info = {
        "title": "A Christmas Carol in Prose; Being a Ghost Story of Christmas",
        "author": "Charles Dickens",
        "source": "Project Gutenberg eBook #46",
        "source_url": "https://www.gutenberg.org/ebooks/46",
        "license": "Public domain in the United States; Project Gutenberg License",
        "direction": "en-ro",
        "model": MODEL_NAME,
        "segments": len(sentences),
        "limit": args.limit or None,
        "seconds": round(time.time() - t0, 1),
        "created": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "decode": {"num_beams": args.beams, "max_length": args.max_len, "batch_size": args.batch},
    }
    (STORY / "story_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
