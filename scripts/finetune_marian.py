# -*- coding: utf-8 -*-
"""Short MarianMT fine-tuning on the demo EN-RO corpus (pipeline check)."""
import warnings
warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")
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
TEST = ROOT / "data" / "processed" / "test.tsv"
OUT = ROOT / "training"
OUT.mkdir(parents=True, exist_ok=True)
MODEL_NAME = "Helsinki-NLP/opus-mt-en-ro"
MAX_LEN = 64
TRAIN_ROWS = 400
MAX_STEPS = 20
BATCH = 8

def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

train_rows = read_tsv(TRAIN)[:TRAIN_ROWS]
test_rows = read_tsv(TEST)[:100]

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

data_collator = DataCollatorForSeq2Seq(tokenizer=tok, model=model, padding=True)

def preprocess(batch):
    # batch is a list of dicts from PairDataset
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
    gradient_accumulation_steps=1,
    learning_rate=2e-5,
    max_steps=MAX_STEPS,
    logging_steps=5,
    save_steps=MAX_STEPS,
    save_total_limit=1,
    report_to="none",
    use_cpu=True,
    remove_unused_columns=False,
    dataloader_num_workers=0,
    seed=42,
    warmup_steps=5,
    fp16=False,
)

trainer = Trainer(
    model=model,
    args=args,
    train_dataset=PairDataset(train_rows),
    data_collator=preprocess,
)

t0 = time.time()
train_result = trainer.train()
train_seconds = round(time.time() - t0, 1)
trainer.save_model(str(OUT / "model"))
tok.save_pretrained(str(OUT / "model"))
log = {
    "model": MODEL_NAME,
    "train_rows": len(train_rows),
    "max_steps": MAX_STEPS,
    "batch_size": BATCH,
    "learning_rate": 2e-5,
    "train_seconds": train_seconds,
    "train_loss": round(train_result.training_loss, 4),
    "log_history": trainer.state.log_history,
}

# evaluate the fine-tuned checkpoint on a 100-segment slice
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
log.update({
    "eval_segments": len(test_rows),
    "eval_bleu": round(bleu.score, 2),
    "eval_chrf": round(chrf.score, 2),
    "eval_seconds": round(time.time() - t0, 1),
    "examples": [
        {"en": r["en"], "reference_ro": r["ro"], "hypothesis_ro": h}
        for r, h in list(zip(test_rows, hyps))[:3]
    ],
})
with open(OUT / "train_log.json", "w", encoding="utf-8") as f:
    json.dump(log, f, ensure_ascii=False, indent=2)
with open(OUT / "translations_finetuned.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["id", "en", "reference_ro", "hypothesis_ro"])
    for r, h in zip(test_rows, hyps):
        w.writerow([r["id"], r["en"], r["ro"], h])
print(json.dumps({k: log[k] for k in ("train_loss", "train_seconds", "eval_bleu", "eval_chrf", "eval_seconds")}, ensure_ascii=False, indent=2))
