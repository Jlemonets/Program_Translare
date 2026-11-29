# Practica — săptămânile I–IV (demo RO–EN)

Acest folder conține lucrul practic pentru săptămânile 1–4: corpus paralel demo, tokenizator BPE, baseline MarianMT, evaluare BLEU/chrF, fine-tuning, traducerea poveștii „A Christmas Carol” și compararea cu o traducere online.

## Ce s-a făcut

1. **Corpus paralel RO–EN** din exporturile Tatoeba (CC-BY 2.0 FR):
   - 5.000 perechi după curățare, normalizare și deduplicare;
   - split: 4.000 antrenare / 500 validare / 500 test;
   - lungime medie: 6,31 cuvinte (RO), 6,40 cuvinte (EN).
2. **Tokenizator SentencePiece BPE** cu vocabular 8.000, antrenat pe setul de antrenare (RO + EN).
3. **Baseline MarianMT** `Helsinki-NLP/opus-mt-en-ro` pe 500 de segmente de test:
   - BLEU: **46,08**
   - chrF: **67,21**
   - TER: **38,12**
4. **Fine-tuning scurt** (400 perechi, 20 pași, batch 8, lr 2e-5):
   - train loss: **4,6366** (modelul este în `training/model`)
   - pe 100 segmente de test: BLEU **45,64**, chrF **67,94**;
   - baseline pe aceleași 100 segmente: BLEU **48,78**, chrF **69,36**.
   - Rezultatul arată doar că pipeline-ul funcționează; nu este un antrenament complet.
5. **Antrenare extinsă — săptămâna 4** (300 pași, 4.000 perechi, batch 8, lr 3e-5):
   - train loss: **2,50**; cea mai bună evaluare: **1,81**;
   - test Tatoeba: BLEU **31,53**, chrF **54,65**, TER **50,61**;
   - concluzie: fine-tuning-ul pe corpusul demo a **degradat** calitatea față de baseline; baseline-ul rămâne mai bun pentru text literar.

## Povestea tradusă și comparația cu online

- Text: **„A Christmas Carol”** de Charles Dickens (Project Gutenberg #46).
- Traducere: 1.746 segmente EN→RO cu baseline-ul MarianMT (`story/a_christmas_carol_ro.txt`).
- Referință online: traducerea LaTimp.net pentru **Stave I** (173 paragrafe).
- Aliniere: 156 grupuri (paragrafe), cu algoritm dinamic pe lungime și număr de propoziții.

| Comparație | Segmente | BLEU | chrF | TER |
|---|---:|---:|---:|---:|
| Baseline vs. traducere online (Stave I) | 156 | 12,66 | 42,50 | 80,02 |
| Model săptămâna 4 vs. traducere online (Stave I) | 156 | 8,51 | 35,51 | 85,08 |
| Baseline vs. test Tatoeba | 500 | 46,08 | 67,21 | 38,12 |
| Model săptămâna 4 vs. test Tatoeba | 500 | 31,53 | 54,65 | 50,61 |

Raport calitativ detaliat: `..\Raport_Calitativ_A_Christmas_Carol.docx`.

## Săptămâna 5 — evaluare, analiză, benchmark

Compararea celor trei modele pe aceleași 500 de segmente de test:

| Model | BLEU | chrF | TER |
|---|---:|---:|---:|
| baseline | 46,08 | 67,21 | 38,12 |
| săptămâna 3 (20 pași) | 44,93 | 66,53 | 38,90 |
| săptămâna 4 (300 pași) | 31,53 | 54,65 | 50,61 |

Cel mai bun model: **baseline**. Analiza erorilor: `error_analysis.md`. Benchmark de inferență: `inference_benchmark.md` (configurația „balanced”, 2 beams, are cel mai bun raport calitate/timp).

## Săptămâna 6 — demo CLI și verificare

```bash
py scripts\translate_cli.py --text "The weather is nice today."
py scripts\translate_cli.py --file input.txt --out output.txt
py scripts\verify_project.py
```

Documentația completă este în `../INSTRUCTIUNI.md`.

## Varianta RO→EN

- corpus inversat: `data/ro_en/` (4.000/500/500);
- model: `Helsinki-NLP/opus-mt-ROMANCE-en`;
- rezultate pe 500 segmente: **BLEU 60,29 / chrF 73,07 / TER 28,15**;
- fișiere: `baseline_ro_en/translations.tsv`, `baseline_ro_en/metrics.json`;
- demo: `py scripts\translate_cli.py --text "Vremea este frumoasă azi." --direction ro-en`.

## Structura folderului

```
Saptamana1-3/
├── data/
│   ├── raw/                     # exporturi Tatoeba (ron, eng, links)
│   └── processed/               # corpus.tsv, train.tsv, val.tsv, test.tsv
├── tokenizer/ro-en-bpe-8000/    # SentencePiece BPE
├── baseline/                    # translations.tsv, metrics.json
├── training/
│   ├── model/                   # modelul din săptămâna 3 (20 pași)
│   └── week4/                   # modelul din săptămâna 4 + train_log.json
├── story/                       # A Christmas Carol: EN, RO, TSV, comparații
├── results/                     # statistici, comparații, acest README
├── scripts/                     # prepare_corpus.py, train_tokenizer.py,
│                                # baseline_marian.py, finetune_marian.py,
│                                # finetune_week4.py, translate_story.py,
│                                # compare_translation.py, align_compare.py
├── INSTRUCTIUNI.md
├── START_AICI.bat
└── requirements.txt
```

## Rulare

```bash
py scripts/prepare_corpus.py
py scripts/train_tokenizer.py
py scripts/baseline_marian.py
py scripts/finetune_marian.py
py scripts/finetune_week4.py
py scripts/translate_story.py --fast
py scripts/align_compare.py
py scripts/align_compare.py --trans story/a_christmas_carol_ro_week4.txt --out comparison_stave1_week4
```

## Mediu

- Python 3.12, Windows 11
- torch 2.10.0 (CPU), transformers 4.57.6
- sentencepiece 0.2.2, sacrebleu 2.6.0, accelerate 1.15.0

## Sursă și licență

Textele demo provin din exporturile Tatoeba (`ron_sentences`, `eng_sentences`, `ron-eng_links`), disponibile public, în principal sub CC-BY 2.0 FR. Textul lui Dickens provine din Project Gutenberg #46 (domeniu public în SUA). Traducerea online LaTimp.net este folosită doar pentru comparație, cu citate scurte.
