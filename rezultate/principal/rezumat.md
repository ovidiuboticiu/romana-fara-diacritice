# Rezultatele rulării principale

Modele: M3-3B, Q3.5-4B, G4-E4B, M3-8B, Q3.5-9B, G4-12B (6). Rulări în plan: 3888; invalide definitiv: 0.

Prag de relevanță practică: ±5 pp. Interval: percentile 95%, bootstrap pe șabloane, stratificat pe tip (10000 eșantioane). Inferența privește acest set fix de modele și aceste familii de sarcini.

## Comparația principală (Q01): cu diacritice − fără diacritice

**Verdict comun (media pe 6 modele): practic echivalente: intervalul cuprinde doar diferențe sub ±5 pp** — diferența +0.8 pp, IC95% [-1.3; +3.2].

Sensibilitatea la perechile pierdute (rezultatele lipsă completate în favoarea fiecărei condiții, descriptiv): in_favoarea_A +0.8 pp; in_favoarea_B +0.8 pp.

Pe model (descriptiv, fără corecție pentru comparații multiple; media comună nu spune că fiecare model se comportă la fel):

| Model | planificate | perechi | pierdute | discordante (+/−) | diferența (pp) | IC95% | verdict descriptiv |
|---|---|---|---|---|---|---|---|
| M3-3B | 216 | 216 | 0 | 27/14 | +6.0 | [-1.4; +13.9] | neconcludent |
| Q3.5-4B | 216 | 216 | 0 | 12/15 | -1.4 | [-7.9; +5.1] | neconcludent |
| G4-E4B | 216 | 216 | 0 | 6/7 | -0.5 | [-3.2; +2.8] | practic echivalente: intervalul cuprinde doar diferențe sub ±5 pp |
| M3-8B | 216 | 216 | 0 | 7/7 | +0.0 | [-3.7; +3.7] | practic echivalente: intervalul cuprinde doar diferențe sub ±5 pp |
| Q3.5-9B | 216 | 216 | 0 | 10/6 | +1.9 | [-0.9; +4.6] | practic echivalente: intervalul cuprinde doar diferențe sub ±5 pp |
| G4-12B | 216 | 216 | 0 | 3/6 | -1.4 | [-5.6; +1.4] | neconcludent |

Exploratoriu, pe tip de sarcină (fără interval): calcul +1.4 pp; extragere -0.2 pp; intelegere +1.2 pp

## Comparația secundară confirmatorie (Q02): versiunea română cu diacritice − versiunea engleză

**Verdict comun (media pe 6 modele): neconcludent** — diferența -2.6 pp, IC95% [-5.2; -0.2].

Sensibilitatea la perechile pierdute (rezultatele lipsă completate în favoarea fiecărei condiții, descriptiv): in_favoarea_A -2.6 pp; in_favoarea_C -2.6 pp.

Pe model (descriptiv, fără corecție pentru comparații multiple; media comună nu spune că fiecare model se comportă la fel):

| Model | planificate | perechi | pierdute | discordante (+/−) | diferența (pp) | IC95% | verdict descriptiv |
|---|---|---|---|---|---|---|---|
| M3-3B | 216 | 216 | 0 | 17/27 | -4.6 | [-11.1; +1.9] | neconcludent |
| Q3.5-4B | 216 | 216 | 0 | 6/23 | -7.9 | [-14.4; -1.9] | diferență detectabilă, estimată la ≥ 5 pp în favoarea versiunii englezești (C) |
| G4-E4B | 216 | 216 | 0 | 8/8 | +0.0 | [-4.2; +4.2] | practic echivalente: intervalul cuprinde doar diferențe sub ±5 pp |
| M3-8B | 216 | 216 | 0 | 9/7 | +0.9 | [-3.2; +5.6] | neconcludent |
| Q3.5-9B | 216 | 216 | 0 | 3/11 | -3.7 | [-6.9; -0.9] | neconcludent |
| G4-12B | 216 | 216 | 0 | 6/7 | -0.5 | [-5.1; +3.2] | neconcludent |

Exploratoriu, pe tip de sarcină (fără interval): calcul -0.7 pp; extragere -1.9 pp; intelegere -5.3 pp

## Semnalele de plafon și de podea (descriptive, PROTOCOL 7.3)

- plafon_A-B: {'modele': ['G4-12B'], 'semnal': False}
- plafon_A-C: {'modele': ['G4-12B'], 'semnal': False}
- podea_A: []
- podea_B: []
- podea_C: []

## Descriptive (C01, Q20, Q24, Q25)

| Model | Cond. | n | acuratețe | literă recunoscută | acuratețe printre recunoscute | fără format | oprite la limită | tokeni prompt | tokeni răspuns | tokeni/s | română | engleză | amestec | cu sedilă | cu diacritice |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M3-3B | A | 216 | 84.7% | 99.1% | 85.5% | 1 | 1 | 702 | 62 | 14.0 | 213 | 0 | 0 | 0 | 213 |
| M3-3B | B | 216 | 78.7% | 99.5% | 79.1% | 1 | 1 | 695 | 69 | 14.0 | 214 | 1 | 1 | 0 | 211 |
| M3-3B | C | 216 | 89.4% | 99.5% | 89.8% | 1 | 0 | 660 | 41 | 13.9 | 0 | 214 | 0 | 0 | 0 |
| Q3.5-4B | A | 216 | 88.4% | 99.1% | 89.3% | 2 | 0 | 175 | 69 | 11.6 | 215 | 0 | 0 | 1 | 214 |
| Q3.5-4B | B | 216 | 89.8% | 99.1% | 90.7% | 2 | 0 | 168 | 72 | 11.6 | 215 | 0 | 0 | 4 | 209 |
| Q3.5-4B | C | 216 | 96.3% | 99.5% | 96.7% | 1 | 0 | 138 | 58 | 11.5 | 0 | 216 | 0 | 0 | 0 |
| G4-E4B | A | 216 | 94.9% | 100.0% | 94.9% | 0 | 0 | 171 | 69 | 10.3 | 213 | 0 | 0 | 0 | 214 |
| G4-E4B | B | 216 | 95.4% | 100.0% | 95.4% | 0 | 0 | 164 | 70 | 10.3 | 211 | 0 | 0 | 0 | 214 |
| G4-E4B | C | 216 | 94.9% | 100.0% | 94.9% | 0 | 0 | 131 | 52 | 10.4 | 0 | 216 | 0 | 0 | 0 |
| M3-8B | A | 216 | 94.0% | 99.5% | 94.4% | 0 | 1 | 702 | 64 | 6.9 | 215 | 0 | 0 | 0 | 216 |
| M3-8B | B | 216 | 94.0% | 100.0% | 94.0% | 0 | 0 | 695 | 64 | 6.9 | 215 | 0 | 0 | 0 | 210 |
| M3-8B | C | 216 | 93.1% | 99.5% | 93.5% | 0 | 2 | 660 | 51 | 6.9 | 0 | 210 | 0 | 0 | 0 |
| Q3.5-9B | A | 216 | 93.5% | 99.5% | 94.0% | 1 | 1 | 175 | 68 | 6.5 | 214 | 0 | 0 | 0 | 215 |
| Q3.5-9B | B | 216 | 91.7% | 99.5% | 92.1% | 1 | 0 | 168 | 62 | 6.5 | 216 | 0 | 0 | 0 | 209 |
| Q3.5-9B | C | 216 | 97.2% | 99.5% | 97.7% | 0 | 1 | 138 | 52 | 6.5 | 0 | 216 | 0 | 0 | 0 |
| G4-12B | A | 216 | 96.8% | 99.5% | 97.2% | 1 | 0 | 175 | 61 | 4.4 | 214 | 0 | 0 | 0 | 216 |
| G4-12B | B | 216 | 98.1% | 99.5% | 98.6% | 1 | 0 | 168 | 58 | 4.4 | 213 | 0 | 0 | 1 | 215 |
| G4-12B | C | 216 | 97.2% | 100.0% | 97.2% | 0 | 0 | 135 | 48 | 4.4 | 0 | 216 | 0 | 0 | 0 |
