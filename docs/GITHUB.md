# Publicare pe GitHub

Proiectul este pregătit să fie urcat pe GitHub ca repository public. Folderele sunt separate pe roluri, iar fișierele mari (modele, arhive brute) sunt excluse prin `.gitignore`.

## Ce intră în repository

- codul din `scripts/`;
- documentația din `docs/`, `README.md`, `INSTRUCTIUNI.md`;
- configurile din `configs/`;
- testele din `tests/`;
- corpusurile procesate mici din `data/processed/` și `data/ro_en/`;
- rezultatele text/JSON din `results/`, `baseline/`, `baseline_ro_en/`;
- textele literare publice din `story/` (fără PDF-uri și fără traducerea online protejată).

## Ce este exclus

- modelele mari (`training/model/`, `training/week4/model/`, checkpoint-uri, `*.safetensors`);
- arhivele Tatoeba brute (`data/raw/*.bz2`);
- PDF-uri și DOCX-uri;
- traducerea online LaTimp.net (`story/latimp.html`, `story/comparison_stave1_*.tsv`) — este folosită doar local pentru comparație.

## Pași pentru publicare

```bash
cd D:\Desktop\Practica\Saptamana1-3
git init
git add .
git commit -m "Traducere automata EN-RO si RO-EN cu Transformer"
git branch -M main
git remote add origin https://github.com/<utilizator>/<repo>.git
git push -u origin main
```

Înainte de `git add`, verifică:

```bash
git status
git ls-files | Measure-Object -Line
```

Dacă ai instalat Git LFS și vrei să incluzi modelele:

```bash
git lfs install
git lfs track "training/**/*.safetensors"
git add .gitattributes
```

Pentru un repository public obișnuit, este mai simplu să **nu** urci modelele: utilizatorii le descarcă automat la prima rulare.

## După clonare

```bash
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py scripts\translate_cli.py --text "The weather is nice today."
```

Prima rulare descarcă modelul MarianMT în cache-ul Hugging Face. Pentru RO→EN:

```bash
py scripts\translate_cli.py --text "Vremea este frumoasă azi." --direction ro-en
```

## Licențe

- codul: MIT (vezi `LICENSE`);
- texte Tatoeba: CC-BY 2.0 FR;
- Project Gutenberg: domeniu public în SUA;
- modelele MarianMT: licențele lor Hugging Face (CC-BY 4.0);
- traducerea LaTimp.net: folosită doar local pentru comparație, nu se redistribuie.
