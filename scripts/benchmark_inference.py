# -*- coding: utf-8 -*-
"""Benchmark inference settings for the baseline MarianMT model (100 test segments)."""
import csv, json, time, warnings
from pathlib import Path
import torch
import sacrebleu
from transformers import MarianMTModel, MarianTokenizer

warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "data" / "processed" / "test.tsv"
RES = ROOT / "results"
MODEL = "Helsinki-NLP/opus-mt-en-ro"
N = 100

CONFIGS = [
    ("fast", 32, 1, 128),
    ("balanced", 16, 2, 128),
    ("quality", 16, 4, 128),
    ("quality160", 16, 4, 160),
]

with open(TEST, encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))[:N]
refs = [r["ro"] for r in rows]

tok = MarianTokenizer.from_pretrained(MODEL)
model = MarianMTModel.from_pretrained(MODEL)
model.eval()
torch.set_num_threads(min(8, torch.get_num_threads()))

results = {}
for name, batch, beams, max_len in CONFIGS:
    hyps = []
    t0 = time.time()
    with torch.no_grad():
        for i in range(0, len(rows), batch):
            b = rows[i:i + batch]
            inputs = tok([r["en"] for r in b], return_tensors="pt", padding=True, truncation=True, max_length=max_len)
            generated = model.generate(**inputs, max_length=max_len, num_beams=beams, early_stopping=True)
            hyps.extend(tok.batch_decode(generated, skip_special_tokens=True))
    secs = time.time() - t0
    bleu = sacrebleu.corpus_bleu(hyps, [refs])
    chrf = sacrebleu.corpus_chrf(hyps, [refs])
    ter = sacrebleu.corpus_ter(hyps, [refs])
    results[name] = {
        "batch": batch, "beams": beams, "max_length": max_len,
        "seconds": round(secs, 1), "segments_per_second": round(len(rows) / secs, 1),
        "bleu": round(bleu.score, 2), "chrf": round(chrf.score, 2), "ter": round(ter.score, 2),
    }
    print(name, results[name], flush=True)

(RES / "inference_benchmark.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
lines = ["# Benchmark inferență (100 segmente, baseline)", "",
         "| Config | Batch | Beams | Max len | Timp | Segmente/s | BLEU | chrF | TER |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for name, r in results.items():
    lines.append(f"| {name} | {r['batch']} | {r['beams']} | {r['max_length']} | {r['seconds']} s | {r['segments_per_second']} | {r['bleu']:.2f} | {r['chrf']:.2f} | {r['ter']:.2f} |")
(RES / "inference_benchmark.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
