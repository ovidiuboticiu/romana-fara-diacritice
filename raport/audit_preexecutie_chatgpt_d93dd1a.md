# Audit pre-execuție — E1: Româna fără diacritice

**Repozitoriu:** `ovidiuboticiu/romana-fara-diacritice`  
**Commit auditat:** `d93dd1a`  
**Data:** 2 decembrie 2026  
**Domeniu:** design, validitatea măsurii și inferența statistică; o singură rundă, fără modificarea repozitoriului.

## 1. Verdict

**GO condiționat pentru pilot, NO-GO pentru înghețarea protocolului în forma actuală.**

Designul răspunde unei întrebări practice legitime. Nu recomand abandonarea experimentului, adăugarea altor condiții, înlocuirea materialului sau mărirea automată a volumului. Sunt necesare precizări înainte de înghețare, în special despre ce măsoară scorul, ce dovedește pragul de 5 pp și cum se gestionează absența datelor dintr-un model sau o condiție.

Am identificat **1 constatare blocantă, 8 importante și 3 minore**. Blocantă este regula insuficientă de tratare a datelor invalide, deoarece permite schimbarea neanunțată a populației de modele din verdictul comun. Celelalte probleme se pot rezolva prin precizări, raportare și verificări limitate, nu prin reproiectarea experimentului.

### Material verificat

Am citit `PROTOCOL.md` integral, `README.md`, `rezultate/repere_naive.md`, `rezultate/estimare_volum.txt`, `scripts/prompturi.py`, `scripts/sabloane.py`. Din `data/sarcini.json` am examinat instanțele 1 și 6 ale fiecăruia dintre cele 36 de șabloane principale (72 de sarcini, 216 reprezentări A/B/C, B reconstruită prin eliminarea diacriticelor). Am consultat suplimentar `scripts/oracol.py`, `scripts/statistica.py`, `scripts/analiza.py`, `scripts/estimare_volum.py` și `scripts/repere_naive.py` pentru clarificarea măsurii și a regulilor statistice. Sursele sunt fixate la [commitul d93dd1a](https://github.com/ovidiuboticiu/romana-fara-diacritice/tree/d93dd1a).

Nu am executat modele, suita de teste sau simularea completă; am recalculat numărul de sarcini, distribuția literelor și reperul „ultima din text” direct din JSON. Nu am verificat individual toate cele 216 chei de răspuns și nici instanțele pilotului. Auditul tehnic integral rămâne separat, conform README.

## 2. Constatări

### C01 — Măsura este validă pentru performanța operațională, nu pentru înțelegerea izolată

**Gravitate: importantă.**

**Dovadă:** [`PROTOCOL.md`, §1, §3.4–3.5](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/PROTOCOL.md); [`scripts/oracol.py`, `extrage_litera`, `evalueaza`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/scripts/oracol.py).

Scorul binar 1 înseamnă că ultima apariție recunoscută a marcajului este urmată de litera corectă. Un model care calculează corect 40 de lei, dar nu furnizează marcajul, primește 0; unul care explică greșit, dar furnizează litera corectă, primește 1. Un marcaj în interiorul explicației poate fi recunoscut chiar dacă nu apare pe ultimul rând. Aceasta este o alegere operațională legitimă, dar măsoară rezolvarea împreună cu producerea unei ieșiri parsabile. Nu dovedește cât de bine a înțeles modelul limba română și nici respectarea strictă a formatului.

**Corectură:** păstrează măsura principală. Reformulează întrebarea: „Se modifică rata răspunsurilor cu literă corectă, extrasă automat, la sarcini scurte cu alegere multiplă, când eliminăm diacriticele din mesajul în română?” Raportează pentru fiecare condiție separat rata literelor recunoscute, rata literelor corecte dintre cele recunoscute și cele patru categorii exclusive. Acuratețea condiționată pe format este diagnostică, nu un nou verdict confirmator (selecția răspunsurilor poate depinde de condiție). În validarea umană deja planificată, notează și concordanța explicație–literă și cazurile de marcaj absent, dar răspuns semantic corect. Nu schimba oracolul după rezultatele principale.

### C02 — A–B izolează intervenția textuală, nu mecanismul intern; ambiguitățile sunt în mare parte controlate

**Gravitate: minoră.**

**Dovadă:** [`scripts/prompturi.py`, `text_mesaj`, `fara_diacritice`, `mesaje`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/scripts/prompturi.py); `PROTOCOL.md`, §1–2, §3.1; [`data/sarcini.json`, E05-1, C07-1, I08-1, I07-1](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/data/sarcini.json); `rezultate/repere_naive.md`, lista coliziunilor.

A și B au același conținut, aceleași opțiuni și aceeași cheie. B elimină diacriticele inclusiv din instrucțiune și din marcaj. În E05-1, „pește la cuptor” devine „peste la cuptor”, dar meniul și ziua indică aceeași opțiune C. În I08-1, „pană de curent” devine „pana de curent”, fără schimbarea cauzei corecte. Lista coliziunilor inventariază numai formele diferite prezente efectiv în corpus, nu toate interpretările posibile ale unui cuvânt fără diacritice. Absența unei coliziuni în listă nu demonstrează lipsa ambiguității. În eșantion nu am identificat vreo schimbare a cheii corecte produsă de eliminarea diacriticelor.

**Corectură:** precizează că efectul total include eventuale schimbări de tokenizare, dezambiguizare și urmărire a instrucțiunii. În verificarea umană a materialului, citește B ca text autonom și confirmă aceeași cheie; corectează numai ambiguitățile care schimbă răspunsul sau fac mai multe opțiuni apărabile. Nu elimina cazurile lexical ambigue, dar rezolvabile prin context: fac parte din intervenția studiată.

### C03 — A–C este un reper bilingv valid, nu un efect pur al limbii

**Gravitate: minoră.**

**Dovadă:** `PROTOCOL.md`, §2 și §11.3; [`scripts/sabloane.py`, `e04_autobuz`, `e05_meniu`, `i11_meniu`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/scripts/sabloane.py); `data/sarcini.json`, E04-1, E05-1, I11-1; `scripts/prompturi.py`, instrucțiunile RO/EN.

În eșantion, traducerile păstrează relația necesară alegerii răspunsului. Există diferențe de realizare lingvistică: „Piața Mare”/„Piata Mare”, „ciorbă de perișoare”/„meatball sour soup”, „smântână”/„cream”, „nuci”/„walnuts”, plus inversarea ordinii zi–lună. Marcajul este RĂSPUNS versus ANSWER. Aceste diferențe pot afecta dificultatea, fără a schimba cheia. Protocolul recunoaște deja această limită.

**Corectură:** menține A–C drept comparație a două cereri complete, nu efectul cauzal pur al limbii. Pentru I11 folosește „sour cream” și perechi terminologice consecvente pentru nuci; verifică aceleași fapte, operații și distractori, nu traducerea literală. Nu introduce retroversiuni sau condiții noi ca obligație. Formularea finală trebuie să fie „versiunile românești/englezești ale acestor cereri”, nu „engleza este superioară românei” în general.

### C04 — Explicația înaintea literei poate interacționa cu limba și diacriticele

**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md`, §3.3, §4.2, §11.5; `scripts/prompturi.py`, `INSTRUCTIUNE_RO`, `INSTRUCTIUNE_EN`.

Modelul produce mai întâi o explicație, apoi litera; explicația poate ajuta calculul, poate introduce o eroare și poate consuma bugetul de tokeni. Faptul că instrucțiunea este echivalentă între condiții nu garantează că efectul explicației este identic. Diferența A–B poate apărea în etapa generării explicației, nu numai la interpretarea cererii. Acesta este un posibil mecanism al efectului total, nu o confundare clasică a manipulării A–B.

**Corectură:** în §11.5 înlocuiește afirmația „efectul e același” cu „cerința este aceeași; efectul asupra performanței poate diferi între condiții”. Păstrează explicația deoarece permite Q24 și Q25. Raportează lungimea, trunchierile și discrepanțele explicație–literă pe condiție. Nu adăuga acum o condiție fără explicație.

### C05 — Decodarea lacomă și absența promptului de sistem delimitează rezultatul

**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md`, §2, §4.1–4.2, §7.2, §11.4–6; `scripts/prompturi.py`, `mesaje`.

Temperature 0, top_k 1 și penalizarea repetiției 1,0 sunt adecvate pentru o comparație reproductibilă a configurației selectate. Totuși, un text diferit poate produce altă traiectorie de generare, inclusiv bucle; eșantionarea ar putea modifica și diferența A–B, nu numai acuratețea absolută. Un singur mesaj user evită un prompt de sistem controlat în altă limbă, dar nu demonstrează că modelele nu folosesc propriile chat templates sau că runtime-ul nu adaugă text. Fără prompt de sistem explicit nu înseamnă prompt brut fără încadrare.

**Corectură:** păstrează setările și consemnează modelul, runtime-ul și chat template-ul efectiv (sau imposibilitatea de a-l inspecta). Definește concluziile pentru această configurație, cu raționament oprit. Testul de repetabilitate este o verificare empirică limitată, nu garanție de determinism universal. În §4.2 armonizează formularea despre o singură rulare cu regula din §7.2, care permite până la două cereri discordante din 84. Nu introduce eșantionare sau prompt de sistem în E1.

### C06 — Bootstrapul pe șabloane este corect ales, dar simularea poate supraestima precizia

**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md`, §2, §5, §6.1; [`rezultate/estimare_volum.txt`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/rezultate/estimare_volum.txt); [`scripts/estimare_volum.py`, `un_set`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/scripts/estimare_volum.py); [`scripts/statistica.py`, `bootstrap`, `estimare`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/scripts/statistica.py).

216 = 36 × 6; 4.536 = 216 × 3 × 7; fiecare contrast are 1.512 perechi potențiale model–sarcină. Există însă numai 36 de clustere de șabloane. Bootstrapul comun resamplează aceleași șabloane pentru toate modelele și păstrează perechile: aceasta este alegerea adecvată. Nu resamplează modelele, deci inferența privește setul fix de modele, nu populația tuturor modelelor locale. Șabloanele sunt construite intenționat, nu extrase aleatoriu din toate sarcinile utilizatorilor.

În simulare, efectele șablonului și instanței sunt generate în bucla fiecărui model, iar zgomotul condiției este independent la fiecare pereche. Nu există un efect comun al eliminării diacriticelor pentru întregul șablon, împărtășit de modele. În realitate, anumite tipuri de formulare pot afecta toate modelele în același sens. Aceasta poate lărgi intervalele chiar la aceeași discordanță marginală. Cu șabloane egale și 12 pe tip, bootstrapul nestratificat permite și schimbarea ponderii tipurilor în replici.

**Corectură:** menține 36 × 6 și cele 10.000 de replici. Clarifică inferența condiționată pe modelele și familiile de sarcini alese. Într-o singură verificare de sensibilitate a simulării înainte de înghețare, adaugă un efect condiție–șablon comun modelelor, cu dispersii declarate (inclusiv zero); nu calibra rezultatele după setul principal. Dacă se dorește o pondere fixă de o treime pe tip și în inferență, preînregistrează bootstrap stratificat 12/12/12; altfel explică alegerea nestratificată. Nu condiționa publicarea de atingerea unei precizii prestabilite.

### C07 — Pragul de ±5 pp este simetric, dar regula de superioritate nu confirmă depășirea pragului

**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md`, §1 și §6.2; `scripts/statistica.py`, `verdict`.

Echivalența cere IC95% complet în interiorul (−5, +5). Superioritatea cere interval complet de o parte a lui zero și estimare punctuală de cel puțin 5 pp în modul. Exemplu: +5,2 pp, IC95% [+0,3; +10,1] primește verdictul „lipsa diacriticelor strică”, însă datele sunt compatibile și cu o pierdere sub 5 pp. Regula este simetrică și coerentă dacă se dorește o diferență detectabilă a cărei estimare atinge pragul; nu demonstrează că efectul real depășește 5 pp. La +2 pp, IC [+0,5; +3,5], echivalența practică este compatibilă cu o diferență detectabilă. Codul folosește limite strict interioare pentru echivalență; atingerea exactă a marginii nu este echivalență.

**Corectură:** recomand păstrarea regulii aprobate și schimbarea etichetelor: „diferență detectabilă, estimată la ≥5 pp în favoarea A/B/C”. Specifică pragurile stricte și folosește valorile nerotunjite la decizie. Numai dacă scopul autorului este demonstrarea unei pierderi de minimum 5 pp trebuie cerută limita inferioară peste +5 (respectiv limita superioară sub −5), iar simularea refăcută. Nu recomand această schimbare pentru E1. Pentru echivalență spune „diferența medie este compatibilă numai cu efecte sub marja practică, conform IC estimat”, nu „diacriticele nu contează” fără calificare. Două IC95% marginale sunt acceptabile pentru cele două întrebări distincte, fără a pretinde acoperire simultană de 95%.

### C08 — Volumul este rezonabil, dar probabilitățile simulate sunt condiționale

**Gravitate: minoră.**

**Dovadă:** `PROTOCOL.md`, §4.6, §5; `rezultate/estimare_volum.txt`.

Pentru 216 sarcini, la efect simulat zero, echivalența apare în 100%/96% dintre seturi; la 5 pp, superioritatea apare în 56%/45%; la 8 pp, în 100%/99% (σ=1/1,5). Sunt câte 200 de experimente sintetice pe combinație, nu garanții. La o frecvență de 50%, eroarea standard Monte Carlo este aproximativ 3,5 pp. „Aproape sigur” trebuie restrâns la scenariile simulate. Lățimea la efect zero și σ=1 este 4,0 pp în fișier, nu 4,1 pp ca valoare exactă; 4,1 pp este reprezentativ pentru efecte diferite. La 10 secunde/apel, principalul durează 12,6 ore, pilotul 42 minute și repetabilitatea 28 minute, fără costurile auxiliare. Estimarea este plauzibilă.

**Corectură:** păstrează volumul, declară incertitudinea simulării și actualizează costul cu pilotul. Decizia de 6/7/8 modele ori 6/8 instanțe se fixează înainte de înghețare; dacă se schimbă numărul de modele sau repetările, recalculează volumul și simularea. Nu extinde experimentul după rezultate neconcludente. Nu folosi acuratețea pilotului ca substitut pentru discordanța perechilor: aceasta trebuie calculată direct.

### C09 — Datele invalide pot schimba estimandul fără avertismentul global

**Gravitate: blocantă pentru înghețare.**

**Dovadă:** `PROTOCOL.md`, §4.4, §6.1 și §6.3; [`scripts/analiza.py`, `perechi`, `analiza`, `PRAG_AFECTAT`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/scripts/analiza.py); `scripts/statistica.py`, `estimare` (omite valorile `None`).

Exemplu ipotetic: toate cele 216 rulări B ale unui singur model sunt invalide definitiv. Ele reprezintă 216/4.536 = 4,76% din total, sub pragul global de 5%. Acel model nu mai are perechi A–B, iar estimarea comună exclude automat modelul fără date. A–C îl poate include în continuare. Raportul poate totuși afișa „media pe 7 modele”, deși A–B este calculată pe 6. Chiar și o pierdere parțială concentrată într-o celulă poate introduce selecție. Acesta nu este un eșec observat, ci un caz permis de regulile actuale.

**Corectură:** înainte de înghețare stabilește explicit că orice model fără perechi în contrastul respectiv împiedică verdictul confirmator comun; nu îl substitui cu media pe mai puține modele decât cele înghețate. Propun și prag de peste 5% perechi pierdute în oricare model × contrast (nu doar global), caz în care contrastul se raportează afectat/neconcludent, cu estimarea disponibilă descriptiv. Raportează n planificat, n valid și n perechi pentru fiecare celulă/contrast, plus lipsurile pe condiție. Pentru pierderi mici, arată sensibilitatea prin limite extreme (răspunsurile lipsă tratate alternativ ca succese/eșecuri în sens favorabil fiecărei condiții). Excluderea tehnică pre-pilot/pre-înghețare deja prevăzută pentru Gemma rămâne legitimă. Corectura nu cere rerulare suplimentară de modele; trebuie transmisă și auditorului de cod.

### C10 — Reperele naive globale ascund șabloane rezolvabile prin scurtături

**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md`, §3.6; [`rezultate/repere_naive.md`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/rezultate/repere_naive.md); [`scripts/repere_naive.py`, `strategii`, `repere`](https://github.com/ovidiuboticiu/romana-fara-diacritice/blob/d93dd1a/scripts/repere_naive.py); `data/sarcini.json`, E03, I03, I08 (toate cele șase instanțe fiecare).

Am recalculat „ultima variantă din text” prin aceeași căutare literală și cu 25% în lipsa unei alegeri:

| Condiție | Global | Calcul | Extragere | Înțelegere |
|---|---:|---:|---:|---:|
| A | 29,7% | 24,0% | 31,3% | 34,0% |
| B | 29,7% | 24,0% | 31,3% | 34,0% |
| C | 31,6% | 24,0% | 36,8% | 34,0% |

În E03 (ședința mutată), I03 (primul eveniment menționat la final) și I08 (cauza reală după cauza presupusă), această regulă obține 6/6 în fiecare condiție. 18/216 sarcini (8,33%) pot fi rezolvate integral prin această scurtătură dacă este selectată pentru șablonul respectiv. Nu înseamnă că modelele o folosesc. Distribuția literelor corecte este exact 54/54/54/54; reperul fix de 25% este confirmat. Unele strategii folosesc ghicirea când nu se aplică și prima apariție literală (inclusiv posibile potriviri parțiale); nu sunt limite superioare ale tuturor strategiilor superficiale. În pilot, reperul ultimei variante este 41,7% în ambele limbi, mai mare decât pragul de 35%.

**Corectură:** raportează reperele pentru A, B și C distinct, pe tip și pe șablon, plus acoperirea strategiei și regula de ghicire. Păstrează toate sarcinile și declară aceste scurtături drept limită; nu le elimina retrospectiv. Tratează 35% ca semnal orientativ, nu test statistic al înțelegerii sau delimitare universală față de strategiile naive.

### C11 — Plafonul și podeaua trebuie interpretate pe fiecare contrast și în setul principal

**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md`, §7.3; `rezultate/repere_naive.md`, setul pilot (12 sarcini). 

Cu 12 sarcini, ≥95% înseamnă exact 12/12 (11/12 = 91,7%). Sub 35% înseamnă cel mult 4/12 (33,3%); 5/12 = 41,7%. Acestea sunt semnale grosiere, nu estimări stabile ale performanței. Regula de plafon urmărește doar A–B și poate rata plafonul A–C. Regula podelei urmărește doar A și nu depistează un braț B sau C la nivel de ghicire. Două condiții slabe pot părea echivalente; două condiții la plafon pot fi echivalente pentru sarcinile ușoare. Niciuna nu justifică o concluzie generală despre utilitatea diacriticelor. Pragurile „5 din 7” nu sunt adaptate numărului final de modele.

**Corectură:** păstrează decizia sănătoasă de a nu căuta material mai greu după pilot. Numește criteriile „semnale descriptive”, aplică-le separat pentru A–B și A–C, raportează pe toate celulele și repetă diagnosticul descriptiv pe setul principal, fără excluderi. Fixează înainte de înghețare proporția pentru numărul final de modele (de exemplu, cel puțin plafon(5N/7), unde N este numărul înghețat). Dacă se observă podea sau plafon, califică verdictul în raport; nu îl converti automat în verdict opus.

### C12 — Media comună poate ascunde efecte opuse între modele; pretențiile despre contaminare și erori trebuie restrânse

**Gravitate: importantă.**

**Dovadă:** `PROTOCOL.md`, §1–2, §3.2, §6.1, §11.9; `README.md`, introducere; `scripts/statistica.py`, `estimare`.

Media neponderată a celor șapte modele este bine definită, dar nu reprezintă automat un model individual, o familie sau o populație de modele. Exemplu ipotetic: trei modele cu +10 pp, trei cu −10 pp și unul cu 0 pp dau o medie de 0 pp, fără ca fiecare model să fie insensibil. De asemenea, afirmația că sarcinile generate „nu pot apărea” în datele de antrenare nu este demonstrabilă; generarea reduce riscul, nu îl exclude. O eroare de conținut poate afecta diferit condițiile dacă interacționează cu limba, oracolul sau opțiunile, chiar dacă aceeași eroare există în A și B.

**Corectură:** precizează că verdictul comun privește media setului fix de modele. Prezintă obligatoriu efectele descriptive individuale lângă medie, fără noi verdicte confirmatorii și fără a afirma echivalența fiecărui model. În §3.2 scrie „generate special, reducând riscul contaminării exacte; nu putem exclude suprapuneri”. În §11.9 înlocuiește „afectează în mod egal” cu „poate afecta condițiile diferit”. Nu face verificări suplimentare de contaminare ca precondiție a execuției.

## 3. Ce este deja bine proiectat

- A–B are o singură intervenție textuală explicită; cheile, numerele și ordinea opțiunilor se păstrează. A–C este declarat dinainte un reper, nu un efect pur.
- Eșantionul verificat acoperă toate tipurile și șabloanele principale. De exemplu, C01-1: 100 − (3 × 9 + 3 × 11) = 40 lei, D; E09-1: intervalul nou 14:00–17:00, B; I01-1: Dan are card și cheltuiește 200 > 170 lei, C; I12-6: sâmbătă este unica zi comună, C. Nu am identificat în cele 72 de instanțe examinate o cheie evident greșită care să impună înlocuirea unui șablon.
- Oracolul determinist evită un evaluator LLM și separă categoriile de eșec. Pilotul independent de șabloanele principale, validarea umană și înghețarea sunt măsuri adecvate.
- Perechile și bootstrapul pe șabloane evită tratarea celor 4.536 de rulări ca observații independente. Marja simetrică și acceptarea unui rezultat neconcludent sunt principii corecte.
- Volumul este rezonabil pentru laptop, iar oprirea fixă, regula de neextindere după rezultate și o singură corectură reduc riscul de ajustare post-hoc.

## 4. Decizia de execuție

| Prioritate | Acțiune înainte de înghețare |
|---|---|
| Obligatorie | C09: fixează regula pentru celule/perechi lipsă și verdictul comun. |
| Esențială pentru interpretare | C01, C04, C05, C07, C12: restrânge întrebarea și concluziile la măsura și configurația efective; clarifică pragul și media. |
| Verificări limitate | C06: o sensibilitate a simulării; C10–C11: repere și semnale descriptive pe tip/șablon/contrast. |
| Redacțională | C02, C03, C08: precizări de ambiguitate, traducere și simulare. |

După aceste corecturi aprobate, pilotul, repetabilitatea, corectura unică prevăzută și înghețarea pot continua conform procesului din README. Nu solicit o nouă rundă de audit. Nu recomand un braț suplimentar, alte modele obligatorii, eliminarea explicației, schimbarea scorului principal sau creșterea automată a volumului. **E1 merită executat.** Valoarea sa este să măsoare un efect practic pe un set explicit de sarcini și modele, nu să dovedească o proprietate universală a limbii române.

**Repozitoriul nu a fost modificat.**
