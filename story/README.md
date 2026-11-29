# Povestea tradusă: *A Christmas Carol* (Charles Dickens)

Am ales **„A Christmas Carol”** de Charles Dickens pentru că este povestea în engleză recomandată în exemplele de plan (EN→RU / EN→RO), este în domeniul public și are un text suficient de lung pentru un test realist de traducere.

## Fișiere

| Fișier | Conținut |
|---|---|
| `a_christmas_carol_en_raw.txt` | textul original descărcat de la Project Gutenberg (#46) |
| `a_christmas_carol_en.txt` | textul curățat, segmentat în propoziții (1.746 segmente) |
| `a_christmas_carol_ro.txt` | traducerea în română, câte o propoziție pe linie |
| `a_christmas_carol_bilingual.tsv` | aliniere bilingvă: `id`, `en`, `ro` |
| `story_info.json` | metadate: model, segmente, durată, parametrii |
| `translate.log` | logul rulării |

## Model și rezultat

- Model: `Helsinki-NLP/opus-mt-en-ro` (MarianMT, EN→RO).
- Segmente: **1.746**.
- Durată: **~20 minute** pe CPU.
- Parametri: batch 8, `num_beams=4`, `max_length=256`.

Textul este o **traducere automată brută**. Nu a fost post-editat; pot apărea greșeli de gen, calchieri și formulări literale (de exemplu „Marley era moartă” în loc de „Marley era mort”). Pentru o variantă finală, textul trebuie revizuit manual.

## De ce a durat 20 de minute

Nu a fost o eroare: modelul a rulat pe **CPU**, cu **4 beams** și **max_length 256**, pentru **1.746 de segmente**. Beam search-ul înmulțește costul, iar propozițiile literare sunt mai lungi decât cele din corpusul Tatoeba.

Pentru o rulare mai rapidă:

```bash
py scripts\translate_story.py --fast
```

`--fast` folosește batch 16, 2 beams și max_length 160 (de obicei ~5–8 minute, cu o calitate ceva mai mică).

Pentru un test scurt:

```bash
py scripts\translate_story.py --limit 100 --fast
```

## Rulare completă

```bash
py scripts\translate_story.py
```

Scriptul descarcă textul dacă lipsește, curăță textul, îl împarte în propoziții, traduce și rescrie fișierele din acest folder.

## Sursă și licență

Textul provine din **Project Gutenberg eBook #46** (`https://www.gutenberg.org/ebooks/46`). În SUA este domeniu public; în alte țări verifică legislația locală. Păstrează atribuirea Project Gutenberg dacă redistribui textul.

## A doua lucrare tradusă

`alice/` conține traducerea EN→RO a cărții **„Alice's Adventures in Wonderland”** de Lewis Carroll: 1.302 segmente, 12 capitole, model MarianMT. Detalii în `alice/README.md`.
