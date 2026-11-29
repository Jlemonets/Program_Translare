# Traducere automată EN→RO și RO→EN cu Transformer

Proiect de practică: sistem de traducere automată bazat pe arhitectura Transformer, cu MarianMT (Hugging Face), corpus paralel Tatoeba, tokenizator SentencePiece BPE, evaluare BLEU/chrF/TER, analiză calitativă și demo CLI.

## Funcționalități

- traducere **engleză → română** și **română → engleză**;
- corpus paralel curățat, split train/valid/test;
- tokenizator SentencePiece BPE cu vocabular 8.000;
- baseline MarianMT și modele fine-tunate;
- evaluare BLEU, chrF, TER;
- comparație cu o traducere literară online;
- raport calitativ automat (verdict, exemple comentate, concluzii);
- demo CLI pentru text sau fișier;
- verificare automată a artefactelor.

## Rezultate

### EN→RO (500 segmente de test)

| Model | BLEU | chrF | TER |
|---|---:|---:|---:|
| Baseline MarianMT | **46,08** | **67,21** | **38,12** |
| Fine-tuning 20 pași | 44,93 | 66,53 | 38,90 |
| Fine-tuning 300 pași | 31,53 | 54,65 | 50,61 |

Baseline-ul rămâne cea mai bună variantă. Fine-tuning-ul pe corpusul demo a degradat calitatea.

### RO→EN (500 segmente de test)

| Model | BLEU | chrF | TER |
|---|---:|---:|---:|
| Baseline MarianMT `opus-mt-ROMANCE-en` | **60,29** | **73,07** | **28,15** |

### Literatură

- „A Christmas Carol” (Dickens) — EN→RO, 1.746 segmente; comparație cu traducerea online pe Stave I: BLEU 12,66 / chrF 42,50 / TER 80,02.
- „Alice’s Adventures in Wonderland” (Carroll) — EN→RO, 1.302 segmente, 12 capitole.

## Structura proiectului

```text
.
├── README.md
├── LICENSE
├── NOTICE.md
├── .gitignore
├── requirements.txt
├── INSTRUCTIUNI.md
├── START_AICI.bat
├── configs/                  # configurații de rulare
├── data/
│   ├── raw/                  # exporturi Tatoeba (excluse din git)
│   ├── processed/            # corpus EN→RO
│   └── ro_en/                # corpus RO→EN
├── tokenizer/                # SentencePiece BPE
├── baseline/                 # baseline EN→RO + metrici
├── baseline_ro_en/           # baseline RO→EN + metrici
├── training/                 # modele fine-tunate EN→RO
├── story/                    # traduceri literare
├── results/                  # metrici, analize, rapoarte
├── reports/                  # configurații rapoarte calitative
├── scripts/                  # pipeline, evaluare, demo, raportare
├── docs/                     # documentație
└── tests/                    # verificări de structură
```

## Clonare

```bash
git clone https://github.com/<utilizator>/<repo>.git
cd <repo>
```

Publicarea repository-ului este descrisă în `docs/GITHUB.md`.

## Pornire rapidă

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
```

Prima rulare descarcă modelul MarianMT în cache-ul Hugging Face.

### Demo EN→RO

```bash
py scripts\translate_cli.py --text "The weather is nice today."
```

### Demo RO→EN

```bash
py scripts\translate_cli.py --text "Vremea este frumoasă azi." --direction ro-en
```

### Meniu interactiv

```bash
START_AICI.bat
```

## Raport calitativ

```bash
py scripts\generate_quality_report.py --book "A Christmas Carol" --author "Charles Dickens" --part "Stave I" --data reports\example_comparison_sample.tsv --curated reports\christmas_carol_curated.json --reference-name "traducerea online LaTimp.net" --out ..\Raport_Calitativ_A_Christmas_Carol.docx
```

Raportul pune accent pe verdict calitativ (bun / acceptabil / problemă), exemple comentate și concluzii. Metricile numerice apar doar în anexă. Eșantionul din `reports/example_comparison_sample.tsv` permite testarea generatorului fără traducerea online completă.

## Documentație

- `INSTRUCTIUNI.md` — ghid complet de utilizare;
- `docs/ARHITECTURA.md` — arhitectura și fluxul;
- `docs/RO_EN.md` — varianta română→engleză;
- `docs/GITHUB.md` — publicare pe GitHub;
- `docs/MODELE.md` — modele și descărcare;
- `results/final_report.md` — raport final;
- `results/error_analysis.md` — analiza erorilor.

## Date și licențe

- Cod: MIT (`LICENSE`).
- Tatoeba: CC-BY 2.0 FR (`data/README.md`).
- Project Gutenberg: domeniu public în SUA.
- Modele MarianMT: licențele lor Hugging Face.
- Traducerea online LaTimp.net este folosită doar local pentru comparație și nu este redistribuită.

## Limitări

- Corpusul demo este general (Tatoeba), nu literar.
- Fine-tuning-ul pe corpus mic nu îmbunătățește baseline-ul.
- Textul literar necesită post-editare umană.
- Evaluarea automată nu surprinde fidelitatea literară.
