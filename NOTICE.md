# Notice — date, modele și licențe

## Cod

Codul din acest repository este distribuit sub licența **MIT** (vezi `LICENSE`).

## Date

- **Tatoeba** (`data/raw/`, `data/processed/`, `data/ro_en/`): propoziții și traduceri din exporturile publice Tatoeba, în principal sub **CC-BY 2.0 FR**. Păstrează atribuirea către Tatoeba și autorii propozițiilor.
- **Project Gutenberg** (`story/a_christmas_carol_en_raw.txt`, `story/alice/alice_en_raw.txt`): texte în domeniu public în SUA. În alte țări verifică legislația locală.
- **Traducerea online LaTimp.net** (`story/latimp.html`, `story/comparison_stave1_*.tsv`): folosită doar local pentru comparație și analiză; **nu este redistribuită** în repository. Rapoartele conțin doar citate scurte, în scop de analiză.

## Modele

- `Helsinki-NLP/opus-mt-en-ro` — model MarianMT EN→RO, licența de pe Hugging Face (CC-BY 4.0).
- `Helsinki-NLP/opus-mt-ROMANCE-en` — model MarianMT multilingv romance→engleză, licența de pe Hugging Face (CC-BY 4.0).

Modelele nu sunt incluse în repository; se descarcă automat la prima rulare sau se regenerează cu scripturile din `scripts/`.
