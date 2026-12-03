# Repetabilitatea (PROTOCOL 7.2)

Aceeași cerere, cu aceleași setări, același prompt și același seed: (P) în pilot; (r1) într-o sesiune ulterioară, după o cerere diferită; (r2) imediat după r1, în aceeași rulare.

| Model | cereri | P = r1 = r2 (text) | aceeași literă în toate |
|---|---|---|---|
| M3-3B | 12 | 7 | 11 |
| Q3.5-4B | 12 | 12 | 12 |
| G4-E4B | 12 | 1 | 12 |
| M3-8B | 12 | 5 | 12 |
| Q3.5-9B | 12 | 12 | 12 |
| G4-12B | 12 | 2 | 12 |
| G4-26B-A4B | 12 | 6 | 12 |

Cereri planificate: 84; lipsă sau invalide: 0; nepotrivite (prompt, seed, limită sau ordine): 0; cu texte diferite: 39; cu litere diferite: 1 (prag: 2).

**Concluzia (regula din PROTOCOL 7.2): o rulare.**
