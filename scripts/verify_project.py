# -*- coding: utf-8 -*-
"""Verify that the project artifacts exist and print a compact summary."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    ("data/processed/train.tsv", "corpus train"),
    ("data/processed/val.tsv", "corpus val"),
    ("data/processed/test.tsv", "corpus test EN→RO"),
    ("data/ro_en/test.tsv", "corpus test RO→EN"),
    ("tokenizer/ro-en-bpe-8000/spm.model", "tokenizer BPE"),
    ("baseline/metrics.json", "metrici baseline EN→RO"),
    ("baseline_ro_en/metrics.json", "metrici baseline RO→EN"),
    ("training/model/config.json", "model săptămâna 3"),
    ("training/week4/model/config.json", "model săptămâna 4"),
    ("training/week4/train_log.json", "log antrenare săptămâna 4"),
    ("story/a_christmas_carol_ro.txt", "traducere A Christmas Carol"),
    ("story/alice/alice_ro.txt", "traducere Alice"),
    ("story/comparison_stave1_aligned.json", "comparație baseline vs online"),
    ("story/comparison_stave1_week4.json", "comparație model 4 vs online"),
    ("results/model_comparison.json", "compararea modelelor"),
    ("results/inference_benchmark.json", "benchmark inferență"),
    ("results/error_analysis.md", "analiza erorilor"),
    ("../Raport_Comparatie_Traducere.docx", "raport comparare"),
    ("README.md", "README GitHub"),
    ("LICENSE", "licență"),
    ("docs/GITHUB.md", "ghid GitHub"),
    ("docs/RO_EN.md", "ghid RO→EN"),
    ("tests/test_structure.py", "teste de structură"),
]

def main():
    ok = True
    print("=" * 64)
    print("VERIFICARE PROIECT — PRACTICA RO-EN")
    print("=" * 64)
    print(f"Folder: {ROOT}\n")
    print("Fișiere:")
    for rel, label in FILES:
        p = ROOT / rel
        if p.exists():
            print(f"  [OK]    {label:32} {rel}")
        else:
            ok = False
            print(f"  [LIPSA] {label:32} {rel}")

    print("\nRezultate:")
    try:
        m = json.load(open(ROOT / "baseline" / "metrics.json", encoding="utf-8"))
        print(f"  Baseline test: BLEU {m.get('bleu')} | chrF {m.get('chrf')} | TER {m.get('ter', '—')}")
    except Exception as e:
        print("  baseline:", e)
    try:
        m = json.load(open(ROOT / "baseline_ro_en" / "metrics.json", encoding="utf-8"))
        print(f"  Baseline RO→EN: BLEU {m.get('bleu')} | chrF {m.get('chrf')} | TER {m.get('ter')}")
    except Exception as e:
        print("  baseline RO→EN:", e)
    try:
        m = json.load(open(ROOT / "results" / "model_comparison.json", encoding="utf-8"))
        best = m.get("best_model")
        print(f"  Cel mai bun model: {best}")
        for name, r in m.get("models", {}).items():
            print(f"    {name:9} BLEU {r['bleu']:>5} | chrF {r['chrf']:>5} | TER {r['ter']:>5}")
    except Exception as e:
        print("  comparare modele:", e)
    try:
        m = json.load(open(ROOT / "story" / "comparison_stave1_aligned.json", encoding="utf-8"))
        print(f"  Stave I vs online (baseline): BLEU {m['bleu']} | chrF {m['chrf']} | TER {m['ter']}")
    except Exception as e:
        print("  comparație Stave I:", e)
    try:
        m = json.load(open(ROOT / "story" / "alice" / "alice_info.json", encoding="utf-8"))
        print(f"  Alice: {m['segments']} segmente, {m['chapters']} capitole, {m['seconds']} s")
    except Exception as e:
        print("  Alice:", e)

    print()
    if ok:
        print("REZULTAT: proiectul are toate artefactele necesare.")
        print("Demo: py scripts\\translate_cli.py --text \"The weather is nice today.\"")
        return 0
    print("REZULTAT: lipsesc fișiere. Rulează pașii din INSTRUCTIUNI.md.")
    return 1

if __name__ == "__main__":
    sys.exit(main())
