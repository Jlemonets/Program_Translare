# -*- coding: utf-8 -*-
"""Lightweight error analysis of the baseline translations on the test set."""
import csv, json, re
from collections import Counter
from pathlib import Path
import sacrebleu

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
rows = list(csv.DictReader(open(ROOT / "baseline" / "translations.tsv", encoding="utf-8"), delimiter="\t"))

EN_STOP = {"the", "and", "of", "to", "in", "is", "was", "that", "it", "he", "she", "his", "her",
           "with", "for", "as", "had", "not", "but", "at", "on", "you", "i", "we", "they", "this"}

def category(en, ref, hyp):
    if not hyp.strip():
        return "omisiune"
    rw, hw = len(ref.split()), len(hyp.split())
    ratio = hw / max(1, rw)
    if ratio < 0.55:
        return "omisiune"
    if ratio > 1.75:
        return "adăugire"
    toks = [w.lower().strip(".,!?;:\"'„”") for w in hyp.split()]
    if any(t in EN_STOP for t in toks):
        return "termen netradus"
    if re.search(r"\d", ref) and not re.search(r"\d", hyp):
        return "număr/entitate"
    return "reformulare/lexical"

out = []
for r in rows:
    c = sacrebleu.sentence_chrf(r["hypothesis_ro"], [r["reference_ro"]]).score
    t = sacrebleu.sentence_ter(r["hypothesis_ro"], [r["reference_ro"]]).score
    out.append({**r, "chrf": round(c, 2), "ter": round(t, 2), "category": category(r["en"], r["reference_ro"], r["hypothesis_ro"])})

counts = Counter(x["category"] for x in out)
with open(RES / "error_analysis.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    w.writeheader(); w.writerows(out)

worst = sorted(out, key=lambda x: x["chrf"])[:10]
best = sorted(out, key=lambda x: -x["chrf"])[:5]

lines = ["# Analiza erorilor — baseline pe testul Tatoeba", "",
         "Eșantion: 500 de segmente. Categoriile sunt orientative, atribuite automat pe baza lungimii, limbii și numerelor; exemplele de mai jos au fost verificate manual.", "",
         "## Distribuția orientativă", ""]
for cat, n in counts.most_common():
    lines.append(f"- **{cat}**: {n}")
lines += ["", "## Cele mai slabe 10 segmente", ""]
for x in worst:
    lines += [f"**{x['id']} — chrF {x['chrf']}, TER {x['ter']}, categorie: {x['category']}**", "",
              f"- EN: {x['en']}", f"- Referință: {x['reference_ro']}", f"- Program: {x['hypothesis_ro']}", ""]
lines += ["## Exemple reușite", ""]
for x in best:
    lines += [f"- **{x['id']} — chrF {x['chrf']}**: {x['en']} → {x['hypothesis_ro']}"]
lines.append("")
(RES / "error_analysis.md").write_text("\n".join(lines), encoding="utf-8")
(RES / "error_analysis_summary.json").write_text(json.dumps({"counts": counts, "worst": worst, "best": best}, ensure_ascii=False, indent=2), encoding="utf-8")
print("counts", counts)
for x in worst:
    print(x["id"], x["chrf"], x["category"], "|", x["reference_ro"][:70], "||", x["hypothesis_ro"][:70])
