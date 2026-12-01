# IMPOSTER – Partyspiel

Ein Partyspiel für 3 bis 20 Personen an **einem** Handy. Alle sehen nacheinander dasselbe geheime Wort, nur die Imposter sehen „Du bist der Imposter“. Danach zeigt die App, **wer beginnt** und ob **im oder gegen den Uhrzeigersinn** gespielt wird. Hinweise, Diskussion und Abstimmung macht die Gruppe selbst.

- rund **10.000 deutsche Begriffe** in 25 Kategorien, jeweils in drei Schwierigkeitsstufen
- 1–3 Imposter (automatische Empfehlung je nach Spielerzahl)
- fairer Zufall über `crypto.getRandomValues`
- Rolle nur durch Gedrückthalten sichtbar, verdeckt sich automatisch
- eigene Kategorien und Wörter, Import per JSON/CSV
- läuft komplett im Browser, ohne Server und ohne Anmeldung

## Online stellen mit GitHub Pages

1. Auf github.com ein neues Repository anlegen, z. B. `imposter` (öffentlich).
2. **Add file → Upload files** und alle Dateien dieses Ordners hochladen (`index.html`, `words.js`, `.nojekyll`, `README.md`, `build.py` und den Ordner `data`).
3. **Settings → Pages → Build and deployment → Source: Deploy from a branch**, Branch `main`, Ordner `/ (root)`, speichern.
4. Nach ein bis zwei Minuten läuft das Spiel unter `https://DEIN-NAME.github.io/imposter/`.

Tipp fürs iPhone: Seite in Safari öffnen → Teilen → „Zum Home-Bildschirm“. Dann startet IMPOSTER wie eine App.

## Wörter ändern

Die Wortlisten liegen als Text in `data/`:

```
# essen|Essen und Trinken      ← Kategorie (id|Name)
@Obst                          ← Unterkategorie
1: Apfel, Banane, Kiwi         ← 1 = einfach
2: Mango, Litschi              ← 2 = mittel
3: Physalis, Kumquat           ← 3 = schwer
```

`data/sperrliste.txt` enthält Begriffe, die bewusst aussortiert wurden.
Nach Änderungen `python3 build.py` ausführen – das erzeugt `words.js` neu, entfernt Duplikate und hält jede Kategorie bei höchstens 425 Begriffen (einstellbar über `MAX_PER_CAT`).

Spieler, eigene Kategorien und Importe speichert die App im Browser (localStorage) des jeweiligen Geräts.
