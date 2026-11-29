# Contribuții

1. Creează un branch: `git checkout -b feature/nume`.
2. Rulează verificările:
   ```bash
   py -m compileall -q scripts
   py -m unittest discover -s tests -v
   ```
3. Păstrează datele și licențele: nu adăuga traduceri protejate, PDF-uri sau modele mari.
4. Trimite un pull request cu o descriere scurtă.

## Stil

- Python 3.12, UTF-8.
- Nume de fișiere și foldere descriptive.
- Documentație în română; codul și comentarii pot fi în română sau engleză.
- Nu modifica rezultatele din `results/` manual; regenerează-le cu scripturile.
