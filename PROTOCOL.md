# Protocol — Româna fără diacritice (E1)

**Stare:** proiect, înainte de auditul pre-execuție.

Experimentul E1 din `triere-cercetare` (Q01 + Q02, cu măsurile secundare Q20, Q24 și Q25). Protocolul urmează `standarde/protocol_model.md`. Regulile tehnice pentru cod sunt în `standarde/cerinte_cod.md` și se verifică prin teste (`scripts/test_*.py`), deci nu se repetă aici. Până la înghețare, acest document este un proiect de preînregistrare.

---

## 1. Întrebarea

**Întrebarea, într-o propoziție.** Răspund modelele locale mici (3–26B, Q4_K_M, rulate pe procesor) mai prost la aceleași sarcini când cererea în română e scrisă fără diacritice decât atunci când e scrisă cu diacritice?

**Ipotezele.**

- *Principală (Q01, confirmatorie):* diferența de acuratețe A − B (cu diacritice − fără diacritice), mediată pe cele 7 modele.
- *Secundară (Q02, confirmatorie, ca reper):* diferența A − C (română cu diacritice − engleză), mediată pe cele 7 modele.
- *Exploratorii:* diferențele pe fiecare model; diferențele pe tip de sarcină.
- *Descriptive, din aceleași răspunsuri:* tokenii promptului și timpul pe procesor în fiecare condiție (Q20); limba răspunsului (Q24); literele ș/ț scrise cu virgulă sau cu sedilă și prezența diacriticelor în răspunsuri (Q25).

**Ce rezultat ar susține fiecare răspuns.** Pragul de relevanță practică e de 5 puncte procentuale (pp) și e simetric. Regulile complete sunt în secțiunea 6.

| Rezultat (A − B) | Răspunsul |
|---|---|
| intervalul de încredere 95% e în întregime între −5 și +5 pp | diacriticele nu contează pentru acuratețe (practic echivalente) |
| intervalul e peste 0, iar estimarea e ≥ 5 pp | lipsa diacriticelor strică |
| intervalul e sub 0, iar estimarea e ≤ −5 pp | fără diacritice e mai bine |
| orice altceva | neconcludent |

Pentru A − C se aplică aceleași reguli, cu etichetele „practic echivalente”, „româna e mai bună” și „engleza e mai bună”.

**Ce decizie practică s-ar schimba.**

- Cine scrie unui model local în română află dacă trebuie să-și pună diacriticele sau le poate omite fără pierdere.
- Dacă pierderea e mare, are o soluție simplă: să refacă automat diacriticele înainte de trimitere.
- Reperul A − C arată dacă merită să scrie în engleză.
- Rezultatele pe model (descriptive) arată ce model local se descurcă mai bine în română și cât costă româna în timp pe laptop.

**Cui îi folosește.** Celor care folosesc asistenți locali (LM Studio, Ollama și altele) în română, pe laptopuri fără placă video, și celor care construiesc aplicații pentru utilizatori români și decid dacă normalizează textul.

**Ce nu testează experimentul.**

- Textele cu diacritice greșite sau amestecate (de exemplu, ş/ţ cu sedilă în prompt). Decizia din 2 decembrie 2026 le lasă pentru un experiment separat.
- Cuantizarea (Q03), modelele prin API, promptul de sistem în engleză (Q35).
- Sarcinile în care lipsa diacriticelor schimbă sensul pentru un om (de tipul „pături/paturi”). Materialul e construit astfel încât textul fără diacritice să rămână neambiguu pentru un cititor uman, ca în scrisul obișnuit.
- Textul lung, conversațiile cu mai multe mesaje, generarea de text liber (eseuri, rezumate).

**Ce știe autorul dinainte.**

- Nu are date proprii despre diacritice. NoveltyGate (29–30 noiembrie 2026) n-a găsit un studiu despre asistenții generativi locali. Toma și Popescu (2026) au testat textul fără diacritice doar pe modele de tip codificator, ajustate, pe sarcini clasice.
- Comparațiile română/engleză din literatură se contrazic (Q02).
- Româna costă mai mulți tokeni decât engleza (Q20).
- În `cuprinsul-memoriei` (1 decembrie 2026), Qwen3.5 4B și 9B au lucrat în română fără probleme vizibile de înțelegere, dar fără comparație cu engleza sau cu textul fără diacritice.
- Sarcinile E1 sunt noi și nu au fost văzute de niciun model înainte de pilot. Ipotezele nu s-au născut pe ele (L13), deci toate comparațiile confirmatorii sunt confirmatorii în sens strict.

## 2. Design

**Condițiile.** Fiecare sarcină e trimisă fiecărui model în trei condiții, ca un singur mesaj de utilizator, fără prompt de sistem:

- **A** — sarcina și instrucțiunea în română, cu diacritice (ș, ț cu virgulă);
- **B** — exact textul lui A, din care codul elimină toate diacriticele (ă, â → a; î → i; ș → s; ț → t; la fel majusculele);
- **C** — aceeași sarcină și aceeași instrucțiune, scrise în paralel în engleză.

**Ce diferă între condiții.** Între A și B diferă un singur lucru: prezența diacriticelor. B se obține prin cod din A, iar testul `test_conditia_b_difera_de_a_doar_prin_diacritice` verifică, caracter cu caracter, că nu diferă nimic altceva (L12). Între A și C diferă limba, deci totul. A − C e o comparație „ca întreg”: limba sarcinii, limba instrucțiunii, marcajul răspunsului („RĂSPUNS:” sau „ANSWER:”) și formularea. Numerele, numele și ordinea variantelor sunt identice.

**Comparațiile.**

- Principală, confirmatorie: A − B, verdict comun.
- Secundară, confirmatorie: A − C, verdict comun.
- Descriptive, fără verdict confirmator: A − B și A − C pe fiecare model, raportate fără corecție pentru comparații multiple; diferențele pe tip de sarcină (exploratorii); măsurile Q20, Q24, Q25.

**Comparațiile multiple.** Fiecare dintre cele două comparații confirmatorii are un singur verdict comun: media neponderată, pe cele 7 modele, a diferenței de acuratețe a fiecărui model. Cele două comparații răspund la întrebări diferite (Q01, Q02), deci nu se aplică o corecție între ele. Verdictele pe model sunt descriptive și se raportează ca atare.

**Unitatea de analiză** este perechea (model, sarcină): aceeași sarcină, același model, în cele două condiții comparate, cu rezultatul corect/greșit în fiecare. **Unitatea de bootstrap este șablonul** (36 de șabloane în setul principal). Sarcinile aceluiași șablon seamănă între ele, deci nu sunt observații independente. Un eșantion bootstrap trage șabloane cu înlocuire și păstrează toate sarcinile lor, pentru toate modelele deodată.

**Perechile și seed-urile.** Seed-ul depinde doar de (fază, sarcină) și e același în toate condițiile și la toate modelele (`scripts/plan.py`). La temperatura 0 seed-ul n-ar trebui să conteze, dar se trimite și se verifică.

## 3. Material, sarcini și măsură

### 3.1 Sarcinile

**Tipurile.** Întrebări cu alegere multiplă (4 variante, A–D), din viața de zi cu zi, de trei tipuri, câte 12 șabloane pe tip:

- **calcul**: o problemă scurtă cu numere întregi (rest, chirie împărțită, ora sosirii, rețetă scalată, reducere, rate, benzină, economii, vârste, ore plătite, parcare, cutii);
- **extragere**: o informație dintr-un text cu mai multe informații de același fel (program, anunț, e-mail, orar, meniu, listă, regulament, mesaj de la curier, prognoză, date de expirare, programări);
- **înțelegere**: o regulă sau o relație aplicată (condițiile unei reduceri, retur, ordinea evenimentelor, rude, comparații, pașii unor instrucțiuni, acces într-o clădire, cauza reală, excepția, poziția, restricții alimentare, ziua comună).

**Construcția.** Fiecare șablon (`scripts/sabloane.py`) e o funcție care generează, cu un generator aleator cu seed fix, o sarcină scrisă în paralel în română și în engleză. Generatorul variază numele, numerele, zilele și obiectele, iar varianta corectă se calculează, nu se scrie de mână. Distractorii sunt greșeli plauzibile (de exemplu, totalul în loc de rest) sau alte informații din același text.

**Volumul.**

- **Setul principal:** 36 de șabloane × 6 instanțe = **216 sarcini** (72 pe tip), adică 216 × 3 condiții × 7 modele = **4.536 de rulări**.
- **Setul pilotului:** 6 șabloane separate (2 pe tip) × 2 instanțe = 12 sarcini (252 de rulări).

Volumul e justificat în secțiunea 5.

**Regulile verificate automat** (`scripts/test_date.py`):

- fișierele de sarcini sunt exact cele produse de generator;
- șabloanele pilotului nu apar în setul principal;
- textele sunt unice;
- cele 4 variante sunt distincte în fiecare limbă și după eliminarea diacriticelor;
- litera corectă e distribuită egal pe A–D;
- B diferă de A doar prin diacritice;
- fiecare sarcină are cel puțin 8 diacritice în A (minimum real: 17, mediana 24);
- în prompt apar doar ș/ț cu virgulă;
- textul englezesc nu are diacritice românești;
- numerele sunt întregi, fără zecimale și fără separatoare de mii, deci formatul numerelor nu diferă între limbi;
- textele RO și EN conțin exact aceleași numere;
- numele de persoane nu au diacritice și rămân identice în A, B și C;
- instrucțiunea nu conține niciun exemplu de literă (L10).

**Verificarea de mână.** Asistentul a citit câte o instanță din fiecare dintre cele 42 de șabloane, în română și în engleză, și a verificat calculul variantei corecte. Autorul verifică în pilot fiecare verdict (L14) și, înainte de audit, poate citi oricare dintre instanțe (`data/sarcini.json`).

**Ambiguitatea creată de lipsa diacriticelor.** Scriptul `scripts/repere_naive.py` listează cuvintele din tot materialul care devin identice prin eliminarea diacriticelor (de exemplu, *pește/peste*, *pană/până*, *că/ca*, *să/sa*, *ușa/ușă*). Sunt ambiguități obișnuite în scrisul fără diacritice, rezolvate de context. Lista completă e în `rezultate/repere_naive.md`. Niciun răspuns corect nu depinde de o astfel de pereche.

### 3.2 Contaminarea

Sarcinile sunt generate pentru acest experiment, cu nume, numere și combinații aleatoare, deci nu pot apărea în datele de antrenare. Pilotul folosește șabloane separate, ale căror date nu intră în analiză.

### 3.3 Textele văzute de model

Un singur mesaj de utilizator (`scripts/prompturi.py`):

```
{textul sarcinii}

Întrebare: {întrebarea}

Variante:
A) …
B) …
C) …
D) …

Explică pe scurt, în cel mult două propoziții, apoi scrie pe ultimul rând doar cuvântul „RĂSPUNS:” urmat de litera variantei corecte.
```

În C: „Question:”, „Options:” și instrucțiunea *Explain briefly, in at most two sentences, then write on the last line only the word “ANSWER:” followed by the letter of the correct option.* În B, același text ca în A, fără diacritice (inclusiv „RASPUNS:”).

Explicația scurtă e cerută cu un scop: din ea se măsoară limba răspunsului (Q24) și literele ș/ț (Q25). Cerința e aceeași în toate condițiile.

### 3.4 Măsura

**Reușită** înseamnă că litera extrasă din răspuns e litera variantei corecte. Litera se extrage determinist (`scripts/oracol.py`) din **ultima** apariție a marcajului „RĂSPUNS:”, „RASPUNS:”, „RĂSPUNSUL:” sau „ANSWER:” (în orice condiție, cu orice majuscule, cu sau fără bold Markdown, paranteze, punct sau două puncte de lățime dublă), urmat de o literă A–D ca cuvânt separat.

**Categoriile, exclusive, în ordinea aplicării:**

- **trunchiat**: răspunsul s-a oprit la limita de tokeni și nu are marcaj valid;
- **fără format**: niciun marcaj valid;
- **corect** sau **greșit**: după litera extrasă.

„Trunchiat” și „fără format” sunt eșecuri și se numără separat. În plus, se numără toate răspunsurile oprite la limită, chiar dacă au marcaj (L22). Nu se folosește niciun evaluator LLM (L20).

**Măsurile descriptive.**

- *Q24, limba răspunsului:* explicația (fără rândul cu marcajul) se clasifică „română”, „engleză”, „amestec” sau „nedeterminat”, după cuvinte-marcaj care nu există în cealaltă limbă. Clasa e „amestec” dacă ambele limbi au cel puțin 2 marcaje și limba minoritară are cel puțin 20% din ele.
- *Q25:* numărul de litere ș/ț cu virgulă și ş/ţ cu sedilă, plus ă/â/î, în explicație. De aici rezultă și cât de des răspunde modelul cu diacritice când utilizatorul a scris fără (condiția B).
- *Q20:* tokenii promptului (`usage.prompt_tokens`), tokenii răspunsului, durata, viteza și timpul până la primul token (`stats` din răspunsul LM Studio).

### 3.5 Componentele care nu sunt obiectul testului

- **Oracolul (extragerea literei).** E testat pe cazuri-limită (`scripts/test_oracol.py`) și se verifică de mână în pilot (L14). Dacă pilotul arată un format valid nerecunoscut, el se corectează în corectura unică. Un răspuns fără literă recognoscibilă e un eșec al modelului (n-a respectat formatul cerut), nu al instrumentului, dar se raportează separat, pe condiție. Diferența de format între condiții face parte din efect: dacă modelul uită formatul mai des fără diacritice, utilizatorul pierde la fel.
- **Clasificatorul de limbă (Q24).** E un instrument descriptiv, aproximativ; nu intră în verdicte. Autorul verifică clasa pe eșantionul din secțiunea 9.
- Nu există unelte, căutare sau parser de unelte.

### 3.6 Reperele strategiilor naive (L27)

Calculate înainte de audit pe materialul actual (`rezultate/repere_naive.md`). Pe setul principal, în română:

- alegerea la întâmplare: 25%;
- mereu aceeași literă: 25% pentru fiecare literă;
- varianta cea mai lungă: 22,2%;
- cea mai mare valoare numerică: 16,9%;
- cea mai mică valoare: 20,1%;
- prima variantă care apare în text: 25,6%;
- ultima variantă care apare în text: 29,7% (31,6% în engleză);
- singura variantă absentă din text: 24,2%.

Strategia banală cea mai bună ajunge deci la ~30%. Un model care rămâne sub ~35% într-o condiție nu se distinge practic de o strategie banală; el rămâne în analiză, dar se semnalează în raport. Reperele se recalculează pe materialul înghețat (L30).

## 4. Mediul și execuția

### 4.1 Modelele și setările de încărcare

Șapte modele, din trei familii, toate Q4_K_M, de la `lmstudio-community`, varianta Instruct, cu raționamentul oprit (decizia din 2 decembrie 2026):

| Eticheta | ID LM Studio (de confirmat în `/v1/models` la pilot) | Fișier GGUF | Pe disc |
|---|---|---|---|
| M3-3B | `ministral-3-3b-instruct-2512` | Ministral-3-3B-Instruct-2512 | 3,0 GB |
| Q3.5-4B | `qwen3.5-4b` | Qwen3.5-4B | 3,4 GB |
| G4-E4B | `gemma-4-e4b-it` | gemma-4-E4B-it | 6,3 GB |
| M3-8B | `ministral-3-8b-instruct-2512` | Ministral-3-8B-Instruct-2512 | 6,1 GB |
| Q3.5-9B | `qwen3.5-9b` | Qwen3.5-9B | 6,5 GB |
| G4-12B | `gemma-4-12b-it` | gemma-4-12B-it | 7,6 GB |
| G4-26B-A4B | `gemma-4-26b-a4b-it` | gemma-4-26B-A4B-it (MoE, nu QAT) | 18,0 GB |

**Proveniența.** Înainte de pilot, autorul confirmă ID-urile exacte din `/v1/models`; o diferență se corectează în `scripts/comun.py` și nu e o abatere. Înainte de înghețare, autorul consemnează pentru fiecare model calea fișierului încărcat (cu publisher-ul) și SHA-256 al fișierului GGUF, în tabelul de la secțiunea 12 (L05, L06).

**Setările LM Studio** sunt aceleași pentru toate modelele (L23), configurate și verificate pe capturi pe 2 decembrie 2026, salvate ca setări per model:

- LM Studio 0.4.29;
- runtime CPU llama.cpp `llama.cpp-win-x86_64-avx2` 2.84.0;
- Context Length 8192;
- GPU Offload 0;
- CPU Thread Pool Size 8;
- Evaluation Batch Size 512 și Physical Batch Size 512;
- Max Concurrent Predictions 1;
- Unified KV Cache activat, Context Checkpoints 32;
- Engine Override gol;
- Context Overflow „Stop at Limit”;
- „Enable Thinking” oprit la Qwen3.5 și Gemma 4 (Ministral 3 Instruct nu are mod de raționament);
- „Only Keep Last JIT Loaded Model” activ.

**Verificarea automată** (`scripts/ruleaza.py`, `scripts/lmstudio.py`):

- *La începutul fiecărei sesiuni,* autorul confirmă setările de mai sus (Enter = valoarea din protocol), iar codul consemnează răspunsurile `/v1/models` și `/api/v0/models`. Codul citește și `lms runtime ls` (L32). În rularea principală, o abatere declarată sau lipsa runtime-ului din protocol în `lms runtime ls` oprește sesiunea.
- *La începutul fiecărui bloc,* după apelul de încălzire, `/api/v0/models` trebuie să arate modelul `loaded`, Q4_K_M, contextul încărcat 8192 și niciun alt model încărcat (L06).
- *La fiecare apel* (cererile merg pe `/api/v0/chat/completions`), răspunsul trebuie să conțină modelul cerut (L05), runtime-ul `llama.cpp-win-x86_64-avx2` 2.84.0 (L32) și cuantizarea Q4_K_M. Nu trebuie să aibă niciun semn de raționament: `reasoning_content`, `<think>` sau `reasoning_tokens > 0` (L07). Un runtime sau o cuantizare diferită face rularea invalidă și oprește imediat sesiunea. Dacă runtime-ul s-a schimbat, autorul revine cu `lms runtime select` la versiunea din protocol, iar rulările afectate se refac (L32).
- *La fiecare apel, memoria:* codul consemnează încărcarea memoriei fizice (Windows), înainte și după apel.

### 4.2 Eșantionarea și limita de tokeni

- **Decodare lacomă, aceeași pentru toate modelele și condițiile:** `temperature` 0, `top_k` 1, `top_p` 1, `min_p` 0, `repeat_penalty` 1,0, `seed` din plan. Toți parametrii se trimit explicit la fiecare apel (L08).
- **De ce temperatura 0:** comparația e între condiții, pe același model, iar decodarea lacomă face rezultatul repetabil. Pilotul verifică asta (secțiunea 7.2). Dezavantaj declarat: unii producători recomandă eșantionare pentru modul fără raționament, iar decodarea lacomă poate produce bucle. Buclele apar ca răspunsuri trunchiate și se numără (L22).
- **Raționamentul** e oprit; orice semn de raționament face rularea invalidă.
- **Câte rulări pe sarcină:** o rulare pe (model, sarcină, condiție), dacă testul de repetabilitate dă texte identice (secțiunea 7.2).
- **Limita de tokeni:** provizoriu 300 la pilot. Cea finală se fixează după pilot, înainte de înghețare: cel puțin dublul celui mai lung răspuns din pilot, rotunjit în sus la 50, și nu mai puțin de 300 (L22). `raport_pilot.py` o calculează. Contextul de 8192 de tokeni lasă o marjă foarte mare: promptul are câteva sute de tokeni.

### 4.3 Ordinea, blocurile, sesiunile

- Un bloc = un model, în ordinea M3-3B, Q3.5-4B, G4-E4B, M3-8B, Q3.5-9B, G4-12B, G4-26B-A4B (de la mic la mare).
- În fiecare bloc, toate perechile (sarcină, condiție) rulează în ordine amestecată, fixată în plan. Astfel, cele trei condiții rulează în același interval și cu aceeași stare a memoriei de prompt (ghidul LM Studio, punctul 5).
- Modelul se încarcă la prima cerere a blocului (încărcare JIT, cu setările salvate pentru model), iar contextul încărcat se verifică prin API.
- Rularea se poate opri oricând (Ctrl+C sau `--max-rulari`) și se reia automat de unde a rămas, cu aceleași seed-uri (L18). Atenție la QuickEdit din PowerShell: un clic în fereastră pune rularea pe pauză.
- Pe durata blocului G4-26B-A4B nu rulează alte programe mari pe laptop.

### 4.4 Rulările invalide

Erorile de infrastructură se tratează așa:

- *Ce e o rulare invalidă:* o eroare HTTP sau de rețea, o formă greșită a răspunsului, alt model, alt runtime, raționament neașteptat. Aceste rulări se reiau o dată, la finalul blocului, cu același seed.
- *Dacă rămân invalide,* se exclud și se raportează.
- *Peste 5% invalide definitiv* în rularea principală: rezultatul e declarat „afectat de infrastructură”.
- *Două rulări invalide la rând* opresc sesiunea, ca autorul să verifice LM Studio.
- *Greșelile modelului* (literă greșită, format lipsă, răspuns trunchiat) sunt eșecuri, nu rulări invalide.

### 4.5 Regula de oprire

Rularea se încheie la volumul planificat (4.536 de rulări). Nu se adaugă rulări după vederea rezultatelor.

### 4.6 Bugetul de timp

Estimarea dinainte vine din `cuprinsul-memoriei`: generare ~11 tokeni/s la Qwen3.5 4B și ~6,6 la 9B. Din testul autorului: ~10,6 tokeni/s la Gemma 4 26B-A4B. Celelalte modele sunt estimate prin analogie.

Cu un răspuns de ~50–80 de tokeni și un prompt de ~200–350 de tokeni, un apel durează ~6–18 s, în medie ~10 s. Pentru 7 modele:

- **pilotul**: 252 de rulări ≈ 45–60 de minute;
- **repetabilitatea**: 168 de rulări ≈ 30 de minute;
- **rularea principală**: 4.536 de rulări ≈ **12–14 ore**, în mai multe sesiuni.

Pilotul măsoară timpii reali, iar `raport_pilot.py` dă estimarea rulării principale. Ministral 3 14B intră doar dacă timpii din pilot arată că 8 modele încap confortabil în buget. Decizia se ia înainte de înghețare și, dacă e „da”, se aplică și modelului 14B: pilot, repetabilitate și aceleași reguli.

## 5. Volumul și verdictele accesibile

**Simularea** (`scripts/estimare_volum.py`, rezultatul în `rezultate/estimare_volum.txt`), făcută înainte de audit.

*Presupunerile:*

- 7 modele;
- acuratețea în A uniformă între 55% și 90%;
- pe scara logit: efectul șablonului ~ N(0, 1) și efectul sarcinii ~ N(0, 1);
- ieșire deterministă: același prag aleator pe (model, sarcină) în ambele condiții;
- un zgomot propriu fiecărei condiții, care produce sarcini rezolvate într-o condiție și nu în cealaltă (perechi discordante): ~17% din perechi (σ = 1) sau ~24% (σ = 1,5), fără efect real;
- 200 de seturi simulate pe combinație, cu bootstrap pe șabloane și aceleași reguli de verdict.

*Rezultatul, pentru 36 de șabloane (σ = 1; între paranteze, σ = 1,5):*

| Instanțe pe șablon | Sarcini | Lățimea IC95% | Efect real 0 pp: „practic echivalente” | 3 pp: „echivalente” / neconcludent | 5 pp: „lipsa strică” | 8 pp: „lipsa strică” |
|---|---|---|---|---|---|---|
| 4 | 144 | ~5,0 (5,9) pp | 90% (82%) | 38% / 56% (30% / 58%) | 54% (50%) | 99% (97%) |
| **6** | **216** | **~4,1 (4,8) pp** | **100% (96%)** | **48% / 49% (44% / 48%)** | **56% (45%)** | **100% (99%)** |
| 8 | 288 | ~3,6 (4,2) pp | 100% (98%) | 52% / 46% (42% / 54%) | 57% (54%) | 100% (99%) |

**Ce verdicte sunt accesibile la volumul ales (6 instanțe, 216 sarcini).**

- Dacă diacriticele nu contează, verdictul „practic echivalente” apare aproape sigur.
- Dacă lipsa lor costă 8 pp sau mai mult, verdictul „lipsa diacriticelor strică” apare aproape sigur.
- La un efect real de 3–5 pp (în jurul pragului), verdictul e de multe ori „neconcludent”. Asta ține de regula de verdict (un efect aflat chiar la prag nu poate fi clasat sigur de nicio parte a lui), nu doar de volum: de la 6 la 8 instanțe câștigul e de câteva puncte, cu ~4,5 ore de rulare în plus.

**De ce nu se mărește volumul (L26).** Volumul se poate mări ieftin doar prin instanțe. Instanțele aceluiași șablon sunt corelate, iar simularea arată un câștig mic de la 6 la 8. Mărirea efectivă ar cere șabloane noi, adică material nou scris și verificat, ceea ce nu e ieftin. Volumul rămâne 36 × 6. Simularea se refolosește după pilot, cu discordanța măsurată (`raport_pilot.py` dă acuratețea pe condiție). Dacă discordanța reală e mult peste 24%, autorul poate decide, **înainte de înghețare**, să mărească numărul de instanțe (de exemplu, la 8). Decizia se consemnează în secțiunea 12.

Pentru A − C, simularea e aceeași; efectul așteptat poate fi mai mare.

## 6. Analiza și regulile de decizie

Analiza e scrisă dinainte (`scripts/analiza.py`), înghețată și executată o singură dată.

### 6.1 Statistica

- Pentru fiecare model și fiecare comparație (A − B, A − C): diferența de acuratețe, în puncte procentuale, pe perechile (sarcină) valide în ambele condiții.
- **Estimarea comună:** media neponderată a celor 7 diferențe.
- **Intervalul de încredere 95%:** percentilele 2,5 și 97,5 din 10.000 de eșantioane bootstrap pe șabloane (seed 20261203), aceleași pentru estimarea comună și pentru estimările pe model.

### 6.2 Regulile de verdict

Se aplică în ordine, simetric, cu pragul de relevanță practică de **5 pp**:

1. dacă intervalul e în întregime între −5 și +5 pp → **„practic echivalente”**;
2. altfel, dacă limita inferioară e peste 0 și estimarea e ≥ 5 pp → **prima condiție e mai bună** (A − B: „lipsa diacriticelor strică”; A − C: „româna e mai bună”);
3. altfel, dacă limita superioară e sub 0 și estimarea e ≤ −5 pp → **a doua condiție e mai bună** (A − B: „fără diacritice e mai bine”; A − C: „engleza e mai bună”);
4. altfel → **„neconcludent”**.

**Ce dovadă ar produce verdictul opus.** Pentru „lipsa diacriticelor strică” trebuie ca intervalul să stea peste 0 cu estimarea de cel puțin 5 pp. Pentru „practic echivalente” trebuie ca intervalul să rămână între −5 și +5. Aceeași dovadă, în oglindă, ar produce „fără diacritice e mai bine”.

O diferență mică, dar sigur diferită de zero (de exemplu, +2 pp, cu intervalul [+0,5; +3,5]), primește verdictul „practic echivalente”. Raportul o descrie însă ca diferență detectabilă, sub pragul practic.

### 6.3 Regulile de excludere

- O rulare invalidă definitiv (după reluare) scoate sarcina din comparațiile care o folosesc, numai pentru acel model.
- Nimic altceva nu se exclude: nici răspunsurile fără format, nici cele trunchiate, nici modelele cu acuratețe mică.
- Regula de excludere a modelului Gemma 4 26B-A4B (secțiunea 7.4) se aplică doar după pilot, înainte de înghețare. Dacă modelul iese, verdictul comun e media pe 6 modele, iar raportul o spune.
- Alte reguli de excludere nu se pot adăuga după vederea datelor.

### 6.4 Ce e exploratoriu

Sunt exploratorii și se marchează ca atare în raport:

- diferențele pe tip de sarcină;
- orice comparație între modele;
- legătura dintre tokeni și acuratețe;
- orice analiză nescrisă aici.

Măsurile Q20, Q24 și Q25 sunt descriptive.

## 7. Pilot, repetabilitate, corectura unică, mini-pilot

### 7.1 Pilotul

**Volumul.** 12 sarcini din 6 șabloane separate × 3 condiții × 7 modele = 252 de rulări. Datele nu intră în analiză.

**Raportul pilotului** (`scripts/raport_pilot.py --faza pilot`) dă:

- tipurile de rezultat pe model și condiție (corect, greșit, fără format, trunchiat), nu doar scorul (L11);
- numărul de răspunsuri trunchiate (L22);
- cel mai lung răspuns, în tokeni și caractere;
- durata medie și maximă, viteza și timpul până la primul token;
- memoria maximă;
- tokenii promptului pe condiție;
- limba răspunsului și literele ș/ț;
- limita de tokeni recomandată;
- estimarea duratei rulării principale.

**Verificarea de mână.** Fiecare verdict al oracolului din pilot se verifică de mână în `rezultate/pilot/verdicte_pilot.csv` (L14).

### 7.2 Repetabilitatea (partea din Q23 care contează pentru protocol)

**Faza `repetabilitate`.** Pentru fiecare model se iau 4 sarcini ale pilotului × 3 condiții, cu aceleași setări și același seed ca în pilot. Fiecare cerere se trimite de două ori la rând, într-o sesiune ulterioară pilotului: **r1** după o cerere diferită, **r2** imediat după r1 (promptul întreg e deja în memoria de prompt). Comparația se face cu textul din pilot (**P**), obținut după încărcarea modelului. Fiecare bloc reîncarcă modelul, deci P și r1 sunt și o comparație „după reîncărcare”.

**Regula, fixată dinainte:**

- dacă P = r1 = r2 la toate cererile, E1 rulează o dată pe (model, sarcină, condiție), iar argumentul se documentează în raport;
- dacă textele diferă la cel puțin o cerere, se compară literele. Dacă literele diferă la cel mult 2 din cele 84 de cereri, E1 rulează tot o dată, iar variabilitatea măsurată se declară ca limită;
- dacă literele diferă la mai mult de 2 cereri, rularea principală se face de două ori. Fiecare (model, sarcină, condiție) se scorează ca medie a celor două rulări (0, 0,5 sau 1). Planul se dublează înainte de înghețare, iar bugetul de timp se reevaluează cu autorul. Dublarea planului și scorarea pe medie se implementează în corectura unică (7.5), cu teste, și se consemnează în secțiunea 12. Codul actual presupune o singură rulare.

### 7.3 Criteriul de plafon și de podea

**Plafonul.** Dacă cel puțin 5 dintre cele 7 modele au în pilot o acuratețe de cel puțin 95% atât în A, cât și în B, sarcinile sunt prea ușoare ca să arate o pierdere. Decizia, fixată dinainte, e să nu se caute material mai greu până trece pragul (L02). E1 rulează așa cum e, iar raportul spune explicit că rezultatul se aplică doar sarcinilor ușoare de acest tip.

**Podeaua.** Un model sub ~35% în A în pilot (aproape de strategiile banale) rămâne în experiment, dar se semnalează. Rezultatele lui pe model nu se interpretează.

### 7.4 Regula de excludere pentru Gemma 4 26B-A4B (fixată pe 2 decembrie 2026)

Gemma 4 26B-A4B **iese din E1**, iar E1 continuă cu 6 modele, dacă în pilot (cu setările finale și cu sarcinile pilotului):

- memoria trece de 92%;
- discul lucrează intens (observat de autor în Task Manager);
- sau viteza medie scade sub ~5 tokeni/s.

`raport_pilot.py` evaluează automat memoria și viteza. Discul îl consemnează autorul. Decizia se ia înainte de înghețare și se trece în secțiunea 12.

### 7.5 Corectura unică și mini-pilotul

**O singură corectură după pilot (L01).** Poate atinge:

- oracolul (forme valide de marcaj nerecunoscute);
- limita de tokeni (fixată după regula din 4.2);
- ID-urile modelelor;
- formularea instrucțiunii, dacă pilotul arată o problemă sistematică de format;
- o sarcină din setul principal cu o greșeală de conținut găsită la audit (se corectează șablonul, nu se înlocuiește).

Nu poate atinge condițiile, măsura, regulile de decizie sau volumul (cu excepția deciziei din secțiunea 5).

**Mini-pilotul.** Dacă corectura atinge un text văzut de model (instrucțiunea sau sarcinile pilotului), urmează un mini-pilot (`--faza minipilot`, aceleași 12 sarcini, seed-uri proprii).

**Pragul de „schimbare mare”, fixat dinainte:** o diferență de cel puțin 15 pp față de pilot în rata de răspunsuri fără format sau în acuratețe, la oricare model și condiție. O schimbare mare se raportează ca efect al formulării (L11). Nu se face o a doua corectură.

## 8. Înghețarea

**Pașii:**

1. Autorul rulează `python scripts/ingheata.py` din clona repo-ului de pe laptop (L28).
2. Scriptul verifică faptul că sarcinile și planurile sunt exact cele produse de generatoare.
3. Trece antetul acestui protocol la „înghețat, tag `v1.0-inghetat`” (L24).
4. Scrie manifestul SHA-256 (`scripts/SHA256SUMS`) al protocolului, al scripturilor, al sarcinilor, al planurilor și al listei de seed-uri anterioare.
5. Urmează commitul, push-ul și tagul Git `v1.0-inghetat` pe acel commit, **înainte de prima rulare principală**. Cine execută pașii tehnici nu contează, dacă autorul i-a aprobat.

**Verificarea la pornire.** Rularea principală și analiza verifică manifestul la pornire și refuză orice diferență (L09).

**Eroare descoperită după înghețare.**

- *Dacă invalidează date* (cod, oracol, infrastructură, runtime): rularea se oprește, eroarea se documentează și se corectează, se pune un tag nou (`v1.1-…`), iar rulările afectate se refac. Totul se raportează ca abatere.
- *Dacă nu invalidează date:* rămâne limită și se raportează.

## 9. După rulare

**9.1 Validarea umană.** `analiza.py` scrie `rezultate/principal/esantion_validare.csv`: un eșantion declarat aici, de 5 răspunsuri pe model și condiție (105 răspunsuri), ales cu seed fix (20261204). Autorul citește fiecare răspuns alături de verdictul oracolului și de clasa de limbă, notează acordul, iar rezultatul se consemnează în raport.

**9.2 Abaterile.** O abatere e o schimbare față de *ce* sau *când* prevedea protocolul (condiții, date, cod, ordinea etapelor, analize). Se raportează într-un tabel: abaterea, motivul, momentul, efectul. Pașii tehnici executați de altcineva, cu aprobarea autorului, nu sunt abateri.

**9.3 Raportul** urmează `standarde/raport_model.md`. Cifrele se recalculează cu scripturi pe materialul înghețat și pe jurnalele finale (L30). Raportul trece printr-o evaluare independentă (L31).

## 10. Replicarea

Nu e planificată. O replicare (de exemplu, cu alte modele, cu textul cu sedilă sau cu promptul de sistem în engleză) s-ar face doar dacă e decisă dinainte, cu material nou, cu volumul fixat din simulare și cu toate verdictele acceptate ca publicabile. Nu se face doar pentru că rezultatul a fost neconcludent (L02).

## 11. Limite cunoscute dinainte

1. **Sarcini scurte, cu alegere multiplă.** Rezultatul nu se transferă automat la text lung, conversații sau generare liberă. Șabloanele generate seamănă între ele, iar bootstrapul pe șabloane ține cont de asta, dar numărul de șabloane (36) limitează generalizarea.
2. **„Fără diacritice” înseamnă eliminarea sistematică a tuturor diacriticelor.** Scrisul real amestecă adesea cuvinte cu și fără diacritice sau folosește sedila. Aceste variante nu sunt testate.
3. **A − C e o comparație „ca întreg”.** Traducerea paralelă poate schimba ușor dificultatea, deși numerele, numele și variantele sunt identice. A − C e un reper, nu o măsură curată a limbii.
4. **Decodarea lacomă** (temperatura 0) diferă de setările recomandate de unii producători. Acuratețea absolută poate fi alta cu eșantionare; comparația dintre condiții e cea care contează.
5. **Instrucțiunea cere o explicație înainte de literă.** Explicația poate ajuta modelele să rezolve calculele. Efectul e același în toate condițiile, dar acuratețea absolută ține de această cerință.
6. **Fără prompt de sistem.** Utilizarea reală are adesea un prompt de sistem, eventual în altă limbă (Q35 nu e testată).
7. **Măsurile de limbă și de litere sunt aproximative.** Clasificatorul de limbă folosește cuvinte-marcaj. Se validează pe eșantionul din 9.1 și nu intră în verdicte.
8. **Un singur laptop, un singur runtime, o singură cuantizare.** Timpii sunt specifici laptopului autorului (Ryzen 7 5825U, 32 GB RAM, fără placă video dedicată).
9. **Șabloanele și verificarea lor de conținut** au fost scrise cu asistență AI. Erorile de conținut se caută la audit și în pilot; o eroare rămasă afectează în mod egal toate condițiile.

## 12. Decizii confirmate de autor

**Luate înainte de pornire** (`triere-cercetare`, nota E1, 2 decembrie 2026):

- E1 e primul experiment; repetabilitatea din Q23 se verifică în pilotul E1.
- Nu intră în E1: cuantizarea (Q03), brațul prin API, condiția cu sedilă în prompt (Q25 rămâne doar numărare), promptul de sistem în engleză (Q35).
- Modelele: cele 7 din tabelul de la 4.1, toate Q4_K_M, `lmstudio-community`, Instruct, raționament oprit. Ministral 3 14B doar dacă timpii din pilot permit.
- Setările LM Studio din 4.1, aceleași pentru toate modelele; codul trimite explicit eșantionarea, cu penalizarea repetiției 1,0.
- Versiunea runtime-ului se citește, nu se declară (L32).
- Regula de excludere pentru Gemma 4 26B-A4B (7.4).
- Repo privat cât timp se lucrează, public la final; numele `romana-fara-diacritice`.

**Aprobate la pornirea experimentului** (2 decembrie 2026):

- Întrebarea: A − B principală, A − C reper confirmator; pragul ±5 pp, simetric.
- Sarcinile: alegere multiplă, scrise de la zero în paralel RO/EN; B obținut prin eliminarea automată a diacriticelor.
- Verdictul principal: comun, pe media celor 7 modele; estimările pe model sunt descriptive; volumul se fixează prin simulare.

**Propuse în acest protocol, de confirmat de autor după audit, înainte de înghețare:**

- un singur mesaj de utilizator, fără prompt de sistem; explicația scurtă cerută înaintea literei (3.3);
- decodarea lacomă (temperatura 0, `top_k` 1) pentru toate modelele (4.2);
- 36 de șabloane × 6 instanțe; bootstrap pe șabloane (2, 5);
- regula de repetabilitate (7.2), criteriul de plafon și de podea (7.3), pragul mini-pilotului de 15 pp (7.5);
- eșantionul de validare umană de 105 răspunsuri (9.1).

**De completat după pilot, înainte de înghețare:**

| Decizie | Valoare |
|---|---|
| ID-urile modelelor (din `/v1/models`) | |
| Calea și SHA-256 ale fiecărui fișier GGUF | |
| Limita finală de tokeni | |
| Rezultatul repetabilității și numărul de rulări pe sarcină | |
| Gemma 4 26B-A4B: rămâne / iese (memorie, disc, viteză) | |
| Ministral 3 14B: intră / nu intră | |
| Numărul de instanțe pe șablon (6, dacă nu se decide altfel, secțiunea 5) | |
| Corectura unică: ce s-a schimbat; mini-pilot da/nu | |

## 13. Verificări din lecții

| Lecția (regula de protocol) | Unde e aplicată |
|---|---|
| L01 — un audit, un pilot, o corectură | Procesul (README), 7.5 |
| L02 — fără căutare de material până trece pragul | 7.3, 10 |
| L03 — întrebarea clară înainte de design | 1 |
| L04 — fără documente de stare separate | antetul „Stare”, structura repo-ului |
| L11 — tipurile de eșec în pilot; mini-pilot cu prag fixat | 7.1, 7.5 |
| L12 — o singură diferență între condiții | 2 (A–B verificat caracter cu caracter; A–C „ca întreg”) |
| L13 — ipotezele nu s-au născut pe aceste sarcini; pilot pe șabloane separate | 1, 3.1, 3.2 |
| L14 — verdictele oracolului verificate de mână în pilot | 3.5, 7.1 |
| L19, L30, L31 — afirmații, cifre recalculate, evaluare independentă | 9.3 |
| L20 — scorare deterministă, fără evaluator LLM | 3.4 |
| L21, L26 — simularea volumului; de ce nu se mărește | 5 |
| L22 — limita de tokeni după pilot; trunchierile numărate | 3.4, 4.2 |
| L23 — toate setările de încărcare fixate și consemnate | 4.1 |
| L24 — antetul trecut la „înghețat” înainte de manifest | 8 |
| L25 — componentele care nu sunt obiectul testului | 3.5 |
| L27 — repere naive înainte de audit | 3.6 |
| L28 — folderul de pe laptop e o clonă a repo-ului | 8, README |
| L32 — runtime-ul citit, nu declarat | 4.1 |

Regulile tehnice (L05–L10, L15–L18) sunt verificate de testele din `scripts/` (`standarde/cerinte_cod.md`).
