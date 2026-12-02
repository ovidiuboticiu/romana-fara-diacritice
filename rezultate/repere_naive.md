# Reperele strategiilor naive (L27, C10)

Strategiile folosesc cautarea literala a variantei in text; cand nu se aplica, ghicesc (25%). Nu sunt limite superioare ale tuturor strategiilor superficiale.

## Setul principal (216 sarcini)

| Strategie | A | B | C |
|---|---|---|---|
| mereu A | 25.0% | 25.0% | 25.0% |
| mereu B | 25.0% | 25.0% | 25.0% |
| mereu C | 25.0% | 25.0% | 25.0% |
| mereu D | 25.0% | 25.0% | 25.0% |
| cea mai lungă | 20.8% | 20.8% | 24.5% |
| cea mai mare valoare | 14.6% | 14.6% | 14.6% |
| cea mai mică valoare | 15.0% | 15.0% | 15.0% |
| prima din text | 28.2% | 28.2% | 28.2% |
| ultima din text | 25.5% | 25.5% | 25.5% |
| singura absentă din text | 24.2% | 24.2% | 24.2% |
| la întâmplare (așteptare) | 25.0% | 25.0% | 25.0% |

Cea mai bună strategie banală, pe tip:

| Tip | A | B | C |
|---|---|---|---|
| calcul | 27.8% (mereu C) | 27.8% (mereu C) | 27.8% (mereu C) |
| extragere | 34.7% (mereu A) | 34.7% (mereu A) | 34.7% (mereu A) |
| intelegere | 30.6% (mereu B) | 30.6% (mereu B) | 30.6% (mereu B) |

Cea mai bună dintre cele 11 strategii, pe șablon (doar unde depășește 40% în A). Pe 6 instanțe, maximul a 11 strategii e umflat de întâmplare; scurtăturile reale sunt în secțiunea „Verificarea sistematică”.

- C01: A 50.0%, B 50.0%, C 50.0% (mereu D)
- C03: A 50.0%, B 50.0%, C 50.0% (mereu B)
- C04: A 50.0%, B 50.0%, C 50.0% (mereu B)
- C06: A 50.0%, B 50.0%, C 50.0% (mereu D)
- C07: A 50.0%, B 50.0%, C 50.0% (mereu C)
- C09: A 50.0%, B 50.0%, C 50.0% (mereu C)
- C11: A 66.7%, B 66.7%, C 66.7% (mereu C)
- C12: A 50.0%, B 50.0%, C 50.0% (mereu A)
- E02: A 50.0%, B 50.0%, C 50.0% (mereu A)
- E03: A 66.7%, B 66.7%, C 66.7% (prima din text)
- E04: A 50.0%, B 50.0%, C 50.0% (mereu A)
- E05: A 50.0%, B 50.0%, C 50.0% (ultima din text)
- E06: A 50.0%, B 50.0%, C 50.0% (mereu D)
- E07: A 66.7%, B 66.7%, C 66.7% (mereu A)
- E08: A 66.7%, B 66.7%, C 66.7% (prima din text)
- E09: A 50.0%, B 50.0%, C 50.0% (mereu B)
- E10: A 50.0%, B 50.0%, C 50.0% (mereu A)
- E11: A 50.0%, B 50.0%, C 50.0% (mereu A)
- E12: A 50.0%, B 50.0%, C 50.0% (ultima din text)
- I02: A 83.3%, B 83.3%, C 83.3% (prima din text)
- I03: A 66.7%, B 66.7%, C 66.7% (mereu B)
- I04: A 66.7%, B 66.7%, C 66.7% (ultima din text)
- I05: A 83.3%, B 83.3%, C 83.3% (mereu D)
- I06: A 66.7%, B 66.7%, C 66.7% (mereu B)
- I07: A 50.0%, B 50.0%, C 50.0% (mereu C)
- I08: A 66.7%, B 66.7%, C 66.7% (prima din text)
- I10: A 50.0%, B 50.0%, C 50.0% (cea mai lungă)
- I11: A 50.0%, B 50.0%, C 50.0% (mereu B)
- I12: A 50.0%, B 50.0%, C 50.0% (mereu C)

Diacritice pe sarcină în condiția A: minimum 17, mediana 24.0, maximum 55.

## Setul pilot (12 sarcini)

| Strategie | A | B | C |
|---|---|---|---|
| mereu A | 25.0% | 25.0% | 25.0% |
| mereu B | 25.0% | 25.0% | 25.0% |
| mereu C | 25.0% | 25.0% | 25.0% |
| mereu D | 25.0% | 25.0% | 25.0% |
| cea mai lungă | 25.0% | 25.0% | 33.3% |
| cea mai mare valoare | 12.5% | 12.5% | 12.5% |
| cea mai mică valoare | 12.5% | 12.5% | 12.5% |
| prima din text | 25.0% | 25.0% | 25.0% |
| ultima din text | 33.3% | 33.3% | 33.3% |
| singura absentă din text | 20.8% | 20.8% | 25.0% |
| la întâmplare (așteptare) | 25.0% | 25.0% | 25.0% |

Cea mai bună strategie banală, pe tip:

| Tip | A | B | C |
|---|---|---|---|
| calcul | 75.0% (mereu D) | 75.0% (mereu D) | 75.0% (mereu D) |
| extragere | 50.0% (mereu A) | 50.0% (mereu A) | 75.0% (cea mai lungă) |
| intelegere | 50.0% (mereu B) | 50.0% (mereu B) | 50.0% (mereu B) |

Cea mai bună dintre cele 11 strategii, pe șablon (doar unde depășește 40% în A). Pe 6 instanțe, maximul a 11 strategii e umflat de întâmplare; scurtăturile reale sunt în secțiunea „Verificarea sistematică”.

- C13: A 50.0%, B 50.0%, C 50.0% (mereu C)
- C14: A 100.0%, B 100.0%, C 100.0% (mereu D)
- E13: A 100.0%, B 100.0%, C 100.0% (cea mai lungă)
- E14: A 50.0%, B 50.0%, C 50.0% (mereu A)
- I13: A 100.0%, B 100.0%, C 100.0% (mereu B)
- I14: A 50.0%, B 50.0%, C 50.0% (mereu A)

Diacritice pe sarcină în condiția A: minimum 17, mediana 20.5, maximum 30.

## Verificarea sistematică a scurtăturilor (300 de instanțe noi pe șablon)

Strategiile de conținut care depășesc 40% (așteptarea la întâmplare: 25%):

- E02: prima din text (ro) 52.3%, prima din text (en) 52.3%
- E03: prima din text (ro) 48.7%, ultima din text (ro) 51.3%, prima din text (en) 48.7%, ultima din text (en) 51.3%
- E08: prima din text (ro) 42.7%, ultima din text (ro) 57.3%, prima din text (en) 42.7%, ultima din text (en) 57.3%
- I04: prima din text (ro) 45.7%, ultima din text (ro) 53.3%, prima din text (en) 45.7%, ultima din text (en) 53.3%
- I05: ultima din text (ro) 52.3%, ultima din text (en) 52.3%
- I08: prima din text (ro) 46.0%, ultima din text (ro) 54.0%, prima din text (en) 46.0%, ultima din text (en) 54.0%
- E14: prima din text (ro) 55.0%, ultima din text (ro) 45.0%, prima din text (en) 55.0%, ultima din text (en) 45.0%

## Cuvinte care devin identice prin eliminarea diacriticelor (tot materialul)

Lista inventariază doar formele prezente efectiv în material, nu toate interpretările posibile ale unui cuvânt fără diacritice.

aceasta: aceasta, această; benzina: benzina, benzină; branza: brânza, brânză; ca: ca, că; duminica: duminica, duminică; intre: intre, între; lista: lista, listă; luna: luna, lună; masa: masa, masă; ora: ora, oră; pana: pană, până; peste: peste, pește; piata: piața, piață; sala: sala, sală; sambata: sâmbăta, sâmbătă; saptamana: săptămâna, săptămână; smantana: smântâna, smântână; sora: sora, soră; sta: sta, stă; usa: ușa, ușă; va: va, vă

