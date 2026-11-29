# Analiza erorilor — baseline MarianMT

Analiza s-a făcut pe traducerile baseline-ului (`Helsinki-NLP/opus-mt-en-ro`) pentru cele 500 de segmente din testul Tatoeba și pe fragmentele literare din „A Christmas Carol”. Categoriile de mai jos au fost verificate manual; distribuția automată (vezi `error_analysis_summary.json`) este doar orientativă, pentru că multe diferențe sunt reformulări acceptabile, nu erori.

## Exemple de erori clare

| # | Engleză | Referință | Program | Problemă |
|---|---|---|---|---|
| 1 | “Shh!” | „Șșt!” | „Taci!” | sens/registru: „Shh!” nu înseamnă „Taci!” |
| 2 | “Face forward.” | „Fața înainte.” | „Faţa în faţă.” | sens: „fața înainte” vs. „față în față” |
| 3 | “Tom watches.” | „Tom veghează.” | „Tom se uită.” | lexic: „a veghea” vs. „a se uita” |
| 4 | “The students return.” | „Studenții revin.” | „Elevii s-au întors.” | lexic/timp: „studenți” vs. „elevi”, prezent vs. trecut |
| 5 | “MARLEY was dead: to begin with.” | „De la bun început vom spune că Marley murise.” | „Pentru început, Marley era moartă.” | gen gramatical greșit (Marley este bărbat) |
| 6 | “Old Marley was as dead as a door-nail.” | „Bătrânul Marley era mort ca un cui de ușă...” | „Bătrânul Marley era mort ca o unghie de ușă.” | idiom tradus literal; „door-nail” = cui, nu unghie |
| 7 | “But I see it,” said the Ghost, “notwithstanding.” | „Cu toate acestea, o văd, spuse fantoma.” | „Dar eu văd,” a spus Duhul, „nu în picioare.” | „notwithstanding” interpretat greșit |
| 8 | “Mercy!” he said. | „Indurare! spuse el.” | „Mercy!” a spus el. | termen netradus |
| 9 | “How now!” said Scrooge. | „Ce mai e și asta? spuse Scrooge.” | „How now!” a spus Scrooge. | expresie netradusă |
| 10 | “The clerk smiled faintly.” | „Copistul zâmbi sfios.” | „Funcţionarul a zâmbit slab.” | lexic/registru: „clerk” = copist, nu funcționar |

## Exemple reușite

- “Because I fell in love.” → „Pentru că m-am îndrăgostit.” (identic cu referința)
- “Don't be cross, uncle!” → „Nu fi supărat, unchiule!” (foarte apropiat)
- “How could it be otherwise?” → „Cum altminteri?” (sens corect)

## Concluzii

- Majoritatea diferențelor față de referință sunt **reformulări lexicale** sau sinonime, nu erori de sens.
- Erorile clare apar la: **gen și acord**, **idiomuri**, **expresii lăsate în engleză**, **termeni polisemantici** (clerk, watch) și **registru**.
- Baseline-ul este mai bun decât modelele fine-tunate pe corpusul demo; pentru textul literar rămâne nevoie de post-editare umană.
- Recomandare: evaluare MQM pe un eșantion mai mare, cu două evaluatoare independente, plus COMET/BERTScore ca semnale auxiliare.
