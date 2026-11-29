# -*- coding: utf-8 -*-
"""Prepare a small Romanian-English demo corpus from Tatoeba exports.

Input:  data/raw/{ron_sentences,eng_sentences,ron-eng_links}.tsv.bz2
Output: data/processed/{corpus,train,val,test}.tsv + results/corpus_stats.json
"""
import bz2, json, random, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
RES = ROOT / "results"
PROC.mkdir(parents=True, exist_ok=True)
RES.mkdir(parents=True, exist_ok=True)

MAX_PAIRS = 5000
SEED = 42
random.seed(SEED)

WS = re.compile(r"\s+")
CTRL = re.compile(r"[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e]")
LETTER = re.compile(r"[^\W\d_]", re.UNICODE)


def norm(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = CTRL.sub(" ", text)
    text = text.replace("\u00a0", " ")
    text = WS.sub(" ", text).strip()
    return text


def word_count(text: str) -> int:
    return len([w for w in text.split(" ") if w])


def main():
    # 1. links: first English translation for each Romanian sentence
    ro_to_en = {}
    needed_en = set()
    with bz2.open(RAW / "ron-eng_links.tsv.bz2", "rt", encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) != 2:
                continue
            ro_id, en_id = parts
            if ro_id not in ro_to_en:
                ro_to_en[ro_id] = en_id
                needed_en.add(en_id)

    # 2. Romanian sentences
    ro_sent = {}
    with bz2.open(RAW / "ron_sentences.tsv.bz2", "rt", encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 2)
            if len(parts) != 3:
                continue
            sid, lang, text = parts
            if sid in ro_to_en:
                ro_sent[sid] = norm(text)

    # 3. English sentences (only the ids we need)
    en_sent = {}
    with bz2.open(RAW / "eng_sentences.tsv.bz2", "rt", encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t", 2)
            if len(parts) != 3:
                continue
            sid, lang, text = parts
            if sid in needed_en:
                en_sent[sid] = norm(text)

    # 4. build and filter pairs
    pairs = []
    seen_ro = set()
    seen_pair = set()
    for ro_id, en_id in ro_to_en.items():
        ro = ro_sent.get(ro_id, "")
        en = en_sent.get(en_id, "")
        if not ro or not en:
            continue
        if "http://" in ro.lower() or "https://" in ro.lower():
            continue
        if len(ro) < 2 or len(en) < 2 or len(ro) > 300 or len(en) > 300:
            continue
        if not LETTER.search(ro) or not LETTER.search(en):
            continue
        rw, ew = word_count(ro), word_count(en)
        if rw == 0 or ew == 0:
            continue
        ratio = rw / ew
        if ratio < 0.35 or ratio > 2.8:
            continue
        key = (ro.casefold(), en.casefold())
        if key in seen_pair or ro.casefold() in seen_ro:
            continue
        seen_pair.add(key)
        seen_ro.add(ro.casefold())
        pairs.append({"id": f"tatoeba-{ro_id}-{en_id}", "ro": ro, "en": en})

    random.shuffle(pairs)
    pairs = pairs[:MAX_PAIRS]

    n = len(pairs)
    n_train = int(n * 0.8)
    n_val = int(n * 0.1)
    train = pairs[:n_train]
    val = pairs[n_train:n_train + n_val]
    test = pairs[n_train + n_val:]

    def write(path, rows):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write("id\tro\ten\n")
            for r in rows:
                f.write(f"{r['id']}\t{r['ro']}\t{r['en']}\n")

    write(PROC / "corpus.tsv", pairs)
    write(PROC / "train.tsv", train)
    write(PROC / "val.tsv", val)
    write(PROC / "test.tsv", test)

    def avg(rows, key):
        return round(sum(len(r[key]) for r in rows) / max(1, len(rows)), 2)

    def avg_words(rows, key):
        return round(sum(word_count(r[key]) for r in rows) / max(1, len(rows)), 2)

    stats = {
        "source": "Tatoeba RO-EN links (CC-BY 2.0 FR)",
        "seed": SEED,
        "max_pairs": MAX_PAIRS,
        "pairs_total": n,
        "splits": {
            "train": len(train),
            "val": len(val),
            "test": len(test),
        },
        "avg_chars": {"ro": avg(pairs, "ro"), "en": avg(pairs, "en")},
        "avg_words": {"ro": avg_words(pairs, "ro"), "en": avg_words(pairs, "en")},
        "filters": {
            "max_chars_per_side": 300,
            "word_ratio_range": [0.35, 2.8],
            "deduplicate_by_ro": True,
        },
    }
    with open(RES / "corpus_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
