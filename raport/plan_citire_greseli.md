# Planul citirii greșelilor (analiză exploratorie)

**Scris după înghețare (tag `v1.0-inghetat`), 3 decembrie 2026.** *Corectură (6 decembrie 2026): planul a fost fixat la 20:48 (ora României), la aproximativ 11 minute după pornirea rulării principale (20:37), nu înainte de ea; în acel moment nu fusese citit niciun rezultat.* Nu face parte din protocolul înghețat și nu schimbă verdictul. Rezultatele lui se raportează separat, ca analiză exploratorie. Data commitului arată că planul a fost fixat înainte de citirea oricărui rezultat.

## Întrebarea

Când un model greșește doar într-una dintre condițiile A (cu diacritice) și B (fără diacritice), greșeala vine din felul în care a înțeles textul? Mai ales: apar în B greșeli de înțelegere legate de cuvinte fără diacritice (de exemplu „fata”, „tara”, „peste”), care nu apar în A?

## Ce se citește

- **Toate perechile discordante A–B** din rularea principală, pe fiecare model: aceeași sarcină, corectă într-o condiție și greșită sau fără format în cealaltă. Se citesc ambele direcții, A corect / B greșit și B corect / A greșit.
- Nu se citesc perechile în care ambele răspunsuri sunt greșite, nici comparația A–C.
- Dacă perechile discordante trec de 300, se citește un eșantion aleator de 300, cu seed fix 20261205, stratificat pe model și direcție. Se raportează și numărul total.

## Categoriile (fixate dinainte)

Fiecare răspuns greșit din pereche primește **o singură** categorie:

1. **Înțelegere greșită a textului:** modelul citește altceva decât scrie, de exemplu confundă o persoană, o cifră sau o condiție.
   - 1a. **Legată de un cuvânt fără diacritice:** confuzia vine dintr-un cuvânt care fără diacritice are alt sens. Se poate da doar în condiția B și doar dacă explicația modelului arată confuzia.
   - 1b. **Altă înțelegere greșită.**
2. **Calcul sau raționament greșit,** cu textul înțeles corect.
3. **Pe lângă întrebare:** răspunde la altă întrebare decât cea pusă sau nu ajunge la o alegere.
4. **Format:** marcajul lipsește, răspunsul e tăiat sau sunt mai multe litere (categoriile „fără format” și „trunchiat” ale oracolului).
5. **Neclar:** explicația nu permite încadrarea.

## Procedura

1. După analiză, un script scrie perechile într-un fișier CSV: sarcina, modelul, direcția, ambele texte, ambele răspunsuri, litera corectă.
2. Claude propune o categorie pentru fiecare răspuns greșit. Autorul o confirmă sau o schimbă. Ambele etichete se păstrează, iar raportul folosește eticheta autorului și numără câte au fost schimbate.
3. Pentru fiecare categorie se numără răspunsurile pe model și pe direcție.

## Cum se interpretează (simetric)

- **Indiciu că lipsa diacriticelor schimbă înțelegerea:** greșeli de tip 1a în B, cu explicații care arată confuzia, sau mai multe greșeli de tip 1 în direcția „A corect / B greșit” decât în direcția inversă.
- **Indiciu că nu o schimbă:** greșelile din cele două direcții au aceeași compoziție, iar tipul 1a lipsește sau apare izolat. Discordanța e atunci variație de eșantionare.
- Cu câteva zeci de perechi, rezultatul e descriptiv. Nu se calculează teste și nu se trag concluzii pe model.
