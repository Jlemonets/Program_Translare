# -*- coding: utf-8 -*-
"""Compare the program's Stave I translation with the online Romanian version.

Reference: LaTimp.net online Romanian translation of A Christmas Carol, Stave I.
The comparison is paragraph-aligned against the English source paragraphs.
"""
import csv, datetime as dt, importlib.util, json, re
from pathlib import Path
from bs4 import BeautifulSoup
import sacrebleu

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "story"
HTML = STORY / "latimp.html"
TRANS = STORY / "a_christmas_carol_ro.txt"

spec = importlib.util.spec_from_file_location("ts", ROOT / "scripts" / "translate_story.py")
ts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ts)

def load_reference():
    soup = BeautifulSoup(HTML.read_text(encoding="utf-8"), "html.parser")
    div = soup.find("div", class_="prose")
    ps = []
    for p in div.find_all("p"):
        t = re.sub(r"\s+", " ", p.get_text(" ", strip=True)).strip()
        if not t or t.lower().startswith("download carte") or t.lower().startswith("piesa in format audio"):
            continue
        ps.append(t)
    return ps

def main():
    raw = ts.RAW.read_text(encoding="utf-8")
    paras = ts.clean_paragraphs(raw)
    end = next(i for i, p in enumerate(paras) if p.startswith("STAVE II:"))
    src_paras = paras[1:end]  # skip the "STAVE I" heading
    ref_paras = load_reference()
    print("source paragraphs:", len(src_paras), "reference paragraphs:", len(ref_paras))
    n = min(len(src_paras), len(ref_paras))
    src_paras, ref_paras = src_paras[:n], ref_paras[:n]

    # sentence ranges for each source paragraph (skip the heading sentence)
    ranges = []
    offset = 1
    for p in src_paras:
        count = len(ts.split_sentences([p]))
        ranges.append((offset, offset + count))
        offset += count
    lines = TRANS.read_text(encoding="utf-8").splitlines()
    print("translation lines:", len(lines), "Stave I body sentences:", offset)
    prog_paras = [" ".join(lines[a:b]) for a, b in ranges]

    bleu = sacrebleu.corpus_bleu(prog_paras, [ref_paras])
    chrf = sacrebleu.corpus_chrf(prog_paras, [ref_paras])
    ter = sacrebleu.corpus_ter(prog_paras, [ref_paras])
    print(f"BLEU {bleu.score:.2f}  chrF {chrf.score:.2f}  TER {ter.score:.2f}")

    rows = []
    for i, (src, prog, ref) in enumerate(zip(src_paras, prog_paras, ref_paras), 1):
        c = sacrebleu.sentence_chrf(prog, [ref]).score
        t = sacrebleu.sentence_ter(prog, [ref]).score
        rows.append({"id": f"p{i:03d}", "en": src, "program_ro": prog, "reference_ro": ref,
                     "chrf": round(c, 2), "ter": round(t, 2)})

    with open(STORY / "comparison_stave1.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "en", "program_ro", "reference_ro", "chrf", "ter"],
                           delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    summary = {
        "book": "A Christmas Carol",
        "stave": "I",
        "reference": "LaTimp.net online Romanian translation",
        "reference_url": "https://www.latimp.net/un-colind-de-craciun-de-charles-dickens-carte-de-citit-online-si-download-pdf/",
        "program_model": "Helsinki-NLP/opus-mt-en-ro (baseline)",
        "paragraphs": n,
        "bleu": round(bleu.score, 2),
        "chrf": round(chrf.score, 2),
        "ter": round(ter.score, 2),
        "created": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    (STORY / "comparison_stave1.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nCele mai mari diferențe (chrF mic):")
    for r in sorted(rows, key=lambda x: x["chrf"])[:5]:
        print(f"  {r['id']} chrF={r['chrf']} TER={r['ter']}")
        print("   EN:", r["en"][:160])
        print("   PROG:", r["program_ro"][:160])
        print("   REF:", r["reference_ro"][:160])
    print("\nCele mai mici diferențe (chrF mare):")
    for r in sorted(rows, key=lambda x: -x["chrf"])[:3]:
        print(f"  {r['id']} chrF={r['chrf']} TER={r['ter']}")

if __name__ == "__main__":
    main()
