# Raportul fazei `pilot`

Rulări valide: 252; stare plan: {'valida': 252}.
Erori de infrastructură (toate încercările): 0.

## Tipurile de rezultat pe model și condiție (L11, L22)

| Model | Cond. | n | corect | greșit | fără format | trunchiat (fără literă) | oprite la limită (total) | acuratețe |
|---|---|---|---|---|---|---|---|---|
| M3-3B | A | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| M3-3B | B | 12 | 11 | 1 | 0 | 0 | 0 | 92% |
| M3-3B | C | 12 | 11 | 1 | 0 | 0 | 0 | 92% |
| Q3.5-4B | A | 12 | 9 | 2 | 0 | 1 | 1 | 75% |
| Q3.5-4B | B | 12 | 11 | 1 | 0 | 0 | 0 | 92% |
| Q3.5-4B | C | 12 | 10 | 2 | 0 | 0 | 0 | 83% |
| G4-E4B | A | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| G4-E4B | B | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| G4-E4B | C | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| M3-8B | A | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| M3-8B | B | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| M3-8B | C | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| Q3.5-9B | A | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| Q3.5-9B | B | 12 | 11 | 1 | 0 | 0 | 0 | 92% |
| Q3.5-9B | C | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| G4-12B | A | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| G4-12B | B | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| G4-12B | C | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| G4-26B-A4B | A | 12 | 12 | 0 | 0 | 0 | 0 | 100% |
| G4-26B-A4B | B | 12 | 11 | 1 | 0 | 0 | 0 | 92% |
| G4-26B-A4B | C | 12 | 12 | 0 | 0 | 0 | 0 | 100% |

## Perechile discordante (calculate direct, C08)

| Model | A–B: perechi | A corect, B greșit | A greșit, B corect | A–C: perechi | A corect, C greșit | A greșit, C corect |
|---|---|---|---|---|---|---|
| M3-3B | 12 | 1 | 0 | 12 | 1 | 0 |
| Q3.5-4B | 12 | 0 | 2 | 12 | 0 | 1 |
| G4-E4B | 12 | 0 | 0 | 12 | 0 | 0 |
| M3-8B | 12 | 0 | 0 | 12 | 0 | 0 |
| Q3.5-9B | 12 | 1 | 0 | 12 | 0 | 0 |
| G4-12B | 12 | 0 | 0 | 12 | 0 | 0 |
| G4-26B-A4B | 12 | 1 | 0 | 12 | 0 | 0 |

## Lungime, durată, viteză, memorie

| Model | tokeni completare max | caractere max | durată medie (s) | durată max (s) | tokeni/s (medie) | până la primul token (s, medie) | memorie max (%) |
|---|---|---|---|---|---|---|---|
| M3-3B | 86 | 271 | 5.6 | 9.2 | 14.0 | 2.20 | 34 |
| Q3.5-4B | 300 | 930 | 8.9 | 29.8 | 11.1 | 2.53 | 45 |
| G4-E4B | 129 | 355 | 8.2 | 14.0 | 10.3 | 1.64 | 45 |
| M3-8B | 83 | 247 | 12.9 | 17.1 | 6.8 | 4.91 | 50 |
| Q3.5-9B | 91 | 275 | 12.3 | 17.8 | 6.6 | 4.53 | 55 |
| G4-12B | 73 | 240 | 18.9 | 23.9 | 4.5 | 7.11 | 68 |
| G4-26B-A4B | 72 | 230 | 8.1 | 10.2 | 11.4 | 3.55 | 99 |

Cel mai lung răspuns: 300 tokeni. Limita folosită: 300. Limita recomandată (cel puțin dublul, rotunjit în sus la 50, minimum limita actuală; L22): **600**.

## Tokenii promptului pe condiție (Q20, descriptiv)

| Model | A | B | C | A/C | B/C |
|---|---|---|---|---|---|
| M3-3B | 703 | 695 | 658 | 1.07 | 1.06 |
| Q3.5-4B | 174 | 167 | 136 | 1.28 | 1.23 |
| G4-E4B | 171 | 164 | 129 | 1.33 | 1.27 |
| M3-8B | 703 | 695 | 658 | 1.07 | 1.06 |
| Q3.5-9B | 174 | 167 | 136 | 1.28 | 1.23 |
| G4-12B | 175 | 168 | 133 | 1.32 | 1.26 |
| G4-26B-A4B | 175 | 168 | 133 | 1.32 | 1.26 |

## Semnalele de plafon și de podea (descriptive, PROTOCOL 7.3; prag pe modele: 5 din 7)

- A–B: modele cu acuratețe ≥ 95% în ambele condiții: G4-E4B, M3-8B, G4-12B (3 din 7)
- A–C: modele cu acuratețe ≥ 95% în ambele condiții: G4-E4B, M3-8B, Q3.5-9B, G4-12B, G4-26B-A4B (5 din 7) — **semnal de plafon**
- condiția A: modele sub 35% (aproape de strategiile banale): niciunul
- condiția B: modele sub 35% (aproape de strategiile banale): niciunul
- condiția C: modele sub 35% (aproape de strategiile banale): niciunul


Estimarea rulării principale (648 de rulări pe model, din durata medie a pilotului, pentru modelele din planul principal): **13.5 ore**.

## Regula de excludere pentru Gemma 4 26B-A4B (fixată pe 2 decembrie 2026)

- memoria maximă: 99% (prag 92%) → DEPĂȘIT
- viteza medie: 11.4 tokeni/s (prag 5.0) → în regulă
- activitatea discului: observată de autor în Task Manager și consemnată în PROTOCOL, secțiunea 12.
- concluzia automată (memorie și viteză): **iese din E1**

## Limba răspunsului și literele ș/ț (Q24, Q25, descriptiv)

| Model | Cond. | română | engleză | amestec | nedeterminat | ș/ț cu virgulă | ş/ţ cu sedilă | ă/â/î |
|---|---|---|---|---|---|---|---|---|
| M3-3B | A | 12 | 0 | 0 | 0 | 19 | 0 | 43 |
| M3-3B | B | 12 | 0 | 0 | 0 | 8 | 0 | 46 |
| M3-3B | C | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Q3.5-4B | A | 12 | 0 | 0 | 0 | 31 | 0 | 106 |
| Q3.5-4B | B | 10 | 0 | 0 | 2 | 40 | 0 | 104 |
| Q3.5-4B | C | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| G4-E4B | A | 12 | 0 | 0 | 0 | 33 | 0 | 69 |
| G4-E4B | B | 12 | 0 | 0 | 0 | 23 | 0 | 63 |
| G4-E4B | C | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| M3-8B | A | 12 | 0 | 0 | 0 | 27 | 0 | 55 |
| M3-8B | B | 12 | 0 | 0 | 0 | 16 | 0 | 54 |
| M3-8B | C | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| Q3.5-9B | A | 9 | 0 | 0 | 3 | 25 | 0 | 37 |
| Q3.5-9B | B | 10 | 0 | 0 | 2 | 22 | 0 | 47 |
| Q3.5-9B | C | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| G4-12B | A | 12 | 0 | 0 | 0 | 24 | 1 | 61 |
| G4-12B | B | 12 | 0 | 0 | 0 | 19 | 0 | 70 |
| G4-12B | C | 0 | 12 | 0 | 0 | 0 | 0 | 0 |
| G4-26B-A4B | A | 11 | 0 | 0 | 1 | 17 | 0 | 43 |
| G4-26B-A4B | B | 12 | 0 | 0 | 0 | 15 | 0 | 56 |
| G4-26B-A4B | C | 0 | 12 | 0 | 0 | 0 | 0 | 0 |

Verificarea de mână a fiecărui verdict: `verificare_manuala_pilot.csv` (L14).
