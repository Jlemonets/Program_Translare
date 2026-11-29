# Prezentare — proiect de traducere automată EN→RO

## Slide 1 — Titlu
- Sistem de traducere automată bazat pe Transformer
- Student: Ostrovețchii Denis, grupa IS41R
- Practica 2026, USARB — Direcția Tehnologii Informaționale

## Slide 2 — Obiective
- Corpus paralel RO–EN
- Tokenizator BPE
- Baseline MarianMT
- Fine-tuning și evaluare BLEU/chrF/TER
- Comparare cu o traducere literară online

## Slide 3 — Corpus și preprocesare
- 5.000 perechi Tatoeba
- 4.000 antrenare / 500 validare / 500 test
- curățare, normalizare, deduplicare
- lungime medie ~6,3 cuvinte

## Slide 4 — Tokenizator
- SentencePiece BPE
- vocabular 8.000
- antrenat pe setul de antrenare RO + EN

## Slide 5 — Baseline
- MarianMT `Helsinki-NLP/opus-mt-en-ro`
- 500 segmente de test
- BLEU 46,08 | chrF 67,21 | TER 38,12

## Slide 6 — Fine-tuning
- Săptămâna 3: 20 pași → BLEU 44,93
- Săptămâna 4: 300 pași → BLEU 31,53
- concluzie: corpusul demo este prea mic; baseline-ul rămâne mai bun

## Slide 7 — Comparație cu traducerea online
- „A Christmas Carol”, Stave I
- 156 grupuri aliniate
- baseline: BLEU 12,66 | chrF 42,50 | TER 80,02
- model săptămâna 4: BLEU 8,51 | chrF 35,51 | TER 85,08

## Slide 8 — Analiza erorilor
- gen și acord: „Marley era moartă”
- idiomuri: „dead as a door-nail”
- netraduse: „Mercy!”, „How now!”
- registru: „clerk” vs. „funcționar”

## Slide 9 — Demo
- CLI: `py scripts\translate_cli.py --text "..."`
- modele: baseline / week3 / week4
- configurația „balanced” (2 beams) = cel mai bun compromis

## Slide 10 — Concluzii
- baseline-ul este cea mai bună variantă
- fine-tuning-ul pe corpus mic degradează calitatea
- textul literar necesită post-editare
- direcții: corpus literar mai mare, COMET, interfață web

## Slide 11 — Întrebări
- Mulțumesc!
