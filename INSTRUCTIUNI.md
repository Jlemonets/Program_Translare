# Instrucțiuni — partea practică RO–EN (săptămânile I–III)

Folderul `Saptamana1-3` conține pipeline-ul demo pentru proiectul de traducere automată: corpus paralel, tokenizator BPE, baseline MarianMT, evaluare BLEU/chrF și un fine-tuning scurt.

> **Important:** scripturile din acest folder **nu modifică documentul Word**. Word-ul se editează separat. Aici se lucrează doar cu datele și modelele din folder.

---

## 1. Pornire rapidă

1. Deschide folderul `D:\Desktop\Practica\Saptamana1-3`.
2. Dublu-click pe **`START_AICI.bat`**.
3. Alege **1** pentru verificarea mediului.
4. Alege **2** pentru demo-ul rapid de traducere (fără antrenare).
5. Dacă vrei să vezi rezultatele, alege **5** (deschide folderul `results`).

Dacă opțiunea 1 afișează totul cu `[OK]`, mediul este pregătit.

---

## 2. Ce face fiecare opțiune din meniu

| Opțiune | Ce face | Durează |
|---|---|---|
| **1. Verifică mediul** | Verifică Python, pachetele (torch, transformers, sentencepiece, sacrebleu, accelerate) și fișierele necesare. | câteva secunde |
| **2. Demo traducere** | Încarcă modelul finisat din `training/model` și traduce 5 propoziții EN→RO. Salvează rezultatul în `results/demo_translations.txt`. | ~10–30 s |
| **3. Pipeline complet** | Rulează toate cele 4 scripturi: corpus → tokenizator → baseline → fine-tuning. **Suprascrie** rezultatele existente. Cere confirmare. | câteva minute (CPU) |
| **4. Instrucțiuni** | Deschide acest fișier. | — |
| **5. Rezultate** | Deschide folderul `results`. | — |
| **6. Raport comparare** | Deschide `Raport_Calitativ_A_Christmas_Carol.docx` (analiza calitativă pentru A Christmas Carol). | — |
| **7. Verifică proiectul** | Rulează `verify_project.py` și afișează starea artefactelor și rezultatele. | câteva secunde |
| **8. Raport calitativ** | Regenerează `Raport_Calitativ_A_Christmas_Carol.docx` din TSV-ul aliniat. | ~10 secunde |

---

## 3. Cum funcționează pipeline-ul

Pipeline-ul are patru pași, în ordine. Fiecare script poate fi rulat și separat, din terminal, cu `py scripts\nume_script.py`.

### Pasul 1 — `prepare_corpus.py`

- Citește exporturile Tatoeba din `data/raw/`:
  - `ron_sentences.tsv.bz2`
  - `eng_sentences.tsv.bz2`
  - `ron-eng_links.tsv.bz2`
- Unește propozițiile RO cu traducerile EN.
- Curăță textul (NFC, spații multiple, caractere de control), elimină perechile goale sau dezechilibrate, deduplică.
- Amestecă datele cu seed 42 și împarte în:
  - `data/processed/train.tsv` — 4.000 perechi
  - `data/processed/val.tsv` — 500 perechi
  - `data/processed/test.tsv` — 500 perechi
- Scrie statisticile în `results/corpus_stats.json`.

### Pasul 2 — `train_tokenizer.py`

- Creează `data/processed/tokenizer_train.txt` din setul de antrenare (RO + EN).
- Antrenează un tokenizator **SentencePiece BPE** cu vocabular 8.000.
- Salvează:
  - `tokenizer/ro-en-bpe-8000/spm.model`
  - `tokenizer/ro-en-bpe-8000/spm.vocab`
  - `tokenizer/ro-en-bpe-8000/tokenizer_info.json` (mostre de tokenizare).

### Pasul 3 — `baseline_marian.py`

- Descarcă (prima dată) modelul `Helsinki-NLP/opus-mt-en-ro`.
- Traduce cele 500 de segmente din `test.tsv` (EN→RO).
- Calculează **BLEU** și **chrF** cu SacreBLEU.
- Salvează:
  - `baseline/translations.tsv` — sursă, referință, traducere
  - `baseline/metrics.json` — scoruri și parametrii de decodare.

### Pasul 4 — `finetune_marian.py`

- Încarcă același model MarianMT.
- Antrenează 20 de pași pe 400 perechi (batch 8, learning rate 2e-5).
- Salvează modelul finisat în `training/model`.
- Evaluează pe 100 de segmente și scrie:
  - `training/train_log.json` — loss, durată, metrici
  - `training/translations_finetuned.tsv` — traduceri.

---

## 3.1. Povestea tradusă (A Christmas Carol)

În folderul `story/` este și o traducere a poveștii **„A Christmas Carol”** de Charles Dickens (EN→RO), făcută cu modelul `Helsinki-NLP/opus-mt-en-ro`:

- `a_christmas_carol_en.txt` — originalul curățat, 1.746 segmente;
- `a_christmas_carol_ro.txt` — traducerea în română;
- `a_christmas_carol_bilingual.tsv` — alinierea EN–RO;
- `story_info.json` — model, durată, parametrii.

Rularea completă a durat **~20 de minute** pe CPU (batch 8, 4 beams, max_length 256). Nu este o eroare; beam search-ul și propozițiile lungi costă. Pentru o rulare mai rapidă:

```bash
py scripts\translate_story.py --fast
```

sau doar un eșantion:

```bash
py scripts\translate_story.py --limit 100 --fast
```

Traducerea este **brută, fără post-editare**; pot apărea greșeli de gen, calchieri și formulări literale. Detalii în `story/README.md`.

---

## 3.2. Săptămâna 4 — antrenare extinsă și raport de comparare

Pentru săptămâna 4 s-a făcut o antrenare mai lungă și s-a comparat traducerea programului cu traducerea românească publicată online (LaTimp.net, Stave I):

```bash
py scripts\finetune_week4.py
py scripts\translate_week4_stave1.py
py scripts\align_compare.py
py scripts\align_compare.py --trans story\a_christmas_carol_ro_week4.txt --out comparison_stave1_week4
```

Rezultate:

| Comparație | Segmente | BLEU | chrF | TER |
|---|---:|---:|---:|---:|
| Baseline vs. traducere online (Stave I) | 156 | 12,66 | 42,50 | 80,02 |
| Model săptămâna 4 vs. traducere online (Stave I) | 156 | 8,51 | 35,51 | 85,08 |
| Baseline vs. test Tatoeba | 500 | 46,08 | 67,21 | 38,12 |
| Model săptămâna 4 vs. test Tatoeba | 500 | 31,53 | 54,65 | 50,61 |

Concluzie: antrenarea suplimentară pe corpusul demo a degradat calitatea; baseline-ul rămâne mai bun pentru textul literar. Raportul detaliat este în `..\Raport_Calitativ_A_Christmas_Carol.docx`.

## 3.3. Săptămâna 5 — evaluare, analiză, benchmark

Evaluarea celor trei modele pe același test (500 segmente):

```bash
py scripts\evaluate_models.py
```

| Model | BLEU | chrF | TER |
|---|---:|---:|---:|
| baseline | 46,08 | 67,21 | 38,12 |
| săptămâna 3 (20 pași) | 44,93 | 66,53 | 38,90 |
| săptămâna 4 (300 pași) | 31,53 | 54,65 | 50,61 |

Cel mai bun model: **baseline**. Analiza erorilor: `results/error_analysis.md`. Benchmark de inferență: `results/inference_benchmark.md` (configurația „balanced”, 2 beams, are cel mai bun raport calitate/timp).

## 3.4. Săptămâna 6 — demo CLI și verificare

Demo-ul proiectului este un CLI simplu:

```bash
py scripts\translate_cli.py --text "The weather is nice today."
py scripts\translate_cli.py --file input.txt --out output.txt
py scripts\translate_cli.py --text "Hello!" --model week3 --beams 4
```

Verificarea tuturor artefactelor:

```bash
py scripts\verify_project.py
```

Documentația proiectului este în `INSTRUCTIUNI.md`, `results/README.md` și `story/README.md`.

## 3.5. Generarea automată a raportului calitativ

Raportul de tip „analiza calității” se generează din TSV-ul aliniat:

```bash
py scripts\generate_quality_report.py --book "A Christmas Carol" --author "Charles Dickens" --part "Stave I" --data story\comparison_stave1_aligned.tsv --curated reports\christmas_carol_curated.json --reference-name "traducerea online LaTimp.net" --out ..\Raport_Calitativ_A_Christmas_Carol.docx
```

Raportul pune accent pe verdictul calitativ (bun / acceptabil / problemă), pe exemple comentate și pe concluzii. Indicatorii BLEU/chrF/TER apar doar în anexă, ca informație secundară. Pentru alte cărți, folosește un TSV cu coloanele `en`, `program_ro`, `reference_ro`, `chrf` și, opțional, un fișier `curated` cu exemplele alese.

---

## 4. Rezultatele de referință

| Etapă | Segmente | BLEU | chrF |
|---|---:|---:|---:|
| Baseline MarianMT | 500 | **46,08** | **67,21** |
| Fine-tuning scurt | 100 | **45,64** | **67,94** |
| Baseline pe aceleași 100 | 100 | **48,78** | **69,36** |

Fine-tuning-ul a fost făcut doar pentru a verifica pipeline-ul. Pe un corpus atât de mic nu are cum să îmbunătățească baseline-ul; scăderea este normală. Pentru rezultate reale ar trebui un corpus mai mare și mai mulți pași de antrenare.

---

## 5. Structura folderului

```
Saptamana1-3/
├── START_AICI.bat              # meniul de pornire
├── INSTRUCTIUNI.md             # acest fișier
├── data/
│   ├── raw/                    # exporturi Tatoeba
│   └── processed/              # corpus.tsv, train.tsv, val.tsv, test.tsv
├── tokenizer/ro-en-bpe-8000/   # tokenizator SentencePiece BPE
├── baseline/                   # metrici și traduceri baseline
├── training/                   # model finisat, log, traduceri
├── story/                      # A Christmas Carol: EN, RO, TSV, README
├── results/                    # statistici, comparație, README, demo
├── requirements.txt            # dependențele Python
└── scripts/                    # cele 4 scripturi + check_env + demo + poveste
```

---

## 6. Ca să nu faci mai rău

- **Nu rula opțiunea 3** dacă vrei doar să vezi că merge. Opțiunea 3 suprascrie corpusul, tokenizatorul, baseline-ul și modelul.
- **Nu șterge** `data/raw/` dacă vrei să poți regenera corpusul fără să descarci din nou.
- **Nu muta** folderul `training/model` dacă vrei să rulezi demo-ul (opțiunea 2).
- **Nu modifica** fișierele din `data/processed/` manual; sunt regenerate de scripturi.
- Scripturile **nu ating** documentul Word. Poți lucra liniștit la Word în paralel.
- Dacă vrei să păstrezi rezultatele actuale, fă o copie a folderului înainte de opțiunea 3.

---

## 7. Dacă ceva nu merge

**„ModuleNotFoundError: No module named ...”**
Rulează în terminal, din folderul `Saptamana1-3`:
```bash
py -m pip install -r requirements.txt
```
sau, minimal:
```bash
py -m pip install sentencepiece sacrebleu accelerate
```
(`torch`, `transformers` și `tokenizers` erau deja instalate.)

**„Repository Not Found” sau eroare la descărcarea modelului**
Verifică internetul. Modelul `Helsinki-NLP/opus-mt-en-ro` se descarcă prima dată în cache-ul Hugging Face; după aceea merge offline.

**Durează mult**
Antrenarea rulează pe CPU. Cei 20 de pași durează ~20 s, dar descărcarea modelului și traducerea a 500 de segmente pot dura câteva minute.

**„Modelul finisat nu există”**
Rulează opțiunea 3 o dată, apoi opțiunea 2.

**Vreau să verific doar mediul**
Rulează:
```bash
py scripts\check_env.py
```

---

## 8. Sursa datelor

Textele demo provin din exporturile **Tatoeba** (`ron_sentences`, `eng_sentences`, `ron-eng_links`), disponibile public. Tatoeba este distribuit în principal sub **CC-BY 2.0 FR**; păstrează atribuirea către Tatoeba și autorii propozițiilor dacă folosești datele în afara acestui demo.
