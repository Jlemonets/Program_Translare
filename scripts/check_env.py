# -*- coding: utf-8 -*-
"""Check the demo environment and required artifacts."""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = [
    ("torch", "PyTorch"),
    ("transformers", "Transformers"),
    ("sentencepiece", "SentencePiece"),
    ("sacrebleu", "SacreBLEU"),
    ("accelerate", "Accelerate"),
]
FILES = [
    ("data/processed/train.tsv", "corpus antrenare"),
    ("data/processed/val.tsv", "corpus validare"),
    ("data/processed/test.tsv", "corpus test"),
    ("tokenizer/ro-en-bpe-8000/spm.model", "tokenizator BPE"),
    ("baseline/metrics.json", "metrici baseline"),
    ("training/model/config.json", "model finisat"),
]

def main():
    ok = True
    print("=" * 56)
    print("VERIFICARE MEDIU — PRACTICA RO-EN, SAPTAMANILE I-III")
    print("=" * 56)
    print(f"Python: {sys.version.split()[0]}")
    print(f"Folder: {ROOT}")
    print()

    print("Pachete:")
    for mod, name in CHECKS:
        try:
            m = importlib.import_module(mod)
            ver = getattr(m, "__version__", "?")
            print(f"  [OK]      {name:12} {ver}")
        except Exception as e:
            ok = False
            print(f"  [LIPSA]   {name:12} {e}")
    print()

    print("Fișiere:")
    for rel, label in FILES:
        p = ROOT / rel
        if p.exists():
            size = p.stat().st_size
            print(f"  [OK]      {label:18} {rel} ({size/1024:.1f} KB)")
        else:
            ok = False
            print(f"  [LIPSA]   {label:18} {rel}")
    print()

    try:
        import torch
        print(f"Dispozitiv: {'GPU' if torch.cuda.is_available() else 'CPU'} (antrenarea demo rulează pe CPU)")
    except Exception:
        pass

    print()
    if ok:
        print("REZULTAT: mediul este pregătit. Poți rula opțiunea 2 (demo) sau 3 (pipeline complet).")
        return 0
    print("REZULTAT: lipsesc pachete sau fișiere. Vezi INSTRUCTIUNI.md, secțiunea «Dacă ceva nu merge».")
    return 1

if __name__ == "__main__":
    sys.exit(main())
