# -*- coding: utf-8 -*-
"""Translate the RO test split with MarianMT and compute BLEU/chrF."""
import warnings
warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")
import csv, json, time
from pathlib import Path
import torch
import sacrebleu
from transformers import MarianMTModel, MarianTokenizer

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "data" / "processed" / "test.tsv"
OUT = ROOT / "baseline"
OUT.mkdir(parents=True, exist_ok=True)
MODEL_NAME = "Helsinki-NLP/opus-mt-en-ro"
BATCH = 16
MAX_LEN = 128

torch.set_num_threads(min(8, torch.get_num_threads()))

rows = []
with open(TEST, encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        rows.append(r)

print(f"loading {MODEL_NAME} ...", flush=True)
tok = MarianTokenizer.from_pretrained(MODEL_NAME)
model = MarianMTModel.from_pretrained(MODEL_NAME)
model.eval()
print("model loaded", flush=True)

hyps = []
t0 = time.time()
for i in range(0, len(rows), BATCH):
    batch = rows[i:i + BATCH]
    src = [r["en"] for r in batch]
    inputs = tok(src, return_tensors="pt", padding=True, truncation=True, max_length=MAX_LEN)
    with torch.no_grad():
        generated = model.generate(
            **inputs,
            max_length=MAX_LEN,
            num_beams=4,
            early_stopping=True,
        )
    hyps.extend(tok.batch_decode(generated, skip_special_tokens=True))
    print(f"{min(i + BATCH, len(rows))}/{len(rows)}", flush=True)

refs = [r["ro"] for r in rows]
bleu = sacrebleu.corpus_bleu(hyps, [refs])
chrf = sacrebleu.corpus_chrf(hyps, [refs])

with open(OUT / "translations.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["id", "en", "reference_ro", "hypothesis_ro"])
    for r, h in zip(rows, hyps):
        w.writerow([r["id"], r["en"], r["ro"], h])

metrics = {
    "model": MODEL_NAME,
    "direction": "en-ro",
    "test_segments": len(rows),
    "bleu": round(bleu.score, 2),
    "bleu_signature": str(bleu),
    "chrf": round(chrf.score, 2),
    "chrf_signature": str(chrf),
    "decode": {"num_beams": 4, "max_length": MAX_LEN, "batch_size": BATCH},
    "seconds": round(time.time() - t0, 1),
    "examples": [
        {"en": r["en"], "reference_ro": r["ro"], "hypothesis_ro": h}
        for r, h in list(zip(rows, hyps))[:5]
    ],
}
with open(OUT / "metrics.json", "w", encoding="utf-8") as f:
    json.dump(metrics, f, ensure_ascii=False, indent=2)
print(json.dumps({k: metrics[k] for k in ("model", "test_segments", "bleu", "chrf", "seconds")}, ensure_ascii=False, indent=2))
