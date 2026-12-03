# Româna fără diacritice

**Răspund modelele AI locale mai prost când le scrii în română fără diacritice?**

Mulți români scriu fără diacritice, inclusiv când vorbesc cu un asistent AI. Experimentul testează pe 6 modele locale mici (Qwen3.5 4B și 9B, Gemma 4 E4B și 12B, Ministral 3 3B și 8B; Gemma 4 26B-A4B a ieșit după pilot, din lipsă de memorie), rulate pe procesor în LM Studio, dacă aceleași sarcini practice ies mai prost când cererea e scrisă fără diacritice. Ca reper, aceleași sarcini se dau și în engleză. Din aceleași răspunsuri se mai măsoară:

- cât costă româna în tokeni și în timp pe laptop;
- cât de des răspund modelele în engleză la o cerere în română;
- dacă scriu ș/ț corect, cu virgulă, sau greșit, cu sedilă.

**Stare:** auditul pre-execuție (Codex și ChatGPT) a fost făcut, iar corecturile sunt aplicate; urmează pilotul. Până la înghețare, protocolul este un proiect de preînregistrare. Detaliile sunt în [PROTOCOL.md](PROTOCOL.md).

## Structura

- `PROTOCOL.md` — întrebarea, designul, regulile de decizie, procesul și limitele;
- `scripts/` — codul (Python 3.10+, doar biblioteca standard) și testele automate;
- `data/` — sarcinile, planurile și, după rulare, jurnalele;
- `rezultate/` — reperele strategiilor naive, materialul de citit în condiția B, simularea volumului, rapoartele pilotului și analiza;
- `raport/` — raportul final (după rulare).

## Procesul

Ordinea etapelor e fixă:

1. protocol și cod;
2. auditul pre-execuție (Codex: codul și execuția; ChatGPT: designul și măsura), într-o singură rundă;
3. corecturile aprobate;
4. pilot și testul de repetabilitate;
5. o singură corectură (→ mini-pilot);
6. înghețare (tag `v1.0-inghetat`);
7. rularea principală;
8. analiza, o singură dată;
9. citirea răspunsurilor;
10. raportul;
11. evaluarea independentă a raportului;
12. o singură revizie;
13. publicarea.

## Comenzile (PowerShell, din folderul experimentului)

Folderul de pe laptop este o clonă a repo-ului: înghețarea și rularea se fac din același loc.

```powershell
cd D:\Users\User\Desktop\Experimente\Romana-Fara-Diacritice
git clone https://github.com/ovidiuboticiu/romana-fara-diacritice .
git pull                                   # înainte de fiecare etapă, după orice schimbare din repo
```

Testele automate (înainte de pilot, pe Windows; trec pe Python 3.10 și 3.12):

```powershell
python -m unittest discover -s scripts -p "test_*.py"
```

Pilotul, repetabilitatea și rapoartele lor (LM Studio pornit, cu setările din protocol, secțiunea 4.1):

```powershell
python scripts\ruleaza.py --faza pilot
python scripts\raport_pilot.py --faza pilot
python scripts\ruleaza.py --faza repetabilitate
python scripts\raport_pilot.py --faza repetabilitate
```

Rapoartele scriu fișierele decizionale (`reper.json`, `repetabilitate.json`) doar pe jurnale complete; verificarea ta de mână a verdictelor se face în `rezultate\pilot\verificare_manuala_pilot.csv`, care nu se suprascrie.

Mini-pilotul (doar dacă e nevoie, după corectura unică):

```powershell
python scripts\ruleaza.py --faza minipilot
python scripts\raport_pilot.py --faza minipilot
```

Înghețarea (refuză dacă deciziile din pilot nu sunt complete), rularea principală și analiza (din clona Git, după tagul `v1.0-inghetat`):

```powershell
python scripts\ingheata.py
python scripts\ruleaza.py --faza principal --un-model
python scripts\analiza.py
```

Rularea principală se face pe etape: fiecare comandă `--un-model` termină un model și se oprește, iar următoarea continuă cu modelul următor din plan (6 etape, ~1–3,5 ore fiecare). Se poate opri oricând și cu Ctrl+C; rularea în curs se reface la pornirea următoare, cu același seed. Analiza se rulează o singură dată, după ultimul model. Între etape nu se actualizează LM Studio sau runtime-ul și nu se schimbă nimic în repo.

La fiecare sesiune, programul întreabă setările LM Studio (Enter = valoarea din protocol). Runtime-ul nu se declară: programul îl citește singur. Atenție la QuickEdit din PowerShell: un clic în fereastră pune rularea pe pauză până apeși o tastă.

Înainte de înghețare, căile, SHA-256 și șabloanele de chat ale fișierelor GGUF (câteva minute; dacă modelele nu sunt în `~\.lmstudio\models`, dă calea din LM Studio, My Models, cu `--dosar`):

```powershell
python scripts\modele_gguf.py
```

Scripturile care pregătesc materialul (deja rulate; rezultatele lor sunt în repo):

```powershell
python scripts\construieste_date.py        # sarcinile
python scripts\plan.py                     # planurile
python scripts\repere_naive.py             # reperele strategiilor naive și materialul de citit în condiția B
python scripts\estimare_volum.py           # simularea volumului (200 de seturi pe combinație, ~5 minute)
```

## Despre realizare

Cercetare independentă, asistată de AI: întrebarea, designul, deciziile, rularea și interpretarea aparțin autorului. Rezultatele nu au trecut printr-o evaluare inter pares umană.

## Summary

*Do small local AI models perform worse when Romanian prompts are written without diacritics?* This experiment (a preregistration draft until the protocol is frozen) gives the same 216 newly generated multiple-choice tasks (arithmetic, information extraction, rule application) to 6 small local models (Qwen3.5 4B/9B, Gemma 4 E4B/12B, Ministral 3 3B/8B; Gemma 4 26B-A4B was dropped after the pilot for lack of memory; Q4_K_M, LM Studio, CPU only, each vendor's recommended sampling settings with fixed seeds). There are three conditions: Romanian with diacritics, the same text with all diacritics removed by code, and a parallel English version. The primary comparison is the accuracy difference between the first two conditions, averaged over models, with a symmetric ±5 percentage-point equivalence margin and a template-level bootstrap stratified by task type. The English condition serves as a reference. Token counts and CPU time, the response language and the comma-below vs cedilla letters (ș/ş) are recorded as descriptive measures. Independent research, assisted by AI: the question, design, decisions, execution and interpretation belong to the author.
