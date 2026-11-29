# -*- coding: utf-8 -*-
"""Translate the first 398 story segments (Stave I heading + body) with the week-4 model."""
import csv, time
from pathlib import Path
import torch
from transformers import MarianMTModel, MarianTokenizer

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "story"
MODEL = ROOT / "training" / "week4" / "model"
OUT = STORY / "a_christmas_carol_ro_week4.txt"
BATCH = 8
MAX_LEN = 256

def main():
    lines = (STORY / "a_christmas_carol_en.txt").read_text(encoding="utf-8").splitlines()
    sentences = lines[:398]  # Stave I heading + 397 body sentences
    print("segments", len(sentences))
    tok = MarianTokenizer.from_pretrained(str(MODEL))
    model = MarianMTModel.from_pretrained(str(MODEL))
    model.eval()
    torch.set_num_threads(min(8, torch.get_num_threads()))
    hyps = []
    t0 = time.time()
    for i in range(0, len(sentences), BATCH):
        batch = sentences[i:i + BATCH]
        inputs = tok(batch, return_tensors="pt", padding=True, truncation=True, max_length=MAX_LEN)
        with torch.no_grad():
            generated = model.generate(**inputs, max_length=MAX_LEN, num_beams=4, early_stopping=True)
        hyps.extend(tok.batch_decode(generated, skip_special_tokens=True))
        print(f"{min(i + BATCH, len(sentences))}/{len(sentences)}", flush=True)
    OUT.write_text("\n".join(hyps) + "\n", encoding="utf-8")
    print("written", OUT, "seconds", round(time.time() - t0, 1))

if __name__ == "__main__":
    main()
