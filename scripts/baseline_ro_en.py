# -*- coding: utf-8 -*-
"""Baseline Romanian -> English translation with MarianMT (opus-mt-ROMANCE-en)."""
import csv, json, time, warnings
from pathlib import Path
import torch
import sacrebleu
from transformers import MarianMTModel, MarianTokenizer

warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "data" / "ro_en" / "test.tsv"
OUT = ROOT / "baseline_ro_en"
OUT.mkdir(exist_ok=True)
MODEL = "Helsinki-NLP/opus-mt-ROMANCE-en"
BATCH = 16
MAX_LEN = 128
BEAMS = 4

rows = list(csv.DictReader(open(TEST, encoding="utf-8"), delimiter="\t"))
tok = MarianTokenizer.from_pretrained(MODEL)
model = MarianMTModel.from_pretrained(MODEL)
model.eval()
torch.set_num_threads(min(8, torch.get_num_threads()))

hyps = []
t0 = time.time()
with torch.no_grad():
    for i in range(0, len(rows), BATCH):
        b = rows[i:i + BATCH]
        inputs = tok([r["ro"] for r in b], return_tensors="pt", padding=True, truncation=True, max_length=MAX_LEN)
        generated = model.generate(**inputs, max_length=MAX_LEN, num_beams=BEAMS, early_stopping=True)
        hyps.extend(tok.batch_decode(generated, skip_special_tokens=True))
        print(f"{min(i + BATCH, len(rows))}/{len(rows)}", flush=True)

refs = [r["en"] for r in rows]
bleu = sacrebleu.corpus_bleu(hyps, [refs])
chrf = sacrebleu.corpus_chrf(hyps, [refs])
ter = sacrebleu.corpus_ter(hyps, [refs])

with open(OUT / "translations.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    w.writerow(["id", "ro", "reference_en", "hypothesis_en"])
    for r, h in zip(rows, hyps):
        w.writerow([r["id"], r["ro"], r["en"], h])

metrics = {
    "model": MODEL,
    "direction": "ro-en",
    "test_segments": len(rows),
    "bleu": round(bleu.score, 2),
    "chrf": round(chrf.score, 2),
    "ter": round(ter.score, 2),
    "seconds": round(time.time() - t0, 1),
    "decode": {"batch_size": BATCH, "num_beams": BEAMS, "max_length": MAX_LEN},
    "examples": [{"ro": r["ro"], "reference_en": r["en"], "hypothesis_en": h} for r, h in list(zip(rows, hyps))[:5]],
}
(OUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: metrics[k] for k in ("model", "test_segments", "bleu", "chrf", "ter", "seconds")}, ensure_ascii=False, indent=2))
