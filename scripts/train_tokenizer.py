# -*- coding: utf-8 -*-
"""Train a SentencePiece BPE tokenizer on the RO+EN training split."""
import csv, json
from pathlib import Path
import sentencepiece as spm

ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / "data" / "processed" / "train.tsv"
OUTDIR = ROOT / "tokenizer" / "ro-en-bpe-8000"
OUTDIR.mkdir(parents=True, exist_ok=True)
TXT = ROOT / "data" / "processed" / "tokenizer_train.txt"

rows = []
with open(TRAIN, encoding="utf-8", newline="") as f:
    for r in csv.DictReader(f, delimiter="\t"):
        rows.append(r)

with open(TXT, "w", encoding="utf-8", newline="\n") as f:
    for r in rows:
        f.write(r["ro"].strip() + "\n")
        f.write(r["en"].strip() + "\n")

spm.SentencePieceTrainer.train(
    input=str(TXT),
    model_prefix=str(OUTDIR / "spm"),
    vocab_size=8000,
    model_type="bpe",
    character_coverage=1.0,
    pad_id=0, unk_id=1, bos_id=2, eos_id=3,
    pad_piece="<pad>", unk_piece="<unk>", bos_piece="<s>", eos_piece="</s>",
    train_extremely_large_corpus=False,
    num_threads=4,
)

sp = spm.SentencePieceProcessor(model_file=str(OUTDIR / "spm.model"))
samples = [
    "Drepturile omului sunt universale.",
    "The right to education is fundamental.",
]
info = {
    "model": "SentencePiece BPE",
    "vocab_size": sp.get_piece_size(),
    "trained_on": str(TRAIN),
    "lines": len(rows) * 2,
    "samples": [
        {"text": s, "pieces": sp.encode(s, out_type=str), "ids": sp.encode(s, out_type=int)}
        for s in samples
    ],
}
with open(OUTDIR / "tokenizer_info.json", "w", encoding="utf-8") as f:
    json.dump(info, f, ensure_ascii=False, indent=2)
print(json.dumps(info, ensure_ascii=False, indent=2)[:1200])
