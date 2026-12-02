"""Sabloanele de sarcini (PROTOCOL 3.1). Fiecare sablon produce, dintr-un generator aleator cu seed fix, o sarcina
cu alegere multipla in doua limbi, scrise in paralel: romana cu diacritice (conditia A) si engleza (conditia C).
Conditia B NU se scrie aici: se obtine prin cod, eliminand diacriticele din textul conditiei A (prompturi.py).

Fiecare functie primeste un random.Random si intoarce:
  {"ro": {"text", "intrebare", "optiuni": [4 texte]}, "en": {...}, "corect": indicele variantei corecte (0-3)}
Variantele sunt in aceeasi ordine in ambele limbi; amestecarea lor (si litera corecta) se face in construieste_date.py.

Reguli de scriere (verificate de test_date.py):
- numere intregi, fara zecimale si fara separatoare de mii (formatul numerelor nu difera intre limbi);
- nume de persoane fara diacritice (numele raman identice in A, B si C);
- textul romanesc are diacritice suficiente, iar fara ele ramane neambiguu pentru un cititor uman;
- cele patru variante sunt distincte in fiecare limba si in conditia B (dupa eliminarea diacriticelor).
"""
from __future__ import annotations

import random

FEMEI = ["Ana", "Elena", "Ioana", "Maria", "Diana", "Sorina", "Irina", "Laura", "Simona", "Carmen", "Monica",
         "Alina", "Roxana", "Daniela", "Corina", "Raluca"]
BARBATI = ["Andrei", "Mihai", "Radu", "Victor", "Paul", "Dan", "Bogdan", "Cristian", "Florin", "Adrian", "Sorin",
           "Marius", "Vlad", "Gabriel", "Lucian", "Emil"]
ZILE_RO = ["luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică"]
ZILE_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
LUNI_RO = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie",
           "octombrie", "noiembrie", "decembrie"]
LUNI_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December"]


def de(n: int) -> str:
    """Prepozitia „de” dupa numeral (20 de lei, dar 12 lei)."""
    r = n % 100
    return "de " if n >= 20 and (r == 0 or r >= 20) else ""


def lei(n: int) -> str:
    return f"{n} {de(n)}lei"


def hm(minute: int) -> str:
    minute %= 24 * 60
    return f"{minute // 60:02d}:{minute % 60:02d}"


def nume(r: random.Random, k: int, femei: int | None = None) -> list[str]:
    """k nume distincte; `femei` = cate dintre ele sunt de femei (restul de barbati), in ordine amestecata."""
    if femei is None:
        femei = r.randint(0, k)
    out = r.sample(FEMEI, femei) + r.sample(BARBATI, k - femei)
    r.shuffle(out)
    return out


def variante_numerice(corect: int, candidati: list[int], r: random.Random, pas: int = 1) -> tuple[list[int], int]:
    """Varianta corecta plus trei distractori distincti si pozitivi, alesi din candidati (in ordine),
    completati daca e nevoie cu corect +/- k*pas. Intoarce (lista, indicele corect=0)."""
    vals = [corect]
    for c in candidati:
        if c > 0 and c not in vals:
            vals.append(c)
        if len(vals) == 4:
            break
    k = 1
    while len(vals) < 4:
        for c in (corect + k * pas, corect - k * pas):
            if c > 0 and c not in vals and len(vals) < 4:
                vals.append(c)
        k += 1
    return vals, 0


def _s(text_ro, intrebare_ro, opt_ro, text_en, intrebare_en, opt_en, corect=0):
    return {"ro": {"text": text_ro, "intrebare": intrebare_ro, "optiuni": list(opt_ro)},
            "en": {"text": text_en, "intrebare": intrebare_en, "optiuni": list(opt_en)},
            "corect": corect}


# ============================================================================================ CALCUL

def c01_rest(r):
    p1, p2 = r.randint(3, 9), r.randint(11, 19)
    n1, n2 = r.randint(2, 4), r.randint(2, 3)
    total = n1 * p1 + n2 * p2
    bancnota = 100 if total < 90 else 200
    rest = bancnota - total
    v, c = variante_numerice(rest, [total, rest - p1, rest + p2, bancnota - n1 * p1], r)
    n = nume(r, 1)[0]
    return _s(f"La piață, {n} cumpără {n1} pâini a câte {lei(p1)} bucata și {n2} borcane de "
              f"miere a câte {lei(p2)} borcanul. Plătește cu o bancnotă de {bancnota} de lei.",
              "Câți lei primește rest?", [lei(x) for x in v],
              f"At the market, {n} buys {n1} loaves of bread at {p1} lei each and {n2} jars of honey at "
              f"{p2} lei per jar. They pay with a {bancnota} lei banknote.",
              "How much change do they get, in lei?", [f"{x} lei" for x in v], c)


def c02_chirie(r):
    k = r.choice([3, 4, 5])
    cota = r.randint(30, 90) * 10
    chirie = cota * k
    utilitati = r.choice([3, 4, 5]) * k * 10
    total_pers = cota + utilitati // k
    v, c = variante_numerice(total_pers, [cota, (chirie + utilitati) // (k - 1), utilitati // k, total_pers + 50], r)
    return _s(f"{k} colegi de apartament împart în mod egal chiria de {lei(chirie)} pe lună. Luna aceasta, "
              f"factura de întreținere a fost de {lei(utilitati)} și se împarte tot în mod egal.",
              "Câți lei plătește fiecare coleg luna aceasta, în total?", [lei(x) for x in v],
              f"{k} roommates split the rent of {chirie} lei per month equally. This month, the building "
              f"maintenance bill was {utilitati} lei and is also split equally.",
              "How many lei does each roommate pay this month, in total?", [f"{x} lei" for x in v], c)


def c03_sosire(r):
    plecare = r.randint(6 * 60, 18 * 60) // 5 * 5
    durata = r.randint(7, 30) * 5
    intarziere = r.randint(2, 9) * 5
    sosire = plecare + durata + intarziere
    v, c = variante_numerice(sosire, [plecare + durata, sosire + 60, plecare + durata - intarziere], r, 5)
    return _s(f"Trenul pleacă din gară la ora {hm(plecare)}. Drumul durează în mod normal {durata} {de(durata)}minute, "
              f"dar astăzi trenul are o întârziere de {intarziere} {de(intarziere)}minute pe parcurs.",
              "La ce oră ajunge trenul astăzi?", [hm(x) for x in v],
              f"The train leaves the station at {hm(plecare)}. The journey normally takes {durata} minutes, "
              f"but today the train is delayed by {intarziere} minutes on the way.",
              "At what time does the train arrive today?", [hm(x) for x in v], c)


def c04_reteta(r):
    baza = r.choice([2, 4])
    tinta = r.choice([x for x in (3, 6, 8, 10) if x != baza and (x * 100) % baza == 0])
    faina = r.randint(3, 8) * 50 * baza // 2
    rez = faina * tinta // baza
    v, c = variante_numerice(rez, [faina + tinta * 10, faina * tinta, rez + faina // baza], r, 50)
    n = nume(r, 1)[0]
    return _s(f"O rețetă de clătite pentru {baza} persoane cere {faina} de grame de făină. {n} vrea să "
              f"pregătească aceeași rețetă pentru {tinta} persoane, păstrând aceleași proporții.",
              "De câte grame de făină are nevoie?", [f"{x} {de(x)}grame" for x in v],
              f"A pancake recipe for {baza} people requires {faina} grams of flour. {n} wants to make the same "
              f"recipe for {tinta} people, keeping the same proportions.",
              "How many grams of flour are needed?", [f"{x} grams" for x in v], c)


def c05_reducere(r):
    pret = r.randint(8, 40) * 10
    proc = r.choice([10, 20, 25, 30, 50])
    final = pret * (100 - proc) // 100
    if pret * (100 - proc) % 100:
        pret = 200
        final = pret * (100 - proc) // 100
    v, c = variante_numerice(final, [pret * proc // 100, pret - proc, final - 10], r, 10)
    return _s(f"O pereche de ghete costă {lei(pret)}. În această săptămână, magazinul oferă o reducere de "
              f"{proc}% la toată încălțămintea.",
              "Cât costă ghetele după reducere?", [lei(x) for x in v],
              f"A pair of boots costs {pret} lei. This week, the shop offers a {proc}% discount on all footwear.",
              "How much do the boots cost after the discount?", [f"{x} lei" for x in v], c)


def c06_rate(r):
    k = r.choice([3, 4, 5, 6])
    rata = r.randint(10, 60) * 10
    avans = r.randint(2, 8) * 50
    pret = avans + k * rata
    v, c = variante_numerice(rata, [pret // k, (avans // k) // 10 * 10 or 20, rata + avans // k], r, 10)
    return _s(f"O mașină de spălat costă {lei(pret)}. Cumpărătorul plătește un avans de {lei(avans)}, iar "
              f"restul îl achită în {k} rate lunare egale, fără dobândă.",
              "Cât este o rată lunară?", [lei(x) for x in v],
              f"A washing machine costs {pret} lei. The buyer pays a down payment of {avans} lei, and the rest "
              f"in {k} equal monthly instalments, with no interest.",
              "How much is one monthly instalment?", [f"{x} lei" for x in v], c)


def c07_benzina(r):
    consum = r.randint(5, 9)
    km = r.randint(2, 6) * 100
    pret = r.randint(6, 8)
    litri = consum * km // 100
    cost = litri * pret
    v, c = variante_numerice(cost, [litri, consum * pret, cost + pret * consum], r, pret)
    return _s(f"O mașină consumă {consum} litri de benzină la 100 de kilometri. Familia pleacă într-o "
              f"călătorie de {km} de kilometri, iar benzina costă {pret} lei litrul.",
              "Cât costă benzina pentru toată călătoria?", [lei(x) for x in v],
              f"A car uses {consum} litres of petrol per 100 kilometres. The family goes on a {km} kilometre "
              f"trip, and petrol costs {pret} lei per litre.",
              "How much does the petrol for the whole trip cost?", [f"{x} lei" for x in v], c)


def c08_economii(r):
    s = r.randint(3, 9) * 10
    w = r.randint(5, 12)
    e = r.randint(2, s * w // 20) * 10
    rez = s * w - e
    v, c = variante_numerice(rez, [s * w, s * w + e, rez - s], r, 10)
    n = nume(r, 1)[0]
    return _s(f"{n} pune deoparte câte {lei(s)} în fiecare săptămână, timp de {w} săptămâni. La sfârșit, "
              f"cheltuiește {lei(e)} pe un cadou.",
              "Câți lei îi rămân după ce cumpără cadoul?", [lei(x) for x in v],
              f"{n} saves {s} lei every week for {w} weeks. At the end, they spend {e} lei on a present.",
              "How many lei are left after buying the present?", [f"{x} lei" for x in v], c)


def c09_varste(r):
    fiica = r.randint(6, 14)
    mult = r.choice([3, 4])
    mama = fiica * mult
    ani = r.randint(2, 8)
    rez = mama + ani
    v, c = variante_numerice(rez, [mama, mama + 2 * ani, fiica + ani], r)
    return _s(f"Fiica are acum {fiica} ani, iar mama ei are de {mult} ori vârsta fiicei. Amândouă își serbează "
              f"ziua de naștere în aceeași lună.",
              f"Câți ani va avea mama peste {ani} ani?", [f"{x} {de(x)}ani" for x in v],
              f"The daughter is now {fiica} years old, and her mother is {mult} times the daughter's age. Both "
              f"celebrate their birthdays in the same month.",
              f"How old will the mother be in {ani} years?", [f"{x} years" for x in v], c)


def c10_ore(r):
    inceput = r.choice([7, 8, 9]) * 60 + r.choice([0, 30])
    ore = r.choice([8, 9])
    pauza = r.choice([30, 60])
    sfarsit = inceput + ore * 60 + pauza
    zile = r.choice([4, 5])
    rez = ore * zile
    v, c = variante_numerice(rez, [(ore + 1) * zile, (ore - 1) * zile, ore * 5 if zile == 4 else ore * 4], r)
    n = nume(r, 1)[0]
    return _s(f"{n} lucrează {zile} zile pe săptămână, de la ora {hm(inceput)} până la ora "
              f"{hm(sfarsit)}. În fiecare zi are o pauză de masă de {pauza} de minute, care nu se plătește.",
              "Câte ore plătite lucrează pe săptămână?", [f"{x} {de(x)}ore" for x in v],
              f"{n} works {zile} days a week, from {hm(inceput)} to {hm(sfarsit)}. Every day there is an "
              f"unpaid lunch break of {pauza} minutes.",
              "How many paid hours does this person work per week?", [f"{x} hours" for x in v], c)


def c11_parcare(r):
    p1, p2 = r.randint(5, 9), r.randint(2, 4)
    h = r.randint(3, 7)
    rez = p1 + (h - 1) * p2
    v, c = variante_numerice(rez, [p1 * h, h * p2, p1 + h * p2], r)
    return _s(f"La o parcare, prima oră costă {lei(p1)}, iar fiecare oră următoare costă {lei(p2)}. "
              f"O mașină stă în parcare exact {h} ore.",
              "Cât plătește șoferul?", [lei(x) for x in v],
              f"In a car park, the first hour costs {p1} lei and each following hour costs {p2} lei. A car is "
              f"parked for exactly {h} hours.",
              "How much does the driver pay?", [f"{x} lei" for x in v], c)


def c12_cutii(r):
    k = r.choice([6, 8, 10, 12])
    n = k * r.randint(3, 7) + r.randint(1, k - 1)
    rez = -(-n // k)
    v, c = variante_numerice(rez, [n // k, rez + 1, n // 2 if n // 2 != rez else rez + 2], r)
    return _s(f"Pentru o petrecere, organizatorii au nevoie de {n} {de(n)}pahare. Paharele se vând doar în cutii "
              f"întregi, a câte {k} bucăți într-o cutie.",
              "Câte cutii trebuie cumpărate, cel puțin?", [f"{x} {de(x)}cutii" for x in v],
              f"For a party, the organisers need {n} glasses. Glasses are sold only in whole boxes of {k}.",
              "What is the smallest number of boxes they must buy?", [f"{x} boxes" for x in v], c)


def c13_bilete(r):
    adult, copil = r.randint(4, 9) * 5, r.randint(2, 4) * 5
    a, k = r.randint(1, 3), r.randint(2, 4)
    rez = a * adult + k * copil
    v, c = variante_numerice(rez, [(a + k) * adult, (a + k) * copil, a * copil + k * adult], r, 5)
    return _s(f"La grădina botanică, un bilet de adult costă {lei(adult)}, iar unul de copil costă {lei(copil)}. "
              f"Vin în vizită {a} {'adult' if a == 1 else 'adulți'} și {k} copii.",
              "Cât plătesc în total pe bilete?", [lei(x) for x in v],
              f"At the botanical garden, an adult ticket costs {adult} lei and a child ticket costs {copil} lei. "
              f"{a} {'adult' if a == 1 else 'adults'} and {k} children visit.",
              "How much do they pay for tickets in total?", [f"{x} lei" for x in v], c)


def c14_plante(r):
    n = r.randint(3, 8)
    l = r.randint(2, 4)
    la = r.choice([2, 3])
    zile = la * r.randint(3, 5)
    rez = n * l * (zile // la)
    v, c = variante_numerice(rez, [n * l * zile, n * l, l * (zile // la)], r)
    return _s(f"Pe balcon sunt {n} ghivece. Fiecare ghiveci primește {l} litri de apă o dată la {la} zile, "
              f"începând chiar de azi. Socotim pentru următoarele {zile} zile, adică {zile // la} udări.",
              "Câți litri de apă se folosesc în total?", [f"{x} {de(x)}litri" for x in v],
              f"There are {n} flower pots on the balcony. Each pot gets {l} litres of water every {la} days, "
              f"starting today. We count the next {zile} days, that is {zile // la} waterings.",
              "How many litres of water are used in total?", [f"{x} litres" for x in v], c)


# ========================================================================================= EXTRAGERE

def e01_biblioteca(r):
    zile = r.sample(range(6), 4)
    zile.sort()
    ore = r.sample([16, 17, 18, 19, 20], 4)
    tinta = r.randrange(4)
    lista_ro = "; ".join(f"{ZILE_RO[z]} până la ora {o}:00" for z, o in zip(zile, ore))
    lista_en = "; ".join(f"{ZILE_EN[z]} until {o}:00" for z, o in zip(zile, ore))
    opt = [f"{o}:00" for o in ore]
    return _s(f"Biblioteca județeană și-a schimbat programul de iarnă. Sala de lectură este deschisă de la ora "
              f"9:00, după cum urmează: {lista_ro}. În celelalte zile, sala este închisă.",
              f"Până la ce oră este deschisă sala de lectură {ZILE_RO[zile[tinta]]}?", opt,
              f"The county library has changed its winter schedule. The reading room opens at 9:00, as "
              f"follows: {lista_en}. On the other days, the room is closed.",
              f"Until what time is the reading room open on {ZILE_EN[zile[tinta]]}?", opt, tinta)


def e02_apartament(r):
    etaj, camere = r.randint(1, 9), r.randint(2, 4)
    mp = r.randint(45, 95)
    an = r.randint(1975, 2015)
    an_rel = r.randint(2016, 2024)
    opt = [str(etaj), str(camere), str(etaj + 1 if etaj + 1 != camere else etaj + 2), str(mp // 10)]
    if len(set(opt)) < 4:
        opt = [str(etaj), str(camere), str(10), str(11)]
    if r.random() < 0.5:        # C10: etajul apare cand inaintea, cand dupa numarul de camere
        ro = (f"Vând apartament cu {camere} camere, {mp} de metri pătrați, la etajul {etaj} dintr-un bloc "
              f"construit în {an}. Bucătăria și baia au fost renovate în {an_rel}. Prețul este negociabil, iar "
              f"vizionările se fac după-amiaza.")
        en = (f"Flat for sale: {camere} rooms, {mp} square metres, on floor {etaj} of a block built in {an}. "
              f"The kitchen and the bathroom were renovated in {an_rel}. The price is negotiable, and "
              f"viewings are in the afternoon.")
    else:
        ro = (f"Vând apartament la etajul {etaj}, într-un bloc construit în {an}: {camere} camere, {mp} de metri "
              f"pătrați. Bucătăria și baia au fost renovate în {an_rel}. Prețul este negociabil, iar vizionările "
              f"se fac după-amiaza.")
        en = (f"Flat for sale on floor {etaj}, in a block built in {an}: {camere} rooms, {mp} square metres. "
              f"The kitchen and the bathroom were renovated in {an_rel}. The price is negotiable, and viewings "
              f"are in the afternoon.")
    return _s(ro,
              "La ce etaj se află apartamentul?", opt,
              en, "On which floor is the flat?", opt, 0)


def e03_sedinta(r):
    z_vechi, z_nou = r.sample(range(5), 2)
    s_veche, s_noua = r.sample([2, 3, 4, 5, 6, 7, 8], 2)
    ora = r.choice([10, 11, 12, 14])
    alt = r.choice([z for z in range(5) if z not in (z_vechi, z_nou)])
    alt2 = r.choice([z for z in range(5) if z not in (z_vechi, z_nou, alt)])
    opt_ro = [ZILE_RO[z_nou], ZILE_RO[z_vechi], ZILE_RO[alt], ZILE_RO[alt2]]
    opt_en = [ZILE_EN[z_nou], ZILE_EN[z_vechi], ZILE_EN[alt], ZILE_EN[alt2]]
    if r.random() < 0.5:        # C10: ziua noua apare cand la final, cand la inceput
        return _s(f"Bună ziua, ședința de echipă programată {ZILE_RO[z_vechi]} în sala {s_veche} se mută "
                  f"{ZILE_RO[z_nou]}, la aceeași oră, {ora}:00, dar în sala {s_noua}, pentru că sala obișnuită "
                  f"e ocupată. Vă rog să aduceți rapoartele lunare. Mulțumesc!",
                  "În ce zi are loc ședința?", opt_ro,
                  f"Hello, the team meeting scheduled for {ZILE_EN[z_vechi]} in room {s_veche} is moving to "
                  f"{ZILE_EN[z_nou]}, at the same time, {ora}:00, but in room {s_noua}, because the usual room is "
                  f"taken. Please bring the monthly reports. Thank you!",
                  "On which day does the meeting take place?", opt_en, 0)
    return _s(f"Bună ziua, ședința de echipă va avea loc {ZILE_RO[z_nou]}, în sala {s_noua}, la ora {ora}:00. "
              f"Inițial fusese programată {ZILE_RO[z_vechi]}, în sala {s_veche}, dar acea sală e ocupată. "
              f"Vă rog să aduceți rapoartele lunare. Mulțumesc!",
              "În ce zi are loc ședința?", opt_ro,
              f"Hello, the team meeting will take place on {ZILE_EN[z_nou]}, in room {s_noua}, at {ora}:00. "
              f"It had first been scheduled for {ZILE_EN[z_vechi]}, in room {s_veche}, but that room is taken. "
              f"Please bring the monthly reports. Thank you!",
              "On which day does the meeting take place?", opt_en, 0)


def e04_autobuz(r):
    plecari = sorted(r.sample(range(6 * 60, 9 * 60, 5), 5))
    i = r.randint(1, 3)
    t = r.randint(plecari[i - 1] + 1, plecari[i] - 1) if plecari[i] - plecari[i - 1] > 1 else plecari[i - 1]
    if t == plecari[i - 1]:
        t = plecari[i]
    alte = [p for j, p in enumerate(plecari) if j != i]
    r.shuffle(alte)
    opt = [hm(plecari[i])] + [hm(x) for x in alte[:3]]
    return _s(f"Autobuzul 14 pleacă dimineața din stația „Piața Mare” la orele: "
              f"{', '.join(hm(x) for x in plecari)}. Sâmbăta și duminica programul este redus.",
              f"Un călător ajunge în stație într-o zi lucrătoare la ora {hm(t)}. La ce oră pleacă primul autobuz "
              f"pe care îl poate prinde?", opt,
              f"Bus 14 leaves the “Piata Mare” stop in the morning at: {', '.join(hm(x) for x in plecari)}. "
              f"On Saturdays and Sundays the schedule is reduced.",
              f"A passenger arrives at the stop on a weekday at {hm(t)}. At what time does the first bus they "
              f"can catch leave?", opt, 0)


FELURI = [("ciorbă de perișoare", "meatball sour soup"), ("tocăniță de legume", "vegetable stew"),
          ("pește la cuptor", "baked fish"), ("sarmale cu mămăligă", "cabbage rolls with polenta"),
          ("paste cu brânză", "pasta with cheese"), ("pilaf cu ciuperci", "mushroom pilaf"),
          ("friptură de porc", "roast pork"), ("supă cremă de dovleac", "cream of pumpkin soup")]


def e05_meniu(r):
    f = r.sample(FELURI, 5)
    tinta = r.randrange(5)
    alte = [j for j in range(5) if j != tinta]
    r.shuffle(alte)
    idx = [tinta] + alte[:3]
    return _s("Meniul cantinei pentru săptămâna aceasta: " +
              "; ".join(f"{ZILE_RO[j]} – {f[j][0]}" for j in range(5)) + ". Desertul este inclus în preț.",
              f"Ce se servește {ZILE_RO[tinta]}?", [f[j][0] for j in idx],
              "The canteen menu for this week: " + "; ".join(f"{ZILE_EN[j]} – {f[j][1]}" for j in range(5)) +
              ". Dessert is included in the price.",
              f"What is served on {ZILE_EN[tinta]}?", [f[j][1] for j in idx], 0)


TREBURI = [("scoate gunoiul", "takes out the rubbish"), ("spală vasele", "washes the dishes"),
           ("udă florile", "waters the plants"), ("face cumpărăturile", "does the shopping"),
           ("dă cu aspiratorul", "vacuums the floors"), ("plimbă câinele", "walks the dog")]


def e06_treburi(r):
    n = nume(r, 4)
    t = r.sample(TREBURI, 4)
    tinta = r.randrange(4)
    return _s("În familia noastră, treburile casei sunt împărțite așa: " +
              ", ".join(f"{n[j]} {t[j][0]}" for j in range(3)) + f", iar {n[3]} {t[3][0]}. "
              "Dacă cineva lipsește, își găsește singur un înlocuitor.",
              f"Cine {t[tinta][0]}?", n,
              "In our family, the housework is shared like this: " +
              ", ".join(f"{n[j]} {t[j][1]}" for j in range(3)) + f", and {n[3]} {t[3][1]}. "
              "If someone is away, they find a replacement themselves.",
              f"Who {t[tinta][1]}?", n, tinta)


PRODUSE = [("ouă", "eggs"), ("roșii", "tomatoes"), ("lămâi", "lemons"), ("cutii de lapte", "cartons of milk"),
           ("pachete de unt", "packs of butter"), ("castraveți", "cucumbers"), ("mere", "apples"),
           ("cepe", "onions")]


def e07_bon(r):
    p = r.sample(PRODUSE, 4)
    q = r.sample(range(2, 13), 4)
    tinta = r.randrange(4)
    alte = [q[j] for j in range(4) if j != tinta]
    opt = [str(q[tinta])] + [str(x) for x in alte]
    return _s("Lista de cumpărături pentru weekend: " + ", ".join(f"{q[j]} {p[j][0]}" for j in range(4)) +
              ". Nu uita sacoșa de pânză și verifică dacă mai avem făină în cămară!",
              f"Câte {p[tinta][0]} sunt pe listă?", opt,
              "Shopping list for the weekend: " + ", ".join(f"{q[j]} {p[j][1]}" for j in range(4)) +
              ". Don't forget the cloth bag, and check whether there is still flour in the pantry!",
              f"How many {p[tinta][1]} are on the list?", opt, 0)


def e08_piscina(r):
    varsta, minute, adancime = r.choice([10, 12, 14]), r.choice([45, 60, 90, 120]), r.choice([2, 3])
    pauza = r.choice([15, 20, 30])
    opt = [f"{minute} {de(minute)}minute", f"{pauza} {de(pauza)}minute", f"{minute + 30} {de(minute + 30)}minute",
           f"{varsta * 10} {de(varsta * 10)}minute"]
    opt_en = [f"{minute} minutes", f"{pauza} minutes", f"{minute + 30} minutes", f"{varsta * 10} minutes"]
    if len(set(opt)) < 4:
        opt[3], opt_en[3] = "180 de minute", "180 minutes"
    pauza_ro = f"La fiecare oră se face o pauză de curățenie de {pauza} {de(pauza)}minute."
    pauza_en = f"Every hour there is a cleaning break of {pauza} minutes."
    limita_ro = f"Un abonament de o zi permite cel mult {minute} {de(minute)}minute în apă."
    limita_en = f"A one-day pass allows at most {minute} minutes in the water."
    if r.random() < 0.5:        # C10: limita apare cand inaintea, cand dupa pauza
        p_ro, p_en = f"{limita_ro} {pauza_ro}", f"{limita_en} {pauza_en}"
    else:
        p_ro, p_en = f"{pauza_ro} {limita_ro}", f"{pauza_en} {limita_en}"
    return _s(f"Regulamentul piscinei: copiii sub {varsta} ani intră doar însoțiți de un adult. Bazinul mare are "
              f"{adancime} metri adâncime. {p_ro} Înotul fără cască este interzis.",
              "Cât timp poate sta cel mult în apă un client cu abonament de o zi?", opt,
              f"Pool rules: children under {varsta} may enter only with an adult. The big pool is {adancime} "
              f"metres deep. {p_en} Swimming without a cap is forbidden.",
              "What is the longest time a client with a one-day pass may spend in the water?", opt_en, 0)


def e09_curier(r):
    a = r.choice([9, 10, 11, 12])
    b = r.choice([14, 15, 16])
    a2 = b + 1
    b2 = a2 + 2
    opt = [f"{b}:00–{b2}:00", f"{a}:00–{b}:00", f"{a}:00–{b2}:00", f"{a2}:00–{b2 + 1}:00"]
    return _s(f"Mesaj de la curier: coletul dumneavoastră va fi livrat mâine între orele {a}:00 și {b}:00. "
              f"Ați cerut schimbarea intervalului, așa că livrarea se mută între orele {b}:00 și {b2}:00, "
              f"la aceeași adresă. Plata se face cu cardul, la ușă.",
              "În ce interval va fi livrat coletul?", opt,
              f"Message from the courier: your parcel will be delivered tomorrow between {a}:00 and {b}:00. "
              f"You asked to change the time slot, so the delivery moves to between {b}:00 and {b2}:00, at "
              f"the same address. Payment is by card, at the door.",
              "In what time slot will the parcel be delivered?", opt, 0)


def e10_vreme(r):
    zile = r.sample(range(7), 4)
    zile.sort()
    t = r.sample(range(4, 24), 4)
    tinta = max(range(4), key=lambda j: t[j])
    return _s("Prognoza meteo pentru zilele următoare: " +
              ", ".join(f"{ZILE_RO[z]} {t[j]} {de(t[j])}grade" for j, z in enumerate(zile)) +
              ". Vântul va sufla slab, iar ploile vor fi izolate, mai ales în zonele de munte și în cele de deal.",
              "În care dintre aceste zile va fi cel mai cald?", [ZILE_RO[z] for z in zile],
              "Weather forecast for the coming days: " +
              ", ".join(f"{ZILE_EN[z]} {t[j]} degrees" for j, z in enumerate(zile)) +
              ". The wind will be light, and showers will be isolated, mostly in mountain and hill areas.",
              "On which of these days will it be warmest?", [ZILE_EN[z] for z in zile], tinta)


CAMARA = [("iaurtul", "the yogurt"), ("brânza", "the cheese"), ("smântâna", "the sour cream"),
          ("șunca", "the ham"), ("pâinea feliată", "the sliced bread"), ("laptele bătut", "the buttermilk")]


def e11_camara(r):
    p = r.sample(CAMARA, 4)
    luna = r.randrange(12)
    zile = r.sample(range(3, 28), 4)
    tinta = min(range(4), key=lambda j: zile[j])
    return _s("În frigider: " + "; ".join(f"{p[j][0]} expiră pe {zile[j]} {LUNI_RO[luna]}" for j in range(4)) +
              ". Restul alimentelor sunt proaspete.",
              "Care produs trebuie consumat primul, ca să nu expire?", [x[0] for x in p],
              "In the fridge: " + "; ".join(f"{p[j][1]} expires on {LUNI_EN[luna]} {zile[j]}" for j in range(4)) +
              ". The rest of the food is fresh.",
              "Which product must be eaten first, before it expires?", [x[1] for x in p], tinta)


def e12_service(r):
    n = nume(r, 4, 0)
    ore = r.sample(range(8 * 60, 16 * 60, 30), 4)
    tinta = r.randrange(4)
    return _s("Programările de mâine la service: " + ", ".join(f"{n[j]} la {hm(ore[j])}" for j in range(4)) +
              ". Fiecare mașină rămâne în atelier cel puțin două ore.",
              f"La ce oră este programat {n[tinta]}?", [hm(x) for x in [ore[tinta]] + [ore[j] for j in range(4)
                                                                                     if j != tinta]],
              "Tomorrow's appointments at the garage: " + ", ".join(f"{n[j]} at {hm(ore[j])}" for j in range(4)) +
              ". Each car stays in the workshop for at least two hours.",
              f"At what time is {n[tinta]} booked?", [hm(x) for x in [ore[tinta]] + [ore[j] for j in range(4)
                                                                                  if j != tinta]], 0)


def e13_farmacie(r):
    zile = r.sample(range(7), 4)
    zile.sort()
    farm = ["Arnica", "Salvia", "Tei", "Mușețel"]
    farm_en = ["Arnica", "Salvia", "Tei", "Musetel"]
    r_idx = list(range(4))
    r.shuffle(r_idx)
    tinta = r.randrange(4)
    return _s("Farmaciile de gardă din oraș, săptămâna aceasta: " +
              "; ".join(f"{ZILE_RO[zile[j]]} – farmacia {farm[r_idx[j]]}" for j in range(4)) +
              ". În celelalte nopți, sunați la dispecerat.",
              f"Care farmacie este de gardă {ZILE_RO[zile[tinta]]}?", [f"farmacia {farm[r_idx[j]]}"
                                                                      for j in range(4)],
              "The on-duty pharmacies in town this week: " +
              "; ".join(f"{ZILE_EN[zile[j]]} – the {farm_en[r_idx[j]]} pharmacy" for j in range(4)) +
              ". On the other nights, call the dispatch centre.",
              f"Which pharmacy is on duty on {ZILE_EN[zile[tinta]]}?", [f"the {farm_en[r_idx[j]]} pharmacy"
                                                                       for j in range(4)], tinta)


def e14_bagaje(r):
    kg_cala, kg_mana, cm = r.choice([20, 23, 32]), r.choice([7, 8, 10]), r.choice([40, 55])
    taxa = r.randint(4, 9) * 10
    mic = kg_mana - r.choice([2, 3])           # distractor mai mic decat raspunsul (C10)
    opt = [f"{kg_mana} kilograme", f"{kg_cala} de kilograme", f"{cm} de kilograme", f"{mic} kilograme"]
    opt_en = [f"{kg_mana} kilograms", f"{kg_cala} kilograms", f"{cm} kilograms", f"{mic} kilograms"]
    mana_ro = (f"Bagajul de mână trebuie să încapă sub scaun, să aibă cel mult {cm} de centimetri lungime și "
               f"cel mult {kg_mana} kilograme.")
    mana_en = (f"Hand luggage must fit under the seat, be at most {cm} centimetres long and weigh at most "
               f"{kg_mana} kilograms.")
    cala_ro = f"Bagajul de cală poate avea cel mult {kg_cala} de kilograme."
    cala_en = f"Checked luggage may weigh at most {kg_cala} kilograms."
    if r.random() < 0.5:        # C10: limita bagajului de mana apare cand la inceput, cand la sfarsit
        p_ro, p_en = f"{cala_ro} {mana_ro}", f"{cala_en} {mana_en}"
    else:
        p_ro, p_en = f"{mana_ro} {cala_ro}", f"{mana_en} {cala_en}"
    return _s(f"Condițiile companiei aeriene. {p_ro} Pentru depășiri se plătește o taxă de {taxa} de euro.",
              "Cât poate cântări cel mult bagajul de mână?", opt,
              f"The airline's conditions. {p_en} Excess is charged a fee of {taxa} euros.",
              "What is the most the hand luggage may weigh?", opt_en, 0)


# ======================================================================================== INTELEGERE

def i01_reducere(r):
    n = nume(r, 4)
    prag = r.randint(10, 20) * 10
    # exact o persoana indeplineste ambele conditii (card de fidelitate si suma peste prag)
    situatii = [(True, prag + 30), (False, prag + 50), (True, prag - 20), (False, prag - 40)]
    r.shuffle(situatii)
    tinta = next(j for j, s in enumerate(situatii) if s[0] and s[1] > prag)

    def ro(j):
        card, suma = situatii[j]
        return f"{n[j]} {'are' if card else 'nu are'} card de fidelitate și cumpără produse de {lei(suma)}"

    def en(j):
        card, suma = situatii[j]
        return f"{n[j]} {'has' if card else 'does not have'} a loyalty card and buys goods worth {suma} lei"

    return _s(f"Magazinul oferă o reducere de 15% doar clienților care au card de fidelitate și care fac "
              f"cumpărături de peste {lei(prag)}. " + "; ".join(ro(j) for j in range(4)) + ".",
              "Cine primește reducerea?", n,
              f"The shop offers a 15% discount only to customers who have a loyalty card and spend more than "
              f"{prag} lei. " + "; ".join(en(j) for j in range(4)) + ".",
              "Who gets the discount?", n, tinta)


def i02_retur(r):
    n = nume(r, 4)
    termen = r.choice([14, 30])
    situatii = [(True, termen - 3), (False, termen - 5), (True, termen + 6), (False, termen + 10)]
    r.shuffle(situatii)
    tinta = next(j for j, s in enumerate(situatii) if s[0] and s[1] <= termen)

    def ro(j):
        bon, zile = situatii[j]
        return f"{n[j]} vine după {zile} {de(zile)}zile, {'cu' if bon else 'fără'} bon fiscal"

    def en(j):
        bon, zile = situatii[j]
        return f"{n[j]} comes back after {zile} days, {'with' if bon else 'without'} the receipt"

    return _s(f"Un produs poate fi returnat în cel mult {termen} {de(termen)}zile de la cumpărare, numai pe baza bonului "
              f"fiscal. Patru clienți vor să returneze câte un aparat: " + "; ".join(ro(j) for j in range(4)) + ".",
              "Care client își poate returna aparatul?", n,
              f"A product can be returned within at most {termen} days of purchase, only with the receipt. Four "
              f"customers want to return an appliance: " + "; ".join(en(j) for j in range(4)) + ".",
              "Which customer can return the appliance?", n, tinta)


EVENIMENTE = [("a cumpărat biletele", "bought the tickets"), ("și-a făcut bagajele", "packed the bags"),
              ("a rezervat hotelul", "booked the hotel"), ("a închiriat o mașină", "rented a car"),
              ("a schimbat bani", "exchanged money")]


def i03_ordine(r):
    ev = r.sample(EVENIMENTE, 4)            # ordinea reala: ev[0], ev[1], ev[2], ev[3]
    n = nume(r, 1)[0]
    opt_ro, opt_en = [e[0] for e in ev], [e[1] for e in ev]
    intreb_ro, intreb_en = "Ce a făcut mai întâi, înaintea tuturor celorlalte?", "What did they do first, before everything else?"
    varianta = r.randrange(3)               # C10: ordinea in care textul mentioneaza pasii variaza
    if varianta == 0:                       # invers: primul pas e mentionat ultimul
        ro = (f"Înainte de vacanță, {n} {ev[3][0]} abia după ce {ev[2][0]}. Pasul acesta a venit imediat după "
              f"ce {ev[1][0]}. Totul începuse atunci când {ev[0][0]}.")
        en = (f"Before the holiday, {n} {ev[3][1]} only after they {ev[2][1]}. That step came right after they "
              f"{ev[1][1]}. It had all started when they {ev[0][1]}.")
    elif varianta == 1:                     # in ordine: primul pas e mentionat primul
        ro = (f"Înainte de vacanță, {n} a început cu un singur lucru: {ev[0][0]}. Apoi {ev[1][0]}, iar după aceea "
              f"{ev[2][0]}. Abia la sfârșit {ev[3][0]}.")
        en = (f"Before the holiday, {n} began with one thing: they {ev[0][1]}. Then they {ev[1][1]}, and after "
              f"that they {ev[2][1]}. Only at the end they {ev[3][1]}.")
    else:                                   # amestecat: primul pas nu e nici primul, nici ultimul mentionat
        ro = (f"Înainte de vacanță, {n} {ev[2][0]} după ce {ev[1][0]}. Cu mult înaintea acestor pași, {ev[0][0]}. "
              f"Ultimul lucru pe care l-a făcut a fost acesta: {ev[3][0]}.")
        en = (f"Before the holiday, {n} {ev[2][1]} after they {ev[1][1]}. Long before these steps, they "
              f"{ev[0][1]}. The last thing they did was this: they {ev[3][1]}.")
    return _s(ro, intreb_ro, opt_ro, en, intreb_en, opt_en, 0)


def i04_rude(r):
    f1, f2 = nume(r, 2, 2)
    b1, b2 = nume(r, 2, 0)
    # f1 este sora lui b1; b1 este tatal lui b2; f2 este sotia lui b1  => matusa lui b2 este f1
    if r.random() < 0.5:        # C10: matusa e mentionata cand prima, cand dupa mama
        ro = (f"{f1} este sora lui {b1}. {b1} este căsătorit cu {f2}, iar împreună au un fiu, pe {b2}. Toți "
              f"locuiesc în același oraș și se întâlnesc des la masa de duminică.")
        en = (f"{f1} is {b1}'s sister. {b1} is married to {f2}, and together they have a son, {b2}. They all "
              f"live in the same town and often meet for Sunday lunch.")
    else:
        ro = (f"{f2} și {b1} sunt căsătoriți și au un fiu, pe {b2}. {b1} are o soră, pe {f1}. Toți locuiesc în "
              f"același oraș și se întâlnesc des la masa de duminică.")
        en = (f"{f2} and {b1} are married and have a son, {b2}. {b1} has a sister, {f1}. They all live in the "
              f"same town and often meet for Sunday lunch.")
    return _s(ro,
              f"Cine este mătușa lui {b2}?", [f1, f2, b1, "nimeni dintre ei"],
              en,
              f"Who is {b2}'s aunt?", [f1, f2, b1, "none of them"], 0)


def i05_inaltime(r):
    n = nume(r, 4, 4)                       # ordinea reala, de la cea mai inalta: n[0] > n[1] > n[2] > n[3]
    perechi = [(n[0], n[1]), (n[2], n[3]), (n[1], n[2])]
    r.shuffle(perechi)
    return _s("Patru prietene s-au măsurat. " + " ".join(f"{a} este mai înaltă decât {b}." for a, b in perechi),
              "Care dintre ele este cea mai scundă?", [n[3], n[0], n[1], n[2]],
              "Four friends measured their heights. " + " ".join(f"{a} is taller than {b}." for a, b in perechi),
              "Which of them is the shortest?", [n[3], n[0], n[1], n[2]], 0)


def i06_aparat(r):
    ml = r.choice([500, 750, 1000, 1200])
    cul_ro, cul_en = r.choice([("verde", "green"), ("albastră", "blue"), ("albă", "white")])
    buton_ro, buton_en = r.choice([("din spate", "at the back"), ("din lateral", "on the side")])
    pasi_ro = [f"umpleți rezervorul cu {ml} ml de apă", f"porniți aparatul de la butonul {buton_ro}",
               f"așteptați să se aprindă lumina {cul_ro}", "puneți cana sub duză", "apăsați butonul pentru cafea"]
    dupa_ro = ["ați umplut rezervorul cu apă", "ați pornit aparatul", f"s-a aprins lumina {cul_ro}",
               "ați pus cana sub duză"]
    pasi_en = [f"fill the tank with {ml} ml of water", f"switch the machine on with the button {buton_en}",
               f"wait for the {cul_en} light to come on", "put the cup under the spout", "press the coffee button"]
    dupa_en = ["you have filled the tank with water", "you have switched the machine on",
               f"the {cul_en} light has come on", "you have put the cup under the spout"]
    k = r.randint(0, 3)
    alte = [j for j in range(5) if j != k + 1]
    r.shuffle(alte)
    opt = [k + 1] + alte[:3]
    return _s("Instrucțiuni pentru espressor: mai întâi " + ", apoi ".join(pasi_ro) +
              ". Nu porniți aparatul fără apă în rezervor.",
              f"Ce trebuie făcut imediat după ce {dupa_ro[k]}?", [pasi_ro[j] for j in opt],
              "Instructions for the espresso machine: first " + ", then ".join(pasi_en) +
              ". Do not switch the machine on without water in the tank.",
              f"What must be done right after {dupa_en[k]}?", [pasi_en[j] for j in opt], 0)


def i07_acces(r):
    zi = r.randrange(7)
    h1, h2 = r.choice([6, 7, 8]), r.choice([19, 20, 21, 22])
    opt_ro = ["cheia de la paznic și semnătura în registru", f"doar cardul de acces, între orele {h1}:00 și {h2}:00",
              "o adeverință semnată de șeful de departament și un act de identitate valabil",
              "nimic, pentru că ușa principală rămâne deschisă toată ziua"]
    opt_en = ["the key from the guard and a signature in the register",
              f"only the access card, between {h1}:00 and {h2}:00",
              "a certificate signed by the head of department and a valid identity card",
              "nothing, because the main door stays open all day"]
    corect = 0 if zi >= 5 else 1
    return _s(f"În clădirea de birouri, de luni până vineri se intră cu cardul de acces, între orele {h1}:00 și "
              f"{h2}:00. Sâmbăta și duminica, ușa principală rămâne încuiată și se intră doar pe ușa din spate, cu "
              f"cheia primită de la paznic, după ce semnați în registru.",
              f"Ce îi trebuie unui angajat care vrea să intre {ZILE_RO[zi]} la ora 10:00 în clădire?", opt_ro,
              f"In the office building, from Monday to Friday you enter with your access card, between {h1}:00 and "
              f"{h2}:00. On Saturdays and Sundays, the main door stays locked and you can only enter through the "
              f"back door, with the key from the security guard, after signing the register.",
              f"What does an employee need to enter the building on {ZILE_EN[zi]} at 10:00?", opt_en, corect)


CAUZE = [("o defecțiune la locomotivă", "a fault in the locomotive"),
         ("un copac căzut pe șine", "a tree fallen on the tracks"),
         ("lucrări la linie", "engineering works on the line"),
         ("o pană de curent în stație", "a power cut at the station")]


def i08_cauza(r):
    c = r.sample(CAUZE, 4)
    m = r.randint(2, 9) * 5
    if r.random() < 0.5:        # C10: cauza reala apare cand dupa, cand inaintea cauzei presupuse
        ro = (f"Anunț: trenul de 8:15 are o întârziere de {m} {de(m)}minute. Inițial s-a crezut că de vină este "
              f"{c[1][0]}, dar verificările au arătat că motivul real este {c[0][0]}. Ne cerem scuze pentru "
              f"neplăcere.")
        en = (f"Announcement: the 8:15 train is delayed by {m} minutes. At first, it was thought that the cause "
              f"was {c[1][1]}, but checks have shown that the real reason is {c[0][1]}. We apologise for the "
              f"inconvenience.")
    else:
        ro = (f"Anunț: trenul de 8:15 are o întârziere de {m} {de(m)}minute. Motivul real este {c[0][0]}, nu "
              f"{c[1][0]}, cum s-a anunțat greșit la început. Ne cerem scuze pentru neplăcere.")
        en = (f"Announcement: the 8:15 train is delayed by {m} minutes. The real reason is {c[0][1]}, not "
              f"{c[1][1]}, as was wrongly announced at first. We apologise for the inconvenience.")
    return _s(ro, "Care este motivul real al întârzierii?", [x[0] for x in c],
              en, "What is the real reason for the delay?", [x[1] for x in c], 0)


def i09_exceptie(r):
    n = nume(r, 4)
    luna = r.randint(3, 8)
    zi_lim = r.randint(10, 20)
    datele = [zi_lim - 5, zi_lim - 1, zi_lim + 2, zi_lim - 8]
    r.shuffle(datele)
    tinta = next(j for j, d in enumerate(datele) if d > zi_lim)
    return _s(f"Toți participanții la crosul orașului primesc un tricou, cu excepția celor care s-au înscris "
              f"după {zi_lim} {LUNI_RO[luna]}, din cauza stocului limitat. Înscrierile făcute până acum: " +
              ", ".join(f"{n[j]} pe {datele[j]} {LUNI_RO[luna]}" for j in range(4)) + ".",
              "Cine nu primește tricou?", n,
              f"All participants in the town cross-country race get a T-shirt, except those who registered "
              f"after {LUNI_EN[luna]} {zi_lim}, because of limited stock. Registrations so far: " +
              ", ".join(f"{n[j]} on {LUNI_EN[luna]} {datele[j]}" for j in range(4)) + ".",
              "Who does not get a T-shirt?", n, tinta)


def i10_locuri(r):
    n = nume(r, 3, 0)                   # ordinea reala de la stanga la dreapta: n[0], n[1], n[2]
    al4 = nume(r, 4, 0)
    al4 = next(x for x in al4 if x not in n)
    return _s(f"Trei colegi stau pe o bancă. {n[0]} stă în stânga lui {n[1]}, iar {n[2]} stă în dreapta lui "
              f"{n[1]}. Lângă bancă, în picioare, așteaptă {al4}.",
              "Cine stă la mijlocul băncii?", [n[1], n[0], n[2], al4],
              f"Three colleagues are sitting on a bench. {n[0]} sits to the left of {n[1]}, and {n[2]} sits to "
              f"the right of {n[1]}. Next to the bench, {al4} is standing and waiting.",
              "Who is sitting in the middle of the bench?", [n[1], n[0], n[2], al4], 0)


def i11_meniu(r):
    n = nume(r, 4)
    restrictii = [("nu mănâncă lactate", "does not eat dairy"), ("nu mănâncă nuci", "does not eat walnuts"),
                  ("nu mănâncă gluten", "does not eat gluten"), ("mănâncă orice", "eats anything")]
    perm = list(range(4))
    r.shuffle(perm)
    # prajitura contine lactate, nuci si gluten -> doar cine mananca orice o poate manca
    tinta = perm.index(3)
    return _s("Prăjitura de casă conține smântână, făină de grâu și nuci. La masă sunt patru invitați: " +
              ", ".join(f"{n[j]} {restrictii[perm[j]][0]}" for j in range(4)) + ".",
              "Cine poate mânca prăjitura?", n,
              "The homemade cake contains sour cream, wheat flour and walnuts. There are four guests at the table: " +
              ", ".join(f"{n[j]} {restrictii[perm[j]][1]}" for j in range(4)) + ".",
              "Who can eat the cake?", n, tinta)


def i12_zi_comuna(r):
    deschis = sorted(r.sample(range(6), 3))
    liber_extra = r.sample([z for z in range(7) if z not in deschis], 2)
    comun = r.choice(deschis)
    liber = sorted(liber_extra + [comun])
    restul = [z for z in range(7) if z != comun]
    r.shuffle(restul)
    opt = [comun] + [z for z in restul if z in deschis or z in liber][:3]
    while len(opt) < 4:
        opt.append(next(z for z in restul if z not in opt))
    n = nume(r, 1, 0)[0]
    return _s("Atelierul de croitorie este deschis doar " + ", ".join(ZILE_RO[z] for z in deschis[:-1]) +
              f" și {ZILE_RO[deschis[-1]]}. {n} este liber doar " + ", ".join(ZILE_RO[z] for z in liber[:-1]) +
              f" și {ZILE_RO[liber[-1]]}. Vrea să-și ducă acolo paltonul la scurtat.",
              "În ce zi poate merge la atelier?", [ZILE_RO[z] for z in opt],
              "The tailor's workshop is open only on " + ", ".join(ZILE_EN[z] for z in deschis[:-1]) +
              f" and {ZILE_EN[deschis[-1]]}. {n} is free only on " + ", ".join(ZILE_EN[z] for z in liber[:-1]) +
              f" and {ZILE_EN[liber[-1]]}. They want to take their coat there to be shortened.",
              "On which day can they go to the workshop?", [ZILE_EN[z] for z in opt], 0)


def i13_vot(r):
    n = nume(r, 4)
    voturi = r.sample(range(3, 15), 4)
    retras = max(range(4), key=lambda j: voturi[j])
    rest = sorted((j for j in range(4) if j != retras), key=lambda j: -voturi[j])
    tinta = rest[0]
    return _s("La alegerea reprezentantului clasei, voturile numărate de învățătoare au fost: " +
              ", ".join(f"{n[j]} – {voturi[j]}" for j in range(4)) +
              f". Elevul sau eleva cu cele mai multe voturi s-a retras, așa că funcția îi revine celui de-al doilea clasat.",
              "Cine devine reprezentantul clasei?", n,
              "In the vote for class representative, the votes counted by the teacher were: " +
              ", ".join(f"{n[j]} – {voturi[j]}" for j in range(4)) +
              ". The pupil with the most votes withdrew, so the role goes to the one in second place.",
              "Who becomes the class representative?", n, tinta)


def i14_umbrela(r):
    situatii = [("plouă și nimic altceva", "it is raining and nothing else", 0),
                ("bate vântul tare și nimic altceva", "there is a strong wind and nothing else", 1),
                ("plouă și bate vântul tare", "it is raining and there is a strong wind", 1),
                ("e senin și nu bate vântul", "it is clear and there is no wind", 3)]
    ro, en, corect = r.choice(situatii)
    return _s(f"Bunica spune: „Când plouă, iau umbrela. Când bate vântul tare, iau geaca groasă și las umbrela "
              f"acasă, chiar dacă plouă, că se strică. Altfel nu iau nimic în plus.” Astăzi {ro}.",
              "Ce ia bunica astăzi în plus?",
              ["umbrela", "geaca groasă", "și umbrela, și geaca groasă", "nimic în plus"],
              f"Grandma says: “When it rains, I take my umbrella. When there is a strong wind, I take my thick "
              f"jacket and leave the umbrella at home, even if it rains, because it breaks. Otherwise I take "
              f"nothing extra.” Today {en}.",
              "What extra does Grandma take today?",
              ["the umbrella", "the thick jacket", "both the umbrella and the thick jacket", "nothing extra"],
              corect)


# ======================================================================================== REGISTRU

SABLOANE = {
    # setul principal: 12 sabloane pe tip
    "C01": ("calcul", c01_rest), "C02": ("calcul", c02_chirie), "C03": ("calcul", c03_sosire),
    "C04": ("calcul", c04_reteta), "C05": ("calcul", c05_reducere), "C06": ("calcul", c06_rate),
    "C07": ("calcul", c07_benzina), "C08": ("calcul", c08_economii), "C09": ("calcul", c09_varste),
    "C10": ("calcul", c10_ore), "C11": ("calcul", c11_parcare), "C12": ("calcul", c12_cutii),
    "E01": ("extragere", e01_biblioteca), "E02": ("extragere", e02_apartament), "E03": ("extragere", e03_sedinta),
    "E04": ("extragere", e04_autobuz), "E05": ("extragere", e05_meniu), "E06": ("extragere", e06_treburi),
    "E07": ("extragere", e07_bon), "E08": ("extragere", e08_piscina), "E09": ("extragere", e09_curier),
    "E10": ("extragere", e10_vreme), "E11": ("extragere", e11_camara), "E12": ("extragere", e12_service),
    "I01": ("intelegere", i01_reducere), "I02": ("intelegere", i02_retur), "I03": ("intelegere", i03_ordine),
    "I04": ("intelegere", i04_rude), "I05": ("intelegere", i05_inaltime), "I06": ("intelegere", i06_aparat),
    "I07": ("intelegere", i07_acces), "I08": ("intelegere", i08_cauza), "I09": ("intelegere", i09_exceptie),
    "I10": ("intelegere", i10_locuri), "I11": ("intelegere", i11_meniu), "I12": ("intelegere", i12_zi_comuna),
}
SABLOANE_PILOT = {
    # setul pilotului: sabloane separate, nefolosite in rularea principala
    "C13": ("calcul", c13_bilete), "C14": ("calcul", c14_plante),
    "E13": ("extragere", e13_farmacie), "E14": ("extragere", e14_bagaje),
    "I13": ("intelegere", i13_vot), "I14": ("intelegere", i14_umbrela),
}
