# -*- coding: utf-8 -*-
"""Command-line translation demo (EN -> RO).

Examples:
  py scripts\translate_cli.py --text "The weather is nice today."
  py scripts\translate_cli.py --file input.txt --out output.txt
  py scripts\translate_cli.py --text "Hello!" --model week3 --beams 4
"""
import argparse, sys, time, warnings
from pathlib import Path
import torch
from transformers import MarianMTModel, MarianTokenizer

warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")

ROOT = Path(__file__).resolve().parents[1]
MODELS = {
    "baseline": "Helsinki-NLP/opus-mt-en-ro",
    "week3": str(ROOT / "training" / "model"),
    "week4": str(ROOT / "training" / "week4" / "model"),
    "ro-en": "Helsinki-NLP/opus-mt-ROMANCE-en",
}

def load(model_key):
    path = MODELS.get(model_key, model_key)
    print(f"Se încarcă modelul: {path}", file=sys.stderr)
    tok = MarianTokenizer.from_pretrained(path)
    model = MarianMTModel.from_pretrained(path)
    model.eval()
    torch.set_num_threads(min(8, torch.get_num_threads()))
    return tok, model

def translate(tok, model, texts, batch, beams, max_len):
    out = []
    for i in range(0, len(texts), batch):
        chunk = texts[i:i + batch]
        inputs = tok(chunk, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
        with torch.no_grad():
            generated = model.generate(
                **inputs, max_length=max_len, num_beams=beams, early_stopping=True
            )
        out.extend(tok.batch_decode(generated, skip_special_tokens=True))
    return out

def main():
    ap = argparse.ArgumentParser(description="Demo traducere EN->RO cu MarianMT")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--text", help="un text de tradus")
    src.add_argument("--file", help="fișier cu câte un segment pe linie")
    ap.add_argument("--out", help="fișier pentru rezultat")
    ap.add_argument("--direction", choices=["en-ro", "ro-en"], default="en-ro")
    ap.add_argument("--model", default=None, help="baseline | week3 | week4 | ro-en | cale locală")
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--beams", type=int, default=2)
    ap.add_argument("--max-len", type=int, default=160)
    ap.add_argument("--limit", type=int, default=0, help="limitează numărul de segmente din fișier")
    args = ap.parse_args()

    if not args.text and not args.file:
        try:
            args.text = input("Text EN: ").strip()
        except EOFError:
            args.text = ""
        if not args.text:
            ap.error("dă --text, --file sau scrie textul interactiv")

    if args.text:
        texts = [args.text]
        meta = []
    else:
        raw = Path(args.file).read_text(encoding="utf-8").splitlines()
        texts = [x.strip() for x in raw if x.strip()]
        if args.limit:
            texts = texts[:args.limit]
        meta = raw
        if not texts:
            ap.error("fișierul nu conține segmente")

    if args.direction == "ro-en":
        model_key = args.model or "ro-en"
        if model_key not in ("ro-en",) and not Path(model_key).exists():
            ap.error("pentru ro-en folosește --model ro-en sau o cale locală")
    else:
        model_key = args.model or "baseline"
    tok, model = load(model_key)
    t0 = time.time()
    hyps = translate(tok, model, texts, args.batch, args.beams, args.max_len)
    elapsed = time.time() - t0

    lines = []
    if args.text:
        lines.append(hyps[0])
    else:
        for h in hyps:
            lines.append(h)
    result = "\n".join(lines)
    print(result)
    if args.out:
        Path(args.out).write_text(result + "\n", encoding="utf-8")
        print(f"\nSalvat în: {args.out}", file=sys.stderr)
    print(f"\n[{len(texts)} segmente, {elapsed:.1f} s, model={model_key}, directie={args.direction}, beams={args.beams}]", file=sys.stderr)

if __name__ == "__main__":
    main()
