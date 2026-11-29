# Varianta română → engleză (RO→EN)

Proiectul are și o variantă de traducere **română → engleză**, folosind modelul multilingv MarianMT `Helsinki-NLP/opus-mt-ROMANCE-en`. Modelul acceptă și româna, fără tag de limbă.

## Date

Corpusul este același corpus Tatoeba, dar inversat: sursa este limba română, referința este engleza.

- `data/ro_en/train.tsv` — 4.000 perechi
- `data/ro_en/val.tsv` — 500 perechi
- `data/ro_en/test.tsv` — 500 perechi

Coloane: `id`, `ro`, `en`.

## Rezultate baseline

Evaluare pe 500 de segmente de test:

| Metrică | Valoare |
|---|---:|
| BLEU | **60,29** |
| chrF | **73,07** |
| TER | **28,15** |

Rezultatele sunt mai bune decât la EN→RO (BLEU 46,08 / chrF 67,21 / TER 38,12), ceea ce arată că modelul multilingv acoperă bine româna ca limbă sursă.

Fișiere:
- `baseline_ro_en/translations.tsv` — sursă RO, referință EN, traducere;
- `baseline_ro_en/metrics.json` — metrici și exemple.

## Rulare

```bash
py scripts\prepare_ro_en.py
py scripts\baseline_ro_en.py
```

Prima comandă creează split-urile inversate; a doua traduce testul și calculează metricile.

## Demo CLI

```bash
py scripts\translate_cli.py --text "Vremea este frumoasă azi." --direction ro-en
py scripts\translate_cli.py --file input_ro.txt --out output_en.txt --direction ro-en
```

Exemplu de rezultat:

```text
Vremea este frumoasă azi.  ->  The weather is beautiful today.
Vreau să învăț engleză.    ->  I want to learn English.
```

## Limitări

- Modelul este multilingv (mai multe limbi romanice), nu specializat doar pe RO→EN.
- Textul literar are aceleași limitări ca la EN→RO: pierde nuanțe, registru și expresii.
- Pentru îmbunătățire se poate face fine-tuning pe un corpus RO→EN literar, similar cu pipeline-ul EN→RO.
