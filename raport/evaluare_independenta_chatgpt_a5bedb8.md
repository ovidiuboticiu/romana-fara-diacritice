# Evaluare independentă a experimentului și raportului „Româna fără diacritice”

**Data:** 6 decembrie 2026  
**Versiune auditată:** `ovidiuboticiu/romana-fara-diacritice`, commit `a5bedb8570c520c54e17253e95a163d2b37ba8b2`.  
**Protocol:** tag `v1.0-inghetat`, commit `b4142838f884f5d9a6f9a97d9c0748ef02cb37ef`.  
**Standard de raportare:** `ovidiuboticiu/triere-cercetare/standarde/raport_model.md`, blob `b5d06c5d452333dd634ad1e38d33ec7c12c10423`.

## 1. Verdict executiv

**Experiment: PASS pentru rezultatele confirmatorii. Raport: acceptabil după corecturi importante, fără necesitatea refacerii rulării principale.**

Am reextras literele din toate cele 3.888 de răspunsuri valide, am comparat cu cheile din materialul înghețat, am reconstruit diferențele și am refăcut bootstrapul stratificat cu 10.000 de replici. Nu am găsit nicio discrepanță de scorare. Am reprodus toate estimările și cele 14 intervale de încredere oficiale (două comune și 12 pe model). Nicio constatare nu schimbă cele două verdicte preînregistrate.

Există însă două probleme de fond: atribuirea prea categorică a mecanismului greșelilor și prezentarea incompletă a respectării procedurilor din pilot. Mai există o eroare procentuală în recomandarea practică referitoare la timp. Nu aș publica raportul fără corectarea acestora.

### Domeniul verificării și convențiile

Am citit fișierele solicitate în versiunile indicate, cu excepția inspecției vizuale a PDF-ului, pe care nu am putut-o efectua. PDF-ul privat a putut fi preluat ca binar (antet PDF 1.5, 118.297 octeți), dar nu am avut o cale de transfer către un renderer de pagini. Prin urmare, paginarea, fontul, marginile și aspectul tabelelor rămân neverificate vizual. Am folosit sursa Markdown pentru toate constatările de conținut. Nu am relansat modelele, nu am modificat repo-ul și nu pretind verificare fizică a laptopului ori evaluare inter pares umană. Nu am recalculat digesturile SHA-256 ale tuturor octeților; am verificat identitatea bloburilor Git și concordanța digesturilor consemnate în jurnale. Nu am refăcut simularea de dimensionare sau auditul bibliografic.

Abrevieri pentru dovezi: **R** = `raport/raport_romana_fara_diacritice.md`; **P** = `PROTOCOL.md` la tag; **J** = `data/rulari_principal.jsonl`; **S** = `data/sesiuni.jsonl`; **O** = `rezultate/principal/rezultate.json`; **Z** = `rezultate/principal/rezumat.md`; **F** = `rezultate/principal/cifre_raport.json`; **G** = `rezultate/principal/citire_greseli.csv`; **V** = `rezultate/principal/esantion_validare_completat.csv`; **M** = `standarde/raport_model.md`. Rândurile CSV sunt rândurile fizice (câmpurile citate pot ocupa mai multe rânduri).

Surse principale: [raportul la commit](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/a5bedb8/raport/raport_romana_fara_diacritice.md), [protocolul înghețat](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/v1.0-inghetat/PROTOCOL.md), [jurnalul principal](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/a5bedb8/data/rulari_principal.jsonl), [rezultatele](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/a5bedb8/rezultate/principal/rezultate.json), [standardul](https://github.com/ovidiuboticiu/triere-cercetare/blob/main/standarde/raport_model.md).

## 2. Reconstrucția independentă a rezultatelor

### 2.1. Integritatea și scorarea

| Verificare | Rezultat recalculat |
|---|---:|
| Poziții în planul principal | 3.888 |
| Înregistrări efective | 3.889 |
| Poziții valide unice | 3.888 |
| Încercări invalide / reluări valide | 1 / 1 |
| Nepotriviri cu planul: ID, model, bloc, sarcină, condiție, seed | 0 |
| Nepotriviri de ordine pentru primele încercări | 0 |
| Perechi A–B în care B nu este A fără diacritice | 0 din 1.296 |
| Nepotriviri de seed între A, B și C în fiecare pereche | 0 |
| Nepotriviri la rescorarea independentă: literă, corectitudine, categorie | 0 din 3.888 |
| Fișiere înghețate schimbate între tag și commit | 0 din 30 |

Sursa: J, r. 1–3889, `data/plan_principal.json`, `data/sarcini.json`, `scripts/oracol.py`, `scripts/SHA256SUMS` la tag și arborii Git. Rescorarea a fost o implementare separată a regulii ultimului marcaj, nu simpla însumare a coloanei `corect`. Toate răspunsurile valide au runtime 2.84.0, modelul cerut, Q4_K_M, limita 600 și parametrii de eșantionare prevăzuți pentru familie. Eșantionul bootstrap a folosit aceleași șabloane pentru toate modelele în fiecare replică. Într-un calcul separat, am verificat și distribuția bootstrap exactă prin convoluție a diferențelor pe șablon; diferențele mici față de cele 10.000 de replici finite nu schimbă verdictele.

### 2.2. Acuratețea și diagnosticul de format

| Condiție | Corecte | Greșite, cu literă | Fără format | Trunchiate, fără literă | Total | Acuratețe |
|---|---:|---:|---:|---:|---:|---:|
| A | 1.193 | 96 | 5 | 2 | 1.296 | 92,0525% |
| B | 1.183 | 108 | 5 | 0 | 1.296 | 91,2809% |
| C | 1.227 | 65 | 2 | 2 | 1.296 | 94,6759% |

Rezultatele R, r. 217–229, coincid cu jurnalul (rotunjirea minimului de recunoaștere: 214/216 = 99,074%, adică aproximativ 99,1%). Cele șapte opriri la limită sunt 3/1/3, dintre care patru fără literă. Niciun semnal de podea; un singur model, G4-12B, îndeplinește pragul de plafon pentru fiecare comparație, sub necesarul de cinci modele.

### 2.3. Comparațiile și bootstrapul refăcut

| Model | Corecte A/B/C (din 216 fiecare) | A−B (pp), IC95% | Discordante A−B (+/−) | A−C (pp), IC95% | Discordante A−C (+/−) |
|---|---|---|---|---|---|
| M3-3B | 183/170/193 | +6,0 [−1,4; +13,9] | 27/14 | −4,6 [−11,1; +1,9] | 17/27 |
| Q3.5-4B | 191/194/208 | −1,4 [−7,9; +5,1] | 12/15 | −7,9 [−14,4; −1,9] | 6/23 |
| G4-E4B | 205/206/205 | −0,5 [−3,2; +2,8] | 6/7 | 0,0 [−4,2; +4,2] | 8/8 |
| M3-8B | 203/203/201 | 0,0 [−3,7; +3,7] | 7/7 | +0,9 [−3,2; +5,6] | 9/7 |
| Q3.5-9B | 202/198/210 | +1,9 [−0,9; +4,6] | 10/6 | −3,7 [−6,9; −0,9] | 3/11 |
| G4-12B | 209/212/210 | −1,4 [−5,6; +1,4] | 3/6 | −0,5 [−5,1; +3,2] | 6/7 |
| **Media comună** | **1193/1183/1227** | **+0,8 [−1,3; +3,2]** | **65/55** | **−2,6 [−5,2; −0,2]** | **49/83** |

- A−B exact: 100 × (1193−1183)/1296 = +0,7716049383 pp; IC95% [−1,3117283951; +3,2407407407]. Verdict: **practic echivalente**, conform regulii stricte ±5 pp.
- A−C exact: 100 × (1193−1227)/1296 = −2,6234567901 pp; IC95% [−5,2469135802; −0,1543209877]. Verdict: **neconcludent** față de marja practică, deși intervalul marginal exclude zero în favoarea versiunilor englezești.

Dovadă: R, r. 15–19, 33–37, 231–263, 297–307, 369; O, r. 1–240; Z, r. 3–41; P, r. 366–391. Am folosit seed 20261203, 12 șabloane per tip, 6 instanțe per șablon, percentilele și ordinea de extragere din codul înghețat. Toate intervalele și etichetele descriptive coincid. Comparațiile pe model nu sunt confirmatorii; nu trebuie tratate ca 12 descoperiri statistice independente.

A−B are 120/1296 = 9,259% perechi discordante. A−C are 132/1296 = 10,185%. Pe tip (calcul/extragere/înțelegere), am reprodus A−B: +1,3889/−0,2315/+1,1574 pp și A−C: −0,6944/−1,8519/−5,3241 pp. Am verificat toate cele 36 de rânduri ale `rezultate/principal/anexa_b_sabloane.md` și Anexa B din R, r. 435–474: nicio nepotrivire la rotunjire.

### 2.4. Citirea greșelilor și validarea

| Categorie | A corect / B greșit | B corect / A greșit |
|---|---:|---:|
| 1a – confuzie atribuită unui cuvânt fără diacritice | 8 | 0 |
| 1b – altă citire greșită | 8 | 5 |
| 2 – calcul/raționament | 43 | 42 |
| 3 – pe lângă întrebare | 1 | 4 |
| 4 – format | 4 | 4 |
| 5 – neclar | 1 | 0 |
| Total | 65 | 55 |

G conține exact cele 120 de perechi discordante unice; am confruntat textele, răspunsurile și direcția cu J: nicio nepotrivire. Autorul a păstrat toate cele 120 de categorii propuse de Claude. Cele opt cazuri 1a sunt șase M3-3B și două Q3.5-4B. Șapte vizează I04, unul I12. Cifra este corectă; interpretarea este discutată în constatările I1–I2.

I04: 35/36 în A, 24/36 în B, 36/36 în C. Diferența A−B este +30,5556 pp; M3-3B are 6/6 vs 1/6, Q3.5-4B are 5/6 vs 1/6. Celelalte patru modele: 6/6 în A și 5–6/6 în B. Fără I04, media ar deveni −1/1260 × 100 = −0,0794 pp; la M3-3B, 8/210 × 100 = +3,8095 pp. Aceste calcule exploratorii sunt corecte; nu înlocuiesc verdictul.

V conține 90 de răspunsuri, 5 în fiecare dintre cele 18 celule; ID-urile sunt aceleași și în aceeași ordine ca în eșantionul oficial necompletat. Răspunsurile și literele corespund jurnalului. Acordul notat cu oracolul și limba: 90/90 fiecare; concordanța explicație–literă: 87/90; răspuns corect judecat după explicație: 82/90. Oracolul are 81 corecte și 9 greșite în eșantion; toate cele 8 explicații incorecte sunt în cele 9 greșite. Un caz (V, r. 98–100) are explicația corectă, dar litera greșită. Toate cele 90 de răspunsuri din eșantion au literă recunoscută. R, r. 201–203, 267–281, 352–358, reproduce corect cifrele.

### 2.5. Tokeni, limbă și durate

| Indicator | A | B | C |
|---|---:|---:|---:|
| Tokeni prompt, medie | 350,056 | 342,657 | 310,139 |
| Tokeni răspuns, medie | 65,266 | 65,769 | 50,159 |
| Durată apel valid, secunde | 12,561 | 12,343 | 9,739 |
| Timp până la primul token, secunde | 4,224 | 4,097 | 3,302 |
| Clasificate română | 1.284 | 1.284 | 0 |
| Clasificate engleză | 0 | 1 | 1.288 |
| Amestec / nedeterminat | 0/12 | 1/10 | 0/8 |
| Explicații cu diacritice | 1.288 | 1.268 | 0 |
| Explicații cu sedilă | 1 | 5 | 0 |

Sursa: J, r. 1–3889; F, r. 143–164; O, r. 242–669; R, r. 283–291. Procentele pentru diacritice sunt 99,3827% și 97,8395%. Promptul B este cu 2,11% mai scurt în medie decât A; la Qwen și Gemma aproximativ 4%, în timp ce la Ministral aproximativ 1%. Raportul A/C pentru prompt la Qwen și Gemma este aproximativ 1,27–1,31, iar la Ministral 1,064. Cifrele de limbă și sedilă sunt corecte ca rezultate ale clasificatorului.

Româna A a costat cu 28,97% mai mult decât engleza C, echivalent cu engleza C având **22,46% mai puțin timp** decât A. Cele două formulări nu sunt interschimbabile. R conține și o rotunjire incorectă a tokenilor de răspuns B (vezi I3 și m1).

## 3. Respectarea protocolului înghețat

### Verificări trecute

P, r. 63–94, 246–304, 366–411, 497–538: trei condiții, șase modele, volum, plan, seed, parametri, excluderi, scorare, regula de decizie și stratificarea sunt respectate de date. Toate cele 30 de fișiere listate în manifest au același SHA de blob Git la tag și la commitul auditat; manifestul și protocolul au și ele aceeași identitate de blob. S, r. 19–36, consemnează șase porniri și șase închideri principale cu același digest de manifest; toate închiderile au `integritate_ok=true` și `fisiere_inghetate_ok=true`. Digestul jurnalului din ultima închidere coincide cu cel din O, r. 3.

Singurul timeout apare la J, r. 3495 (`principal-G4-12B-E06-4-A`); reluarea validă cu același ID este ultima înregistrare, r. 3889. Respectă regula P, r. 298–308. Nu s-au pierdut perechi, nu s-a prelungit volumul în funcție de rezultate. Pilotul și repetabilitatea sunt separate de principal. S, r. 1–18, consemnează închideri valide: pilotul ≈47 min, repetabilitatea 27 min.

`rezultate/pilot/raport_pilot.md`, r. 3–30 și secțiunile despre plafon, memorie și lungime, confirmă 252 rulări valide, 0 erori, plafon A–C la cinci modele, maximum 300 tokeni, recomandare 600 și memorie 99% la G4-26B-A4B (11,4 tokeni/s). Excluderea este legitimă după P, r. 469–477. `rezultate/repetabilitate/raport_repetabilitate.md`, r. 5–17, confirmă 84 poziții complete, 39 diferențe de text, 1 diferență de literă, sub pragul 2; 24/24 texte identice la Qwen. Concluzia „o rulare” respectă P, r. 446–452. Nu s-a schimbat promptul după pilot, deci absența mini-pilotului este justificată.

R, r. 205–209, declară completările tehnice după corectura unică, corectarea runtime-ului și Q24/Q25, precum și utilizarea unei clone existente. Opțiunea `--un-model` figurează deja în protocolul înghețat (P, r. 294); este o modificare de proces pre-înghețare, nu o încălcare ulterioară a planului confirmator. Evenimentul runtime și rularea pe baterie sunt declarate în R, r. 193; nu am găsit vreo rulare validă cu runtime diferit. Bateria nu era interzisă explicit de protocol, dar afectează interpretarea timpilor. Nu pot confirma din datele cerute faptul că niciun rezultat nu fusese citit la fixarea planului exploratoriu, nici momentul fizic al comutării pe baterie.

Duratele brute din J: suma apelurilor valide 12,4717 ore (~12,5); S: suma intervalelor pornire–închidere 13,2539 ore. F, r. 166–167, indică 12,48 și 13,22 ore pe baza agregărilor per model și intervalelor primei/ultimei cereri. Raportul de ~13,2 ore este compatibil cu această a doua definiție; etichetarea trebuie clarificată, nu schimbă vreun rezultat. G4-12B: 4,42 h între prima/ultima cerere, estimarea din pilot 18,9 × 648/3600 ≈3,40 h.

## 4. Constatări și corecturi

Gravitatea este raportată la consecința reală. Nu am identificat o constatare blocantă pentru verdictele confirmatorii. Următoarele șapte constatări importante trebuie rezolvate înainte de versiunea de publicare; constatările minore țin de exactitate și conformitate.

### I1 — Importantă: categoria 1a este asimetrică prin definiție; mecanismul nu este demonstrat cauzal

**Dovadă:** `raport/plan_citire_greseli.md`, r. 16–20, definește 1a ca aplicabilă exclusiv în B; r. 34–37 interpretează simetric apariția greșelilor. R, r. 17–19, 35–37, 267–281, 299, 305, 328, 345, 369, afirmă că opt greșeli au fost „produse” de cuvânt, că acesta și-a pierdut sensul și că interpretarea ar fi slăbită dacă 1a ar fi apărut în A. G, r. 741–815, 970–984, 1531–1557, confirmă confuziile relatate. Exemplele sunt credibile, în special I04-3 („Matusa ... este mama sa”), însă în A nu se putea atribui niciodată eticheta 1a. Zero în A este structural, nu o observație independentă de criteriul de codare. În plus, „matusa” nu este ortografic identic cu „mama”, iar „marti” cu „martie”. Textele arată confuzii, nu identifică singure mecanismul intern.

**Corectură:** păstrează cifrele și etichetele originale, precizând restricția. În Rezumat/Abstract/Concluzie: „Citirea exploratorie a identificat opt răspunsuri discordante din B cu confuzii de cuvinte compatibile cu un efect al eliminării diacriticelor; categoria a fost definită numai pentru B.” Pentru I04: „diferență descriptivă mare, concentrată în acest șablon”. Reformulează contraproba din 7.5 ca prezența acelorași confuzii semantice (mătușă–mamă, marți–martie) și în A sau lipsa diferenței pe material nou, cu o rubrică identică în ambele condiții. Nu recodifica post hoc drept analiză confirmatorie și nu pretinde că absența 1a în A dovedește mecanismul.

### I2 — Importantă: atribuirea restului discordanței variației de eșantionare nu rezultă din date

**Dovadă:** R, r. 299 și 313: restul diferențelor sunt descrise drept greșeli echilibrate de calcul/raționament, „adică variație obișnuită de eșantionare”. G și R, r. 269–277, arată numai 85/120 de cazuri de calcul/raționament, nu toate celelalte 112 cazuri după eliminarea celor opt 1a. Rămân 13 de tip 1b, cinci pe lângă întrebare, opt de format și unul neclar. Echilibrul 43/42 nu identifică sursa variației. Testul de repetabilitate nu separă mecanismele pe setul principal; bootstrapul pe șabloane nu estimează separat variația între seed-uri pentru aceeași cerere.

**Corectură:** „Cele mai multe perechi discordante (85/120) au implicat calcul sau raționament, cu frecvențe asemănătoare în ambele direcții (43/42). Acest echilibru este compatibil cu variația de eșantionare, dar nu o identifică drept cauză. O singură rulare pe celulă nu permite separarea variabilității între seed-uri de efectul condiției.” În R, r. 233, înlocuiește concluzia despre absența efectelor comune pe șablon cu faptul verificabil că lățimea observată (4,55 pp) este comparabilă cu simularea, fără diagnostic cauzal.

### I3 — Importantă: procentul de timp economisit este greșit și recomandarea trebuie limitată

**Dovadă:** R, r. 283, indică corect ≈29% mai mult timp pentru A față de C; R, r. 322, spune incorect ≈29% mai puțin timp pentru C. J, F, r. 143–164: 12,5608 vs 9,7393 s. Diferența relativă la A este 22,46%, nu 29%. R, r. 193, confirmă și variația mediului (baterie).

**Corectură:** „Versiunile englezești au avut, pe acest laptop și în aceste sesiuni, o durată medie cu aproximativ 22,5% mai mică decât versiunile românești cu diacritice (9,74 s față de 12,56 s). Diferența poate fi legată de numărul de tokeni, însă contribuția mecanismelor nu a fost izolată.” R, r. 320–322: recomandarea despre refacerea automată a diacriticelor trebuie prezentată ca ipoteză practică, nu ca eficiență măsurată; experimentul nu a testat un restaurator de diacritice, costurile sau erorile sale. Pentru Qwen3.5 4B, avantajul C rămâne descriptiv, fără corecție pentru comparații multiple; eticheta „detectabilă, ≥5 pp” trebuie să spună „estimată la ≥5 pp”, nu că efectul real depășește 5 pp.

### I4 — Importantă: verificarea umană integrală a pilotului nu este documentată

**Dovadă:** P, r. 434, cere verificarea manuală a fiecărui verdict în `rezultate/pilot/verificare_manuala_pilot.csv`. Fișierul la commit, r. 2–253, are 252/252 câmpuri de verdict necompletate; în directorul pilot nu există o variantă completată. R, r. 165–171, 205–209, nu declară lipsa. `rezultate/pilot/raport_pilot.md` trimite la această fișă. Fișa de repetabilitate prezintă și ea câmpuri necompletate, dar cerința de verificare integrală citată este explicită pentru pilot.

**Corectură:** dacă există dovada contemporană, publică fișa completată și precizează când și de cine a fost verificată. Dacă verificarea nu a fost efectuată sau nu există dovada, declară exact acest fapt în 5.2 și tabelul de abateri din 5.7. O verificare făcută acum trebuie marcată retrospectivă, nu înainte de înghețare. Aceasta este o problemă de trasabilitate, nu o dovadă că oracolul a greșit; rescorarea principală independentă a găsit 0 diferențe, astfel că nu justifică invalidarea automată sau reluarea experimentului.

### I5 — Importantă: simularea nu a fost recalculată pentru numărul final de modele

**Dovadă:** P, r. 360, cere recalcularea volumului și simulării dacă se schimbă numărul de modele sau de rulări; r. 620 consemnează doar aproximarea √(7/6) ≈ 8%. `rezultate/estimare_volum.txt`, r. 1, și R, r. 150, indică simularea pentru șapte modele; nu am găsit o ieșire distinctă pentru șase modele în arborele repo-ului. Corecția aproximativă de 8% presupune o scalare care nu este garantată în prezența efectelor comune pe șablon. Excluderea modelului de 26B rămâne justificată, iar volumul principal a fost fixat înainte de execuție.

**Corectură:** declară în 5.7 că simularea completă pentru șase modele nu a fost documentată înainte de înghețare și că s-a folosit aproximarea de precizie. Nu reconstitui fictiv o preînregistrare. Opțional, o simulare retrospectivă poate fi etichetată ca atare, fără schimbarea pragului sau volumului. Precizia observată și verdictele nu depind de justificarea retrospectivă a volumului.

### I6 — Importantă: validarea umană are acoperire mai îngustă decât sugerează unele formulări

**Dovadă:** R, r. 201, 203, 352, 358, consemnează 90/90 acord, 10 rânduri asistate de Claude și 120/120 categorii confirmate fără modificări. V are 90/90 litere recunoscute, deci nu cuprinde niciunul dintre cele 16 cazuri fără literă (12 fără format, 4 trunchiate). Coloana observație este goală la toate cele 90 de rânduri; nu se pot identifica cele 10 rânduri asistate. Nu există o a doua codare oarbă a greșelilor, iar confirmarea autorului nu constituie o măsură a acordului independent inter-evaluator.

**Corectură:** „În eșantionul de 90 de răspunsuri, toate cu literă recunoscută, autorul a confirmat extragerea corectă la 90/90, cu asistență pentru zece cazuri. Eșantionul nu a inclus răspunsuri fără literă; nu este o validare completă a detectorului de absență a formatului.” Identifică cele 10 rânduri dacă se mai pot identifica; altfel, declară lipsa. Eventuala citire ulterioară a celor 16 cazuri fără literă este un control retrospectiv. Nu pretinde independență umană integrală.

### I7 — Importantă: separarea verdictului confirmatoriu de direcția efectului A−C trebuie să rămână coerentă

**Dovadă:** R, r. 250 și 301, descrie corect diferența detectabilă în favoarea versiunilor englezești, dar R, r. 307, afirmă „Nici avantajul englezei, nici echivalența nu au fost stabilite”. IC95% marginal [−5,2469; −0,1543] exclude zero; lipsa verdictului de superioritate practică nu înseamnă lipsa oricărei dovezi de avantaj. R, r. 326–328, acoperă corect cele două direcții pentru A−B, dar pentru A−C omite dovada care ar favoriza româna. M, r. 9 și 72, cere contraproba la fiecare verdict.

**Corectură:** „Avantajul mediu al versiunilor englezești este detectabil la nivelul intervalului marginal de 95%, dar nu poate fi încadrat prin regula preînregistrată drept practic echivalent sau diferență estimată de cel puțin 5 pp.” Adaugă explicit și alternativa A−C în favoarea A: estimare ≥+5 pp și limită inferioară strict pozitivă; echivalența cere ambele limite strict în interiorul marjei. În tabelele per model, păstrează termenul „aplicare descriptivă a regulii”, nu verdict confirmatoriu.

### Constatări minore

| ID | Dovadă | Corectură concretă |
|---|---|---|
| m1 | R, r. 283; F, r. 148, 155: B are 65,769 tokeni/răspuns | „65 în A, 66 în B și 50 în C”, sau „aproximativ 65–66 în A/B”. |
| m2 | R, r. 15, 33 vs r. 183–188; J, r. 3495 și 3889 | „3.888 poziții planificate, toate valide în final, după o reluare” în ambele rezumate; nu se înțelege că toate cele 3.889 încercări au fost valide. |
| m3 | R, r. 29 vs r. 61–69 | Abstractul afirmă că întrebarea nu fusese măsurată. Înlocuiește cu „Our targeted search found no prior study addressing this question in small local generative models”. Căutarea nu a fost sistematică. |
| m4 | R, r. 55 și 99; P, r. 138 | „Fără pierdere practică medie la aceste cereri și aceste modele”; autorul a verificat că nu s-au schimbat variantele corecte și nu au devenit plauzibile răspunsuri multiple în eșantion, nu că nu exista nicio ambiguitate lingvistică. |
| m5 | R, r. 87, 139–146; P, r. 86, 398 | Menționează că IC95% sunt marginale, nu simultane; adaugă 216/216 perechi, 0 pierdute per model, 0 replici neestimabile și sensibilitatea la date lipsă neschimbată (sau trimite explicit la Z/O). |
| m6 | R, r. 181–191, 494; S, r. 19–36; F, r. 166–167 | Separă 84 poziții de 168 apeluri în tabelul repetabilității; denumește precis 13,22 h între primele/ultimele apeluri per model vs 13,25 h suma sesiunilor; suma brută apeluri valide este 12,47 h (~12,5). |
| m7 | R, r. 267, 281, 328; `raport/plan_citire_greseli.md`, r. 3; M, r. 7 | Etichetează citirea „exploratorie, decisă după înghețare și după pornirea rulării, înainte de citirea rezultatelor conform declarației autorului”; I04 și eliminarea sa „exploratorii, identificate după vederea datelor”. Data commitului nu dovedește singură necitirea rezultatelor. |
| m8 | R, r. 285 și 291; J, O | „Clasificatorul a indicat predominant limba cererii”, nu o afirmație absolută; pentru cele șapte opriri la limită, spune că au fost puține și incluse în analiză, nu că nu pot schimba estimările. |
| m9 | P, r. 198; R, r. 115, 283; `scripts/analiza.py`, r. 138 | Completează Q20 cu timpul până la primul token: A 4,224 s, B 4,097 s, C 3,302 s (toate n=1296). Este măsură descriptivă preînregistrată, disponibilă în jurnal, dar omisă din raport. |
| m10 | R, r. 205–209; P, r. 536; M, r. 52 | Transformă lista abaterilor în tabel: abatere, motiv, moment, efect. Înlocuiește „efect: niciunul” cu efectul verificat („nu modifică scorarea/planul”, „nu a fost identificat efect asupra verdictului”) unde nu există demonstrație pentru orice efect posibil. |
| m11 | R, r. 433–474; M, r. 93 | Anexa B prezintă șabloane agregate, nu fiecare sarcină. Păstreaz-o (este utilă) și adaugă o trimitere la un tabel CSV pe sarcină, model, condiție, sau redenumește explicit anexa și precizează abaterea de la standard. |
| m12 | R, r. 197, 363, 496; M, r. 50, 82 | Adaugă rezultatul acestei reconstrucții independente în 5.5 și precizează că este audit AI, nu peer review. Verifică digestul fișierului CRLF în forma originală sau explică reproductibilitatea normalizării; nu declara reproducerea bit-cu-bit dacă nu a fost verificată. |

## 5. Conformitatea cu standardul de raportare

Structura este conformă în ansamblu: Rezumat și Abstract structurate, introducere, întrebare, literatură (căutare țintită), metodă, integritate, rezultate, discuție, limite, transparență, concluzie, bibliografie și patru anexe. Capitolul opțional despre comparația cu experimentele anterioare a fost omis justificat, cu renumerotare corectă. Secțiunea 4.3 declară corect inexistența unui agent și a uneltelor. R, r. 365, explică rolurile Claude, Codex și ChatGPT, responsabilitatea autorului și lipsa peer review-ului uman; această parte este conformă cu M, r. 80–82. R, r. 352–359, conține limitele esențiale și nu pretinde generalizarea universală. Aș adăuga explicit că nu s-a estimat incertitudinea între modele alese aleatoriu sau între seed-uri și că citirea greșelilor nu a fost oarbă.

Conformitate parțială pentru etichetarea exploratorie (m7), tabelul de abateri (I4, I5, m10), contraproba simetrică (I1, I7), completitudinea măsurilor (m9), Anexa B (m11) și replicarea independentă (m12). Nu consider că o analiză stabilită după înghețare dar înainte de citirea datelor trebuie fals etichetată ca decisă după vederea datelor; diferența de moment trebuie declarată explicit, în spiritul standardului. Recomand amendarea regulii generale din standard pentru a distinge cele două situații, fără a reclasifica analiza drept confirmatorie.

**Forma PDF:** sursa are separatoare de pagină pentru Rezumat/Abstract, directive `Needspace`, tabele, anexe; acestea arată intenția de paginare. Nu am inspectat randarea PDF și nu certific respectarea cerințelor de o pagină per rezumat, Tinos 12, margini 2,5 cm, spațiere 1,5, copertă și cuprins. Nu este o constatare de defect vizual, ci o verificare rămasă deschisă.

## 6. Verdict simetric final

**Ce susțin datele:** la setul fix de șase modele Q4_K_M, CPU, configurația testată și cele 216 sarcini din 36 de șabloane, rata literelor corecte extrase automat este practic echivalentă în medie cu și fără diacritice, după pragul preînregistrat de ±5 pp. Versiunile englezești au un avantaj mediu estimat la 2,62 pp, cu IC95% marginal care exclude zero, însă verdictul privind pragul practic rămâne neconcludent. I04 reprezintă un semnal exploratoriu credibil de sensibilitate localizată; nu este o nouă descoperire confirmatorie.

**Ce nu susțin datele:** echivalența la fiecare model, inexistența oricărui efect al diacriticelor, un avantaj englezesc real de cel puțin 5 pp, superioritatea englezei ca limbă în general, identificarea cauzală a mecanismului semantic, atribuirea tuturor discordanțelor rămase eșantionării sau necesitatea/inutilitatea universală a restaurării automate. Experimentul nu izolează separat înțelegerea, tokenizarea, traducerea și urmărirea formatului.

**Ce dovadă mi-ar schimba verdictul:**

| Verdict actual | Dovezi care ar conduce la alt verdict |
|---|---|
| A−B practic echivalente | Estimare ≥+5 pp cu IC strict peste 0: diferență detectabilă estimată la ≥5 pp în favoarea A; estimare ≤−5 pp cu IC strict sub 0: în favoarea B. Un IC care atinge/depășește marja fără a satisface o regulă de superioritate: neconcludent. |
| A−C neconcludent | IC strict în interiorul [−5;+5]: practic echivalente. Estimare ≤−5 pp cu IC strict sub 0: în favoarea C. Estimare ≥+5 pp cu IC strict peste 0: în favoarea A. |
| Mecanism exploratoriu | Material nou, rubrică semantică identică în A/B, evaluare fără acces la condiție pe cât este posibil și seed-uri repetate: un exces reproductibil de aceleași confuzii în B ar întări ipoteza; frecvențe similare sau efect invers ar slăbi-o. |
| Integritate confirmatorie | O discrepanță reală de scorare, de plan, de date sau de manifest care ar modifica verdictul ar determina reevaluarea lui, indiferent de direcția schimbării. Nu am găsit o asemenea discrepanță. |

**Decizie:** 0 constatări blocante pentru rezultatele confirmatorii, 7 importante și 12 minore, plus inspecția vizuală PDF neefectuată. Corectează raportul, documentează abaterile și păstrează neschimbate protocolul înghețat, datele și verdictul oficial. Nu recomand o nouă rundă de rulări pentru acest experiment doar pentru a elimina un rezultat neconcludent sau pentru a obține un rezultat mai favorabil.
