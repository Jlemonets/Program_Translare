@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Practica RO-EN - Saptamanile I-III

:menu
cls
echo ============================================================
echo   PRACTICA RO-EN - SAPTAMANILE I-III
echo   Folder: %CD%
echo ============================================================
echo.
echo   1. Verifica mediul si fisierele
echo   2. Demo traducere (rapid, fara antrenare)
echo   3. Ruleaza pipeline-ul complet (suprascrie rezultatele)
echo   4. Deschide instructiunile
echo   5. Deschide folderul cu rezultate
echo   6. Deschide raportul de comparare
echo   7. Verifica proiectul
echo   8. Genereaza raportul calitativ
echo   0. Iesire
echo.
set "opt="
set /p "opt=Alege o optiune: "
if /i "%opt%"=="1" goto check
if /i "%opt%"=="2" goto demo
if /i "%opt%"=="3" goto full
if /i "%opt%"=="4" goto instructions
if /i "%opt%"=="5" goto results
if /i "%opt%"=="6" goto report
if /i "%opt%"=="7" goto verify
if /i "%opt%"=="8" goto reportgen
if /i "%opt%"=="0" exit /b 0
goto menu

:check
cls
py scripts\check_env.py
echo.
pause
goto menu

:demo
cls
py scripts\demo_translate.py
echo.
pause
goto menu

:full
cls
echo ATENTIE: optiunea 3 regenereaza corpusul, tokenizatorul,
echo baseline-ul si modelul finisat. Fisierele existente vor fi
echo suprascrise. Dureaza cateva minute (CPU) si poate descarca
echo din nou modelul MarianMT daca nu este in cache.
echo.
set "confirm="
set /p "confirm=Continui? (d/n): "
if /i not "%confirm%"=="d" goto menu
echo.
py scripts\prepare_corpus.py
if errorlevel 1 goto error
py scripts\train_tokenizer.py
if errorlevel 1 goto error
py scripts\baseline_marian.py
if errorlevel 1 goto error
py scripts\finetune_marian.py
if errorlevel 1 goto error
echo.
echo GATA. Rezultatele au fost regenerate.
pause
goto menu

:instructions
start "" notepad "INSTRUCTIUNI.md"
goto menu

:results
start "" "results"
goto menu

:report
start "" "..\Raport_Calitativ_A_Christmas_Carol.docx"
goto menu

:verify
py scripts\verify_project.py
pause
goto menu

:reportgen
py scripts\generate_quality_report.py --book "A Christmas Carol" --author "Charles Dickens" --part "Stave I" --data story\comparison_stave1_aligned.tsv --curated reports\christmas_carol_curated.json --reference-name "traducerea online LaTimp.net" --out "..\Raport_Calitativ_A_Christmas_Carol.docx"
pause
goto menu

:error
echo.
echo EROARE: un pas nu s-a terminat cu succes.
echo Vezi INSTRUCTIUNI.md, sectiunea "Daca ceva nu merge".
pause
goto menu
