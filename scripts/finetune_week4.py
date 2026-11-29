# -*- coding: utf-8 -*-
"""Week 4: longer MarianMT fine-tuning with validation/checkpoints and test evaluation."""
import csv, json, os, time
from pathlib import Path
import torch
import sacrebleu
from torch.utils.data import Dataset
from transformers import (
    MarianMTModel, MarianTokenizer,
    Trainer, TrainingArguments, DataCollatorForSeq2Seq,
)

os.environ["TOKENIZERS_PARALLELISM"] = "false"
ROOT = Path(__file__).resolve().parents[1]
TRAIN = ROOT / "data" / "processed" / "train.tsv"
VAL = ROOT / "data" / "processed" / "val.tsv"
TEST = ROOT / "data" / "processed" / "test.tsv"
OUT = ROOT / "training" / "week4"
OUT.mkdir(parents=True, exist_ok=True)
MODEL_NAME = "Helsinki-NLP/opus-mt-en-ro"
MAX_LEN = 128
MAX_STEPS = 300
BATCH = 8

def read_tsv(path, limit=None):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    return rows[:limit] if limit else rows

train_rows = read_tsv(TRAIN)
val_rows = read_tsv(VAL, 200)
test_rows = read_tsv(TEST)

class PairDataset(Dataset):
    def __init__(self, rows):
        self.rows = rows
    def __len__(self):
        return len(self.rows)
    def __getitem__(self, i):
        return self.rows[i]

print("loading model ...", flush=True)
tok = MarianTokenizer.from_pretrained(MODEL_NAME)
model = MarianMTModel.from_pretrained(MODEL_NAME)
model.config.use_cache = False

def collate(batch):
    src = [r["en"] for r in batch]
    tgt = [r["ro"] for r in batch]
    model_inputs = tok(src, max_length=MAX_LEN, truncation=True, padding=True, return_tensors="pt")
    labels = tok(tgt, max_length=MAX_LEN, truncation=True, padding=True, return_tensors="pt")["input_ids"]
    labels[labels == tok.pad_token_id] = -100
    model_inputs["labels"] = labels
    return model_inputs

args = TrainingArguments(
    output_dir=str(OUT / "checkpoint"),
    per_device_train_batch_size=BATCH,
    per_device_eval_batch_size=BATCH,
    learning_rate=3e-5,
    max_steps=MAX_STEPS,
    warmup_steps=30,
    weight_decay=0.01,
    logging_steps=25,
    eval_strategy="steps",
    eval_steps=100,
    save_steps=100,
    save_total_limit=2,
    load_best_model_at_end=True,
    metric_for_best_model="eval_loss",
    greater_is_better=False,
    report_to="none",
    use_cpu=True,
    remove_unused_columns=False,
    dataloader_num_workers=0,
    seed=42,
    fp16=False,
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=PairDataset(train_rows),
    eval_dataset=PairDataset(val_rows),
    data_collator=collate,
)

t0 = time.time()
train_result = trainer.train()
train_seconds = round(time.time() - t0, 1)
trainer.save_model(str(OUT / "model"))
tok.save_pretrained(str(OUT / "model"))

# evaluate on the full test set
model = trainer.model
model.eval()
hyps = []
t0 = time.time()
with torch.no_grad():
    for i in range(0, len(test_rows), 8):
        batch = test_rows[i:i + 8]
        inputs = tok([r["en"] for r in batch], return_tensors="pt", padding=True, truncation=True, max_length=MAX_LEN)
        generated = model.generate(**inputs, max_length=MAX_LEN, num_beams=4, early_stopping=True)
        hyps.extend(tok.batch_decode(generated, skip_special_tokens=True))
refs = [r["ro"] for r in test_rows]
bleu = sacrebleu.corpus_bleu(hyps, [refs])
chrf = sacrebleu.corpus_chrf(hyps, [refs])
ter = sacrebleu.corpus_ter(hyps, [refs])

with open(OUT / "translations_test.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["id", "en", "reference_ro", "hypothesis_ro"])
    for r, h in zip(test_rows, hyps):
        w.writerow([r["id"], r["en"], r["ro"], h])

log = {
    "model": MODEL_NAME,
    "train_rows": len(train_rows),
    "val_rows": len(val_rows),
    "test_rows": len(test_rows),
    "max_steps": MAX_STEPS,
    "batch_size": BATCH,
    "learning_rate": 3e-5,
    "train_seconds": train_seconds,
    "train_loss": round(train_result.training_loss, 4),
    "eval_loss_best": round(trainer.state.best_metric, 4) if trainer.state.best_metric is not None else None,
    "test_bleu": round(bleu.score, 2),
    "test_chrf": round(chrf.score, 2),
    "test_ter": round(ter.score, 2),
    "log_history": trainer.state.log_history,
}
(OUT / "train_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: log[k] for k in ("train_loss", "eval_loss_best", "train_seconds", "test_bleu", "test_chrf", "test_ter")}, ensure_ascii=False, indent=2))
