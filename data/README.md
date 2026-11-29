# Date

## EN→RO

- `processed/train.tsv` — 4.000 perechi
- `processed/val.tsv` — 500 perechi
- `processed/test.tsv` — 500 perechi

Coloane: `id`, `ro`, `en`.

## RO→EN

- `ro_en/train.tsv` — 4.000 perechi
- `ro_en/val.tsv` — 500 perechi
- `ro_en/test.tsv` — 500 perechi

Aceleași perechi, dar sursa este româna și referința este engleza.

## Sursă

Exporturi Tatoeba:

- `ron_sentences.tsv.bz2`
- `eng_sentences.tsv.bz2`
- `ron-eng_links.tsv.bz2`

Disponibile la <https://downloads.tatoeba.org/exports/>. Arhivele brute sunt excluse din git (vezi `.gitignore`); pot fi descărcate din nou și prelucrate cu `scripts/prepare_corpus.py`.

## Licență

Tatoeba este distribuit în principal sub **CC-BY 2.0 FR**. Păstrează atribuirea către Tatoeba și autorii propozițiilor.
