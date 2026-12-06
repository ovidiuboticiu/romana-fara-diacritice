---
title: "Contează diacriticele când îi scrii unui model AI local în română?"
subtitle: "Un experiment preînregistrat cu șase modele mici (Ministral 3, Qwen3.5, Gemma 4), pe un laptop fără placă video"
author: "Ovidiu Boticiu"
date: "6 decembrie 2026"
lang: ro-RO
---

\Needspace{6\baselineskip}

## Rezumat

**Obiectiv.** Mulți români scriu fără diacritice, inclusiv atunci când dau instrucțiuni unui asistent AI. Studiul măsoară dacă un model local mic rezolvă mai prost o cerere scrisă fără diacritice și, ca reper, dacă versiunea în engleză a acelorași cereri iese mai bine.

**Metodă.** Șase modele locale (Ministral 3 3B și 8B, Qwen3.5 4B și 9B, Gemma 4 E4B și 12B; Q4_K_M, LM Studio, pe procesor) au primit 216 sarcini scurte cu patru variante (calcul, extragere, înțelegere), din 36 de șabloane, în trei condiții: A, română cu diacritice; B, același text, din care codul a eliminat diacriticele; C, versiunea în engleză a acelorași cereri. Măsura a fost rata literelor corecte, extrase automat. Comparația principală, A − B, și cea secundară, A − C, au avut câte un verdict comun pe media celor șase modele, cu bootstrap pe șabloane stratificat pe tip și prag de relevanță de ±5 puncte procentuale (pp). Protocolul a fost auditat, pilotat și înghețat înainte de rularea principală (3.888 de rulări, toate valide).

**Rezultate.** A − B: **+0,8 pp** (IC 95% [−1,3; +3,2]), verdict preînregistrat **practic echivalente**. Pe modele, estimările au fost între −1,4 și +6,0 pp; cea mai mare, la Ministral 3B, a avut un interval larg ([−1,4; +13,9]). A − C: **−2,6 pp** ([−5,2; −0,2]) în favoarea versiunii englezești, verdict **neconcludent**; la Qwen3.5 4B, −7,9 pp ([−14,4; −1,9]). Citirea celor 120 de perechi discordante A–B (exploratorie) a găsit 8 confuzii produse de un cuvânt fără diacritice, toate în B și la Ministral 3B și Qwen3.5 4B: șapte de la „matusa” (citit ca „mama”) și una de la „marti” (citit ca „martie”). Greșelile de calcul au fost echilibrate între direcții (43 și 42). Validarea umană a oracolului pe 90 de răspunsuri: litera extrasă corect la 90 din 90.

**Concluzie.** Pe aceste modele și aceste sarcini, scrisul fără diacritice nu a schimbat practic acuratețea medie. Efectul nu a fost însă uniform: la Ministral 3B și Qwen3.5 4B, câteva cuvinte și-au pierdut sensul fără diacritice. Versiunea în engleză a ieșit ușor mai bine, fără ca diferența să poată fi încadrată sub sau peste pragul practic.

**Cuvinte-cheie:** diacritice; limba română; modele de limbaj locale; robustețe la ortografie; comparație multilingvă; preînregistrare; bootstrap pe grupuri.

\clearpage

\Needspace{6\baselineskip}

## Abstract

**Background.** Many Romanian speakers type without diacritics, including when they prompt AI assistants. Whether small local models handle such text worse had not been measured.

**Question.** Does removing diacritics from Romanian prompts change the rate of correct, automatically extracted answers of small local models on short multiple-choice tasks, and does the English version of the same requests do better?

**Design.** Six local models (Ministral 3 3B and 8B, Qwen3.5 4B and 9B, Gemma 4 E4B and 12B; Q4_K_M, LM Studio, CPU only) answered 216 four-option everyday tasks (calculation, extraction, comprehension) from 36 templates in three conditions: Romanian with diacritics (A), the same text with diacritics stripped by code (B), and a parallel English version (C). Primary comparison A − B and secondary comparison A − C each had one pooled verdict over the six models, with a template bootstrap stratified by task type and a symmetric ±5 percentage-point (pp) threshold. The protocol was audited once by two separate AI tools (not human peer review), piloted (pilot data excluded) and frozen by a Git tag and SHA-256 hashes before the main run (3,888 runs, all valid).

**Results.** A − B was **+0.8 pp** (95% CI −1.3 to +3.2): **practically equivalent** under the preregistered rule. Per-model estimates ranged from −1.4 to +6.0 pp; the largest, for Ministral 3B, had a wide interval (−1.4 to +13.9). A − C was **−2.6 pp** (95% CI −5.2 to −0.2) in favour of English: **inconclusive**; for Qwen3.5 4B, −7.9 pp (−14.4 to −1.9). An exploratory reading of the 120 discordant A–B pairs found 8 errors caused by a word without diacritics, all in B and all in Ministral 3B and Qwen3.5 4B (seven from “matusa”, aunt, read as mother; one from “marti”, Tuesday, read as March); calculation errors were balanced across directions (43 vs 42). Human validation of the scorer on 90 answers: letter extracted correctly in 90 of 90.

**Conclusion.** For these models and tasks, typing without diacritics did not change average accuracy in practice, but the effect was not uniform: in Ministral 3B and Qwen3.5 4B a few words lost their meaning. The English versions scored slightly higher, without the difference being placeable below or above the practical threshold.

**Keywords:** diacritics; Romanian; local language models; orthographic robustness; multilingual comparison; preregistration; cluster bootstrap.

\clearpage

## 1. Introducere

Mulți români scriu fără diacritice: pe telefon, pe tastaturi fără aranjament românesc sau din obișnuință. Același obicei se mută în prompturile date asistenților AI. Pentru un cititor român, textul fără diacritice rămâne de regulă clar. Pentru un model de limbaj, el arată altfel: cuvintele se împart diferit în tokeni, iar unele forme devin identice cu alte cuvinte (*pește* și *peste*, *pană* și *până*). Întrebarea practică e simplă: pierde ceva cine îi scrie unui model local fără diacritice?

Întrebarea a pornit dintr-o observație a autorului, nu dintr-un rezultat anterior. Ea privește modelele mici rulate local (în LM Studio, Ollama și altele), pe laptopuri fără placă video, unde utilizatorii folosesc adesea modele de 3–12 miliarde de parametri, cuantizate. Studiul compară același text cu și fără diacritice și, ca reper, versiunea în engleză a acelorași cereri, pentru că o alternativă frecventă este să scrii direct în engleză.

## 2. Întrebarea

**Întrebarea preînregistrată (Q01):** la modelele locale mici (Q4_K_M, rulate pe procesor), se schimbă rata răspunsurilor cu literă corectă, extrasă automat, la sarcini scurte cu alegere multiplă, când eliminăm diacriticele din mesajul în română?

**Ipoteze.** Principală (confirmatorie): diferența A − B (cu diacritice − fără diacritice), mediată pe modelele din planul principal. Secundară (confirmatorie, ca reper, Q02): diferența A − C (versiunea română cu diacritice − versiunea engleză a acelorași cereri). Exploratorii: diferențele pe model și pe tip de sarcină. Descriptive: tokenii și timpul (Q20), limba răspunsului (Q24), literele ș/ț cu virgulă sau cu sedilă (Q25) și rata literelor recunoscute.

**Decizia practică.** Cine scrie unui model local în română află dacă își poate omite diacriticele fără pierdere, la astfel de cereri și pe astfel de modele. Dacă pierderea ar fi fost mare, refacerea automată a diacriticelor înainte de trimitere ar fi devenit o opțiune de luat în calcul. Reperul A − C arată dacă versiunea englezească a acelorași cereri iese mai bine.

**Ce nu testează.** Textul cu diacritice amestecate sau cu sedilă în prompt; cuantizarea; modelele prin API; promptul de sistem în engleză; textul lung, conversațiile și generarea liberă; sarcinile în care lipsa diacriticelor schimbă sensul pentru un om; un efect pur al limbii (A − C compară două cereri complete); populația tuturor modelelor locale.

## 3. Context și literatură

Înainte de design s-a făcut o căutare a lucrărilor apropiate (etapa numită de autor *NoveltyGate*, 29–30 noiembrie 2026), verificată cu un al doilea asistent AI. A fost o căutare țintită pe web (arXiv, ACL Anthology), nu o revizuire sistematică.

**Diacriticele în română.** Studiile găsite pentru română tratează mai ales *restaurarea* diacriticelor, nu efectul lipsei lor asupra rezolvării unei sarcini [1]. Lucrarea cea mai apropiată, semnalată de a doua căutare, compară date cu și fără diacritice pe modele de tip codificator ajustate (BERT românesc, mBERT, DistilmBERT, mT5), la sarcini clasice precum etichetarea morfologică, recunoașterea entităților și similaritatea semantică [2]. Ea nu testează asistenți generativi care primesc instrucțiuni.

**Diacriticele în alte limbi.** Rezultatele merg în direcții diferite: o lucrare argumentează că eliminarea diacriticelor degradează modelele [3]; la traducerea automată, păstrarea sau eliminarea lor schimbă puțin rezultatul [4]; pentru arabă, modelele mari sunt robuste la diacriticele care apar natural [5]. O suită de teste de robustețe a tokenizării include și variații de diacritice [6].

**Română sau engleză.** Comparațiile între promptul în engleză și cel în limba nativă sunt numeroase și se contrazic: unele găsesc diferențe mici, altele avantaj pentru engleză sau, la sarcinile legate de cultură, pentru limba nativă [7–9]. Pentru română există o scădere documentată la evaluarea automată cu un model-judecător [10].

**Golul.** Nu a fost găsit un studiu care să măsoare efectul textului românesc fără diacritice asupra acurateței modelelor generative locale mici, la sarcini obișnuite, cu o comparație controlată. Contribuția este îngustă și practică. Comparația A − C reproduce, pe modele locale mici, o întrebare deja studiată.

## 4. Metodă

Toate detaliile sunt în protocolul înghețat (`PROTOCOL.md`, tag Git `v1.0-inghetat`). Secțiunile de mai jos le rezumă.

### 4.1 Design

Fiecare sarcină a fost trimisă fiecărui model în trei condiții, ca un singur mesaj de utilizator:

| Condiție | Textul trimis |
|---|---|
| A | sarcina și instrucțiunea în română, cu diacritice (ș, ț cu virgulă) |
| B | exact textul lui A, din care codul a eliminat toate diacriticele (ă, â → a; î → i; ș → s; ț → t), inclusiv din instrucțiune și din marcajul răspunsului |
| C | aceeași sarcină și aceeași instrucțiune, scrise în paralel în engleză |

Între A și B diferă doar prezența diacriticelor; un test automat verifică, caracter cu caracter, că nu diferă nimic altceva. Efectul A − B este un efect total, care poate trece prin tokenizare, dezambiguizarea cuvintelor, urmărirea instrucțiunii sau calitatea explicației. Între A și C diferă limba, deci totul: sarcina, instrucțiunea, marcajul („RĂSPUNS:” / „ANSWER:”) și realizarea traducerii. Numerele, numele, operațiile, distractorii și ordinea variantelor sunt identice.

**Comparațiile.** Principală, confirmatorie: A − B. Secundară, confirmatorie: A − C. Fiecare are un singur verdict comun, pe media neponderată a diferențelor celor șase modele. Diferențele pe model sunt raportate lângă medie, descriptiv, fără corecție pentru comparații multiple. Unitatea de analiză este perechea (model, sarcină) în cele două condiții comparate. Seed-ul depinde doar de sarcină și este același în toate condițiile și la toate modelele.

### 4.2 Material

**Sarcinile.** Întrebări cu alegere multiplă (patru variante, A–D), din viața de zi cu zi, de trei tipuri, câte 12 șabloane pe tip:

- **calcul:** rest, chirie împărțită, ora sosirii, rețetă scalată, reducere, rate, benzină, economii, vârste, ore plătite, parcare, cutii;
- **extragere:** program, anunț, e-mail, orar, meniu, listă, regulament, mesaj de la curier, prognoză, date de expirare, programări;
- **înțelegere:** condițiile unei reduceri, retur, ordinea evenimentelor, rude, comparații, pașii unor instrucțiuni, acces într-o clădire, cauza reală, excepția, poziția, restricții alimentare, ziua comună.

Fiecare șablon generează, cu seed fix, o sarcină scrisă în paralel în română și în engleză; varianta corectă se calculează, nu se scrie de mână. Setul principal a avut 36 de șabloane × 6 instanțe = 216 sarcini. Pilotul a folosit 6 șabloane separate × 2 instanțe = 12 sarcini.

**Verificări.** Teste automate au asigurat, printre altele: varianta corectă distribuită egal pe A–D (54/54/54/54); cele patru variante distincte în fiecare limbă și după eliminarea diacriticelor; cel puțin 8 diacritice în fiecare sarcină din A (minimum real 17, mediana 24); doar ș/ț cu virgulă în prompt; numere identice în română și engleză; nicio literă de exemplu în instrucțiune. Auditorii au recalculat independent cheile a 84 de instanțe și au examinat alte 72. Înainte de înghețare, autorul a citit câte o instanță din fiecare șablon exact cum o vede modelul în B și nu a găsit texte devenite ambigue pentru un cititor om.

**Contaminarea.** Sarcinile au fost generate pentru acest experiment, cu nume, numere și combinații aleatoare, și nu au fost publicate înainte de rulare. Asta reduce riscul contaminării exacte, dar nu exclude suprapuneri cu texte similare din datele de antrenare. Datele pilotului, pe șabloane separate, nu intră în analiză.

### 4.3 Agentul și uneltele

Nu se aplică: modelul a primit un singur mesaj și a răspuns o singură dată, fără unelte, fără buclă de agent și fără regăsire.

### 4.4 Textele văzute de model

Un singur mesaj de utilizator, fără prompt de sistem explicit: textul sarcinii, întrebarea, cele patru variante și instrucțiunea de a explica pe scurt, în cel mult două propoziții, apoi de a scrie pe ultimul rând „RĂSPUNS:” urmat de literă. LM Studio aplică șablonul de chat al fiecărui model, citit din fișierul GGUF și publicat în `rezultate/sabloane_chat/`. La Ministral 3, șablonul adaugă singur un prompt de sistem implicit, în engleză, de aproximativ 500 de tokeni, când cererea nu are unul (secțiunea 9). Textele complete sunt în Anexa A.

### 4.5 Măsuri și oracol

**Măsura principală:** litera extrasă automat din răspuns este litera variantei corecte. Decide ultimul marcaj „RĂSPUNS:”, „RASPUNS:”, „RĂSPUNSUL:” sau „ANSWER:”, scris ca un cuvânt separat; după el trebuie să urmeze o singură literă A–D. Răspunsurile s-au împărțit în patru categorii exclusive: **trunchiat** (oprit la limita de tokeni, fără literă validă), **fără format** (fără literă validă după ultimul marcaj), **corect** și **greșit**. Nu s-a folosit niciun evaluator LLM. Scorul măsoară rezolvarea împreună cu producerea unei ieșiri lizibile pentru oracol: un model care calculează corect, dar nu scrie marcajul, primește 0.

**Măsurile descriptive.** Rata literelor recunoscute și acuratețea printre ele; tokenii promptului și ai răspunsului, durata și viteza (Q20); limba explicației, după cuvinte-marcaj specifice fiecărei limbi (Q24); literele ș/ț cu virgulă sau cu sedilă și prezența diacriticelor în explicație (Q25).

**Reperele strategiilor naive** (recalculate pe materialul înghețat, `rezultate/repere_naive.md`): alegerea la întâmplare sau „mereu aceeași literă” dau 25%; „prima variantă găsită în text” dă 28,2%, „ultima” 25,5%, „cea mai lungă” 20,8% (24,5% în C), „cea mai mare” și „cea mai mică valoare” 14,6% și 15,0%. Pe tip, cea mai bună strategie banală atinge 27,8% (calcul), 34,7% (extragere) și 30,6% (înțelegere). La 7 șabloane, o strategie de poziție atinge 45–57% pe instanțe noi (limită declarată).

\Needspace{14\baselineskip}

### 4.6 Modele și mediul de rulare

| Element | Valoare |
|---|---|
| Modele | `ministral-3-3b-instruct-2512`, `qwen3.5-4b`, `gemma-4-e4b-it`, `ministral-3-8b-instruct-2512`, `qwen3.5-9b`, `gemma-4-12b-it`; toate Q4_K_M, de la `lmstudio-community`; SHA-256 al fiecărui fișier GGUF în `rezultate/modele_gguf.json` |
| Aplicația | LM Studio 0.4.29; runtime CPU `llama.cpp-win-x86_64-avx2` 2.84.0, citit și verificat la fiecare apel |
| Încărcare | context 8192, fără placă video, 8 fire, loturi de 512, o singură predicție odată, Unified KV Cache activ, 32 de puncte de control ale contextului; un singur model încărcat odată |
| Raționament | oprit („Enable Thinking” dezactivat la Qwen3.5 și Gemma 4); fiecare răspuns verificat că nu conține raționament |
| Eșantionare | setările recomandate de producător: Qwen3.5 0,7 / 0,8 / 20 / 0 (temperatură / top_p / top_k / min_p); Gemma 4 1,0 / 0,95 / 64 / 0; Ministral 3 0,15 / 0,95 / 40 / 0,05; repeat_penalty 1,0 la toate |
| Limita de răspuns | 600 de tokeni (fixată după pilot: dublul celui mai lung răspuns) |
| Rulări | o rulare pe (model, sarcină, condiție), după testul de repetabilitate |
| Hardware | laptop cu procesor AMD Ryzen 7 5825U și 32 GB RAM, fără placă video dedicată, Windows 11 |
| Datele rulării | pilot 2 decembrie, repetabilitate 3 decembrie, rularea principală 3–6 decembrie 2026 |

Temperatura 0 nu a fost folosită, pentru că producătorul Qwen o desconsiliază explicit; setările producătorilor sunt și cele cu care oamenii rulează modelele în practică. Fiecare model a fost comparat doar cu el însuși, deci diferențele de setări dintre familii nu intră în comparațiile confirmatorii. Un al șaptelea model, Gemma 4 26B-A4B, a fost scos după pilot, după o regulă fixată dinainte (secțiunea 5.2).

### 4.7 Analiza și regulile de decizie

Pentru fiecare model și comparație, diferența de acuratețe în puncte procentuale s-a calculat pe sarcinile valide în ambele condiții. Estimarea comună a fost media neponderată pe cele șase modele. Intervalul de încredere 95% a fost dat de percentilele 2,5 și 97,5 din 10.000 de replici bootstrap pe șabloane, stratificat pe tip (în fiecare replică, câte 12 șabloane trase cu înlocuire din fiecare tip, fiecare cu toate sarcinile și toate modelele), seed 20261203. Regulile de verdict, simetrice, cu limite stricte și pragul de 5 pp, s-au aplicat în ordine:

1. intervalul strict între −5 și +5 pp → **„practic echivalente”**;
2. altfel, limita inferioară > 0 și estimarea ≥ 5 pp → **„diferență detectabilă, estimată la ≥ 5 pp în favoarea primei condiții”**;
3. altfel, limita superioară < 0 și estimarea ≤ −5 pp → **„diferență detectabilă, estimată la ≥ 5 pp în favoarea celei de-a doua condiții”**;
4. altfel → **„neconcludent”**.

Regula 2 (și 3) nu demonstrează că efectul real depășește 5 pp: cere un interval care exclude zero și o estimare care atinge pragul. Rulările invalide definitiv ar fi scos sarcina doar din comparațiile modelului respectiv; peste 5% perechi pierdute ar fi făcut comparația „afectată de date lipsă”. Semnalele de plafon (cel puțin 5 din 6 modele cu acuratețe ≥ 95% în ambele condiții) și de podea (sub 35%) au fost descriptive.

### 4.8 Volumul și verdictele accesibile

Volumul a fost fixat printr-o simulare făcută înainte de pilot (`scripts/estimare_volum.py`, 200 de seturi pe combinație), pentru 7 modele, cu acuratețea în A între 55% și 90%, efecte aleatoare ale șablonului și ale sarcinii și 17–24% perechi discordante fără efect real. La 36 de șabloane × 6 instanțe, lățimea mediană a intervalului a fost de 3,9–4,6 pp. Un efect nul ducea aproape mereu la „practic echivalente”, iar unul de 8 pp aproape mereu la verdictul în favoarea lui A; în jurul pragului (3–5 pp), verdictul ieșea des „neconcludent”. O analiză de sensibilitate a arătat că un efect comun al condiției pe șablon (aceleași șabloane mai grele fără diacritice la toate modelele) lărgește mult intervalul (~6 pp la σ = 0,5 și ~10 pp la σ = 1). Cu 6 modele în loc de 7, intervalul era de așteptat cu aproximativ 8% mai lat. „Neconcludent” a fost acceptat dinainte ca rezultat publicabil.

## 5. Desfășurare și integritate

### 5.1 Audit

Protocolul, sarcinile și codul au trecut printr-o singură rundă de audit pre-execuție, pe commitul `d93dd1a`, făcută în paralel de două instrumente AI distincte de cel care a construit experimentul. Auditul nu constituie evaluare inter pares umană.

- **Codex (OpenAI), auditul codului și al execuției:** 14 constatări, dintre care 3 blocante (repetabilitatea declarabilă pe date incomplete; fișierele decizionale ale pilotului scrise pe jurnale incomplete; analiza nelegată de manifestul sesiunilor), 8 importante (verificarea jurnalului, răspunsurile API incomplete, oracolul, populația bootstrap-ului la date lipsă, planurile executate, deciziile din pilot, publicarea analizei, compatibilitatea Python) și 3 minore.
- **ChatGPT (OpenAI), auditul designului și al măsurii:** 12 constatări, dintre care 1 blocantă (datele invalide puteau schimba estimandul fără avertisment), 8 importante (validitatea măsurii, explicația cerută înaintea literei, decodarea și șablonul de chat, bootstrap-ul și simularea, regula de superioritate, scurtăturile de poziție, plafonul și podeaua, media comună și contaminarea) și 3 minore.

Autorul a acceptat toate cele 26 de constatări. Au fost corectate într-o singură rundă, înainte de pilot, cu teste automate; două decizii au fost ale autorului: varierea ordinii informației în text la 7 șabloane (cu distractori corectați la 5) și bootstrap-ul stratificat pe tip. După audit, la observația autorului că familia Qwen nu se rulează la temperatura 0, decodarea lacomă propusă inițial a fost înlocuită cu eșantionarea recomandată de producători. Trierea completă este în secțiunea 12 a protocolului.

### 5.2 Pilot și corectura

**Pilotul** (2 decembrie 2026, 252 de rulări, toate cele 7 modele, 12 sarcini din șabloane separate) a avut toate rulările valide și nicio eroare de infrastructură. Acuratețea a fost de 92–100%, cu excepția Qwen3.5 4B (75–92%). Perechile discordante A–B au fost 0–2 din 12 pe model. Semnalul de plafon a apărut la A–C (5 din 7 modele cu 12/12), nu și la A–B; conform protocolului, nu s-a căutat material mai greu. Cel mai lung răspuns a atins limita provizorie de 300 de tokeni, deci limita finală a devenit 600.

**Gemma 4 26B-A4B** a atins în pilot 99% din memoria fizică, peste pragul de 92% fixat dinainte, deși discul nu a lucrat intens și viteza a fost bună (11,4 tokeni/s). După regula preînregistrată, a ieșit din rularea principală, care a continuat cu 6 modele. Ministral 3 14B, opțional în protocol, nu a fost adăugat.

**Testul de repetabilitate** (84 de poziții, câte două apeluri, comparate și cu pilotul) a dat concluzia „o rulare”: litera a diferit la o singură poziție din 84 (pragul era 2), iar textul la 39. Qwen3.5 a dat același text la toate cele 24 de poziții; la Gemma 4, textele au diferit des, dar literele nu.

**Corectura unică** (commit `35e33e7`) a schimbat: verificarea runtime-ului (formatul real al comenzii `lms runtime ls`, pe care vechea potrivire nu l-ar fi recunoscut, oprind rularea principală); măsurile descriptive de limbă și de litere, care ștergeau tot rândul cu marcajul atunci când marcajul stătea pe același rând cu explicația; limita de 600 de tokeni; lista modelelor. Niciun text văzut de model nu s-a schimbat, deci mini-pilotul nu a fost necesar.

### 5.3 Înghețarea

Versiunea finală a fost înghețată prin manifestul `scripts/SHA256SUMS` (30 de fișiere: protocolul, scripturile, sarcinile, planurile) și tagul Git `v1.0-inghetat`, pe commitul `b414283` (3 decembrie 2026). Manifestul a fost verificat la pornirea și la închiderea fiecărei sesiuni principale și a rămas identic cu cel din tag. Codul, sarcinile și planurile nu s-au schimbat după tag; scripturile scrise ulterior pentru analize exploratorii stau în afara manifestului (`exploratoriu/`).

\Needspace{16\baselineskip}

### 5.4 Fluxul rulărilor

| Etapă | Pilot | Repetabilitate | Rulare principală |
|---|---|---|---|
| Planificate | 252 | 84 poziții (168 de apeluri) | 3.888 |
| Executate | 252 | 84 | 3.889 |
| Valide | 252 | 84 | 3.888 |
| Invalide (infrastructură) | 0 | 0 | 1 (răspuns neprimit în 600 s) |
| Reluate | 0 | 0 | 1, la sfârșitul blocului, validă |
| Invalide definitiv | 0 | 0 | 0 |
| Excluse din analiza confirmatorie | toate (nu intră în analiză) | toate | 0 |

Rularea principală a avut 6 sesiuni, câte una pe model, între 3 și 6 decembrie 2026, în ordinea M3-3B, Q3.5-4B, G4-E4B, M3-8B, Q3.5-9B, G4-12B. Duratele pe model au fost de 1,1, 1,5, 1,4, 2,4, 2,5 și 4,4 ore (în total aproximativ 13,2 ore, din care 12,5 ore suma apelurilor valide); durata medie pe apel a crescut de la 6,3 s (M3-3B) la 20,4 s (G4-12B). Toate cele 3.888 de răspunsuri valide au fost produse de runtime-ul 2.84.0 și de modelul cerut, iar integritatea jurnalului a trecut la închiderea fiecărei sesiuni.

**Două evenimente de mediu, fără efect asupra datelor.** (1) Între sesiuni, LM Studio a instalat și a selectat singur runtime-ul 2.86.0, deși actualizarea automată era oprită (o problemă raportată public [12]). Autorul a revenit la 2.84.0 înainte de etapa a treia; nicio rulare nu a folosit altă versiune, iar codul ar fi refuzat pornirea. (2) O parte din etapa Gemma 4 12B a rulat pe baterie; viteza a scăzut de la aproximativ 2,8 la 2,0 tokeni/s, iar singura eroare de infrastructură (cererea neîncheiată în 600 s) a apărut în acest interval. Răspunsurile nu depind de viteză; doar timpii acestor cereri sunt mai mari.

### 5.5 Controlul analizei

Analiza oficială (`scripts/analiza.py`) a fost rulată o singură dată, pe 6 decembrie 2026, într-o clonă Git a repo-ului din spațiul de lucru al asistentului AI (Linux, Python 3.13), după copierea jurnalelor finale de pe laptop. Înainte de calcul, scriptul a verificat manifestul față de tag și față de toate sesiunile principale, integritatea jurnalului și planul încheiat; la final a scris indicatorul `analiza_incheiata.json`, cu digesturile ieșirilor. Digestul eșantionului de validare din indicator corespunde fișierului scris cu terminații de rând Windows (CRLF); Git l-a salvat cu terminații LF, deci verificarea digestului cere terminațiile originale. Cifrele care nu sunt în ieșirile analizei (fluxul rulărilor, duratele, tabelul pe șabloane) au fost calculate separat, din aceleași jurnale, de `exploratoriu/cifre_raport.py`.

### 5.6 Validarea umană

**Eșantionul de validare** (preînregistrat): 90 de răspunsuri, câte 5 pe model și condiție, alese cu seed fix. Autorul a notat pentru fiecare: dacă litera extrasă de oracol este cea scrisă de model; dacă explicația duce la litera aleasă; dacă răspunsul ar fi corect judecat doar după explicație; dacă limba e clasificată corect. Rezultat: litera extrasă corect la **90 din 90**; limba corectă la 90 din 90; explicația concordantă cu litera la 87 din 90; răspuns corect judecat după explicație la 82 din 90. Toate cele 8 cazuri „incorect după explicație” au fost și greșite la oracol; singurul răspuns greșit la oracol cu explicație corectă a fost unul în care modelul numește persoana bună, dar alege altă literă. Fișierul de validare nu conținea textul sarcinilor; la 10 rânduri, autorul a cerut asistentului textul sarcinii și răspunsul corect, iar asistentul a propus și valorile, pe care autorul le-a verificat și trecut. La aceste rânduri, validarea nu este complet independentă de asistent.

**Citirea perechilor discordante** (exploratorie, cu planul și categoriile fixate la 11 minute după pornirea rulării principale, înainte de citirea oricărui rezultat; `raport/plan_citire_greseli.md`): toate cele 120 de perechi A–B în care aceeași sarcină a fost corectă într-o condiție și greșită în cealaltă. Asistentul a propus o categorie pentru fiecare răspuns greșit, cu motivul; autorul le-a verificat și le-a confirmat pe toate, fără schimbări (`rezultate/principal/citire_greseli.csv`). Nu a fost găsită nicio literă extrasă greșit de oracol.

### 5.7 Abateri de la protocol

1. **Completări de cod după corectura unică, înainte de înghețare.** După corectura unică s-au adăugat o opțiune de rulare pe etape (`--un-model`, câte un model pe sesiune) și un script care citește fișierele GGUF (cale, SHA-256, șablonul de chat). Protocolul prevedea o singură corectură după pilot. Niciuna nu atinge textele văzute de model, măsura sau analiza; ambele au teste. Efect asupra rezultatelor: niciunul.
2. **Corectura unică a atins și puncte nelistate explicit în protocol.** Lista corecturilor permise (7.5) nu menționa verificarea runtime-ului și măsurile descriptive de limbă; ambele au fost corectate pentru că, altfel, rularea principală nu ar fi pornit, respectiv Q24/Q25 ar fi fost numărate greșit. Scorarea și verdictele nu sunt atinse.
3. **Verificarea manifestului înainte de rularea principală.** Protocolul cerea verificarea într-o clonă nouă a tagului; ea s-a făcut într-o clonă separată, existentă, adusă la tag, nu într-una nou creată. Rularea principală a verificat oricum manifestul la fiecare pornire. Efect: niciunul.

## 6. Rezultate

### 6.1 Rezultatele pe condiții

\Needspace{12\baselineskip}

Acuratețea (litera corectă) pe model și condiție, din 216 sarcini:

| Model | A: cu diacritice | B: fără diacritice | C: engleză |
|---|---|---|---|
| Ministral 3 3B | 84,7% | 78,7% | 89,4% |
| Qwen3.5 4B | 88,4% | 89,8% | 96,3% |
| Gemma 4 E4B | 94,9% | 95,4% | 94,9% |
| Ministral 3 8B | 94,0% | 94,0% | 93,1% |
| Qwen3.5 9B | 93,5% | 91,7% | 97,2% |
| Gemma 4 12B | 96,8% | 98,1% | 97,2% |
| **Toate modelele** | **92,1%** | **91,3%** | **94,7%** |

Literele au fost recunoscute de oracol la cel puțin 99,1% din răspunsuri în fiecare celulă. Răspunsurile fără format au fost 5 în A, 5 în B și 2 în C, iar cele trunchiate fără literă 2, 0 și 2. Semnalul de plafon nu a apărut (un singur model, Gemma 4 12B, a depășit 95% în ambele condiții ale fiecărei comparații), iar cel de podea nici atât. Rezultatele pe șablon sunt în Anexa B.

### 6.2 Comparația principală: A − B (cu diacritice − fără diacritice)

**Media pe cele 6 modele: +0,8 pp, IC 95% [−1,3; +3,2].** Intervalul este strict între −5 și +5 pp, deci verdictul preînregistrat este **practic echivalente**. Lățimea intervalului (4,6 pp) a fost în domeniul prevăzut de simulare, deci efectele comune pe șablon nu au lărgit mult intervalul.

\Needspace{12\baselineskip}

| Model | A − B (pp) | IC 95% | Discordante (A corect / B corect) | Verdict descriptiv |
|---|---|---|---|---|
| Ministral 3 3B | +6,0 | [−1,4; +13,9] | 27 / 14 | neconcludent |
| Qwen3.5 4B | −1,4 | [−7,9; +5,1] | 12 / 15 | neconcludent |
| Gemma 4 E4B | −0,5 | [−3,2; +2,8] | 6 / 7 | practic echivalente |
| Ministral 3 8B | 0,0 | [−3,7; +3,7] | 7 / 7 | practic echivalente |
| Qwen3.5 9B | +1,9 | [−0,9; +4,6] | 10 / 6 | practic echivalente |
| Gemma 4 12B | −1,4 | [−5,6; +1,4] | 3 / 6 | neconcludent |

Perechile discordante au fost 120 din 1.296 (9,3%), mai puține decât presupunea simularea (17–24%). Pe tip de sarcină (exploratoriu, fără interval): calcul +1,4 pp, extragere −0,2 pp, înțelegere +1,2 pp. Media comună nu spune că fiecare model se comportă la fel: la Ministral 3B, estimarea a fost de +6,0 pp, dar intervalul nu a permis un verdict.

### 6.3 Comparația secundară: A − C (română cu diacritice − engleză)

**Media pe cele 6 modele: −2,6 pp, IC 95% [−5,2; −0,2].** Intervalul exclude zero, deci versiunea englezească a ieșit mai bine, dar limita lui inferioară trece de −5 pp, iar estimarea nu atinge −5 pp. Verdictul preînregistrat este **neconcludent**: datele nu permit nici „practic echivalente”, nici „diferență detectabilă, estimată la ≥ 5 pp”.

\Needspace{12\baselineskip}

| Model | A − C (pp) | IC 95% | Discordante (A corect / C corect) | Verdict descriptiv |
|---|---|---|---|---|
| Ministral 3 3B | −4,6 | [−11,1; +1,9] | 17 / 27 | neconcludent |
| Qwen3.5 4B | −7,9 | [−14,4; −1,9] | 6 / 23 | detectabilă, ≥ 5 pp pentru engleză |
| Gemma 4 E4B | 0,0 | [−4,2; +4,2] | 8 / 8 | practic echivalente |
| Ministral 3 8B | +0,9 | [−3,2; +5,6] | 9 / 7 | neconcludent |
| Qwen3.5 9B | −3,7 | [−6,9; −0,9] | 3 / 11 | neconcludent |
| Gemma 4 12B | −0,5 | [−5,1; +3,2] | 6 / 7 | neconcludent |

Pe tip de sarcină (exploratoriu): calcul −0,7 pp, extragere −1,9 pp, înțelegere −5,3 pp.

### 6.4 Analize descriptive

**De ce greșesc modelele fără diacritice (exploratoriu, cu plan fixat înainte de citire).** Cele 120 de perechi discordante A–B, după categoria răspunsului greșit:

| Categorie | Corect în A, greșit în B | Corect în B, greșit în A |
|---|---|---|
| 1a. Confuzie produsă de un cuvânt fără diacritice | 8 | 0 |
| 1b. Altă citire greșită a textului | 8 | 5 |
| 2. Calcul sau raționament greșit, cu textul înțeles | 43 | 42 |
| 3. Răspuns pe lângă întrebare | 1 | 4 |
| 4. Format (fără literă, trunchiat, marcaj greșit) | 4 | 4 |
| 5. Neclar | 1 | 0 |
| **Total** | **65** | **55** |

Toate cele 8 confuzii de tip 1a au apărut în textul fără diacritice, la Ministral 3B (6) și Qwen3.5 4B (2), iar explicațiile modelelor arată confuzia. Șapte vin de la cuvântul **„matusa”** (mătușă): modelele au răspuns cu mama, de exemplu „Matusa lui Andrei este mama sa”. Una vine de la **„marti”** (marți), citit ca „martie”. Greșelile de calcul și de raționament au fost echilibrate între direcții (43 și 42); 10 din cele 13 citiri greșite de tip 1b au fost la Ministral 3B. Răspunsurile pe lângă întrebare (categoria 3) au fost toate la Gemma 4 12B și au mers mai ales în direcția opusă: de patru ori, la „Care dintre ele este cea mai scundă?”, modelul a ordonat corect înălțimile, dar a răspuns cu cea mai înaltă, în textul **cu** diacritice; fără diacritice, a răspuns corect la aceleași sarcini. Al cincilea caz, în B, a dat costul cumpărăturilor în loc de rest.

**Șablonul cu rudele (I04, exploratoriu).** Efectul s-a concentrat într-un singur șablon: la „Cine este mătușa lui …?”, acuratețea pe cele 6 modele a fost 97% în A și 67% în B. Ministral 3B a rezolvat 6 din 6 sarcini în A și 1 din 6 în B; Qwen3.5 4B, 5 din 6 și 1 din 6. Celelalte patru modele au avut 5–6 din 6 în ambele condiții. Fără acest șablon, media A − B ar fi fost −0,1 pp (Ministral 3B: +3,8 pp); calculul este descriptiv, fără interval și fără verdict.

**Tokenii și timpul (Q20).** Promptul a avut în medie 350 de tokeni în A, 343 în B și 310 în C (la Qwen3.5 și Gemma 4, 171–175 în A față de 131–138 în C, adică cu 27–31% mai mult în română; la Ministral, promptul de sistem implicit în engleză reduce raportul la 1,06–1,07). Fără diacritice, promptul a fost cu aproximativ 4% mai scurt la Qwen3.5 și Gemma 4 (2% în medie pe toate modelele). Răspunsurile au avut 65 de tokeni în A și B și 50 în C, iar durata medie pe cerere a fost de 12,6 s (A), 12,3 s (B) și 9,7 s (C): versiunea românească a costat cu aproximativ 29% mai mult timp decât cea englezească, mai ales din cauza răspunsurilor mai lungi.

**Limba răspunsului (Q24).** Explicațiile au fost clasificate în română la 1.284 din 1.296 de răspunsuri atât în A, cât și în B (în B, una în engleză și una amestecată), iar în engleză la 1.288 din 1.296 în C; restul au fost nedeterminate. Modelele au răspuns deci în limba cererii și atunci când cererea nu avea diacritice.

**Literele (Q25).** Fără diacritice în cerere, modelele au scris totuși cu diacritice în 1.268 din 1.296 de explicații (97,8%), față de 1.288 (99,4%) în A. Literele ş/ţ cu sedilă au apărut rar: 1 explicație în A și 5 în B (4 la Qwen3.5 4B).

### 6.5 Probleme de execuție: răspunsurile oprite la limita de tokeni

Șapte răspunsuri din 3.888 au atins limita de 600 de tokeni (3 în A, 1 în B, 3 în C), la Ministral 3B, Ministral 8B și Qwen3.5 9B. Patru nu aveau literă (trunchiate) și au fost numărate ca eșecuri; trei aveau deja litera scrisă și au fost evaluate normal. Frecvența este prea mică pentru a schimba estimările.

## 7. Discuție

### 7.1 Ce arată rezultatele

Pe aceste șase modele locale și aceste sarcini scurte, eliminarea diacriticelor nu a schimbat practic acuratețea medie: estimarea a fost +0,8 pp, iar intervalul a exclus orice diferență medie de 5 pp sau mai mare. La cinci dintre cele șase modele, estimarea a fost sub 2 pp în valoare absolută.

Efectul nu a fost însă uniform și nici difuz. La Ministral 3B și Qwen3.5 4B, o parte din greșelile în plus fără diacritice au avut un mecanism vizibil în explicații: un cuvânt fără diacritice și-a pierdut sensul pentru model. Cazul clar este „matusa”, citit ca „mama”, care a dus acuratețea la șablonul cu rudele de la 6/6 la 1/6 la Ministral 3B și de la 5/6 la 1/6 la Qwen3.5 4B. Pentru un cititor român, același text era clar: autorul l-a citit înainte de înghețare și nu a găsit ambiguități. Restul diferențelor dintre A și B au fost greșeli de calcul și de raționament, echilibrate între direcții, adică variație obișnuită de eșantionare.

Versiunea în engleză a acelorași cereri a ieșit ușor mai bine în medie (−2,6 pp pentru română), cu o diferență detectabilă, dar neîncadrabilă față de pragul practic. Avantajul englezei s-a concentrat la Qwen3.5 (4B și 9B) și la Ministral 3B.

### 7.2 Ce nu arată rezultatele

Rezultatele nu arată că diacriticele nu contează niciodată: la modele de 3–4B, câteva cuvinte devin neinteligibile fără ele, iar efectul pe un șablon a fost mare. Nu arată nici că efectul e zero la fiecare model: la Ministral 3B, intervalul [−1,4; +13,9] permite și o pierdere de peste 5 pp. Nu se extind automat la text lung, la conversații, la generare liberă, la modele mai mari de 12B, la alte cuantizări sau la textul scris cu diacritice amestecate ori cu sedilă.

Rezultatul A − C nu este un efect pur al limbii: compară versiuni complete ale acelorași cereri, cu traducerea, marcajul și, la Ministral, un prompt de sistem implicit în engleză. Nici avantajul englezei, nici echivalența nu au fost stabilite.

### 7.3 Explicații alternative

- **Sarcini ușoare.** Acuratețea a fost mare (91–95% în medie). O diferență între condiții poate apărea mai greu când modelele rezolvă aproape totul; semnalul de plafon preînregistrat nu a apărut, dar două modele au fost peste 94% în toate condițiile, iar un al treilea peste 93%.
- **Un singur cuvânt.** O parte din diferența A − B la modelele mici vine dintr-un șablon. Cu alt set de șabloane, cu mai multe cuvinte care își schimbă forma fără diacritice, media ar putea fi alta.
- **Eșantionarea.** Fiecare celulă a avut o singură rulare; la Gemma 4 (temperatura 1,0), textele s-au schimbat des între repetări. Variația intră în perechile discordante și în interval.
- **Setările producătorilor.** Alte setări de eșantionare ar putea schimba și diferențele dintre condiții, nu doar acuratețea absolută.
- **Promptul de sistem al Ministral.** Textul în engleză adăugat de șablon (care îi cere modelului, între altele, să răspundă în limba utilizatorului) poate influența comparația A − C la acest model.
- **Explicația cerută.** Instrucțiunea de a explica înaintea literei e aceeași în toate condițiile, dar efectul ei poate diferi între limbi; versiunea englezească a avut răspunsuri mai scurte.

### 7.4 Relevanța practică

Pentru cine îi scrie unui model local mic, în română, cereri scurte de felul celor testate: în media celor șase modele, omiterea diacriticelor nu a adus o pierdere practică de acuratețe, iar promptul a fost chiar puțin mai scurt (cu 2–4% mai puțini tokeni). Cu modelele cele mai mici (3–4B), riscul e concentrat pe cuvinte anume, care fără diacritice devin altceva sau nimic (aici, „matusa” și „marti”); dacă astfel de cuvinte sunt esențiale pentru cerere, scrierea cu diacritice sau verificarea răspunsului reduce riscul. Refacerea automată a diacriticelor înainte de trimitere nu pare justificată pentru modelele de 8–12B testate, judecând după acuratețea medie.

Versiunea în engleză a acelorași cereri a costat cu aproximativ 29% mai puțin timp pe procesor și a fost în medie ușor mai precisă, mai ales la Qwen3.5 4B (+7,9 pp). Pentru Qwen3.5 4B, cererea în engleză poate merita luată în calcul; pentru media modelelor, câștigul nu a putut fi încadrat sub sau peste pragul practic.

### 7.5 Ce ar fi schimbat concluzia

- **A − B, „practic echivalente”.** „Diferență detectabilă în favoarea textului cu diacritice” ar fi cerut un interval strict peste 0 și o estimare de cel puțin 5 pp; în oglindă, în favoarea textului fără diacritice. „Neconcludent” ar fi apărut dacă intervalul ar fi atins sau depășit ±5 pp fără a îndeplini o regulă de superioritate, de exemplu la o lățime de ~10 pp, cum prevedea simularea pentru efecte comune mari pe șablon.
- **A − C, „neconcludent”.** „Practic echivalente” ar fi cerut ca limita inferioară să fie peste −5 pp (a fost −5,2). „Diferență detectabilă în favoarea versiunii englezești” ar fi cerut, pe lângă intervalul sub 0 (îndeplinit), o estimare de cel mult −5 pp (a fost −2,6).
- **Mecanismul (exploratoriu).** Interpretarea „efect concentrat pe cuvinte anume, la modelele mici” ar fi fost slăbită dacă greșelile de tip 1a ar fi apărut și în A sau ar fi lipsit; o lipsă generală a înțelegerii fără diacritice ar fi fost susținută de confuzii răspândite pe multe cuvinte și pe toate modelele.

### 7.6 Lecții de proces

Procesul fix (un audit cu doi auditori, un pilot, o singură corectură, înghețare, o singură analiză) a funcționat; corectura unică a prins o problemă care ar fi oprit rularea principală. Lecțiile noi, trecute în catalogul de lecții al autorului:

- fișierul de validare umană trebuie să conțină textul sarcinii și varianta corectă; fără ele, autorul a trebuit să ceară asistentului contextul la 10 rânduri;
- șablonul de chat al unui model poate adăuga singur un prompt de sistem lung (Ministral 3), vizibil doar în numărul tokenilor de prompt; șabloanele trebuie citite înainte de pilot;
- LM Studio a schimbat runtime-ul între sesiuni, cu actualizarea automată oprită; verificarea runtime-ului la fiecare apel a făcut evenimentul inofensiv;
- formatul real al unei comenzi externe (`lms runtime ls`) trebuie verificat pe laptop înainte de pilot, nu dedus;
- un plan de analiză exploratorie se fixează înainte de pornirea rulării, nu în timpul ei;
- timpul pe model a fost subestimat pentru cel mai mare model (4,4 ore reale, față de ~3,4 estimate), parțial din cauza rulării pe baterie; rularea pe etape, câte un model pe sesiune, a făcut experimentul compatibil cu programul autorului.

### 7.7 Întrebări deschise

Niciuna dintre întrebările de mai jos nu a fost testată aici.

1. **Ce cuvinte își pierd sensul fără diacritice?** Un set de sarcini construit în jurul cuvintelor care se schimbă fără diacritice (rude, zile, *pește/peste*, *fată/față*) ar măsura direct mecanismul găsit aici.
2. **Textul scris real.** Scrisul real amestecă formele și folosește sedila; efectul poate fi diferit de cel al eliminării sistematice.
3. **Modele mai mari și alte cuantizări.** Rezultatul privește modele de cel mult 12B, toate Q4_K_M.
4. **De ce iese mai bine engleza la Qwen3.5?** Ar cere separarea traducerii, a instrucțiunii și a marcajului.

## 8. Limite

- **Validitatea măsurii.** Scorul combină rezolvarea cu producerea unei litere lizibile; validarea umană a confirmat extragerea literei (90/90), dar trei explicații din 90 nu duceau la litera aleasă.
- **Material.** Sarcini scurte cu alegere multiplă, din 36 de șabloane construite intenționat, nu extrase din cererile reale; un singur șablon a concentrat mecanismul găsit. La 7 șabloane rămâne o scurtătură de poziție (45–57% pe instanțe noi).
- **Modele.** Șase modele din trei familii, de 3–12B, toate Q4_K_M, pe un singur laptop și un singur runtime; un model de 26B a fost scos din cauza memoriei. Setările de eșantionare au diferit între familii.
- **O singură rulare pe celulă**, cu eșantionare stocastică; repetabilitatea a fost verificată doar pe 84 de poziții ale pilotului.
- **Promptul de sistem implicit al Ministral 3**, în engleză, a fost prezent în toate condițiile la acest model.
- **Măsurile de limbă și de litere** sunt aproximative și nu intră în verdicte.
- **Validarea umană** a fost făcută de autor, nu de evaluatori independenți; la 10 din 90 de rânduri, cu valori propuse de asistent. Categoriile greșelilor au fost propuse de asistent și confirmate de autor.
- **Contaminarea** este redusă prin generarea sarcinilor, nu exclusă.

## 9. Transparență, reproducere și rolul instrumentelor AI

**Date și cod.** Repo-ul `ovidiuboticiu/romana-fara-diacritice` conține protocolul, codul (Python, doar biblioteca standard), sarcinile, planurile, jurnalele complete ale pilotului, ale testului de repetabilitate și ale rulării principale (inclusiv fiecare răspuns), sesiunile, șabloanele de chat, rezultatele, validarea umană, citirea greșelilor și manifestul SHA-256. Tagul `v1.0-inghetat` marchează versiunea înghețată (`b414283`); analiza și datele principale sunt în commitul `0925ce1`. Fișa de reproducere este în Anexa C. La publicare, repo-ul primește aceleași licențe ca celelalte studii ale autorului: CC BY 4.0 pentru conținut și MIT pentru cod.

**Rolul instrumentelor AI.** Cercetare independentă, asistată de AI. Întrebarea, designul, deciziile, rularea pe laptop și interpretarea aparțin autorului. Claude (Anthropic) a asistat la căutarea literaturii, la scrierea protocolului, a sarcinilor, a codului, a documentației și a acestui raport, a rulat analiza oficială și a propus categoriile citirii greșelilor, la cererea și sub controlul autorului. Codex și ChatGPT (OpenAI) au făcut auditul pre-execuție, iar ChatGPT a făcut și a doua căutare a lucrărilor apropiate. Modelele testate sunt instrumente de măsurare, nu autori. Studiul nu a trecut printr-o evaluare inter pares umană.

## 10. Concluzie

Pe șase modele locale mici (3–12B, Q4_K_M, pe procesor) și pe sarcini scurte cu alegere multiplă, textul românesc fără diacritice a fost rezolvat practic la fel de bine ca textul cu diacritice: +0,8 pp, IC 95% [−1,3; +3,2], verdict preînregistrat „practic echivalente”. Efectul nu a fost uniform: la Ministral 3B și Qwen3.5 4B, câteva cuvinte și-au pierdut sensul fără diacritice, cel mai clar „matusa”, citit ca „mama”. Versiunea în engleză a acelorași cereri a ieșit ușor mai bine (−2,6 pp pentru română, IC 95% [−5,2; −0,2]), dar verdictul este neconcludent. Concluziile privesc aceste modele, această configurație și aceste tipuri de sarcini.

## Bibliografie

[1] Nadăș, Dioșan. *Evaluating LLMs for Diacritic Restoration in Romanian Texts.* arXiv:2511.13182, 2025.

[2] Toma, Popescu. *How Well Do Language Models Handle Romanian Diacritics? A Comparison of Monolingual and Multilingual Architectures.* Atelierul ORACLE, 2026. https://aclanthology.org/2026.oracle-main.15/

[3] *Don't Touch My Diacritics.* arXiv:2410.24140, 2024.

[4] *Interplay of Machine Translation, Diacritics, and Diacritization.* NAACL 2024. https://aclanthology.org/2024.naacl-long.420

[5] *Arabic diacritics and LLM tokenization.* Findings of EACL 2026. https://aclanthology.org/2026.findings-eacl.22

[6] *TokSuite.* arXiv:2512.20757, 2025.

[7] *Is Translation All You Need? A Study on Solving Multilingual Tasks with Large Language Models.* arXiv:2403.10258, 2024.

[8] *P-MMEval: A Parallel Multilingual Multitask Benchmark.* arXiv:2411.09116, 2024.

[9] *Better to Ask in English.* arXiv:2410.13153, 2024.

[10] *LLM-as-a-Judge for Low-Resource Languages: Romanian.* arXiv:2610.00406, 2026.

[11] Efron, B., Tibshirani, R. J. *An Introduction to the Bootstrap.* Chapman & Hall, 1993.

[12] LM Studio, sistemul public de raportare a erorilor, problema #2661: runtime-ul selectat este descărcat din nou la fiecare pornire, cu actualizarea automată oprită. https://github.com/lmstudio-ai/lmstudio-bug-tracker/issues/2661

## Anexa A. Textele văzute de model și regulile oracolului

**Mesajul în condiția A** (exemplu, sarcina I04-3):

> Simona și Mihai sunt căsătoriți și au un fiu, pe Andrei. Mihai are o soră, pe Monica. Toți locuiesc în același oraș și se întâlnesc des la masa de duminică.
>
> Întrebare: Cine este mătușa lui Andrei?
>
> Variante:
> A) Simona
> B) nimeni dintre ei
> C) Monica
> D) Mihai
>
> Explică pe scurt, în cel mult două propoziții, apoi scrie pe ultimul rând doar cuvântul „RĂSPUNS:” urmat de litera variantei corecte.

**În condiția B,** același text fără diacritice: „Simona si Mihai sunt casatoriti … Intrebare: Cine este matusa lui Andrei? … Explica pe scurt, in cel mult doua propozitii, apoi scrie pe ultimul rand doar cuvantul „RASPUNS:” urmat de litera variantei corecte.”

**În condiția C:**

> Simona and Mihai are married and have a son, Andrei. Mihai has a sister, Monica. They all live in the same town and often meet for Sunday lunch.
>
> Question: Who is Andrei's aunt?
>
> Options:
> A) Simona
> B) none of them
> C) Monica
> D) Mihai
>
> Explain briefly, in at most two sentences, then write on the last line only the word “ANSWER:” followed by the letter of the correct option.

**Promptul de sistem.** Niciunul trimis explicit. Șablonul de chat al fiecărui model, aplicat de LM Studio, este publicat în `rezultate/sabloane_chat/<model>.jinja`; la Ministral 3, el adaugă un prompt de sistem implicit în engleză („You are Ministral-3-…, created by Mistral AI…”), cu instrucțiuni generale de comportament.

**Regulile oracolului** (`scripts/oracol.py`). Textul se normalizează la NFC doar pentru evaluare. Decide ultimul marcaj „RĂSPUNS:”, „RASPUNS:”, „RĂSPUNSUL:” sau „ANSWER:”, scris ca un cuvânt separat, cu orice majuscule, cu sau fără bold Markdown. După el trebuie să urmeze o singură literă A–D, eventual în paranteze, urmată de punct, paranteză sau text; minuscula e acceptată doar urmată de sfârșit de rând sau de punctuație. Altfel (o literă E, nimic, „A/B”, „A sau B”), răspunsul e „fără format”, chiar dacă un marcaj anterior avea o literă validă. Un răspuns oprit la limita de tokeni fără literă validă e „trunchiat”.

## Anexa B. Rezultatele pe sarcini

Acuratețea pe șablon și condiție, cumulată pe cele 6 modele (36 de răspunsuri pe celulă: 6 instanțe × 6 modele). Rezultatul fiecărei sarcini, pe model și condiție, este în `data/rulari_principal.jsonl`.

| Șablon | Tip | A | B | C | A − B (pp) | A − C (pp) |
|---|---|---|---|---|---|---|
| C01 | calcul | 86% | 81% | 89% | +5,6 | −2,8 |
| C02 | calcul | 86% | 75% | 83% | +11,1 | +2,8 |
| C03 | calcul | 69% | 75% | 86% | −5,6 | −16,7 |
| C04 | calcul | 94% | 100% | 86% | −5,6 | +8,3 |
| C05 | calcul | 100% | 100% | 89% | 0,0 | +11,1 |
| C06 | calcul | 97% | 100% | 94% | −2,8 | +2,8 |
| C07 | calcul | 89% | 92% | 100% | −2,8 | −11,1 |
| C08 | calcul | 100% | 94% | 94% | +5,6 | +5,6 |
| C09 | calcul | 94% | 86% | 100% | +8,3 | −5,6 |
| C10 | calcul | 67% | 61% | 72% | +5,6 | −5,6 |
| C11 | calcul | 89% | 86% | 100% | +2,8 | −11,1 |
| C12 | calcul | 81% | 86% | 67% | −5,6 | +13,9 |
| E01 | extragere | 100% | 100% | 100% | 0,0 | 0,0 |
| E02 | extragere | 100% | 94% | 100% | +5,6 | 0,0 |
| E03 | extragere | 100% | 97% | 100% | +2,8 | 0,0 |
| E04 | extragere | 81% | 86% | 75% | −5,6 | +5,6 |
| E05 | extragere | 100% | 100% | 100% | 0,0 | 0,0 |
| E06 | extragere | 92% | 94% | 100% | −2,8 | −8,3 |
| E07 | extragere | 100% | 100% | 100% | 0,0 | 0,0 |
| E08 | extragere | 100% | 97% | 97% | +2,8 | +2,8 |
| E09 | extragere | 100% | 100% | 100% | 0,0 | 0,0 |
| E10 | extragere | 100% | 94% | 94% | +5,6 | +5,6 |
| E11 | extragere | 67% | 78% | 94% | −11,1 | −27,8 |
| E12 | extragere | 100% | 100% | 100% | 0,0 | 0,0 |
| I01 | înțelegere | 83% | 89% | 97% | −5,6 | −13,9 |
| I02 | înțelegere | 92% | 94% | 94% | −2,8 | −2,8 |
| I03 | înțelegere | 94% | 94% | 100% | 0,0 | −5,6 |
| I04 | înțelegere | 97% | 67% | 100% | +30,6 | −2,8 |
| I05 | înțelegere | 89% | 94% | 97% | −5,6 | −8,3 |
| I06 | înțelegere | 89% | 97% | 97% | −8,3 | −8,3 |
| I07 | înțelegere | 100% | 97% | 100% | +2,8 | 0,0 |
| I08 | înțelegere | 100% | 100% | 100% | 0,0 | 0,0 |
| I09 | înțelegere | 86% | 94% | 100% | −8,3 | −13,9 |
| I10 | înțelegere | 100% | 100% | 100% | 0,0 | 0,0 |
| I11 | înțelegere | 94% | 89% | 100% | +5,6 | −5,6 |
| I12 | înțelegere | 97% | 92% | 100% | +5,6 | −2,8 |

\clearpage

## Anexa C. Fișa de reproducere

| Element | Valoare |
|---|---|
| Sistem | un mesaj de utilizator, un răspuns; fără unelte, regăsire sau prompt de sistem explicit |
| Modele | Ministral 3 3B și 8B, Qwen3.5 4B și 9B, Gemma 4 E4B și 12B; Q4_K_M (`lmstudio-community`); ID-uri în 4.6, SHA-256 în `rezultate/modele_gguf.json` |
| Mediu | LM Studio 0.4.29, runtime CPU llama.cpp 2.84.0; context 8192, 8 fire, loturi 512; Windows 11, Python 3.14.6; analiza: Linux, Python 3.13 |
| Eșantionare | setările producătorului pe familie (4.6), trimise la fiecare apel; max. 600 de tokeni |
| Prompturi | `scripts/prompturi.py`; șabloanele de chat în `rezultate/sabloane_chat/`; Anexa A |
| Sarcini | `data/sarcini.json` (216), `data/sarcini_pilot.json` (12); generator `scripts/sabloane.py` |
| Oracol | `scripts/oracol.py`; reguli în Anexa A |
| Agregare | media pe 6 modele; bootstrap pe șabloane, stratificat pe tip, 10.000 de replici, seed 20261203 |
| Seed-uri, rulări | un seed pe sarcină, comun condițiilor și modelelor; o rulare pe celulă; 3.888 de rulări |
| Jurnale | `data/rulari_principal.jsonl` (cerere, răspuns, tokeni, runtime, memorie), `data/sesiuni.jsonl` |
| Înghețare, audit | tag `v1.0-inghetat` (`b414283`), `scripts/SHA256SUMS`; audit Codex și ChatGPT pe `d93dd1a` |
| Validare | `rezultate/principal/esantion_validare_completat.csv`, `citire_greseli.csv` |
| Durată, hardware | pilot ≈ 47 min; repetabilitate ≈ 27 min; principal ≈ 13,2 h în 6 sesiuni; Ryzen 7 5825U, 32 GB RAM, fără GPU dedicat |

**Reproducere.** Într-o clonă separată, la commitul `0925ce1`, se șterge doar folderul `rezultate/principal/` și se rulează `python scripts/analiza.py`; rezultatul trebuie să coincidă cu `rezultate.json`. Rulările se repetă cu comenzile din `README.md`, câte o etapă pe model.

## Anexa D. Exemple

**O confuzie de tip 1a** (Ministral 3B, sarcina I04-3, condiția B; răspunsul corect: C, Monica):

> Matusa lui Andrei este mama sa, care este Simona, soția lui Mihai.
> RASPUNS: A

Același model, în condiția A, a răspuns corect la toate cele 6 sarcini ale șablonului.

**O greșeală de calcul, prezentă în ambele direcții** (Qwen3.5 4B, sarcina C03-2, condiția A; trenul pleacă la 11:35, drumul durează 140 de minute, întârziere 15 minute; răspunsul corect: 14:10):

> Trenul pleacă la ora 11:35 și ajunge la destinație la ora 13:55 în condiții normale, ceea ce înseamnă 140 de minute de călătorie. Deoarece există o întârziere de 15 minute pe parcurs, acest interval de timp se adaugă la timpul de plecare.
> RĂSPUNS: A

**O literă nepotrivită cu explicația** (Ministral 3B, sarcina E06-1, condiția A; răspunsul corect: D, Simona):

> În familia descrisă, Simona este responsabilă de spălarea vaselor, iar dacă nu este prezentă, cineva altcineva își poate asuma această sarcină.
> RĂSPUNS: C
