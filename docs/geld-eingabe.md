# Bauauftrag: Ausgaben in Geld'n Stuff eintragen (aus dem Tracker)

Ziel: Im Tracker gibt es ein Feld **„Ausgabe“**. Damit trägt man eine Ausgabe in die Geld'n-Stuff-Tabelle ein, genau wie in der Geld'n-Stuff-App. Die Gegenstelle ist ein eigenes Apps-Script („Geld Eingang“, Quelltext im privaten Repo `konstiSmile/Geld-n-Stuff-App` unter `extern/Eingang.gs`). Es kann nur Ausgaben eintragen und den letzten Eintrag rückgängig machen. Der Tracker bekommt nur die Oberfläche.

## Ablauf (wie in Geld'n Stuff)
1. **Bereich:** zwei Kacheln, „Essen“ 🍴 und „Sonstige Ausgabe“ 🧾.
2. **Kategorie:** Kacheln aus `bereiche[Bereich]`. Symbole wie in Geld'n Stuff: Einkaufen 🛒, Bestellen 🛵, Mensa Essen 🍽️, OnTheGo 🥨, Restaurant 🍝, Cafe und Kaffee ☕, ToGoodToGo 🥡, Haushalt 🏠, Drogerie 🧴, Kleidung 👕, Sport und Fahrrad 🚲, Technik 💻, Freizeit und Ausflüge 🎟️, Mobilität 🚆, Geschenke 🎁, Urlaub 🏖️, Uni 🎓, Sonstiges 📦. Unbekannte bekommen •.
3. **Betrag** (Zahlentastatur, Komma erlaubt), **Notiz** mit bis zu 5 Vorschlägen als Chips (`notizen["Bereich|Kategorie"]`, sonst `notizen[Bereich]`), **Datum** mit „Heute“ / „Gestern“ (Standard: heute, keine Zukunft).
4. **Speichern** → Meldung „✓ 12,50 € · Restaurant gespeichert“ mit **Rückgängig** (7 s, ruft `undo` auf).

## Schnittstelle
Die Adresse (`…/exec`) und das Passwort trägt der Nutzer in den Einstellungen ein, so wie beim Tabellen-Backup. Gespeichert wird beides **nur im localStorage** (z. B. Schlüssel `tracker-geld` = `{url, key}`), **nie im Code**, denn das Repo ist öffentlich. Ohne Adresse ist das Feld ausgeblendet oder zeigt „In den Einstellungen einrichten“.

Alle Antworten sind JSON mit `ok: true/false`, bei einem Fehler zusätzlich `err` (deutscher Text, direkt anzeigbar).

```
GET  URL?key=KEY&a=lists
  → { ok, jahr, bereiche: { "Essen": [...], "Sonstige Ausgabe": [...] },
      notizen: { "Essen|Einkaufen": ["Rewe", ...], "Essen": [...] } }

POST URL   body: {"key":KEY,"a":"save","e":{"bereich":"Essen","kategorie":"Restaurant","betrag":"12,50","notiz":"Pizza","datum":"2026-11-28"}}
  → { ok, msg, jahr, row, sig }

POST URL   body: {"key":KEY,"a":"undo","jahr":2026,"row":123,"sig":"…"}   (Werte aus der save-Antwort)
  → { ok, msg }
```
- POST **ohne** `mode:'no-cors'` und mit `Content-Type: text/plain;charset=utf-8` senden. So gibt es keine Vorabfrage, und die Antwort ist lesbar.
- Ein Aufruf dauert 1–3 s (Apps Script). Deshalb einen Ladezustand zeigen und den Knopf sperren, damit nicht doppelt gespeichert wird.
- `lists` im localStorage zwischenspeichern: sofort anzeigen, im Hintergrund erneuern (Kategorien ändern sich selten).
- Das Jahr wählt die Gegenstelle selbst nach dem Datum (2026 → Tabelle 2026, 2027 → Tabelle 2027, sobald eingetragen).
- Optional: offline speichern und später senden (Warteschlange), so wie beim Backup.
