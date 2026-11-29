# -*- coding: utf-8 -*-
"""Quick translation demo with the fine-tuned model (EN -> RO)."""
import warnings
warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")
import datetime as dt
from pathlib import Path
import torch
from transformers import MarianMTModel, MarianTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "training" / "model"
OUT = ROOT / "results" / "demo_translations.txt"

SENTENCES = [
    "The weather is nice today.",
    "I want to learn Romanian.",
    "This is a short test.",
    "The students are working on a translation project.",
    "The model was trained on a small parallel corpus.",
]

def main():
    if not (MODEL_DIR / "config.json").exists():
        raise SystemExit(
            "Modelul finisat nu există în training/model. "
            "Rulează mai întâi opțiunea 3 din START_AICI.bat."
        )

    print("Se încarcă modelul finisat...", flush=True)
    tok = MarianTokenizer.from_pretrained(str(MODEL_DIR))
    model = MarianMTModel.from_pretrained(str(MODEL_DIR))
    model.eval()

    inputs = tok(SENTENCES, return_tensors="pt", padding=True, truncation=True, max_length=64)
    with torch.no_grad():
        generated = model.generate(**inputs, max_length=64, num_beams=4, early_stopping=True)
    translations = tok.batch_decode(generated, skip_special_tokens=True)

    lines = []
    lines.append("Demo traducere EN -> RO")
    lines.append("Model: training/model (fine-tuning scurt)")
    lines.append("Data: " + dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    lines.append("=" * 70)
    for src, tgt in zip(SENTENCES, translations):
        lines.append(f"EN: {src}")
        lines.append(f"RO: {tgt}")
        lines.append("-" * 70)
    text = "\n".join(lines)
    print()
    print(text)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(f"\nRezultatul a fost salvat în: {OUT}")

if __name__ == "__main__":
    main()
