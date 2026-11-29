# -*- coding: utf-8 -*-
"""Evaluate baseline, week-3 and week-4 models on the same test set."""
import csv, json, time, warnings
from pathlib import Path
import torch
import sacrebleu
from transformers import MarianMTModel, MarianTokenizer

warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "data" / "processed" / "test.tsv"
RES = ROOT / "results"
RES.mkdir(exist_ok=True)
BATCH = 16
MAX_LEN = 128
BEAMS = 4

MODELS = {
    "baseline": {"path": "Helsinki-NLP/opus-mt-en-ro", "translations": ROOT / "baseline" / "translations.tsv"},
    "week3": {"path": str(ROOT / "training" / "model"), "translations": ROOT / "training" / "translations_week3.tsv"},
    "week4": {"path": str(ROOT / "training" / "week4" / "model"), "translations": ROOT / "training" / "week4" / "translations_test.tsv"},
}

def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

test_rows = read_tsv(TEST)

def load_translations(path):
    if not path.exists():
        return None
    rows = read_tsv(path)
    if len(rows) != len(test_rows):
        return None
    return [r["hypothesis_ro"] for r in rows]

def translate_model(model_path):
    tok = MarianTokenizer.from_pretrained(model_path)
    model = MarianMTModel.from_pretrained(model_path)
    model.eval()
    torch.set_num_threads(min(8, torch.get_num_threads()))
    hyps = []
    t0 = time.time()
    with torch.no_grad():
        for i in range(0, len(test_rows), BATCH):
            batch = test_rows[i:i + BATCH]
            inputs = tok([r["en"] for r in batch], return_tensors="pt", padding=True, truncation=True, max_length=MAX_LEN)
            generated = model.generate(**inputs, max_length=MAX_LEN, num_beams=BEAMS, early_stopping=True)
            hyps.extend(tok.batch_decode(generated, skip_special_tokens=True))
    return hyps, time.time() - t0, tok

def main():
    refs = [r["ro"] for r in test_rows]
    results = {}
    for name, info in MODELS.items():
        hyps = load_translations(info["translations"])
        seconds = None
        if hyps is None:
            print(f"translating with {name} ...", flush=True)
            hyps, seconds, tok = translate_model(info["path"])
            with open(info["translations"], "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f, delimiter="\t", lineterminator="\n")
                w.writerow(["id", "en", "reference_ro", "hypothesis_ro"])
                for r, h in zip(test_rows, hyps):
                    w.writerow([r["id"], r["en"], r["ro"], h])
        bleu = sacrebleu.corpus_bleu(hyps, [refs])
        chrf = sacrebleu.corpus_chrf(hyps, [refs])
        ter = sacrebleu.corpus_ter(hyps, [refs])
        results[name] = {
            "model": info["path"],
            "segments": len(test_rows),
            "bleu": round(bleu.score, 2),
            "chrf": round(chrf.score, 2),
            "ter": round(ter.score, 2),
            "seconds": round(seconds, 1) if seconds else None,
        }
        print(name, results[name], flush=True)

    best = max(results, key=lambda k: results[k]["chrf"])
    summary = {"test_segments": len(test_rows), "best_model": best, "models": results}
    (RES / "model_comparison.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# Compararea modelelor pe testul Tatoeba", "", "| Model | Segmente | BLEU | chrF | TER | Timp |", "|---|---:|---:|---:|---:|---:|"]
    for name, r in results.items():
        t = f"{r['seconds']} s" if r["seconds"] else "—"
        lines.append(f"| {name} | {r['segments']} | {r['bleu']:.2f} | {r['chrf']:.2f} | {r['ter']:.2f} | {t} |")
    lines += ["", f"Cel mai bun model după chrF: **{best}**.", ""]
    (RES / "model_comparison.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
