# Alice's Adventures in Wonderland — traducere EN→RO

A doua lucrare literară tradusă în cadrul practicii, aleasă din lista de texte propuse în plan (Lewis Carroll, *Alice's Adventures in Wonderland*).

## Fișiere

| Fișier | Conținut |
|---|---|
| `alice_en_raw.txt` | textul original de la Project Gutenberg (#11) |
| `alice_en.txt` | textul englez curățat, pe capitole și paragrafe |
| `alice_ro.txt` | traducerea în română, pe capitole și paragrafe |
| `alice_bilingual.tsv` | aliniere la nivel de propoziție: `id`, `chapter`, `para`, `type`, `en`, `ro` |
| `alice_en_sentences.txt` | 1.302 segmente englezești |
| `alice_ro_sentences.txt` | cele 1.302 traduceri |
| `alice_info.json` | model, setări, durată, număr de capitole |
| `alice_translate.log` | logul rulării |

## Model și rezultat

- Model: `Helsinki-NLP/opus-mt-en-ro` (MarianMT, EN→RO).
- Segmente: **1.302** (12 capitole).
- Durată: **~11 minute** pe CPU.
- Setări: batch 16, `num_beams=2`, `max_length=160` (varianta rapidă).
- Traducerea este automată, cu post-editare ușoară: titlurile celor 12 capitole au fost reformulate, iar două segmente care ieșiseră goale au fost completate manual.

Textul rămâne o traducere brută: pot apărea calchieri, pierderi de jocuri de cuvinte și formulări literale. Pentru o variantă finală este nevoie de revizuire umană.

## Rulare

```bash
py scripts\translate_alice.py --limit 20   # test rapid
py scripts\translate_alice.py              # toată cartea
```

## Sursă și licență

Textul provine din **Project Gutenberg eBook #11** (`https://www.gutenberg.org/ebooks/11`). În SUA este domeniu public; în alte țări verifică legislația locală. Păstrează atribuirea Project Gutenberg dacă redistribui textul.
