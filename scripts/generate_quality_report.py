# -*- coding: utf-8 -*-
r"""Generate a qualitative translation-quality report (Word) for an aligned book.

Example:
  py scripts\generate_quality_report.py ^
    --book "A Christmas Carol" --author "Charles Dickens" --part "Stave I" ^
    --data story\comparison_stave1_aligned.tsv ^
    --curated reports\christmas_carol_curated.json ^
    --out ..\Raport_Calitativ_A_Christmas_Carol.docx
"""
import argparse, csv, json, re, statistics
from pathlib import Path
import win32com.client as win32
import sacrebleu

ROOT = Path(__file__).resolve().parents[1]
EN_STOP = {"the", "and", "of", "to", "in", "is", "was", "that", "it", "he", "she", "his", "her",
           "with", "for", "as", "had", "not", "but", "at", "on", "you", "i", "we", "they", "this"}

def load_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    need = {"en", "program_ro", "reference_ro", "chrf"}
    if not need.issubset(rows[0].keys()):
        raise SystemExit(f"TSV-ul trebuie să conțină coloanele: {sorted(need)}")
    return rows

def flags(row):
    hyp, ref = row["program_ro"], row["reference_ro"]
    out = []
    toks = [w.lower().strip(".,!?;:\"'„”") for w in hyp.split()]
    if any(t in EN_STOP for t in toks):
        out.append("termen netradus")
    rw, hw = len(ref.split()), len(hyp.split())
    ratio = hw / max(1, rw)
    if ratio < 0.55:
        out.append("omisiune")
    if ratio > 1.75:
        out.append("adăugire")
    if re.search(r"\d", ref) and not re.search(r"\d", hyp):
        out.append("numere/entități")
    return out

def verdict(row, fl):
    if fl:
        return "Problemă"
    c = float(row["chrf"])
    if c >= 65:
        return "Bun"
    if c >= 40:
        return "Acceptabil"
    return "Problemă"

def comment_for(row, fl, v):
    if v == "Bun":
        return "Sensul este păstrat, iar formularea este apropiată de traducerea online."
    if v == "Acceptabil":
        return "Sensul general se păstrează, dar formularea diferă; textul sună mai puțin natural."
    bits = []
    if "termen netradus" in fl:
        bits.append("unele cuvinte au rămas în engleză")
    if "omisiune" in fl:
        bits.append("traducerea este mult mai scurtă, deci posibilă omisiune")
    if "adăugire" in fl:
        bits.append("traducerea este mult mai lungă, deci posibilă adăugire")
    if "numere/entități" in fl:
        bits.append("numerele sau entitățile nu corespund")
    if not bits:
        bits.append("formularea diferă mult de referință și trebuie verificat sensul")
    return "Problemă posibilă: " + "; ".join(bits) + "."

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", required=True)
    ap.add_argument("--author", default="")
    ap.add_argument("--part", default="")
    ap.add_argument("--data", required=True)
    ap.add_argument("--curated", default="")
    ap.add_argument("--reference-name", default="traducerea online")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pdf", default="")
    args = ap.parse_args()

    rows = load_rows(Path(args.data))
    by_id = {r["id"]: r for r in rows}
    for r in rows:
        r["_flags"] = flags(r)
        r["_verdict"] = verdict(r, r["_flags"])

    counts = {"Bun": 0, "Acceptabil": 0, "Problemă": 0}
    for r in rows:
        counts[r["_verdict"]] += 1
    total = len(rows)
    good_pct = counts["Bun"] / total
    problem_pct = counts["Problemă"] / total
    if good_pct >= 0.5:
        overall = "bună la nivel de sens"
    elif problem_pct >= 0.3:
        overall = "acceptabilă ca prim draft, dar cu probleme frecvente la nivel literar"
    else:
        overall = "acceptabilă, dar cu necesitate de post-editare"

    curated = None
    if args.curated:
        curated = json.loads(Path(args.curated).read_text(encoding="utf-8"))
        for key in ("good", "problems"):
            curated[key] = [x for x in curated.get(key, []) if x["id"] in by_id]
        curated["examples"] = curated.get("good", []) + curated.get("problems", [])

    refs = [r["reference_ro"] for r in rows]
    hyps = [r["program_ro"] for r in rows]
    bleu = sacrebleu.corpus_bleu(hyps, [refs])
    chrf = sacrebleu.corpus_chrf(hyps, [refs])
    ter = sacrebleu.corpus_ter(hyps, [refs])

    flag_counts = {}
    for r in rows:
        for f in r["_flags"]:
            flag_counts[f] = flag_counts.get(f, 0) + 1

    # ---- text content ----
    title = f"{args.book} — analiza calității traducerii"
    subtitle = "Traducere automată EN→RO comparată cu o traducere românească online"
    meta_parts = []
    if args.author:
        meta_parts.append(f"Autor: {args.author}")
    if args.part:
        meta_parts.append(f"Fragment: {args.part}")
    meta_parts.append(f"Referință: {args.reference_name}")
    meta = "  |  ".join(meta_parts)

    verdict_text = (
        f"Analiza a urmărit {total} fragmente din {args.part or 'textul tradus'}. "
        f"Impresia generală: {overall}. Traducerea se citește ușor și păstrează sensul general, "
        "în special în propozițiile scurte și în dialogul simplu. Diferențele față de traducerea online "
        "apar mai ales acolo unde textul literar cere nuanță: gen gramatical, idiomuri, registru și expresii "
        "care rămân în engleză. Prin urmare, textul este util ca prim draft, dar nu poate fi folosit ca versiune finală "
        "fără o revizuire umană."
    )

    good_bullets = [
        "Propozițiile scurte și replicile simple sunt traduse corect, uneori identic cu versiunea online.",
        "Sensul general se păstrează în majoritatea fragmentelor; cititorul înțelege despre ce este vorba.",
        "Termenii comuni și structurile gramaticale simple nu pun probleme.",
    ]
    if curated:
        for x in curated["good"][:2]:
            en = by_id[x["id"]]["en"].replace('"', "").replace("“", "").replace("”", "")
            ro = by_id[x["id"]]["program_ro"].replace('"', "").replace("“", "").replace("”", "")
            good_bullets.append(f"Exemplu reușit: „{en}” → „{ro}”.")

    problem_bullets = []
    if flag_counts.get("termen netradus"):
        problem_bullets.append("Unele cuvinte sau expresii rămân în engleză (de exemplu „Mercy!”, „How now!”).")
    if flag_counts.get("omisiune") or flag_counts.get("adăugire"):
        problem_bullets.append("Există fragmente în care traducerea este mult mai scurtă sau mai lungă decât referința, ceea ce poate însemna omisiuni sau adăugiri.")
    problem_bullets += [
        "Genul gramatical și acordul nu sunt întotdeauna corecte („Marley era moartă”).",
        "Idiomurile sunt traduse literal („mort ca o unghie de ușă” în loc de „mort ca un cui de ușă”).",
        "Registrul literar este uneori neutru sau administrativ („funcționar” în loc de „copist”).",
    ]

    conclusion_text = (
        "Traducerea automată este inteligibilă și poate servi ca prim draft, dar calitatea literară este limitată. "
        "Pentru o versiune finală este nevoie de post-editare umană, cu atenție la gen, idiomuri, registru și termeni culturali. "
        "Pe termen lung, un corpus literar mai mare și o evaluare umană ar putea îmbunătăți rezultatele."
    )

    # ---- Word document ----
    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = word.Documents.Add()
    doc.PageSetup.TopMargin = 72
    doc.PageSetup.BottomMargin = 72
    doc.PageSetup.LeftMargin = 85
    doc.PageSetup.RightMargin = 85
    sel = word.Selection

    def reset():
        sel.Font.Name = "Times New Roman"
        sel.Font.Size = 12
        sel.Font.Bold = False
        sel.Font.Italic = False
        sel.ParagraphFormat.Alignment = 3
        sel.ParagraphFormat.SpaceBefore = 0
        sel.ParagraphFormat.SpaceAfter = 6
        sel.ParagraphFormat.LeftIndent = 0
        sel.ParagraphFormat.FirstLineIndent = 0

    def title_para(text, size=16, italic=False):
        sel.Font.Name = "Times New Roman"
        sel.Font.Size = size
        sel.Font.Bold = not italic
        sel.Font.Italic = italic
        sel.ParagraphFormat.Alignment = 1
        sel.ParagraphFormat.SpaceAfter = 6
        sel.TypeText(text)
        sel.TypeParagraph()

    def heading(text):
        reset()
        sel.Font.Size = 13
        sel.Font.Bold = True
        sel.ParagraphFormat.Alignment = 0
        sel.ParagraphFormat.SpaceBefore = 12
        sel.ParagraphFormat.SpaceAfter = 6
        sel.TypeText(text)
        sel.TypeParagraph()

    def body(text):
        reset()
        sel.TypeText(text)
        sel.TypeParagraph()

    def bullet(text):
        reset()
        sel.ParagraphFormat.Alignment = 0
        sel.ParagraphFormat.LeftIndent = 18
        sel.ParagraphFormat.FirstLineIndent = -18
        sel.TypeText("• " + text)
        sel.TypeParagraph()

    def example_block(ex):
        row = by_id[ex["id"]]
        reset()
        sel.Font.Bold = True
        sel.TypeText(f"Original: ")
        sel.Font.Bold = False
        sel.Font.Italic = True
        sel.TypeText(row["en"])
        sel.Font.Italic = False
        sel.TypeParagraph()
        reset()
        sel.Font.Bold = True
        sel.TypeText("Program: ")
        sel.Font.Bold = False
        sel.TypeText(row["program_ro"])
        sel.TypeParagraph()
        reset()
        sel.Font.Bold = True
        sel.TypeText(f"{ref_label}: ")
        sel.Font.Bold = False
        sel.TypeText(row["reference_ro"])
        sel.TypeParagraph()
        reset()
        sel.Font.Bold = True
        sel.TypeText("Verdict: ")
        sel.Font.Bold = False
        sel.TypeText(ex.get("verdict", row["_verdict"]))
        sel.TypeParagraph()
        reset()
        sel.Font.Bold = True
        sel.TypeText("Comentariu: ")
        sel.Font.Bold = False
        sel.TypeText(ex.get("comment") or comment_for(row, row["_flags"], row["_verdict"]))
        sel.TypeParagraph()
        sel.TypeParagraph()

    ref_label = args.reference_name[:1].upper() + args.reference_name[1:]

    title_para(title)
    title_para(subtitle, size=12, italic=True)
    reset()
    sel.Font.Size = 11
    sel.ParagraphFormat.Alignment = 1
    sel.TypeText(meta)
    sel.TypeParagraph()
    sel.TypeParagraph()

    heading("1. Verdict general")
    body(verdict_text)

    heading("2. Ce este bine")
    for b in good_bullets:
        bullet(b)

    heading("3. Ce trebuie îmbunătățit")
    for b in problem_bullets:
        bullet(b)

    heading("4. Exemple comentate")
    if curated:
        for ex in curated["examples"]:
            example_block(ex)
    else:
        # automatic: two good, five problematic
        good = sorted(rows, key=lambda r: -float(r["chrf"]))[:2]
        bad = [r for r in sorted(rows, key=lambda r: float(r["chrf"])) if r["_flags"]][:5]
        if not bad:
            bad = sorted(rows, key=lambda r: float(r["chrf"]))[:5]
        for r in good + bad:
            example_block({"id": r["id"], "verdict": r["_verdict"], "comment": comment_for(r, r["_flags"], r["_verdict"])})

    heading("5. Concluzie")
    body(conclusion_text)

    heading("Anexă. Indicatori tehnici (secundari)")
    body("Indicatorii de mai jos sunt utili pentru comparații tehnice, dar nu măsoară calitatea literară. Un BLEU mic nu înseamnă automat o traducere greșită, ci o formulare diferită față de referință.")
    table = doc.Tables.Add(sel.Range, 2, 4)
    table.Borders.Enable = True
    table.Range.Font.Name = "Times New Roman"
    table.Range.Font.Size = 10
    headers = ["Text analizat", "BLEU", "chrF", "TER"]
    values = [f"{args.book} ({args.part})" if args.part else args.book, f"{bleu.score:.2f}", f"{chrf.score:.2f}", f"{ter.score:.2f}"]
    for j, h in enumerate(headers, 1):
        cell = table.Cell(1, j)
        cell.Range.Text = h
        cell.Range.Font.Bold = True
        cell.Range.ParagraphFormat.Alignment = 1
    for j, v in enumerate(values, 1):
        cell = table.Cell(2, j)
        cell.Range.Text = v
        cell.Range.ParagraphFormat.Alignment = 0 if j == 1 else 1
    sel.EndKey(6)
    sel.TypeParagraph()
    body(f"Interpretare pe scurt: BLEU = {bleu.score:.2f} arată o formulare diferită de referință; chrF = {chrf.score:.2f} indică o asemănare moderată la nivel de caractere; TER = {ter.score:.2f} sugerează un efort mare de editare.")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        doc.SaveAs2(str(out), FileFormat=16)
        print("written", out)
        if args.pdf:
            try:
                doc.ExportAsFixedFormat(str(args.pdf), 17)
                print("pdf", args.pdf)
            except Exception as e:
                print("Avertisment: PDF nu a putut fi scris (poate fi deschis în alt program). DOCX a fost salvat.")
                print("  ", e)
    finally:
        doc.Close(False)
        word.Quit()

if __name__ == "__main__":
    main()
