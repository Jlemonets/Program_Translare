# Raport final — proiect de traducere automată EN→RO

## 1. Obiectiv

Proiectul a urmărit construirea și evaluarea unui sistem de traducere automată engleză→română bazat pe arhitectura Transformer, cu accent pe: pregătirea corpusului, tokenizare, antrenare/fine-tuning, evaluare cu BLEU/chrF/TER și analiza diferențelor față de o traducere literară existentă.

## 2. Ce s-a realizat

| Săptămâna | Activități | Rezultate |
|---|---|---|
| I | Mediu Python, PyTorch, Transformers, SentencePiece, SacreBLEU | mediu funcțional |
| II | Corpus Tatoeba RO–EN, curățare, split, tokenizator BPE | 5.000 perechi; 4.000/500/500; vocabular 8.000 |
| III | Baseline MarianMT, BLEU/chrF, fine-tuning scurt | baseline 46,08/67,21/38,12; model 20 pași 44,93/66,53/38,90 |
| IV | Antrenare 300 pași, checkpoint-uri, evaluare, comparație | model 300 pași 31,53/54,65/50,61 |
| V | Evaluare comparativă, analiza erorilor, benchmark de inferență | baseline cel mai bun; „balanced” 2 beams = cel mai bun compromis |
| VI | Demo CLI, verificare, documentație | `translate_cli.py`, `verify_project.py` |

## 3. Rezultate cantitative

### Test Tatoeba (500 segmente)

| Model | BLEU | chrF | TER |
|---|---:|---:|---:|
| Baseline | **46,08** | **67,21** | **38,12** |
| Săptămâna 3 (20 pași) | 44,93 | 66,53 | 38,90 |
| Săptămâna 4 (300 pași) | 31,53 | 54,65 | 50,61 |

### RO→EN (500 segmente de test)

| Model | BLEU | chrF | TER |
|---|---:|---:|---:|
| Baseline MarianMT `opus-mt-ROMANCE-en` | **60,29** | **73,07** | **28,15** |

### Comparație cu traducerea online (Stave I, 156 grupuri)

| Model | BLEU | chrF | TER |
|---|---:|---:|---:|
| Baseline | 12,66 | 42,50 | 80,02 |
| Săptămâna 4 | 8,51 | 35,51 | 85,08 |

### Benchmark inferență (100 segmente)

| Config | Timp | BLEU | chrF | TER |
|---|---:|---:|---:|---:|
| fast (1 beam) | 4,1 s | 48,30 | 69,75 | 34,97 |
| balanced (2 beams) | 7,9 s | **49,95** | **69,97** | **34,31** |
| quality (4 beams) | 11,3 s | 48,78 | 69,36 | 35,95 |

## 4. Analiza erorilor

- Majoritatea diferențelor față de referință sunt reformulări lexicale acceptabile.
- Erori clare: gen și acord („Marley era moartă”), idiomuri („dead as a door-nail”), expresii netraduse („Mercy!”, „How now!”), termeni polisemantici („clerk”, „watch”), registru.
- Baseline-ul este mai bun decât modelele fine-tunate pe corpusul demo; textul literar necesită post-editare umană.

## 5. Demo

```bash
py scripts\translate_cli.py --text "The weather is nice today."
py scripts\translate_cli.py --file input.txt --out output.txt
py scripts\verify_project.py
```

## 6. Concluzii

1. Baseline-ul MarianMT rămâne cea mai bună variantă pe datele disponibile.
2. Fine-tuning-ul pe 4.000 de perechi Tatoeba a degradat calitatea (BLEU 46,08 → 31,53); corpusul este prea mic și din alt domeniu decât textul literar.
3. Pentru literatură este nevoie de un corpus literar aliniat, mai multe date și post-editare.
4. Configurația „balanced” (2 beams) oferă cel mai bun raport calitate/timp; 4 beams nu aduc un câștig clar.
5. Proiectul este reproductibil: corpus, tokenizator, modele, metrici, traduceri și rapoarte sunt salvate în folder.

## 7. Limitări și direcții viitoare

- Corpus demo (Tatoeba) și două texte literare; nu acoperă domeniul tehnic.
- Evaluarea automată nu surprinde fidelitatea literară; este nevoie de evaluare umană MQM.
- Direcții: corpus literar mai mare, modele NLLB/M2M100, COMET/BERTScore, interfață web, post-editare asistată.

## 8. Fișiere principale

- `baseline/`, `baseline_ro_en/`, `training/`, `training/week4/` — modele și metrici.
- `docs/RO_EN.md`, `docs/GITHUB.md` — varianta RO→EN și publicarea.
- `story/a_christmas_carol_*`, `story/alice/*` — traduceri literare.
- `story/comparison_stave1_*` — comparația cu traducerea online.
- `results/model_comparison.*`, `results/error_analysis.md`, `results/inference_benchmark.*`.
- `Raport_Calitativ_A_Christmas_Carol.docx` — raportul calitativ (analiza literară).
- `Raport_Comparatie_Traducere.docx` — raportul cantitativ (anexă tehnică).
