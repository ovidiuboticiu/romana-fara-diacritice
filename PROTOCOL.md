# Protocol — Româna fără diacritice (E1)

**Stare:** proiect; auditul pre-execuție (Codex și ChatGPT, commit `d93dd1a`), pilotul și testul de repetabilitate au fost făcute, iar corectura unică după pilot e aplicată (secțiunea 12). Urmează completarea secțiunii 12 de către autor și înghețarea.

Experimentul E1 din `triere-cercetare` (Q01 + Q02, cu măsurile secundare Q20, Q24 și Q25). Protocolul urmează `standarde/protocol_model.md`. Regulile tehnice pentru cod sunt în `standarde/cerinte_cod.md` și se verifică prin teste (`scripts/test_*.py`), deci nu se repetă aici. Până la înghețare, acest document este un proiect de preînregistrare. Trierea auditului e în secțiunea 12.

---

## 1. Întrebarea

**Întrebarea, într-o propoziție (C01).** La modelele locale mici (3–26B, Q4_K_M, rulate pe procesor), se schimbă rata răspunsurilor cu literă corectă, extrasă automat, la sarcini scurte cu alegere multiplă, când eliminăm diacriticele din mesajul în română?

Măsura cuprinde atât rezolvarea, cât și producerea unei ieșiri pe care oracolul o poate citi. Nu măsoară separat „înțelegerea limbii” (secțiunea 3.4).

**Ipotezele.**

- *Principală (Q01, confirmatorie):* diferența A − B (cu diacritice − fără diacritice), mediată pe modelele din planul principal.
- *Secundară (Q02, confirmatorie, ca reper):* diferența A − C (versiunea română cu diacritice − versiunea engleză a acelorași cereri), mediată pe aceleași modele.
- *Exploratorii:* diferențele pe fiecare model; diferențele pe tip de sarcină.
- *Descriptive, din aceleași răspunsuri:*
  - tokenii și timpul pe procesor în fiecare condiție (Q20);
  - limba răspunsului (Q24);
  - literele ș/ț cu virgulă sau cu sedilă și prezența diacriticelor (Q25);
  - rata literelor recunoscute și acuratețea printre ele (C01, diagnostic).

**Ce rezultat ar susține fiecare răspuns.** Pragul de relevanță practică e de 5 puncte procentuale (pp) și e simetric (regulile complete în secțiunea 6.2; C07):

| Rezultat (A − B) | Răspunsul |
|---|---|
| intervalul de încredere 95% e strict între −5 și +5 pp | **practic echivalente**: diferența medie e compatibilă doar cu efecte sub marja practică |
| intervalul e strict peste 0, iar estimarea e ≥ 5 pp | **diferență detectabilă, estimată la ≥ 5 pp în favoarea textului cu diacritice** |
| intervalul e strict sub 0, iar estimarea e ≤ −5 pp | **diferență detectabilă, estimată la ≥ 5 pp în favoarea textului fără diacritice** |
| orice altceva | **neconcludent** |

Regula de superioritate nu demonstrează că efectul real depășește 5 pp. Arată o diferență sigur diferită de zero, a cărei estimare atinge pragul. De exemplu, +5,2 pp cu intervalul [+0,3; +10,1] primește a doua etichetă, deși datele sunt compatibile și cu o pierdere sub 5 pp. Pentru A − C se aplică aceleași reguli, cu „versiunea românească” și „versiunea englezească”.

**Ce decizie practică s-ar schimba.**

- Cine scrie unui model local în română află dacă, la acest tip de cereri și pe aceste modele, își poate omite diacriticele fără pierdere.
- Dacă pierderea e mare, are o opțiune: refacerea automată a diacriticelor înainte de trimitere.
- Reperul A − C arată dacă versiunea englezească a acelorași cereri iese mai bine.
- Rezultatele pe model (descriptive) arată ce model se descurcă mai bine și costul românei în timp.

**Cui îi folosește.** Celor care folosesc asistenți locali (LM Studio, Ollama și altele) în română, pe laptopuri fără placă video, și celor care construiesc aplicații pentru utilizatori români și decid dacă normalizează textul.

**Ce nu testează experimentul.**

- Textul cu diacritice greșite sau amestecate (sedila în prompt); cuantizarea (Q03); modelele prin API; promptul de sistem în engleză (Q35).
- Sarcinile în care lipsa diacriticelor schimbă sensul pentru un om.
- Textul lung, conversațiile cu mai multe mesaje, generarea liberă.
- Un efect pur al limbii: A − C compară două cereri complete (secțiunea 2).
- Populația tuturor modelelor locale: inferența privește acest set fix de modele (C06, C12).

**Ce știe autorul dinainte.**

- Nu are date proprii despre diacritice. NoveltyGate (29–30 noiembrie 2026) n-a găsit un studiu despre asistenții generativi locali. Toma și Popescu (2026) au testat doar modele de tip codificator, ajustate, pe sarcini clasice.
- Comparațiile română/engleză din literatură se contrazic (Q02). Româna costă mai mulți tokeni (Q20).
- În `cuprinsul-memoriei`, Qwen3.5 4B și 9B au lucrat în română fără probleme vizibile, dar fără comparație.
- Sarcinile E1 sunt noi și n-au fost văzute de niciun model înainte de pilot. Ipotezele nu s-au născut pe ele (L13).

## 2. Design

**Condițiile.** Fiecare sarcină e trimisă fiecărui model în trei condiții, ca un singur mesaj de utilizator, fără prompt de sistem explicit:

- **A** — sarcina și instrucțiunea în română, cu diacritice (ș, ț cu virgulă);
- **B** — exact textul lui A, din care codul elimină toate diacriticele (ă, â → a; î → i; ș → s; ț → t; la fel majusculele), inclusiv din instrucțiune și din marcajul răspunsului;
- **C** — aceeași sarcină și aceeași instrucțiune, scrise în paralel în engleză.

„Fără prompt de sistem explicit” nu înseamnă prompt brut: LM Studio aplică șablonul de chat al fiecărui model (C05). Șablonul efectiv se consemnează la pilot (secțiunea 12).

**Ce diferă între condiții.** Între A și B diferă doar prezența diacriticelor. B se obține prin cod din A, iar un test verifică, caracter cu caracter, că nu diferă nimic altceva (L12). Efectul total A − B poate trece prin mai multe căi (C02), toate parte din intervenția studiată:

- tokenizarea;
- dezambiguizarea cuvintelor;
- urmărirea instrucțiunii;
- calitatea explicației.

Între A și C diferă limba, deci totul: limba sarcinii, a instrucțiunii, marcajul („RĂSPUNS:” / „ANSWER:”) și realizarea lingvistică a traducerii (de exemplu, „ciorbă de perișoare” / „meatball sour soup”). A − C compară **versiunile românești și englezești ale acestor cereri**, nu limba română cu limba engleză în general (C03). Numerele, numele, faptele, operațiile, distractorii și ordinea variantelor sunt identice.

**Comparațiile.**

- Principală, confirmatorie: A − B, verdict comun.
- Secundară, confirmatorie: A − C, verdict comun.
- Descriptive, fără verdict confirmator: A − B și A − C pe fiecare model, raportate fără corecție pentru comparații multiple; diferențele pe tip de sarcină (exploratorii); măsurile descriptive din secțiunea 1.

**Comparațiile multiple.** Fiecare dintre cele două comparații confirmatorii are un singur verdict comun: media neponderată a diferenței fiecărui model din planul principal. Cele două comparații răspund la întrebări diferite (Q01, Q02), deci au câte un interval marginal de 95%, fără a pretinde acoperire simultană de 95%.

**Ce înseamnă media comună (C12).** Media comună privește setul fix de modele. Nu reprezintă un model anume și nu spune că fiecare model se comportă la fel: trei modele cu +10 pp și trei cu −10 pp pot da media 0. De aceea, efectele pe fiecare model se prezintă obligatoriu lângă medie, ca descriptive.

**Unitatea de analiză** este perechea (model, sarcină) în cele două condiții comparate. **Unitatea de bootstrap este șablonul** (36 în setul principal). Bootstrapul e **stratificat pe tip** (C06): fiecare replică trage, cu înlocuire, câte 12 șabloane din fiecare tip, deci ponderea tipurilor rămâne cea din design. Un șablon tras își păstrează toate sarcinile, pentru toate modelele deodată.

**Generalizarea.** Inferența e condiționată de modelele alese și de familiile de sarcini construite. Șabloanele sunt construite intenționat, nu extrase la întâmplare din cererile utilizatorilor.

**Seed-urile.** Seed-ul depinde doar de (fază, sarcină) și e același în toate condițiile și la toate modelele (`scripts/plan.py`).

## 3. Material, sarcini și măsură

### 3.1 Sarcinile

**Tipurile.** Întrebări cu alegere multiplă (4 variante, A–D), din viața de zi cu zi, de trei tipuri, câte 12 șabloane pe tip:

- **calcul:** rest, chirie împărțită, ora sosirii, rețetă scalată, reducere, rate, benzină, economii, vârste, ore plătite, parcare, cutii;
- **extragere:** program, anunț, e-mail, orar, meniu, listă, regulament, mesaj de la curier, prognoză, date de expirare, programări;
- **înțelegere:** condițiile unei reduceri, retur, ordinea evenimentelor, rude, comparații, pașii unor instrucțiuni, acces într-o clădire, cauza reală, excepția, poziția, restricții alimentare, ziua comună.

**Construcția.** Fiecare șablon (`scripts/sabloane.py`) generează, cu seed fix, o sarcină scrisă în paralel în română și în engleză. Varianta corectă se calculează, nu se scrie de mână.

**Volumul.**

- **Setul principal:** 36 de șabloane × 6 instanțe = **216 sarcini**, adică 216 × 3 condiții × 7 modele = **4.536 de rulări**; după ieșirea lui Gemma 4 26B-A4B (secțiunea 12), 6 modele și **3.888 de rulări**.
- **Setul pilotului:** 6 șabloane separate × 2 instanțe = 12 sarcini (252 de rulări).

**Corecturile de material după audit**, înainte ca vreun model să vadă sarcinile (C10, C03):

- *Ordinea în text variază la 7 șabloane.* Informația corectă nu mai stă mereu pe aceeași poziție în text: ziua nouă (E03), cauza reală (I08), primul eveniment (I03, în trei ordini), etajul (E02), limita de timp (E08), mătușa (I04) și limita bagajului de mână (E14).
- *Distractori corectați la 5 șabloane.* La C06, C09, C10, E14 și I07, varianta corectă nu mai e sistematic cea mai mare, cea mai mică sau cea mai lungă.
- *Gramatică:* numeralele urmate de „de” sunt corectate peste tot (de exemplu, „105 minute”, „15 minute”).
- *Traducere:* „sour cream” pentru „smântână” și „walnuts” consecvent pentru „nuci” (I11); „cleaning break of N minutes” (E08), ca varianta să apară literal și în engleză.

**Regulile verificate automat** (`scripts/test_date.py`):

- fișierele sunt exact cele produse de generator;
- șabloanele pilotului nu apar în setul principal;
- textele sunt unice;
- cele 4 variante sunt distincte în fiecare limbă și după eliminarea diacriticelor;
- litera corectă e distribuită egal pe A–D (54/54/54/54);
- B diferă de A doar prin diacritice;
- fiecare sarcină are cel puțin 8 diacritice în A (minimum real: 17, mediana 24);
- în prompt apar doar ș/ț cu virgulă, iar textul englezesc nu are diacritice românești;
- numerele sunt întregi, fără zecimale și fără separatoare de mii, și aceleași în RO și EN;
- numele de persoane nu au diacritice;
- instrucțiunea nu conține niciun exemplu de literă (L10).

**Verificarea de mână.**

- Asistentul a citit câte o instanță din fiecare dintre cele 42 de șabloane, în română și în engleză.
- Auditorii au recalculat independent cheile a 84 de instanțe (Codex: instanțele 1 și 2 ale fiecărui șablon), toate corecte, și au examinat alte 72 (ChatGPT).
- Înainte de înghețare, autorul citește `rezultate/material_B_de_citit.md` (câte o instanță din fiecare șablon, exact cum o vede modelul în B), **ca text autonom**. Confirmă că varianta corectă e aceeași și că nu devin apărabile mai multe variante (C02). Corectează doar ambiguitățile care schimbă răspunsul. Ambiguitățile rezolvabile din context rămân: fac parte din intervenția studiată.

**Cuvintele care devin identice prin eliminarea diacriticelor** (de exemplu, *pește/peste*, *pană/până*, *că/ca*) sunt listate în `rezultate/repere_naive.md`. Lista cuprinde doar formele prezente efectiv în material, nu toate interpretările posibile ale unui cuvânt fără diacritice. Absența unui cuvânt din listă nu dovedește lipsa ambiguității.

### 3.2 Contaminarea

Sarcinile sunt generate pentru acest experiment, cu nume, numere și combinații aleatoare. Asta reduce riscul contaminării exacte, dar nu putem exclude suprapuneri cu texte similare din datele de antrenare (C12). Pilotul folosește șabloane separate, ale căror date nu intră în analiză.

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

În C: „Question:”, „Options:” și *Explain briefly, in at most two sentences, then write on the last line only the word “ANSWER:” followed by the letter of the correct option.* În B: textul lui A, fără diacritice.

Explicația scurtă permite măsurile Q24 și Q25. Cerința e aceeași în toate condițiile, dar efectul ei asupra performanței poate diferi între condiții (C04). Efectul A − B poate apărea și la generarea explicației, nu doar la înțelegerea cererii. E un mecanism posibil al efectului total, nu o confundare.

### 3.4 Măsura

**Reușită** înseamnă că litera extrasă automat din răspuns e litera variantei corecte (`scripts/oracol.py`, după corectura Codex 6).

**Cum se extrage litera:**

- Textul se normalizează la NFC doar pentru evaluare; textul brut rămâne neschimbat în jurnal.
- **Decide ultimul marcaj** „RĂSPUNS:”, „RASPUNS:”, „RĂSPUNSUL:” sau „ANSWER:” din răspuns, în orice condiție. Marcajul trebuie să fie cuvânt separat (nu „NONANSWER:”), cu orice majuscule, cu sau fără bold Markdown.
- După ultimul marcaj trebuie să urmeze o singură literă A–D, eventual în paranteze, urmată de punct, paranteză sau text. Minuscula e acceptată doar urmată de sfârșit de rând sau de punctuație, ca „Răspuns: a doua variantă” să nu fie citit ca A.
- Dacă după ultimul marcaj urmează altceva, răspunsul e „fără format”, chiar dacă un marcaj anterior avea o literă validă. Exemple: o literă E, nimic, două litere de tipul „A/B”, „A sau B”, „C, D”.

**Categoriile, exclusive, în ordinea aplicării:**

- **trunchiat:** răspunsul s-a oprit la limita de tokeni și nu are literă validă;
- **fără format:** nicio literă validă după ultimul marcaj (sau niciun marcaj);
- **corect** sau **greșit:** după litera extrasă.

„Trunchiat” și „fără format” sunt eșecuri și se numără separat. În plus se numără toate răspunsurile oprite la limită (L22). Nu se folosește niciun evaluator LLM (L20). Oracolul nu se schimbă după vederea rezultatelor principale.

**Ce măsoară scorul (C01).** Scorul măsoară rezolvarea împreună cu producerea unei ieșiri pe care oracolul o poate citi:

- un model care calculează corect, dar nu scrie marcajul, primește 0;
- un model care explică greșit, dar scrie litera corectă, primește 1.

Pentru fiecare condiție se raportează separat, ca diagnostic: rata literelor recunoscute, acuratețea printre literele recunoscute și cele patru categorii. Acuratețea printre cele recunoscute nu e un verdict nou, pentru că selecția răspunsurilor cu literă poate depinde de condiție.

**Măsurile descriptive.**

- *Q24:* limba explicației (fără rândul cu marcajul): „română”, „engleză”, „amestec” sau „nedeterminat”, după cuvinte-marcaj care nu există în cealaltă limbă. Clasa e „amestec” dacă ambele limbi au cel puțin 2 marcaje și limba minoritară are cel puțin 20% din ele.
- *Q25:* literele ș/ț cu virgulă și ş/ţ cu sedilă, plus ă/â/î, în explicație.
- *Q20:* tokenii promptului și ai răspunsului, durata, viteza și timpul până la primul token.

### 3.5 Componentele care nu sunt obiectul testului

- **Oracolul** e testat pe cazuri-limită (`scripts/test_oracol.py`) și se verifică de mână în pilot (L14). Diferența de format între condiții face parte din efectul măsurat: dacă modelul uită formatul mai des fără diacritice, utilizatorul pierde la fel. De aceea, categoriile se raportează pe condiție.
- **Clasificatorul de limbă** e aproximativ, nu intră în verdicte și se verifică pe eșantionul din secțiunea 9.1.
- **Răspunsurile API incomplete** sunt erori de infrastructură, nu greșeli ale modelului (Codex 5): fără conținut, fără motiv de oprire recunoscut, fără contoare de tokeni valide sau cu câmpuri de raționament de tip neașteptat. Un text gol, cu structură validă, e un răspuns al modelului (fără format).

### 3.6 Reperele strategiilor naive (L27, C10)

Calculate pe materialul actual (`rezultate/repere_naive.md`), pe A, B și C separat, pe tip și pe șablon. Strategiile caută literal varianta în text; când nu se aplică, ghicesc (25%). Nu sunt limite superioare ale tuturor strategiilor superficiale.

**Pe setul principal** (A și B; C între paranteze, unde diferă):

- la întâmplare și „mereu aceeași literă”: 25%;
- prima variantă din text: 28,2%;
- ultima variantă din text: 25,5%;
- cea mai lungă: 20,8% (24,5%);
- cea mai mare / cea mai mică valoare: 14,6% / 15,0%.

**Pe tip,** cea mai bună strategie banală atinge 27,8% (calcul), 34,7% (extragere) și 30,6% (înțelegere).

**Verificarea sistematică:** 300 de instanțe noi pe fiecare șablon, cu variante amestecate. Nicio strategie de conținut nu mai rezolvă un șablon întreg. La 7 șabloane (E02, E03, E08, I04, I05, I08, E14), o strategie de poziție atinge 45–57%, deoarece informația corectă e la început sau la sfârșit în aproximativ jumătate din instanțe. Acesta e un rest declarat ca limită (secțiunea 11). Sarcinile nu se elimină.

**Pragul de 35%** (secțiunea 7.3) e un semnal orientativ, nu un test statistic al înțelegerii. Reperele se recalculează pe materialul înghețat (L30).

## 4. Mediul și execuția

### 4.1 Modelele și setările de încărcare

Șapte modele, din trei familii, toate Q4_K_M, de la `lmstudio-community`, varianta Instruct, cu raționamentul oprit:

| Eticheta | ID LM Studio (de confirmat în `/v1/models` la pilot) | Fișier GGUF | Pe disc |
|---|---|---|---|
| M3-3B | `ministral-3-3b-instruct-2512` | Ministral-3-3B-Instruct-2512 | 3,0 GB |
| Q3.5-4B | `qwen3.5-4b` | Qwen3.5-4B | 3,4 GB |
| G4-E4B | `gemma-4-e4b-it` | gemma-4-E4B-it | 6,3 GB |
| M3-8B | `ministral-3-8b-instruct-2512` | Ministral-3-8B-Instruct-2512 | 6,1 GB |
| Q3.5-9B | `qwen3.5-9b` | Qwen3.5-9B | 6,5 GB |
| G4-12B | `gemma-4-12b-it` | gemma-4-12B-it | 7,6 GB |
| G4-26B-A4B | `gemma-4-26b-a4b-it` | gemma-4-26B-A4B-it (MoE, nu QAT) | 18,0 GB |

**Proveniența.** Înainte de pilot, autorul confirmă ID-urile în `/v1/models`; o diferență se corectează în `scripts/comun.py` și nu e o abatere. Înainte de înghețare, autorul consemnează în secțiunea 12, pentru fiecare model (L05, L06, Codex 13, C05):

- calea fișierului încărcat (cu publisher-ul);
- SHA-256 al fișierului GGUF;
- șablonul de chat implicit, citit din metadatele GGUF (`tokenizer.chat_template`) de `scripts/modele_gguf.py`, în locul unei capturi; scriptul nu vede o modificare făcută de mână în LM Studio (Prompt Template), iar autorul confirmă că setările modelelor au rămas implicite.

**Setările LM Studio** sunt aceleași pentru toate modelele (L23), salvate ca setări per model:

- LM Studio 0.4.29;
- runtime CPU `llama.cpp-win-x86_64-avx2` 2.84.0;
- Context Length 8192;
- GPU Offload 0;
- CPU Thread Pool Size 8;
- Evaluation Batch Size și Physical Batch Size 512;
- Max Concurrent Predictions 1;
- Unified KV Cache activat, Context Checkpoints 32, Engine Override gol;
- Context Overflow „Stop at Limit”;
- „Enable Thinking” oprit la Qwen3.5 și Gemma 4;
- „Only Keep Last JIT Loaded Model” activ.

**Verificarea automată** (`scripts/ruleaza.py`, `scripts/lmstudio.py`):

- *La începutul sesiunii:*
  - autorul confirmă toate setările de mai sus, inclusiv Unified KV Cache, Context Checkpoints și Engine Override;
  - codul consemnează `/v1/models` și `/api/v0/models`;
  - codul citește `lms runtime ls` (L32): comanda trebuie să se încheie cu codul 0, iar numele și versiunea runtime-ului să apară exact, ca elemente separate (Codex 13);
  - în rularea principală, o abatere declarată sau lipsa runtime-ului opresc sesiunea.
- *La începutul fiecărui bloc:* după apelul de încălzire, `/api/v0/models` arată modelul `loaded`, Q4_K_M, contextul încărcat 8192 și niciun alt model încărcat (L06). Un răspuns `/v1/models` fără listă oprește blocul cu diagnostic.
- *La fiecare apel* (pe `/api/v0/chat/completions`): răspunsul trebuie să aibă modelul cerut (L05), runtime-ul exact din protocol (L32), cuantizarea Q4_K_M și o structură completă (secțiunea 3.5), fără raționament (L07). Un runtime sau o cuantizare diferită oprește imediat sesiunea; se revine cu `lms runtime select`, iar rulările afectate se refac.
- *Memoria fizică* (Windows) se consemnează înainte și după fiecare apel.

### 4.2 Eșantionarea și limita de tokeni

- **Eșantionarea recomandată de producătorul fiecărei familii, pentru modul fără raționament** (decizia autorului, 2 decembrie 2026). Aceleași setări se folosesc în toate condițiile, cu `seed` din plan. Toți parametrii se trimit explicit la fiecare apel și se salvează în jurnal (L08):

  | Familia | `temperature` | `top_p` | `top_k` | `min_p` | `repeat_penalty` | Sursa |
  |---|---|---|---|---|---|---|
  | Qwen3.5 | 0,7 | 0,8 | 20 | 0 | 1,0 | cardul Qwen (mod fără raționament; cardul avertizează împotriva decodării lacome) |
  | Gemma 4 | 1,0 | 0,95 | 64 | 0 | 1,0 | configurația de generare publicată de Google |
  | Ministral 3 Instruct | 0,15 | 0,95 | 40 | 0,05 | 1,0 | Mistral recomandă 0,1–0,15; restul sunt valorile implicite ale llama.cpp, trimise explicit |

- **De ce nu temperatura 0:** cardul Qwen recomandă explicit să nu se folosească decodarea lacomă, din cauza performanței mai slabe și a repetițiilor. Setările producătorilor sunt și cele cu care oamenii rulează modelele în realitate. Fiecare model e comparat doar cu el însuși (A cu B, A cu C), deci diferențele de setări dintre familii nu intră în comparații.
- **Costul:** zgomotul de eșantionare mărește numărul de perechi discordante, mai ales la Gemma (temperatura 1,0). Simularea cu σ = 1,5 (~24% discordante) acoperă acest caz, iar pilotul măsoară discordanța reală (secțiunea 5).
- **Ce acoperă concluziile (C05):** aceste setări, cu raționamentul oprit. Alte setări ar putea schimba nu doar acuratețea absolută, ci și diferența A − B. Buclele, dacă apar, se văd ca răspunsuri oprite la limită și se numără (L22).
- **Motivele de oprire acceptate:** „stop” și „length”. Altul e eroare de infrastructură, iar pilotul arată dacă LM Studio folosește alte valori.
- **Câte rulări pe sarcină:** o rulare pe (model, sarcină, condiție), dacă testul de repetabilitate permite (regula din 7.2, care acceptă cel mult 2 cereri cu litere diferite din 84). Altfel, două rulări. Cu seed fix, același prompt ar trebui să dea același text; testul verifică asta pe laptop, dar e o verificare empirică limitată, nu o garanție de determinism. O singură rulare înseamnă un singur eșantion pe sarcină și condiție: variația de eșantionare intră în perechile discordante și e acoperită de intervalul bootstrap.
- **Limita de tokeni:** provizoriu 300 la pilot. Cea finală e cel puțin dublul celui mai lung răspuns din pilot, rotunjit în sus la 50, și nu mai puțin de 300 (L22). Înghețarea refuză o limită sub cea recomandată.

### 4.3 Ordinea, blocurile, sesiunile

- Un bloc = un model, de la mic la mare: M3-3B, Q3.5-4B, G4-E4B, M3-8B, Q3.5-9B, G4-12B, G4-26B-A4B.
- În bloc, toate perechile (sarcină, condiție) rulează în ordine amestecată, fixată în plan.
- Modelul se încarcă la prima cerere (JIT, cu setările salvate).
- Rularea se poate opri oricând și se reia automat, cu aceleași seed-uri (L18). Atenție la QuickEdit în PowerShell.
- Rularea principală se poate face pe etape, câte un model pe sesiune (`--un-model`), în ordinea blocurilor; pauzele dintre etape nu schimbă planul, iar fiecare model se reîncarcă oricum la începutul blocului lui. LM Studio, runtime-ul și setările rămân neschimbate până la final (codul verifică runtime-ul la fiecare sesiune).
- **Planurile executate nu se schimbă** (Codex 8). Pilotul, repetabilitatea și mini-pilotul folosesc mereu toate cele 7 modele. O excludere decisă după pilot (secțiunea 7.4) se trece în `comun.EXCLUSE_PRINCIPAL` și atinge doar planul principal.
- Un model adăugat după pilot (Ministral 3 14B) ar avea nevoie de faze proprii de calificare, implementate în corectura unică.

### 4.4 Rulările invalide

- **Ce e o rulare invalidă:** o eroare HTTP sau de rețea, un răspuns cu structură incompletă, alt model, alt runtime, altă cuantizare sau raționament neașteptat. Aceste rulări se reiau o dată, la finalul blocului, cu același seed.
- **Dacă rămân invalide,** se exclud și se raportează. Regulile pentru comparații sunt în 6.3.
- **Peste 5% invalide definitiv** în rularea principală: rezultatul e declarat „afectat de infrastructură”.
- **Două rulări invalide la rând** opresc sesiunea.
- **Greșelile modelului** sunt eșecuri, nu rulări invalide: literă greșită, format lipsă, răspuns trunchiat.

### 4.5 Regula de oprire

Rularea se încheie la volumul planificat. Nu se adaugă rulări după vederea rezultatelor și nu se extinde experimentul după un rezultat neconcludent.

### 4.6 Bugetul de timp

Estimarea dinainte vine din `cuprinsul-memoriei` (~11 tokeni/s la Qwen3.5 4B, ~6,6 la 9B) și din testul autorului (~10,6 la Gemma 4 26B-A4B); celelalte modele sunt estimate prin analogie. La ~10 s pe apel:

- **pilotul:** 252 de rulări ≈ 42 de minute;
- **repetabilitatea:** 84 de poziții, fiecare cu 2 apeluri ≈ 28 de minute;
- **rularea principală:** 4.536 de rulări ≈ **12,6 ore**, fără costurile auxiliare (încărcarea modelelor, încălzirea).

Pilotul măsoară timpii reali, iar `raport_pilot.py` actualizează estimarea (C08). Ministral 3 14B intră doar dacă timpii din pilot permit, cu decizia luată înainte de înghețare.

## 5. Volumul și verdictele accesibile

**Simularea** (`python scripts/estimare_volum.py`, 200 de seturi pe combinație; rezultatul în `rezultate/estimare_volum.txt`), făcută înainte de pilot.

**Presupunerile:**

- 7 modele;
- acuratețea în A uniformă între 55% și 90%;
- pe scara logit: efectul șablonului ~ N(0, 1) și efectul sarcinii ~ N(0, 1), trase **independent pentru fiecare model** (ipoteza de independență între modele);
- același prag aleator pe (model, sarcină) în ambele condiții (ieșirea e fixă pentru un prompt și un seed date);
- un zgomot propriu fiecărei condiții (σ = 1 sau 1,5), care produce ~17% sau ~24% perechi discordante fără efect real;
- bootstrap stratificat pe tip, cu aceleași reguli de verdict.

**Incertitudinea simulării.** Probabilitățile simulate sunt condiționate de aceste presupuneri, nu garanții. Eroarea standard Monte Carlo a unei frecvențe de 50% e ~3,5 pp.

**Tabelul principal, pentru 36 de șabloane** (σ = 1; între paranteze, σ = 1,5):

| Instanțe | Sarcini | Lățimea IC95% (efect 0) | Efect 0 pp: „practic echivalente” | 3 pp: „echivalente” / neconcludent | 5 pp: „≥ 5 pp pentru A” | 8 pp: „≥ 5 pp pentru A” |
|---|---|---|---|---|---|---|
| 4 | 144 | 4,7 (5,7) pp | 91% (87%) | 36% / 53% (28% / 62%) | 56% (52%) | 98% (99%) |
| **6** | **216** | **3,9 (4,6) pp** | **100% (96%)** | **47% / 48% (34% / 56%)** | **54% (49%)** | **100% (100%)** |
| 8 | 288 | 3,4 (4,0) pp | 100% (99%) | 52% / 44% (42% / 56%) | 56% (51%) | 100% (100%) |

**Sensibilitatea (C06).** Simularea s-a refăcut cu un efect comun al condiției pe șablon: unele șabloane devin mai grele sau mai ușoare fără diacritice pentru toate modelele deodată, ~ N(0, σ_s) pe logit (6 instanțe, σ = 1):

| σ_s | Lățimea IC95% | Efect 0: „echivalente” / neconcludent | 3 pp: „echivalente” / „≥ 5 pp pentru A” / neconcludent | 5 pp: „≥ 5 pp pentru A” | 8 pp: „≥ 5 pp pentru A” |
|---|---|---|---|---|---|
| 0 | 3,9 pp | 100% / 0% | 47% / 6% / 48% | 54% | 100% |
| 0,5 | ~6 pp | 74% / 26% | 16% / 22% / 62% | 66% | 98% |
| 1 | ~10 pp | 8% / 86% | 4% / 33% / 62% | 60% | 94% |

**Ce verdicte sunt accesibile la 6 instanțe.**

- Fără efecte comune ale șablonului, un efect nul dă aproape mereu „practic echivalente”, iar un efect de 8 pp dă aproape mereu verdictul în favoarea lui A.
- În jurul pragului (3–5 pp), verdictul iese des „neconcludent”, din cauza regulii de verdict.
- Dacă eliminarea diacriticelor afectează unele șabloane la fel la toate modelele, intervalul se lărgește mult. Atunci „practic echivalente” devine greu de obținut, chiar dacă efectul mediu e nul.
- Rezultatul real arată ce caz s-a produs: lățimea intervalului e raportată.

**De ce nu se mărește volumul (L26).** Instanțele în plus aduc puțin (de la 6 la 8: câteva puncte), iar efectul comun pe șablon nu scade decât cu mai multe șabloane, adică material nou. Volumul rămâne 36 × 6.

**Revizuirea după pilot.** Discordanța perechilor se calculează direct în pilot (`raport_pilot.py`), nu din acuratețe. Dacă e mult peste 24%, autorul poate decide, înainte de înghețare, alt număr de instanțe; atunci volumul și simularea se recalculează. La fel, dacă se schimbă numărul de modele sau de rulări pe sarcină. Publicarea nu e condiționată de atingerea unei precizii.

## 6. Analiza și regulile de decizie

Analiza e scrisă dinainte (`scripts/analiza.py`), înghețată și executată o singură dată.

### 6.1 Statistica

- **Cadrul** vine din plan, nu din datele valide (Codex 7): modelele din planul principal și șabloanele înghețate, grupate pe tip. Șablonul fiecărei sarcini se ia din sarcinile înghețate, nu din jurnal (Codex 4).
- **Pe model:** pentru fiecare model și comparație, diferența de acuratețe (pp) pe sarcinile valide în ambele condiții.
- **Estimarea comună:** media neponderată pe modele. Dacă un model nu are nicio pereche, estimarea comună e **neestimabilă**; nu se înlocuiește cu media pe mai puține modele.
- **Intervalul 95%:** percentilele 2,5 și 97,5 din 10.000 de replici bootstrap pe șabloane, stratificat pe tip (seed 20261203). Replicile neestimabile se numără și se raportează.
- Deciziile folosesc valorile nerotunjite.

### 6.2 Regulile de verdict

Se aplică în ordine, simetric, cu limite stricte și pragul de **5 pp**:

1. intervalul strict între −5 și +5 pp → **„practic echivalente”**: diferența medie e compatibilă doar cu efecte sub marja practică, conform intervalului estimat;
2. altfel, limita inferioară > 0 și estimarea ≥ 5 pp → **„diferență detectabilă, estimată la ≥ 5 pp în favoarea primei condiții”** (A − B: textul cu diacritice; A − C: versiunea românească);
3. altfel, limita superioară < 0 și estimarea ≤ −5 pp → **„diferență detectabilă, estimată la ≥ 5 pp în favoarea celei de-a doua condiții”**;
4. altfel → **„neconcludent”**.

Atingerea exactă a marginii ±5 nu e echivalență.

**Ce dovadă ar produce verdictul opus:**

- pentru verdictul în favoarea lui A: intervalul strict peste 0 și estimarea de cel puțin 5 pp;
- pentru „practic echivalente”: intervalul strict între ±5 pp;
- aceeași dovadă, în oglindă, pentru verdictul în favoarea lui B.

O diferență mică, dar sigur diferită de zero (de exemplu, +2 pp, [+0,5; +3,5]), e „practic echivalente”. Raportul o descrie ca diferență detectabilă, sub marja practică.

### 6.3 Datele lipsă și regulile de excludere (C09)

- **O rulare invalidă definitiv** scoate sarcina din comparațiile care o folosesc, numai pentru acel model.
- **Un model fără nicio pereche** într-o comparație face verdictul comun al comparației **„neestimabil”**: fără verdict confirmator.
- **Peste 5% perechi pierdute** la oricare model, într-o comparație, fac comparația **„afectată de date lipsă”**: fără verdict confirmator; estimarea rămâne descriptivă.
- **Ce se raportează:** pentru fiecare model și comparație, perechile planificate, valide și pierdute, plus sensibilitatea la perechile pierdute. Sensibilitatea completează rezultatele lipsă o dată în favoarea fiecărei condiții și dă media pe modele în ambele cazuri, descriptiv.
- **Nimic altceva nu se exclude:** nici răspunsurile fără format, nici cele trunchiate, nici modelele cu acuratețe mică.
- **Excluderea lui Gemma 4 26B-A4B** se poate decide doar după pilot și înainte de înghețare (7.4). Dacă iese, modelele planului principal sunt 6, iar raportul o spune.

### 6.4 Ce e exploratoriu

Sunt exploratorii și marcate ca atare:

- diferențele pe tip de sarcină;
- comparațiile între modele;
- legătura dintre tokeni și acuratețe;
- orice analiză nescrisă aici.

Măsurile Q20, Q24, Q25 și diagnosticul de format (C01) sunt descriptive. Semnalele de plafon și podea sunt în 7.3.

## 7. Pilot, repetabilitate, corectura unică, mini-pilot

### 7.1 Pilotul

**Volumul.** 12 sarcini din 6 șabloane separate × 3 condiții × 7 modele = 252 de rulări. Datele nu intră în analiză.

**Raportul pilotului** (`scripts/raport_pilot.py --faza pilot`) dă:

- tipurile de rezultat pe model și condiție (L11);
- răspunsurile oprite la limită (L22);
- **perechile discordante A–B și A–C, calculate direct** (C08);
- cel mai lung răspuns, durata, viteza, timpul până la primul token, memoria;
- tokenii promptului pe condiție;
- limba și literele ș/ț;
- semnalele de plafon și podea;
- regula pentru Gemma 4 26B-A4B;
- limita de tokeni recomandată;
- estimarea duratei rulării principale.

**Fișierul decizional** (`reper.json`) se scrie **doar pe jurnal complet și verificat** (planul încheiat, jurnalul identic cu ultima sesiune închisă, integritatea trecută), cu digestul jurnalului (Codex 2). Pe un jurnal incomplet, raportul se scrie marcat INTERMEDIAR, fără fișier decizional.

**Verificarea de mână.** Fiecare verdict al oracolului se verifică de mână (L14) în `verificare_manuala_pilot.csv`. Foaia se creează o singură dată și nu se suprascrie (Codex 10); rândurile sunt legate de răspuns prin SHA-256 al textului.

### 7.2 Repetabilitatea

**Cum se testează.** Pentru fiecare model se iau 4 sarcini ale pilotului × 3 condiții = 12 poziții, 84 în total, cu aceleași setări, același prompt, același seed și aceeași limită ca în pilot. Fiecare poziție trimite **aceeași cerere de două ori la rând, în aceeași rulare** (Codex 1):

- **r1** vine după o cerere diferită;
- **r2** vine imediat după r1, cu promptul întreg în memoria de prompt;
- cele două se salvează împreună, deci o întrerupere nu lasă o pereche incompletă; poziția se reface întreagă.

Comparația se face cu textul din pilot (**P**), dintr-o sesiune anterioară. Fiecare bloc reîncarcă modelul, deci P și r1 sunt și o comparație „după reîncărcare”.

**Concluzia** se calculează pornind de la toate cele 84 de poziții planificate. Fiecare trebuie să aibă P valid, cu același prompt, seed și limită, într-o sesiune anterioară. Valorile posibile:

- **„incomplet”:** o poziție lipsește, e invalidă definitiv sau nu se potrivește cu pilotul;
- **„o rulare”:** P = r1 = r2 la toate pozițiile, sau literele diferă la cel mult 2 poziții din 84 (variabilitatea măsurată se declară ca limită);
- **„două rulări”:** literele diferă la mai mult de 2 poziții. Fiecare (model, sarcină, condiție) se rulează de două ori și se scorează ca medie (0, 0,5 sau 1). Dublarea și scorarea se implementează în corectura unică, cu teste; bugetul se reevaluează cu autorul.

Înghețarea și rularea principală refuză concluziile „incomplet” și „două rulări” (cât timp dublarea nu e implementată).

### 7.3 Semnalele de plafon și de podea (C11)

Sunt **semnale descriptive**, nu teste, și se calculează în pilot și în rularea principală:

- **Plafonul,** separat pentru A − B și pentru A − C: modelele cu acuratețe de cel puțin 95% în ambele condiții. Semnalul apare când sunt cel puțin ⌈5N/7⌉ astfel de modele, unde N e numărul de modele din plan (5 din 7, 5 din 6).
- **Podeaua,** pe fiecare condiție: modelele sub 35%, aproape de strategiile banale.

Cu 12 sarcini în pilot, pragurile sunt grosiere: 95% înseamnă 12/12, iar sub 35% înseamnă cel mult 4/12.

**Ce se face la un semnal.**

- Nu se caută material mai greu după pilot (L02), iar semnalul nu schimbă verdictul.
- La un semnal de plafon, verdictul se califică în raport: e valabil pentru sarcini ușoare de acest tip.
- La un semnal de podea, rezultatele pe acel model nu se interpretează.

### 7.4 Regula de excludere pentru Gemma 4 26B-A4B (fixată pe 2 decembrie 2026)

Gemma 4 26B-A4B **iese din E1**, iar E1 continuă cu 6 modele, dacă în pilot:

- memoria trece de 92%;
- discul lucrează intens (observat de autor în Task Manager);
- sau viteza medie scade sub ~5 tokeni/s.

`raport_pilot.py` evaluează memoria și viteza. O măsurare lipsă dă **„nedeterminat”**, nu „în regulă” (Codex 9). Observația despre disc o consemnează autorul în secțiunea 12, iar decizia se ia înainte de înghețare.

### 7.5 Corectura unică și mini-pilotul

**O singură corectură după pilot (L01).** Poate atinge:

- oracolul (forme valide de marcaj nerecunoscute);
- limita de tokeni;
- ID-urile modelelor;
- formularea instrucțiunii, la o problemă sistematică de format;
- o sarcină cu o greșeală de conținut;
- dublarea rulărilor, dacă 7.2 o cere;
- lista modelelor din planul principal (7.4).

Nu poate atinge condițiile, măsura, regulile de decizie sau volumul (cu excepția deciziilor din secțiunile 5 și 7.2).

**Mini-pilotul.** Dacă corectura atinge un text văzut de model, urmează un mini-pilot (`--faza minipilot`, aceleași 12 sarcini, seed-uri proprii). Raportul lui compară fiecare model și condiție cu pilotul: acuratețea și rata „fără format”, cu numitorii ambelor faze.

**Pragul de „schimbare mare”, fixat dinainte:** o diferență de cel puțin 15 pp, marcată în tabel. Se raportează ca efect al formulării (L11). Nu se face o a doua corectură.

## 8. Înghețarea

**Pașii** (`python scripts/ingheata.py`, din clona repo-ului, L28):

1. Scriptul verifică, sub aceeași rezervare exclusivă ca rulările:
   - sarcinile și planurile sunt exact cele produse de generatoare;
   - pilotul și repetabilitatea sunt încheiate;
   - fișierele lor decizionale sunt complete și corespund jurnalelor actuale;
   - concluzia repetabilității e acceptabilă;
   - limita de tokeni nu e sub cea recomandată;
   - mini-pilotul, dacă a rulat, e încheiat și raportat (Codex 2).
2. Trece antetul protocolului la „înghețat, tag `v1.0-inghetat`” (L24).
3. Scrie manifestul `scripts/SHA256SUMS`: protocolul, scripturile, sarcinile, planurile, seed-urile anterioare.
4. Urmează commitul, push-ul și tagul `v1.0-inghetat`, înainte de prima rulare principală. Cine execută pașii tehnici nu contează, dacă autorul i-a aprobat.

**Terminațiile de linie** sunt fixate la LF prin `.gitattributes`, ca digesturile să fie aceleași în orice clonă (Codex 12). Înainte de prima rulare principală, manifestul se verifică într-o clonă nouă a tagului.

**Ce se verifică după înghețare** (Codex 3):

- *Rularea principală* refuză orice diferență față de manifest și orice manifest diferit de cel al sesiunilor principale anterioare.
- *La închiderea fiecărei sesiuni* se recalculează hashurile tuturor fișierelor înghețate.
- *Analiza* cere ca toate pornirile și închiderile principale să aibă manifestul curent și ca ultima închidere să fi trecut integritatea și verificarea fișierelor. Cere și ca manifestul curent să fie identic cu cel din tagul `v1.0-inghetat` (citit prin Git).

**Eroare descoperită după înghețare.**

- *Dacă invalidează date:* rularea se oprește, eroarea se documentează și se corectează, se pune un tag nou (`v1.1-…`), iar rulările afectate se refac. Totul se raportează ca abatere.
- *Altfel:* rămâne limită și se raportează.

## 9. După rulare

**9.1 Validarea umană.** `analiza.py` scrie `rezultate/principal/esantion_validare.csv`: 5 răspunsuri pe model și condiție (105 la 7 modele, 90 la 6), cu seed fix (20261204). Pentru fiecare răspuns, autorul notează (C01, C04):

- acordul cu oracolul;
- dacă explicația concordă cu litera;
- dacă răspunsul e semantic corect fără marcaj;
- dacă limba e clasificată corect.

**9.2 Publicarea atomică a analizei** (Codex 10). Ieșirile se scriu întâi ca fișiere temporare, apoi se redenumesc; indicatorul `analiza_incheiata.json`, cu digesturile lor, se scrie ultimul. O analiză întreruptă înainte de indicator se poate executa din nou, pentru că e deterministă; după indicator, analiza refuză.

**9.3 Abaterile.** O abatere e o schimbare față de *ce* sau *când* prevedea protocolul. Se raportează într-un tabel: abaterea, motivul, momentul, efectul. Pașii tehnici executați de altcineva, cu aprobarea autorului, nu sunt abateri.

**9.4 Raportul** urmează `standarde/raport_model.md`. Cifrele se recalculează cu scripturi pe materialul înghețat și pe jurnalele finale (L30), iar raportul trece printr-o evaluare independentă (L31). Formulările finale se limitează la „versiunile românești și englezești ale acestor cereri”, la acest set de modele și la această configurație (C03, C05, C12).

## 10. Replicarea

Nu e planificată. O replicare s-ar face doar dacă e decisă dinainte, cu material nou, cu volumul fixat din simulare și cu toate verdictele acceptate ca publicabile. Exemple: alte modele, textul cu sedilă, promptul de sistem în engleză, alte setări de eșantionare (de exemplu, aceleași pentru toate familiile). Nu se face doar pentru că rezultatul a fost neconcludent (L02).

## 11. Limite cunoscute dinainte

1. **Sarcini scurte, cu alegere multiplă,** din 36 de șabloane construite intenționat. Rezultatul nu se transferă automat la text lung, conversații sau generare liberă.
2. **„Fără diacritice” înseamnă eliminarea sistematică a tuturor diacriticelor.** Scrisul real amestecă adesea formele sau folosește sedila.
3. **A − C compară versiuni complete ale acelorași cereri.** Realizarea traducerii (termeni, ordinea zi–lună, marcajul) poate schimba dificultatea fără a schimba cheia.
4. **Setările de eșantionare diferă între familii** (cele recomandate de producători). Comparațiile sunt în interiorul fiecărui model, dar comparațiile descriptive între modele amestecă și efectul setărilor. Alte setări ar putea schimba și diferența dintre condiții, nu doar acuratețea absolută.
5. **Explicația cerută înaintea literei** e aceeași cerință în toate condițiile, dar efectul ei asupra performanței poate diferi între condiții (C04).
6. **Fără prompt de sistem explicit,** dar cu șablonul de chat al fiecărui model, aplicat de LM Studio. La Ministral 3, șablonul adaugă singur un prompt de sistem implicit, în engleză, când cererea nu are unul (observat în pilot: ~700 de tokeni de prompt la Ministral, față de ~170 la celelalte modele; confirmat în șablonul din GGUF). Textul lui îi spune modelului, între altele, să ceară clarificări când cererea e ambiguă și să răspundă în limba utilizatorului; conține și data curentă ca text de completat, iar cum o completează LM Studio nu s-a verificat. E același în toate condițiile, deci nu atinge A − B în interiorul modelului; e însă ceea ce primește oricine folosește Ministral în LM Studio fără prompt de sistem, iar la A − C cererea în română vine după un text de sistem în engleză.
7. **Măsurile de limbă și de litere sunt aproximative** și nu intră în verdicte.
8. **Un singur laptop, un singur runtime, o singură cuantizare.** Timpii sunt specifici laptopului autorului. După ieșirea lui Gemma 4 26B-A4B, cel mai mare model are 12B parametri: rezultatul privește modelele mici.
9. **Șabloanele și verificarea lor** au fost scrise cu asistență AI și verificate de doi auditori. O eroare de conținut rămasă poate afecta condițiile diferit, dacă interacționează cu limba, cu oracolul sau cu variantele (C12).
10. **Scurtăturile de poziție reziduale:** la 7 șabloane, o strategie de poziție atinge ~45–57% (secțiunea 3.6).
11. **Media comună privește setul fix de modele** și poate ascunde efecte opuse între modele; de aceea, efectele pe model se raportează lângă medie.
12. **Precizia depinde de efectele comune pe șablon:** dacă eliminarea diacriticelor afectează unele șabloane la fel la toate modelele, intervalul se lărgește (secțiunea 5).

## 12. Decizii confirmate de autor

**Luate înainte de pornire** (`triere-cercetare`, nota E1, 2 decembrie 2026):

- E1 e primul experiment; repetabilitatea din Q23 se verifică în pilotul E1.
- Nu intră în E1: cuantizarea, brațul prin API, sedila în prompt, promptul de sistem în engleză.
- Modelele și setările LM Studio din 4.1; versiunea runtime-ului se citește, nu se declară (L32).
- Regula pentru Gemma 4 26B-A4B (7.4). Repo privat cât timp se lucrează, public la final.

**Aprobate la pornirea experimentului** (2 decembrie 2026):

- Întrebarea: A − B principală, A − C reper confirmator, pragul ±5 pp simetric.
- Sarcinile: alegere multiplă, scrise în paralel RO/EN; B obținut prin cod.
- Verdictul principal: comun, pe media modelelor; volumul fixat prin simulare.

**Trierea auditului pre-execuție** (2 decembrie 2026, commit auditat `d93dd1a`): autorul a acceptat toate cele **14 constatări Codex** și toate cele **12 constatări ChatGPT**, într-o singură rundă de corecturi.

| Constatarea | Corectura |
|---|---|
| Codex 1 (blocantă) | Repetabilitatea: perechi r1/r2 atomice; concluzia pornind de la toate cele 84 de poziții; „incomplet” / „o rulare” / „două rulări” (7.2) |
| Codex 2 (blocantă) | Fișiere decizionale doar pe jurnal complet, cu digesturi; verificate la înghețare și la rularea principală (7.1, 8) |
| Codex 3 (blocantă) | Analiza leagă manifestul de sesiunile principale și de tag; hashurile se recalculează la închidere (8) |
| Codex 4 | Verificarea jurnalului compară șablonul, cuantizarea, limita și blocul acceptat; șablonul pentru statistică vine din sarcinile înghețate |
| Codex 5 | Răspunsurile API incomplete sunt erori de infrastructură (3.5) |
| Codex 6 | Oracolul: NFC, marcaj cuvânt separat, ultimul marcaj decide, răspunsurile multiple sunt „fără format” (3.4) |
| Codex 7, ChatGPT C09 (blocantă) | Cadrul din plan; „neestimabil” când un model nu are perechi; „afectat” la peste 5% perechi pierdute; sensibilitate (6.1, 6.3) |
| Codex 8 | Planurile executate nu se schimbă; excluderile ating doar planul principal (4.3) |
| Codex 9 | „Nedeterminat” la măsurători lipsă; tabelul mini-pilot–pilot (7.4, 7.5) |
| Codex 10 | Analiză publicată atomic; foaia de verificare manuală nu se suprascrie (7.1, 9.2) |
| Codex 11 | Compatibilitate Python 3.10 (testele trec pe 3.10 și 3.12) |
| Codex 12 | Rezervare și pentru generatoare și înghețare; `.gitattributes` cu LF (8) |
| Codex 13 | Potrivire exactă în `lms runtime ls`, cu cod 0; trei setări în plus; GGUF și șablonul de chat consemnate (4.1) |
| Codex 14 | Comanda simulării cu 200 de seturi; presupunerea de independență declarată (5) |
| ChatGPT C01 | Întrebarea reformulată; diagnosticul de format (1, 3.4) |
| ChatGPT C02, C03 | Efectul total A − B; A − C ca versiuni ale cererilor; corecturi de traducere; citirea materialului B (2, 3.1) |
| ChatGPT C04, C05 | Formulările despre explicație, decodare și șablonul de chat (3.3, 4.2, 11) |
| ChatGPT C06 | **Bootstrap stratificat pe tip, 12/12/12** (decizia autorului); sensibilitatea simulării (2, 5) |
| ChatGPT C07 | Etichetele verdictelor; limite stricte (1, 6.2) |
| ChatGPT C08 | Incertitudinea simulării; discordanța calculată direct în pilot; costul în timp (4.6, 5) |
| ChatGPT C10 | **Ordinea informației în text variată la 7 șabloane și distractori corectați la 5** (decizia autorului: corectură, nu doar limită); repere pe condiție, tip și șablon (3.1, 3.6) |
| ChatGPT C11 | Semnale descriptive de plafon și podea, pe comparație, cu prag ⌈5N/7⌉ (7.3) |
| ChatGPT C12 | Media comună și efectele pe model; contaminarea redusă, nu exclusă (2, 3.2, 11) |

**Confirmată după audit, înainte de pilot** (2 decembrie 2026): eșantionarea recomandată de producătorul fiecărei familii în locul decodării lacome, propuse inițial de asistent (secțiunea 4.2). Autorul a observat că familia Qwen nu e recomandată la temperatura 0.

**Propuse în acest protocol și confirmate de autor înainte de înghețare** (3 decembrie 2026):

- un singur mesaj de utilizator, fără prompt de sistem explicit; explicația scurtă înaintea literei;
- 36 de șabloane × 6 instanțe;
- regula de repetabilitate, semnalele de plafon și podea, pragul mini-pilotului de 15 pp;
- eșantionul de validare umană.

**De completat după pilot, înainte de înghețare:**

| Decizie | Valoare |
|---|---|
| ID-urile modelelor (din `/v1/models`) | Cele 7 din 4.1, confirmate în pilot la fiecare apel (model, runtime 2.84.0, Q4_K_M) |
| Calea, publisher-ul și SHA-256 ale fiecărui fișier GGUF | În `rezultate/modele_gguf.json` (`python scripts/modele_gguf.py`) |
| Șablonul de chat al fiecărui model | Citit din GGUF, în `rezultate/sabloane_chat/<model>.jinja`, cu SHA-256 în `modele_gguf.json` (decizia autorului: script în locul capturilor). Rulat pe 3 decembrie 2026, fără probleme, pentru toate cele 7 fișiere (lmstudio-community, `D:\LMStudio\Models`). Ministral 3 3B și 8B: prompt de sistem implicit în engleză (11.6). Qwen3.5 4B și 9B au același șablon, la fel Gemma 4 12B și 26B-A4B |
| Limita finală de tokeni | **600**: cel mai lung răspuns din pilot a avut 300 de tokeni (Q3.5-4B, C14-2-A, tăiat la limită), deci 2 × 300 |
| Concluzia repetabilității și numărul de rulări pe sarcină | **„o rulare”**: 84/84 poziții valide și potrivite cu pilotul; textul diferă la 39 de poziții, litera la 1 (M3-3B, I13-1-A: B în P și r1, D în r2), sub pragul de 2. Qwen3.5 dă același text la toate cele 24 de poziții; la Gemma 4 textele diferă des, dar litera nu. Seed-ul fix nu garantează textul identic pe acest laptop |
| Gemma 4 26B-A4B: memorie, disc (observat), viteză → rămâne / iese | Memorie 99% (> 92%); disc 0–1%, fără activitate intensă (capturile autorului din Task Manager); viteză 11,4 tokeni/s. **Iese** după regula din 7.4 (ajunge un criteriu): `EXCLUSE_PRINCIPAL = ("G4-26B-A4B",)`, planul principal are 6 blocuri și 3888 de rulări. Simularea din secțiunea 5 a presupus 7 modele; cu 6, la aceleași presupuneri, intervalul e cu aproximativ √(7/6) ≈ 8% mai lat |
| Ministral 3 14B: intră / nu intră | **Nu intră** (decizia autorului, 3 decembrie 2026): ar cere faze de calificare proprii, deci o a doua corectură (L01), și ~4–5 h în plus; E1 rămâne o întrebare despre modele mici, fără model peste 12B, iar asta se declară ca limită |
| Numărul de instanțe pe șablon (6, dacă nu se decide altfel) | 6 (planul principal: 216 sarcini) |
| Materialul B citit de autor (secțiunea 3.1): observații | Citit pe 3 decembrie 2026 (`rezultate/material_B_de_citit.md`, 42 de sarcini): fără probleme; varianta corectă rămâne aceeași și nu devin apărabile alte variante |
| Corectura unică: ce s-a schimbat; mini-pilot da/nu | (1) `lms runtime ls`: potrivire pe elementul `nume@versiune` și bifa ✓ de pe același rând (formatul real din pilot; vechea potrivire ar fi oprit rularea principală); (2) măsurile de limbă și de litere (Q24, Q25): se taie doar marcajul, nu tot rândul, când „RĂSPUNS:” stă pe același rând cu explicația; scorarea nu se schimbă; (3) limita de tokeni 600; (4) Gemma 4 26B-A4B scos din planul principal. **Fără mini-pilot:** niciun text văzut de model nu s-a schimbat (7.5) |
| Promptul de sistem implicit al Ministral 3 | Păstrat și declarat ca limită (11.6) |

## 13. Verificări din lecții

| Lecția (regula de protocol) | Unde e aplicată |
|---|---|
| L01 — un audit, un pilot, o corectură | Procesul (README), 7.5, 12 |
| L02 — fără căutare de material până trece pragul | 4.5, 7.3, 10 |
| L03 — întrebarea clară înainte de design | 1 |
| L04 — fără documente de stare separate | antetul „Stare”, structura repo-ului |
| L11 — tipurile de eșec în pilot; mini-pilot cu prag fixat | 7.1, 7.5 |
| L12 — o singură diferență între condiții | 2 |
| L13 — ipotezele nu s-au născut pe aceste sarcini; pilot pe șabloane separate | 1, 3.1, 3.2 |
| L14 — verdictele oracolului verificate de mână în pilot | 3.5, 7.1 |
| L19, L30, L31 — afirmații, cifre recalculate, evaluare independentă | 9.4 |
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
