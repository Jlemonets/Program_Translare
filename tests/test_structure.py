# -*- coding: utf-8 -*-
"""Smoke tests for the project structure (no model download required)."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "README.md",
    "LICENSE",
    "NOTICE.md",
    ".gitignore",
    "requirements.txt",
    "INSTRUCTIUNI.md",
    "data/processed/train.tsv",
    "data/processed/val.tsv",
    "data/processed/test.tsv",
    "data/ro_en/train.tsv",
    "data/ro_en/val.tsv",
    "data/ro_en/test.tsv",
    "tokenizer/ro-en-bpe-8000/spm.model",
    "baseline/metrics.json",
    "baseline_ro_en/metrics.json",
    "training/model/config.json",
    "training/week4/model/config.json",
    "story/a_christmas_carol_ro.txt",
    "story/alice/alice_ro.txt",
    "results/model_comparison.json",
    "results/inference_benchmark.json",
    "results/error_analysis.md",
    "docs/ARHITECTURA.md",
    "docs/RO_EN.md",
    "docs/GITHUB.md",
    "configs/baseline.json",
    "configs/ro_en.json",
    "reports/example_comparison_sample.tsv",
]

class StructureTests(unittest.TestCase):
    def test_required_files(self):
        missing = [rel for rel in REQUIRED if not (ROOT / rel).exists()]
        self.assertEqual(missing, [], f"Lipsesc fișiere: {missing}")

    def test_metrics_json(self):
        for rel, keys in [
            ("baseline/metrics.json", {"bleu", "chrf"}),
            ("baseline_ro_en/metrics.json", {"bleu", "chrf", "ter"}),
            ("results/model_comparison.json", {"models", "best_model"}),
            ("results/inference_benchmark.json", {"fast", "balanced", "quality"}),
        ]:
            data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            for key in keys:
                self.assertIn(key, data, f"{rel} nu conține {key}")

    def test_readme_sections(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        for section in ["Funcționalități", "Rezultate", "Pornire rapidă", "Documentație"]:
            self.assertIn(section, text)

    def test_gitignore_excludes_models_and_raw_data(self):
        text = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pattern in ["training/model/", "*.safetensors", "data/raw/*.bz2"]:
            self.assertIn(pattern, text)

    def test_ro_en_corpus_columns(self):
        header = (ROOT / "data/ro_en/test.tsv").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(header.split("\t"), ["id", "ro", "en"])

if __name__ == "__main__":
    unittest.main()
