# -*- coding: utf-8 -*-
"""Align source/reference paragraphs (length + sentence-count DP) and compare."""
import argparse, csv, datetime as dt, importlib.util, json, math
from pathlib import Path
from bs4 import BeautifulSoup
import sacrebleu

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "story"

spec = importlib.util.spec_from_file_location("ts", ROOT / "scripts" / "translate_story.py")
ts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ts)

def load_reference():
    soup = BeautifulSoup((STORY / "latimp.html").read_text(encoding="utf-8"), "html.parser")
    div = soup.find("div", class_="prose")
    out = []
    for p in div.find_all("p"):
        t = " ".join(p.get_text(" ", strip=True).split())
        if not t or t.lower().startswith("download carte") or t.lower().startswith("piesa in format audio"):
            continue
        out.append(t)
    return out

def align(src_paras, ref_paras):
    N, M = len(src_paras), len(ref_paras)
    src_len = [len(p) for p in src_paras]
    ref_len = [len(p) for p in ref_paras]
    src_sent = [len(ts.split_sentences([p])) for p in src_paras]
    ref_sent = [len(ts.split_sentences([p])) for p in ref_paras]
    moves = [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 2), (1, 4), (4, 1)]
    INF = 1e18
    dp = [[INF] * (M + 1) for _ in range(N + 1)]
    back = [[None] * (M + 1) for _ in range(N + 1)]
    dp[0][0] = 0.0
    for i in range(N + 1):
        for j in range(M + 1):
            if dp[i][j] >= INF:
                continue
            for a, b in moves:
                ni, nj = i + a, j + b
                if ni > N or nj > M:
                    continue
                sl = sum(src_len[i:ni]); rl = sum(ref_len[j:nj])
                ss = sum(src_sent[i:ni]); rs = sum(ref_sent[j:nj])
                lc = abs(math.log((sl + 1) / (rl + 1)))
                sc = abs(math.log((ss + 1) / (rs + 1)))
                size = 0.15 * ((a - 1) + (b - 1))
                diag = 0.3 * abs(ni / N - nj / M)
                cost = lc + 0.6 * sc + size + diag
                if dp[i][j] + cost < dp[ni][nj]:
                    dp[ni][nj] = dp[i][j] + cost
                    back[ni][nj] = (i, j)
    groups = []
    i, j = N, M
    while i > 0 or j > 0:
        pi, pj = back[i][j]
        groups.append((pi, i, pj, j))
        i, j = pi, pj
    groups.reverse()
    return groups

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trans", default=str(STORY / "a_christmas_carol_ro.txt"))
    ap.add_argument("--out", default="comparison_stave1_aligned")
    args = ap.parse_args()
    trans_path = Path(args.trans)
    raw = ts.RAW.read_text(encoding="utf-8")
    paras = ts.clean_paragraphs(raw)
    end = next(i for i, p in enumerate(paras) if p.startswith("STAVE II:"))
    src_paras = paras[1:end]
    ref_paras = load_reference()
    print("source", len(src_paras), "reference", len(ref_paras))

    ranges = []
    offset = 1
    for p in src_paras:
        count = len(ts.split_sentences([p]))
        ranges.append((offset, offset + count))
        offset += count
    lines = trans_path.read_text(encoding="utf-8").splitlines()
    prog_paras = [" ".join(lines[a:b]) for a, b in ranges]

    groups = align(src_paras, ref_paras)
    print("aligned groups", len(groups))
    rows = []
    for k, (i, ni, j, nj) in enumerate(groups, 1):
        src = " ".join(src_paras[i:ni])
        prog = " ".join(prog_paras[i:ni])
        ref = " ".join(ref_paras[j:nj])
        c = sacrebleu.sentence_chrf(prog, [ref]).score
        t = sacrebleu.sentence_ter(prog, [ref]).score
        rows.append({"id": f"g{k:03d}", "src_i": i, "src_n": ni - i,
                     "ref_j": j, "ref_n": nj - j,
                     "en": src, "program_ro": prog, "reference_ro": ref,
                     "chrf": round(c, 2), "ter": round(t, 2)})

    prog_all = [r["program_ro"] for r in rows]
    ref_all = [r["reference_ro"] for r in rows]
    bleu = sacrebleu.corpus_bleu(prog_all, [ref_all])
    chrf = sacrebleu.corpus_chrf(prog_all, [ref_all])
    ter = sacrebleu.corpus_ter(prog_all, [ref_all])
    print(f"BLEU {bleu.score:.2f} chrF {chrf.score:.2f} TER {ter.score:.2f}")

    with open(STORY / (args.out + ".tsv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter="\t",
                           quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writeheader(); w.writerows(rows)

    summary = {
        "book": "A Christmas Carol", "stave": "I",
        "reference": "LaTimp.net online Romanian translation",
        "reference_url": "https://www.latimp.net/un-colind-de-craciun-de-charles-dickens-carte-de-citit-online-si-download-pdf/",
        "program_model": "Helsinki-NLP/opus-mt-en-ro (baseline)" if "week4" not in trans_path.name else "training/week4/model",
        "program_translation": trans_path.name,
        "groups": len(rows), "source_paragraphs": len(src_paras), "reference_paragraphs": len(ref_paras),
        "bleu": round(bleu.score, 2), "chrf": round(chrf.score, 2), "ter": round(ter.score, 2),
        "created": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    (STORY / (args.out + ".json")).write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nAliniere în zona 45-60:")
    for r in rows:
        if 42 <= r["src_i"] <= 58:
            print(f"{r['id']} src[{r['src_i']}:{r['src_i']+r['src_n']}] ref[{r['ref_j']}:{r['ref_j']+r['ref_n']}] chrF={r['chrf']}")
            print("  EN:", r["en"][:100])
            print("  REF:", r["reference_ro"][:100])

    print("\nCele mai mari diferențe:")
    for r in sorted(rows, key=lambda x: x["chrf"])[:5]:
        print(f"{r['id']} chrF={r['chrf']} TER={r['ter']}")
        print("  EN:", r["en"][:150])
        print("  PROG:", r["program_ro"][:150])
        print("  REF:", r["reference_ro"][:150])

if __name__ == "__main__":
    main()
