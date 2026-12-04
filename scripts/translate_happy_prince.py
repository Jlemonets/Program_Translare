# -*- coding: utf-8 -*-
"""Translate The Happy Prince in both directions and compare with the bilingual reference.

EN→RO: English original -> Romanian, compared with the Romanian translation.
RO→EN: Romanian translation -> English, compared with the English original.
"""
import csv, importlib.util, json, re, time, warnings
from pathlib import Path
from bs4 import BeautifulSoup
import sacrebleu
import torch
from transformers import MarianMTModel, MarianTokenizer

warnings.filterwarnings("ignore", message="Recommended: pip install sacremoses.")

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "story" / "happy_prince"
OUT.mkdir(parents=True, exist_ok=True)
EN_HTML = OUT / "celt_en.html"
RO_HTML = OUT / "fairytalez_ro.html"
BATCH = 16
MAX_LEN = 160
BEAMS = 2
MODELS = {
    "en-ro": "Helsinki-NLP/opus-mt-en-ro",
    "ro-en": "Helsinki-NLP/opus-mt-ROMANCE-en",
}

spec = importlib.util.spec_from_file_location("ac", ROOT / "scripts" / "align_compare.py")
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)
spec2 = importlib.util.spec_from_file_location("ts", ROOT / "scripts" / "translate_story.py")
ts = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(ts)

def english_paragraphs():
    soup = BeautifulSoup(EN_HTML.read_text(encoding="utf-8"), "html.parser")
    ps = []
    for p in soup.find_all("p"):
        t = re.sub(r"\s+", " ", p.get_text(" ", strip=True)).strip()
        if not t or t.startswith("p.") or t == "* * *":
            continue
        ps.append(t)
    return ps

def romanian_paragraphs():
    soup = BeautifulSoup(RO_HTML.read_text(encoding="utf-8"), "html.parser")
    art = soup.find("article", id="post-6840")
    ps = [re.sub(r"\s+", " ", p.get_text(" ", strip=True)).strip() for p in art.find_all("p")]
    ps = [p for p in ps if p]
    return ps[1:86]

def translate_paragraphs(paras, model_name):
    tok = MarianTokenizer.from_pretrained(model_name)
    model = MarianMTModel.from_pretrained(model_name)
    model.eval()
    torch.set_num_threads(min(8, torch.get_num_threads()))
    items = []
    for pi, para in enumerate(paras):
        for s in ts.split_sentences([para]):
            items.append({"para": pi, "en": s})
    t0 = time.time()
    with torch.no_grad():
        for i in range(0, len(items), BATCH):
            batch = items[i:i + BATCH]
            inputs = tok([x["en"] for x in batch], return_tensors="pt", padding=True, truncation=True, max_length=MAX_LEN)
            generated = model.generate(**inputs, max_length=MAX_LEN, num_beams=BEAMS, early_stopping=True)
            for item, hyp in zip(batch, tok.batch_decode(generated, skip_special_tokens=True)):
                item["out"] = hyp
    prog = []
    for pi in range(len(paras)):
        prog.append(" ".join(x["out"] for x in items if x["para"] == pi))
    return prog, items, round(time.time() - t0, 1)

def metrics(prog_paras, src_paras, ref_paras):
    groups = ac.align(src_paras, ref_paras)
    hyps = [" ".join(prog_paras[i:ni]) for i, ni, j, nj in groups]
    refs = [" ".join(ref_paras[j:nj]) for i, ni, j, nj in groups]
    bleu = sacrebleu.corpus_bleu(hyps, [refs])
    chrf = sacrebleu.corpus_chrf(hyps, [refs])
    ter = sacrebleu.corpus_ter(hyps, [refs])
    return {"groups": len(groups), "bleu": round(bleu.score, 2), "chrf": round(chrf.score, 2), "ter": round(ter.score, 2)}, groups, hyps, refs

def main():
    en = english_paragraphs()
    ro = romanian_paragraphs()
    (OUT / "happy_prince_en.txt").write_text("\n\n".join(en) + "\n", encoding="utf-8")
    (OUT / "happy_prince_ro_reference.txt").write_text("\n\n".join(ro) + "\n", encoding="utf-8")

    print(f"EN paragraphs: {len(en)}, RO paragraphs: {len(ro)}", flush=True)

    print("EN→RO ...", flush=True)
    en_ro, en_ro_items, en_ro_secs = translate_paragraphs(en, MODELS["en-ro"])
    print("RO→EN ...", flush=True)
    ro_en, ro_en_items, ro_en_secs = translate_paragraphs(ro, MODELS["ro-en"])

    en_ro_metrics, en_ro_groups, en_ro_hyps, en_ro_refs = metrics(en_ro, en, ro)
    ro_en_metrics, ro_en_groups, ro_en_hyps, ro_en_refs = metrics(ro_en, ro, en)

    (OUT / "happy_prince_en_ro.txt").write_text("\n\n".join(en_ro) + "\n", encoding="utf-8")
    (OUT / "happy_prince_ro_en.txt").write_text("\n\n".join(ro_en) + "\n", encoding="utf-8")

    with open(OUT / "happy_prince_en_ro.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writerow(["id", "para", "en", "ro_program"])
        for i, x in enumerate(en_ro_items, 1):
            w.writerow([f"e{i:04d}", x["para"], x["en"], x["out"]])

    with open(OUT / "happy_prince_ro_en.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writerow(["id", "para", "ro", "en_program"])
        for i, x in enumerate(ro_en_items, 1):
            w.writerow([f"r{i:04d}", x["para"], x["en"], x["out"]])

    with open(OUT / "happy_prince_comparison.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writerow(["direction", "group", "source", "program", "reference"])
        for k, ((i, ni, j, nj), hyp, ref) in enumerate(zip(en_ro_groups, en_ro_hyps, en_ro_refs), 1):
            w.writerow(["en-ro", k, " ".join(en[i:ni]), hyp, ref])
        for k, ((i, ni, j, nj), hyp, ref) in enumerate(zip(ro_en_groups, ro_en_hyps, ro_en_refs), 1):
            w.writerow(["ro-en", k, " ".join(ro[i:ni]), hyp, ref])

    info = {
        "work": "The Happy Prince",
        "author": "Oscar Wilde",
        "reference": "Fairytalez Romanian translation + English original (CELT)",
        "directions": {
            "en-ro": {"model": MODELS["en-ro"], "paragraphs": len(en), "segments": len(en_ro_items), "seconds": en_ro_secs, **en_ro_metrics},
            "ro-en": {"model": MODELS["ro-en"], "paragraphs": len(ro), "segments": len(ro_en_items), "seconds": ro_en_secs, **ro_en_metrics},
        },
        "decode": {"batch_size": BATCH, "num_beams": BEAMS, "max_length": MAX_LEN},
    }
    (OUT / "happy_prince_info.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(info, ensure_ascii=False, indent=2))
    print("\nEN→RO sample:")
    print("EN:", en[0][:200])
    print("RO program:", en_ro[0][:200])
    print("RO reference:", ro[0][:200])
    print("\nRO→EN sample:")
    print("RO:", ro[0][:200])
    print("EN program:", ro_en[0][:200])
    print("EN reference:", en[0][:200])

if __name__ == "__main__":
    main()
