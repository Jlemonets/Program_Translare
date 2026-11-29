# Arhitectura proiectului

## Privire generală

Proiectul este un pipeline de traducere automată EN→RO și RO→EN bazat pe modele Transformer (MarianMT) și biblioteci Hugging Face. Include pregătirea corpusului, tokenizare, antrenare/fine-tuning, evaluare, analiză calitativă și un demo CLI.

```text
Tatoeba RO-EN
      │
      ▼
data/processed (curățare, split)
      │
      ├──► tokenizer/ (SentencePiece BPE 8.000)
      │
      ├──► baseline/ (MarianMT EN→RO, evaluare BLEU/chrF/TER)
      │
      ├──► training/model/ (fine-tuning scurt, 20 pași)
      ├──► training/week4/ (fine-tuning extins, 300 pași)
      │
      ├──► baseline_ro_en/ (MarianMT RO→EN, evaluare)
      │
      └──► story/ (traduceri literare, comparații)
                  │
                  ▼
          results/ + reports/ (metrici, analize, rapoarte)
```

## Foldere

| Folder | Rol |
|---|---|
| `data/raw/` | exporturi Tatoeba brute |
| `data/processed/` | corpus curățat și split-uri EN→RO |
| `data/ro_en/` | split-uri inversate RO→EN |
| `tokenizer/` | tokenizator SentencePiece BPE |
| `baseline/` | model baseline EN→RO, traduceri și metrici |
| `baseline_ro_en/` | model baseline RO→EN, traduceri și metrici |
| `training/` | modele fine-tunate EN→RO (săptămânile 3 și 4) |
| `story/` | texte literare, traduceri și comparații |
| `results/` | metrici, benchmark, analiza erorilor, rapoarte finale |
| `reports/` | configurații pentru rapoarte calitative |
| `scripts/` | scripturi de pipeline, evaluare, demo, raportare |
| `docs/` | documentație de proiect |
| `tests/` | verificări de structură și smoke tests |
| `configs/` | configurații reproductibile |

## Fluxul de lucru

1. **Corpus**: `prepare_corpus.py` curăță și împarte datele Tatoeba.
2. **Tokenizator**: `train_tokenizer.py` antrenează SentencePiece BPE.
3. **Baseline EN→RO**: `baseline_marian.py` traduce testul și calculează metrici.
4. **Fine-tuning**: `finetune_marian.py` (20 pași) și `finetune_week4.py` (300 pași).
5. **RO→EN**: `prepare_ro_en.py` + `baseline_ro_en.py`.
6. **Evaluare**: `evaluate_models.py`, `benchmark_inference.py`, `error_analysis.py`.
7. **Literatură**: `translate_story.py`, `translate_alice.py`, `align_compare.py`.
8. **Raport calitativ**: `generate_quality_report.py`.
9. **Demo**: `translate_cli.py`.
10. **Verificare**: `verify_project.py`.

## Modele

- `Helsinki-NLP/opus-mt-en-ro` — baseline EN→RO.
- `Helsinki-NLP/opus-mt-ROMANCE-en` — baseline RO→EN (multilingv romance→engleză).
- `training/model` — fine-tuning scurt EN→RO (20 pași).
- `training/week4/model` — fine-tuning extins EN→RO (300 pași).

Modelele mari nu sunt incluse în git; se descarcă automat la prima rulare sau se regenerează cu scripturile.
