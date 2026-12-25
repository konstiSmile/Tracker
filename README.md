# Tracker

Persönlicher Tracker für Stimmung, Schlaf, Kaffee/Koffein, Sport und Gewohnheiten (positiv/negativ). Web-App (PWA), Daten nur lokal im Gerät (`localStorage`, Schlüssel `tracker-v1`). Keine Build-Schritte: `index.html`, `app.js`, `app.css`, `sw.js`.

Live über GitHub Pages: `https://konstiSmile.github.io/Tracker/`

## Datenformat (`tracker-v1`)
```
{ v:1,
  cfg:{ v, theme, acts:[{id,name,i,hid?}], limit, halfLife, coffee:[{id,name,mg,e,i,sizes?,hid?}], sports:[{id,name,e,i,hid?}], habits:[{id,name,type:'pos'|'neg',e,i,hid?}] },
  days:{ "JJJJ-MM-TT":{
    mood:{ v:1-5, tags:[], qa:[{q,a}], note },
    sleep:{ bed:"HH:MM", wake:"HH:MM", dur:min, q:1-5, fall, wakes, morning, score, deep, rem, light, awake, rhr, src, note },
    coffee:[{id,t:"HH:MM",k,name,mg,e,i}],
    sport:[{id,t,name,e,i,c?}],
    habits:{ habitId:1 },
    did:{ t:[actId], h:{uni:1-4, arbeit:1-4}, note },
    ev:{ en, an, zf, ko, st: 1-5, krank, dl, ereig, streit, bild, weg: 1 },
    note } } }
```
Schlaf gehört zum **Tag des Aufwachens**.

## Import (z. B. Uhr-Screenshots, von Claude ausgewertet)
Einstellungen → Daten, Backup und Import. Dort „Auftrag für Claude kopieren“, im Chat mit Screenshot einfügen, JSON zurück einfügen:
```
{"tracker":1,"days":{"2026-11-08":{"sleep":{"bed":"23:20","wake":"07:05","score":82,"deep":75,"rem":95,"light":230,"awake":25,"rhr":54,"src":"uhr"}}}}
```
„Zusammenführen“ ergänzt Felder je Tag, „Alles ersetzen“ ersetzt die gesamte Datenbasis (für Backups).

## Änderungen
In `sw.js` die Cache-Version (`tracker-vN`) und in `app.js` `VERSION` erhöhen. Der Service Worker lädt zuerst aus dem Netz, sonst aus dem Zwischenspeicher.

## Version 1.1
- Kaffee und Sport: Oft genutztes steht vorn (Gewichtung nach Häufigkeit, gleichem Wochentag und Tageszeit, letzte 120 Tage). Knöpfe „Wie gestern“ und „Wie letzten <Wochentag>“.
- CoffeeB als Getränke (Espresso, Lungo, Lungo Forte, Decaf). Der Hersteller nennt keinen mg-Wert; geschätzt aus ca. 5,7 bis 6,2 g Arabica pro Ball (`est: true`, Anzeige „≈“).
- Restkoffein-Kurve (Halbwertszeit einstellbar, Standard 5 h) mit Wert jetzt und beim Zubettgehen.
- Schlaf-Rhythmus (Balkenchart, Streuung, Wochenende vs. Woche), Wochenrückblick (KW, Vergleich zur Vorwoche, „Woche für Claude kopieren“), Muster nach Restkoffein beim Zubettgehen.
- Config-Migration: `cfg.v = 2` ergänzt fehlende Standard-Getränke bei bestehenden Daten.

## Version 1.2
Weiches Design: gedämpfte Salbei-/Apricot-Töne, warmes Dunkel und Creme im Hellmodus, größere Rundungen, sanfte Schatten, Überschriften in Serifenschrift (`ui-serif`/New York), Fließtext in Rundschrift (`ui-rounded`/SF Rounded), Navigation mit Unschärfe. Neue Icons in den gleichen Farben.

## Version 1.3
Farbschema „Bergnebel“ nach Vorlage des Nutzers: #F8DEBD (Pfirsichcreme), #D1B091 (Sand), #9C8E8D (Mauvegrau), #4E4C4F (Anthrazit), #22211F (fast Schwarz). Dunkel: warmes Schwarz mit Sand als Akzent; Hell: Creme mit dunklem Sandbraun. Stimmungsfarben abgestimmt (Rosenstaub bis Moos-/Salbeigrün). Icons in den neuen Farben.

## Version 1.4 (Update-Mechanik)
- Service Worker holt Dateien mit `cache: 'no-cache'` (prüft beim Server nach, umgeht die 10 Minuten Zwischenspeicher von GitHub Pages).
- Echte Update-Prüfung: lädt `app.js` ohne Cache und vergleicht `VERSION`. Beim Start und beim Zurückkehren in die App (höchstens alle 10 Min.) sowie über Einstellungen → App → „Nach Update suchen“. Bei neuer Version erscheint unten „Update … bereit · Neu laden“ (leert Zwischenspeicher und Service Worker, Daten in `localStorage` bleiben).
- **Bei jedem Release drei Stellen erhöhen:** `VERSION` in `app.js`, `?v=` an `app.js` in `index.html`, `CACHE` in `sw.js`.
- Achtung: Lernkiste und Tracker liegen unter demselben Ursprung (`konstismile.github.io`). „Website-Daten löschen“ in Safari löscht die Daten beider Apps.

## Version 1.5
Helleres Design (neuer Standard, `cfg.v = 3`; ein gespeicherter Dunkelmodus wird einmalig auf Hell umgestellt, in Einstellungen → Darstellung wieder wählbar). Orientierung an den oberen drei Farben #F8DEBD, #D1B091, #9C8E8D als Flächen; Schrift in den dunklen Tönen (#34302F, #4E4C4F, #22211F), Akzent-Text in dunklem Sand (`--acc-t`). Sanfter Verlauf im Hintergrund, helle Icons.

## Version 1.6
Eigenes Zeitrad statt der Browser-Zeitfelder: Stunden 00–23, Minuten in 5-Minuten-Schritten. Schließt nicht beim Drehen, nur mit dem Haken (✓) oder Tippen neben das Fenster (übernimmt den gewählten Wert); „Jetzt“ und „Leeren“ (bei Kaffee-Uhrzeit ohne „Leeren“). Wird das Rad nicht angefasst, bleibt eine vorhandene krumme Uhrzeit (z. B. 12:34) unverändert. Gilt für Schlaf (Bett, Aufgewacht), Kaffee-Uhrzeit und Sport-Uhrzeit.

### 1.7
- Zeitrad: nur noch vertikale Bewegung (kein seitliches Verschieben mehr), ausgewählte Zahl wird per Schriftgröße statt Skalierung hervorgehoben.

### 1.8
- Koffein: Die Anzeige "Um 22 Uhr noch im Körper" und die Markierung in der Kurve beziehen sich jetzt fest auf 22 Uhr (vorher: Zubettgehzeit). Der Verlauf-Vergleich "Restkoffein beim Zubettgehen" bleibt bei der echten Bettzeit.

### 1.9
- Backup in Google Tabelle: Einstellungen → Daten, Backup und Import → „Backup in Google Tabelle“. Adresse der Apps-Script-Web-App und Passwort eintragen (Skript: `sheets-backup.gs`). Die App sendet ca. 20 s nach jeder Änderung das komplette Backup (Blätter „Rohdaten“ und „Tage“); offline wird nachgeholt. Adresse und Passwort liegen separat unter `tracker-sync` im localStorage.

### 1.10
(Hinweis: ab 1.11 hat auch app.css eine ?v=-Nummer im Link; sonst bleibt eine alte Stilvorlage im Zwischenspeicher. Release-Checkliste: beide ?v= erhöhen.)
- Passwortfeld (Tabellen-Backup) ist verschwommen und zeigt immer gleich viele Punkte; Auge-Knopf rechts macht es sichtbar/unsichtbar.

### 1.11
- Fix: app.css wird jetzt mit Versionsnummer geladen, damit neue Stile (Passwortfeld) sicher ankommen.

### 1.12
- Sport: neue Option „Pendelweg 🚴“ (≈3–4 km, `commute:true`, Standard 15 min, leicht). Chip mit bläulicher Umrandung; Eintrag trägt `c:1`. Verlauf → Sport: Tage nur mit Pendelweg und die Balken in „Nach Sportart“ sind blau statt grün. Migration `cfg.v = 4` ergänzt Pendelweg bei bestehenden Daten.

### 1.13
- **Langes Drücken** (ca. 0,5 s) auf Getränk, Sportart oder Gewohnheit öffnet „Bearbeiten“: Symbol, Name, Speichern, Verstecken/Einblenden, Löschen. Versteckte Einträge (`hid:true`) stehen unter einem kleinen grauen „weitere (n)“. In den Einstellungen sind die Listen antippbare Chips mit demselben Fenster.
- **Gewohnheiten:** 12 zusätzliche Vorschläge (h9–h20, je 6 positiv/negativ), anfangs versteckt. „＋ Neu“ unter „weitere“.
- **Sport:** Antippen fügt sofort hinzu (keine Dauer/Intensität mehr; Eintrag `{id,t,name,e,c?}`). 16 Sportarten, 6 neue anfangs versteckt. Verlauf zählt Einheiten statt Minuten (`sportN`). Blauer Streifen beim Pendelweg in der Tagesliste entfernt (Chip und Verlauf bleiben blau).
- **Stimmung:** Regler 1–5 in Zehntelschritten (rot → grün), `mood.v` kann Kommawerte haben; Emoji über `Math.round`.
- **Koffein:** Kurve gedrückt halten und ziehen zeigt das Restkoffein zur Uhrzeit, beim Loslassen wieder 22 Uhr. Getränke können **Größen** haben (`sizes:[{l,mg}]`, erste = Standard); beim Antippen erscheint die Größenwahl, der Eintrag heißt z. B. „Cola 0,5 l“.
- Migration `cfg.v = 5`: ergänzt Größen bei unveränderten Standard-Getränken, „Mate“, neue Sportarten und Gewohnheiten (versteckt). Gelöschte Standard-Einträge kommen nicht zurück.

### 2.0 (neues Design „Abendlicht“, Heute-Ansicht)
- Gestaltungsgrundlagen zentral in `tokens.css`: Farben, ein Verlauf pro Bereich (Stimmung, Schlaf, Koffein, Sport, Gewohnheiten), Schriften, 8-px-Raster, Radien, Schatten, Zeiten. Helles und dunkles Thema.
- Schriften liegen in `fonts/` (Lora für Überschriften und Zahlen, Instrument Sans für Text; beide unter SIL Open Font License), funktionieren offline.
- Alle Emojis ersetzt durch eigene flache Zeichnungen in `icons.js` (Stimmungs-Gesichter, Getränke, Sportfiguren, Gewohnheiten, Tab-Symbole). Getränke, Sportarten und Gewohnheiten haben dazu das Feld `i` (Symbolname); `e` bleibt für ältere Sicherungen. Migration `cfg.v` 6 ordnet alle Einträge zu, auch selbst angelegte (über das Emoji).
- Bearbeiten-Fenster: Symbolauswahl statt Emoji-Feld.
- Heute: Kopf mit Illustrationskachel je Bereich, ausgewählte Einträge mit Verlauf und Häkchen bzw. Zähler (z. B. „2×“), Koffein-Kurve mit Verlaufsfüllung, Erholung mit den Stimmungs-Gesichtern, kurze Animationen, kleine Animation, wenn alle sichtbaren positiven Gewohnheiten erledigt sind.
- Gewohnheits-Symbole eindeutig gemacht: „Gelernt“ ist jetzt ein Heft mit Stift (nicht mehr Bücherstapel wie „Gelesen“), „Kreativ“ eine Palette, „Spät gegessen“ Teller mit Mond, „Bildschirm im Bett“ Bett mit Handy, „Aufgeräumt“ ein Besen. Sterne und Mond allein gibt es nicht mehr.
- Verlauf und Einstellungen nutzen schon Farben, Schrift und Zeichnungen; deren eigener Umbau folgt.
- Entwurfsdateien unter `design/` (Stilblatt, Erzeuger der Sportfiguren).

### 2.1
- **Koffein-Kurve:** Solange man die Kurve abtastet, scrollt die Seite nicht mehr (`touch-action:none` plus `touchmove`-Sperre).
- **Kleines Menü bei langem Drücken** (Getränk, Sportart, Gewohnheit): Verstecken, Löschen (zweimal tippen), Bearbeiten. Tippen daneben schließt es. Erst „Bearbeiten“ öffnet das große Fenster (`openMenu`, `#menu`).
- **Getränke** als kompaktes Raster, zwei nebeneinander (`.cgrid`, `.cti`); Häkchen bzw. Zähler als kleine Marke oben rechts.
- **Mehrere Stimmungen pro Tag:** `mood.log = [{id,t,v}]`, `mood.v` ist der Tagesschnitt (Verlauf und Muster rechnen damit weiter). Ältere Tage mit nur `mood.v` erscheinen als ein Eintrag ohne Uhrzeit. Regler ändert den gerade aktiven Eintrag (10 Minuten lang oder nach Antippen), sonst legt er einen neuen an.
- Test: `tests/t3.py` (Playwright, 70 Prüfungen hell/dunkel).

### 2.2
- Standard-Halbwertszeit von Koffein 6 h statt 5 h. Migration `cfg.v = 7`: wer noch 5 h (alter Standard) eingestellt hatte, bekommt 6 h; eigene Werte bleiben.

### 2.3
- Koffein-Kurve: dünne gestrichelte Orientierungslinie bei 50 mg (Faustregel nach EFSA: Effekte auf den Schlaf ab etwa 100 mg kurz vor dem Schlafen, darunter keine gefunden). Die mittlere Hilfslinie entfällt, wenn sie zu nah an der 50er-Linie läge.

### 2.4
- Die 50-mg-Linie erscheint nur, wenn die Kurve an dem Tag über 50 mg kommt.

### 2.5
- **Heute kürzer:** Jede Karte lässt sich über ihren Kopf ein- und ausklappen (`cfg.fold`, eingeklappt mit Kurzfassung rechts). Schlaf klappt von selbst zu, wenn er beim Öffnen schon vollständig ist. Reihenfolge heute nach Tageszeit (vor 11 Uhr Schlaf oben, ab 17 Uhr Stimmung und Gewohnheiten oben).
- **Hinweistexte** verschwinden nach der ersten Nutzung (`cfg.seen`: `lp`, `cg`, `mood`).
- **Abend-Check-in** (`ciSheet`): fünf Schritte im Fenster (Stimmung, Gefühle, Gewohnheiten, Bewegung, Frage des Tages), danach Abschluss mit Erfolgen und einer Erkenntnis. Karte oben ab 17 Uhr, sonst Knopf unten. `day.ci = 1`.
- **Wochenrückblick** (`wrSheet`, `DB.weeks[Montag] = {v,best,hard,plan,done}`): Woche in Zahlen, Bewertung, schönster Moment, Schwieriges, Vorsatz. Karte auf Heute sonntags ab 12 Uhr sowie montags und dienstags für die Vorwoche; jederzeit unter Verlauf → Woche.
- **Erfolge** (`fbList`, `fbCheck`, `#fb`): kurze Meldung oben, passend zum Tag oder zur Woche, jede höchstens einmal pro Tag (`tracker-fb` im localStorage), nur für heute.
- **Erkenntnis** (`insights`): ein Satz aus den eigenen Daten, z. B. Stimmung an Sporttagen gegen Tage ohne.
- Kleine Belohnung: Alle fünf Bereiche eingetragen lässt alle Kacheln kurz aufleuchten.

## Scriptable-Widget (10.11.2026)
- `widget/Tracker.js`: Widget für Homescreen (klein, mittel) und Sperrbildschirm. Zeigt eine Erinnerung nach Tageszeit (Schlaf, Stimmung, offene Gewohnheiten, Abend-Check-in), Koffein jetzt und um 22 Uhr, Gewohnheiten, Stimmung. Adresse und Passwort liegen im Schlüsselbund von Scriptable.
- `sheets-backup.gs`: `doGet` liefert mit `&w=1` einen kleinen Auszug (letzte 4 Tage, Halbwertszeit, Gewohnheiten). Nach dem Einfügen als neue Version bereitstellen. Das Widget versteht auch das komplette Backup der älteren Fassung.
- Test: `node tests/t_widget.js`. Die App selbst ist unverändert (Version 2.5).

## Version 2.6 (11.11.2026)
- Einstellungen: Kachel „App-Ideen“ mit Notizfeld (`cfg.ideas`, wird mitgesichert). Nur zum Sammeln.
- Backup sendet zusätzlich `w` (heutige Erfolge `fb`, Erkenntnis `ins`) für das Widget; das Apps Script legt es im Blatt „Widget“ ab. Nicht Teil der Daten.
- Widget: fragt erneut nach der Stimmung, wenn der letzte Eintrag 5 h alt ist (bis 21 Uhr, nicht nach dem Check-in); erinnert an den Wochenrückblick (So ab 12 Uhr, Mo/Di für die Vorwoche); zeigt ohne offene Erinnerung einen Erfolg oder eine Erkenntnis. `doGet&w=1` liefert jetzt 10 Tage, die letzten 2 Wochen (`done`) und `hint`.
- Tests: `node tests/t_widget.js` (48), `tests/t6.py` (Ideen-Kachel).


## Version 2.7 (13.11.2026)
- Abend-Check-in hat jetzt 6 Schritte. Neu als Schritt 3: „Was hast du heute so gemacht?“ mit Kacheln Uni, Arbeit, Erledigungen, Haushalt, Gelesen, Erholung, Prokrastiniert und freiem Textfeld (`day.did = {t:[id], note}`, Liste in `cfg.acts`). Reihenfolge unter der Woche Pflichten zuerst, am Wochenende Erholung zuerst (`actsFor`).
- Neue Erfolge dazu (Uni-Tage in Folge, Uni und Arbeit, gestern aufgeschoben – heute angepackt, Gelesen in Folge, Erholung als Balance u. a.). Im Abschluss zählen sie als eigene Gruppe neben den Gewohnheiten.
- Apps Script: neue Spalte „Gemacht“ im Blatt „Tage“.
- Neues Symbol `koffer` für Arbeit.

## Version 2.8 (15.11.2026)
- Check-in Schritt 1: zusätzlich Regler **Energie** (erschöpft … voller Energie) und **Anspannung** (ganz entspannt … sehr angespannt), ganze Stufen 1–5, und Knopf „Krank oder Beschwerden“ (`day.ev = {en, an, krank}`). Gedacht als feste Abendbewertung für spätere Auswertungen.
- Apps Script: Spalten Energie, Anspannung, Krank und **Wetter** (Tageshöchst-/Tiefsttemperatur, Sonnenstunden, Niederschlag, Tageslänge) automatisch von Open-Meteo, Blatt „Wetter“ als Zwischenspeicher, höchstens alle 6 Stunden abgefragt. Ort über `ORT` oben im Skript.

## Version 3.3 (26.11.2026)
- Wetter-Blatt: Umschalter Heute / Morgen / Übermorgen (vom angezeigten Tag aus), alle Angaben für den gewählten Tag.
- Neuer Abschnitt „Regen“: Gesamtmenge, Zeitfenster mit Menge und Wahrscheinlichkeit („14–17 Uhr · 2,4 mm · 30 %“), Balken über 24 h (Höhe = mm, Deckkraft = Wahrscheinlichkeit).
- Stundenverlauf zeigt zusätzlich mm pro Stunde; Abfrage holt dafür `hourly=precipitation` (alter Zwischenspeicher wird neu geladen).
- „Nächste Tage“ → „Weitere Tage“ (Tag 3–5).


## Version 4.0 (26.11.2026) – Sync über Supabase
- Einstellungen → „Sync zwischen Geräten“: Sync-Code (20 Zeichen, ohne Konto) erzeugen oder eingeben. Code liegt nur in `tracker-sb` (localStorage), nicht in den Daten.
- Gespeichert wird pro Tag (`tracker_days`), dazu `tracker_meta` (cfg, weeks, hint fürs Widget). SQL: `supabase/tracker.sql`, Zugriff nur über `tr_pull`, `tr_push`, `tr_widget`, `tr_undo`.
- Abgleich ca. 3 s nach jeder Änderung und beim Öffnen. Geänderte Tage erkennt die App über Prüfsummen (`h`), Server-Stand je Tag (`u`) schützt vor Überschreiben.
- Zwei Geräte am selben Tag: Listen (Getränke, Sport, Stimmungseinträge) und fehlende Felder werden zusammengeführt; bei echtem Widerspruch (gleiches Feld, anderer Wert) fragt die App nach (Karte „Unterschiede klären“).
- Löschschutz: mehr als 3 gelöschte Tage auf einmal werden zurückgehalten („Wiederherstellen“ oder „Auch online löschen“).
- Google-Tabelle nur noch einmal täglich (erstes Öffnen ab 4 Uhr) plus „Jetzt sichern“.
- Widget liest aus Supabase (`tr_widget`) mit dem Sync-Code (Schlüsselbund `tracker_code`).
- Test `tests/t13.py` (braucht lokales PostgreSQL mit `supabase/tracker.sql`).
## Version 3.2 (25.11.2026)
- Heute → Stimmung: Feld statt Regler (x = Stimmung 1–5, y = Energie 1–5). Finger auflegen, bewegen, erst Loslassen trägt ein; Punkte zeigen die Einträge des Tages.
- Eintrag speichert zusätzlich `e` (Energie): `mood.log = [{id,t,v,e}]`. Check-in Schritt 1 behält den Regler.
- Gefühle in Gruppen (Angenehm, Unangenehm, Körper), direkt sichtbar; gleiche Liste im Check-in. Alte Gefühle (z. B. „energiegeladen“) bleiben an alten Tagen sichtbar.
- „Kopfschmerzen“ → Regler 1–5 (`mood.kopf`, Start 3).
- Test `tests/t12.py`; `t3.py` nutzt `moodSet`.

## Version 3.1 (25.11.2026)
- Check-in Schritt 5 (Gewohnheiten): „Hast du alle Supplemente genommen?“ – Vitamin D, Vitamin B12, Magnesiumbisglycinat, Kreatin, dazu „Alle genommen“.
- Kreatin angetippt → Regler 0–20 g in 1-g-Schritten, Start 6 g (`KR_DEF`).
- Daten: `day.sup = {vd, b12, mg: 1, kr: Gramm}`; nicht angetippt = fehlt. Noch keine Spalte im Blatt „Tage“ (steht in den Rohdaten).
- Test `tests/t11.py`.

## Version 3.0 (24.11.2026)
- Wetter oben rechts auf der Heute-Seite: kleiner Kreis mit Symbol und Höchsttemperatur des angezeigten Tags (bis 7 Tage zurück, sonst ausgeblendet).
- Antippen öffnet ein Blatt: Ort (aktueller Standort, München, Rosenheim, Garmisch-Partenkirchen; `cfg.wxLoc`), jetzt/Tageswerte, Regen, Sonne, Sonnenauf-/-untergang, Stundenverlauf, nächste 3 Tage.
- Daten direkt von Open-Meteo (ohne Schlüssel), Zwischenspeicher `tracker-wx` (30 Min., nicht im Backup). Standort ohne Erlaubnis → München.
- Tagespfeile dezenter neben „Heute“. Service Worker fängt fremde Adressen nicht mehr ab.
- Test `tests/t10.py`.

## Version 2.9 (15.11.2026)
- Check-in hat 7 Schritte. Neu Schritt 4 „Wie war dein Tag?“: Regler Zufriedenheit mit dem Tag (`ev.zf`), Konzentration (`ev.ko`), Stress durch Uni oder Arbeit (`ev.st`, nur wenn Uni/Arbeit angetippt) und Ja-Kacheln Deadline/Prüfung in 7 Tagen (`dl`), Wichtiges Ereignis (`ereig`), Streit oder Konflikt (`streit`), Spät noch am Bildschirm (`bild`), Woanders übernachtet (`weg`).
- Schritt „Gemacht“: bei Uni und Arbeit ungefähre Dauer in vier Stufen (`did.h`, 1 = unter 1 h, 2 = 1–3 h, 3 = 3–5 h, 4 = über 5 h).
- Gewohnheiten Alkohol (`h6`) und Rauchen (`h16`) entfernt, auch aus alten Tagen (`cfg.v = 8`).
- Apps Script: Spalten Uni-Zeit, Arbeitszeit, Zufriedenheit, Konzentration, Stress, Deadline bald, Ereignis, Streit, Bildschirm spät, Woanders.


## Version 4.1 (26.11.2026) – Apple Health
- Kurzbefehl „Tracker Health“ schickt Schlaf (Phasen), Ruhepuls, HRV, Schritte von gestern und Workouts an `tr_health_put` (Tabelle `tracker_health`, SQL `supabase/tracker_health.sql`). Keine Kalorien.
- App holt die Daten beim Abgleich (`tr_health_get`, lokal `tracker-health`) und füllt nur leere Felder: Schlaf (`bed`, `wake`, `deep`, `rem`, `light`, `awake`, `src:'uhr'`), `sleep.rhr`, `sleep.hrv`, `day.steps`. Was gefüllt wurde, steht in `day.hlf` (kommt nach Löschen nicht wieder).
- Workouts erscheinen in der Sport-Karte unter „Von der Uhr“ zum Übernehmen (Eintrag mit `min`, `hw`) oder Ausblenden (`day.hwx`). Gleiche Sportart ±60 min schon eingetragen → kein Vorschlag.
- Karte „Daten von der Uhr holen“ (heute ab 5 Uhr, wenn noch keine Uhrdaten für heute) und Einstellungen → Apple Health starten `shortcuts://run-shortcut?name=Tracker%20Health`.
- Test `tests/t14.py`.
## Version 4.2 (27.11.2026) – Mitteilungen, ohne Workouts
- **Mitteilungen (Web-Push über Supabase):** Einstellungen → Mitteilungen → „Mitteilungen einschalten“ (nur vom Home-Bildschirm). 6:30 Uhr „Uhrdaten holen“, 9:00 Uhr „Uhrdaten fehlen noch“ – beide nur, wenn heute noch keine Health-Daten angekommen sind. Tippen öffnet den Tracker. „Test senden“ schickt sofort eine.
- Teile: SQL `supabase/tracker_push.sql` (Tabellen `tracker_push`, `tracker_push_cfg`, RPCs `tr_push_sub`/`tr_push_unsub` für die App, `tr_push_due`/`tr_push_list`/`tr_push_gone`/`tr_push_vapid*` nur für service_role, pg_cron alle 15 Min.), Edge Function `supabase/functions/tracker-push/index.ts` (Verify JWT aus; legt VAPID-Schlüssel beim ersten Aufruf selbst an, Privatschlüssel bleibt in der Datenbank). Zeiten pro Abo in `t1`/`t2` (Ortszeit Europe/Berlin), Fenster 2 h, `sent_m`/`sent_c` verhindern Doppelversand.
- App: lokal `tracker-push` = `{on, ep}`; beim Start prüft `puCheck`, ob das Abo noch da ist bzw. sich die Adresse geändert hat. „Auf diesem Gerät trennen“ meldet auch die Mitteilungen ab. `sw.js`: `push` und `notificationclick`.
- Workout-Vorschläge („Von der Uhr“) entfernt – Kurzbefehle können auf dem iPhone keine Workouts lesen. Alte `hwx`-Einträge bleiben harmlos in den Daten.
- Tests `tests/t15.py` (neu), `tests/t14.py` angepasst.

## Version 4.3 (27.11.2026) – Einstellungen aufgeräumt, große Sync-Karte
- Einstellungen in vier Gruppen (`.sgh`): Erfassen (Koffein, Sportarten, Gewohnheiten) · Verbindungen (Sync, Apple Health, Mitteilungen) · Daten (Backup = Kopie + Google-Tabelle; Import inkl. „Auftrag für Claude“) · App (Darstellung, App-Ideen, Version und Update). „Alle Daten löschen“ als eigener Knopf ganz unten. Erklärtexte gekürzt.
- Heute: Fehlen die Uhrdaten (gleiche Bedingung wie bisher, `hlDue`), steht ganz oben eine große Karte „Synchronisieren“ mit Knopf „Jetzt synchronisieren“ (startet den Kurzbefehl).

## Version 4.4 (27.11.2026) – Einstellungen aufklappbar
- Die vier Gruppen sind jetzt aufklappbare Karten (`details.card.grp`, Unterzeile mit Inhalt), darin die Unterpunkte als aufklappbare Felder (`details.sub`). Auf/zu bleibt beim Neuzeichnen erhalten (`data-k`, `S.dk`, `toggle`-Listener). Gruppen öffnen sich selbst, wenn ein Unterpunkt etwas zeigen muss (Sync-Nachfrage, Import-Meldung, Mitteilungs-Meldung).

## Version 4.5 (27.11.2026) – Morgen-Check-in
- Heute 4–13 Uhr, solange `day.mo` fehlt: Karte „Guten Morgen“ ganz oben. Fehlen Uhrdaten, zuerst „Jetzt synchronisieren“, darunter „Morgen-Check-in“. Danach wie bisher die Karte „Synchronisieren“, falls die Uhrdaten weiter fehlen.
- Blatt `moSheet` (`S.mo`, Aktionen `moopen`, `modone` → `day.mo = 1`): Wie erholt (`sleep.q`), Wie schnell eingeschlafen (`sleep.fall`), Stimmungsfeld (neuer `mood.log`-Eintrag mit Energie), Träume/Notiz (`sleep.note`).
- Schlaf-Karte: Fragen (Erholung, Einschlafen, nachts wach, Aufwachen), manuelle Uhr-Werte und Screenshot-Tipp entfernt; zeigt Zeiten, Uhrdaten, Zusammenfassung des Morgen-Check-ins und Knopf dorthin. Alte Werte (`wakes`, `morning`, `score`) bleiben in den Daten.
- Import: „Auftrag für Claude“ (Screenshot) entfernt.
- `mfMove` sucht Gesicht/Text im eigenen Kasten (Stimmungsfeld funktioniert auch im Blatt). Test `tests/t16.py`.

## Version 4.6 (27.11.2026) – neue Gewohnheiten
- Positiv neu (sichtbar): Morgens Tageslicht (`h21`), Pause ohne Handy (`h22`), Abends runtergefahren (`h23`). Migration `cfg.v < 9` fügt sie bestehenden Listen hinzu.
- Bewusst nicht gebaut: Bewegungspunkte/Belastungs-Stufen – Daten (Schritte, Sport) werden ohnehin erfasst, Bewertung kann später nachgerüstet werden.

## Version 4.7 (27.11.2026) – automatische Gewohnheiten
- Gewohnheiten-Karte, Abschnitt „Automatisch“ (`AUTO_H`, `autoHab`, `autoStreak`; nur berechnet, nicht gespeichert, nicht antippbar): Koffein‑Stopp (kein Eintrag ab 14:00; heute vor 14 Uhr offen), Vor 22 Uhr / Vor 23 Uhr / Vor Mitternacht geschlafen (aus `sleep.bed`, 18:00 bis einschließlich Grenze; früher = alle Stufen). „x Tage in Folge“; Tage ohne Daten zählen als offen.
- `.hgrid` Spalten `minmax(0,1fr)` (lange Namen sprengen das Raster nicht mehr). Test `tests/t17.py`.

## Version 4.8 (27.11.2026) – Leiste unten rutscht nicht mehr
- iOS-Home-Bildschirm: nach dem Schließen der Tastatur blieb die Ansicht verschoben, die Tab-Leiste stand mitten im Bild. `vpFix()` (Mini-Scroll) nach `focusout` von Eingabefeldern, bei `visualViewport`-Vergrößerung und in `closeSheet`; `#tabs` mit `translateZ(0)`. Falls es weiter auftritt: Grundumbau auf eigenen Scroll-Bereich (`#app` mit 100dvh) statt Seiten-Scroll.
- „Koffein‑Stopp“ heißt jetzt „Kein Koffein ab 14 Uhr“ (offen: „läuft noch“).

## Version 4.9 (27.11.2026) – Gewohnheiten-Reihenfolge
- Reihenfolge Positiv · Negativ · Automatisch. „Automatisch · x von 4“ ist standardmäßig zugeklappt (`S.open.hauto`, gilt bis zum Neustart der App).

## Version 4.10 (27.11.2026)
- `translateZ(0)` an `#tabs` wieder entfernt (veränderte die Leiste auf dem iPhone). Gegen das Verrutschen bleibt `vpFix()`.

## Version 4.11 (27.11.2026) – schwebende Leiste
- Tab-Leiste schwebt: Abstand zu Rand und Unterkante, rundum gerundet, leicht durchscheinend mit Unschärfe (`backdrop-filter`), im dunklen Thema etwas heller als die Karten.

## Version 4.12 (27.11.2026) – kleinere Gewohnheiten-Kacheln, Leiste wie iOS
- Gewohnheiten (auch im Check-in): drei Kacheln nebeneinander, Symbol oben, Name darunter, Häkchen oben rechts. Automatisch als 2×2.
- Kürzere Namen (Migration `cfg.v < 10`, nur wenn der Name noch dem alten Standard entspricht): Draußen, 2 L getrunken, Produktiv, Mit Menschen, Viel Handy, Junkfood, Grübeln, Handy im Bett, Morgenlicht, Handypause, Runtergefahren u. a. Automatisch: Schlaf vor 22/23/0 Uhr.
- Tab-Leiste als Kapsel (wie die schwebende iOS-Leiste): rund, schmaler, dezenter Schatten, Beschriftung 12 px.

## Version 4.13 (27.11.2026) – Sport als Kacheln
- Sport-Karte und Check-in Schritt 6: Dreier-Kacheln wie bei den Gewohnheiten (`.hab` in `.hgrid`), Zähler „2ד oben rechts, „Neu“ als Kachel. Namen der Sportarten unverändert (Einträge hängen am Namen).

## Version 4.36 (25.12.2026) – Ausgaben-Liste nie leer
- Ausgabe-Blatt: Sind die letzten 7 Tage leer, zeigt es „Zuletzt eingetragen“ mit den letzten 5 älteren Einträgen (ohne Summe), statt den Abschnitt ganz auszublenden. Widget- und Geld'n-Stuff-Einträge fehlen weiterhin (dafür Leseabfrage in „Geld Eingang“ nötig). Test t21 ergänzt.

## Version 4.35 (24.12.2026) – Check-ins unten
- Unter der Tagesnotiz stehen jetzt zwei Zeilen: „Morgen-Check-in“ und „Abend-Check-in“ (bzw. „… erledigt · ändern“ mit Haken), für heute und jeden vergangenen Tag. Der Morgen-Check-in in der Schlaf-Karte bleibt zusätzlich. Test t5 angepasst.

## Schlaf-Widget (Scriptable, 20.12.2026)
- Neues Skript `widget/Schlaf.js`, Entwurf A „Geteilt“, für das mittlere Widget. Links die letzten 7 Nächte als Balken (Einschlafen bis Aufwachen, grün = pünktlich aufgewacht, rosa = zu spät, Linien bei 23 und 7 Uhr). Rechts morgens die Bilanz (Aufwachzeit, pünktlich/zu spät, Schlafdauer), ab 16 Uhr ein Countdown bis 23 Uhr. Darunter die Serie „Pünktlich auf“, unten der wichtigste Hinweis (Check-in offen, Uhrdaten fehlen, Stimmung offen) und ein Plus.
- Plus startet das Skript in Scriptable: Bereich → Kategorie → Betrag/Notiz → „Geld Eingang“ (mit Rückgängig). Adresse und Passwort von „Geld Eingang“ im Scriptable-Schlüsselbund (`geld_url`, `geld_key`). Diese Ausgaben fehlen in der Liste „Letzte 7 Tage“ der App (die kennt nur eigene Einträge).
- Kleines Widget (Variante 2): oben die 7 Nächte als Mini-Graph, darunter Aufwachzeit mit „pünktlich/zu spät“ oder abends der Countdown, unten die Serie bzw. der Hinweis. Ein Tipp öffnet den Tracker (klein hat nur ein Tippziel, kein Plus).
- Ziele oben im Skript (`CONFIG`): 7:00 / Wochenende 8:00, Toleranz 30 min, Handy weg 23:00. Sync-Code wie beim Tracker-Widget (`tracker_code`). Test: `node tests/t_schlaf.js`.

## Version 4.34 (15.12.2026) – Ausgaben bearbeiten und löschen
- Ausgabe-Liste: Zeile nach links wischen oder antippen → „Bearbeiten“ / „Löschen“ (Löschen mit „Wirklich?“). Bearbeiten öffnet das Ausgabe-Blatt vorbefüllt, „Änderung speichern“ ruft `edit`. Nur sichtbar, wenn „Geld Eingang“ in `lists` `caps: ['edit','delete']` meldet (Fassung vom 15.12., Repo Geld-n-Stuff-App `extern/Eingang.gs`). Log speichert jetzt `sig`; ältere Einträge ohne `sig` lassen sich nur aus der Liste entfernen. Schlägt Löschen fehl (Zeile verändert), bietet die Meldung „Aus Liste entfernen“. Test t24.

## Version 4.33 (14.12.2026) – Ausgaben der Woche
- Ausgabe-Blatt: „Letzte 7 Tage“ mit Wochensumme, darunter nach Tagen gruppiert (Heute, Gestern, „Sa., 12.12.“) mit Tagessumme (Variante B). Der Bereich scrollt (max. 300 px, die neuesten 3–5 sichtbar). Log hält bis zu 80 Einträge.
- Stil-Dateien bekommen wieder eine neue `?v=` (tokens.css, app.css, icons.js standen noch auf 4.22 → iPhone zeigte in 4.32 alte Stile). **Bei jeder Version alle vier `?v=` in index.html hochzählen.**

## Version 4.32 (14.12.2026) – Zuletzt eingetragene Ausgaben
- Ausgabe-Blatt (Plus): unter den Bereichen die letzten 5 Einträge (Kategorie, Datum, Notiz, Betrag). Nur was über den Tracker auf diesem Gerät eingetragen wurde (localStorage `tracker-geld-log`, max. 20, `geLog`/`geRecent`); Rückgängig entfernt den Eintrag auch dort. Einträge aus der Geld'n-Stuff-App fehlen (dafür bräuchte „Geld Eingang“ eine Leseabfrage). Test t21 ergänzt.

## Version 4.31 (13.12.2026) – Schlaf-Experiment, Stimmungs-Erinnerungen
- **Morgen-Check-in** neu: „Schlafschiene getragen?“ (`sleep.spl` ja/nein), „Nach dem Wecker aufgestanden?“ (`sleep.up`: sofort · 15 · spaet · ohne), „Warum wurde es spät?“ (`sleep.why` Mehrfachauswahl aus `WHY`, bei Sonstiges `sleep.whyNote`, danach „Hat sich gelohnt?“ `sleep.worth`). Die Warum-Frage erscheint nur, wenn die Einschlafzeit nach „Spät ist es ab“ liegt (`isLate`, ohne Uhrdaten immer mit Hinweis). Schlaf-Karte zeigt die Antworten in der Zusammenfassung.
- **Schlafziele** (Einstellungen → Erfassen, `DB.cfg.sl` = `{wd, we, tol, late}`, Standard 7:00 / 8:00 / 30 min / 23:30).
- **Automatisch** neu: „Aufstehzeit eingehalten“ (`sleep.wake` ≤ Ziel + Toleranz, über dem Ziel blasser) und „Direkt aufgestanden“ (sofort = erfüllt, bis 15 min = blasser, später = nein, ohne Wecker = offen und unterbricht keine Serie, `skip`). Rückwirkend berechnet.
- **Rhythmus** (`rhythmWeek`) im Wochenrückblick (Schritt 1) und in Verlauf → Woche: eingehaltene Ziele, Schlafschiene, Ø und Schwankung Aufwachen/Einschlafen mit Vorwoche, Spanne, Schlafmitte Wochenende, späte Nächte, Gründe mit Anzahl, Ø Einschlafzeit und „gelohnt“.
- **Stimmungs-Erinnerungen:** Einstellungen → Mitteilungen → „Stimmung abfragen“. Zwei Zufallszeiten pro Tag (11–13, 16–18 Uhr), nur ohne Stimmungseintrag in den 150 Minuten davor, wechselnde Texte. Tippen öffnet ein kurzes Stimmungs-Blatt (`S.mo = 2`, `mqSheet`, `goTo('mood')` über Hash `#stimmung` oder Nachricht vom Service Worker). Teile: SQL `supabase/tracker_push_mood.sql` (Tabelle `tracker_push_mood`, `tr_push_mood` für die App, `tr_push_mood_due` für die Edge Function), Edge Function ergänzt (Fehler dort stoppen die Morgen-Mitteilungen nicht).
- Abend-Check-in: „Spät noch am Bildschirm“ ausgeblendet (doppelt zur Warum-Frage), alte Werte bleiben sichtbar.
- Tests t23 (neu), t9, t16, t17 angepasst.

## Version 4.30 (30.11.2026) – Bildschirmzeit bewerten
- Drei neue automatische Gewohnheiten (eine Kachel je Kategorie, Stufe im Untertitel, untere Stufen blasser `.mid`): Wenig Sozial (unter 30 min / unter 1 h) · Wenig Unterhaltung (unter 1 / 2 / 3 h) · Gelernt am Handy (ab 30 min / 1 h / 2 h). Zählt als erfüllt ab der niedrigsten Stufe (Serie). Ohne App-Daten offen („kommt morgen“ bzw. „keine Daten“). Kategorie-Minuten wie in der Karte (`bzMin`, ohne „Web“). Tests t17, t22.

## Version 4.29 (30.11.2026)
- script.google.com (Geld'n-Stuff-App) → Werkzeuge.

## Version 4.28 (30.11.2026)
- „Web“ (Sammelposten der Home-Bildschirm-Web-Apps) wird in den Kategorien ausgeblendet (`BZ_SKIP`), da die Seiten darin einzeln in der Liste stehen. Bleibt in `day.apps` gespeichert; Gesamtzeit oben unverändert (Wert von iOS).

## Version 4.27 (29.11.2026)
- Neue Kategorie Kommunikation (`kom`, Farbe `.h-b`): WhatsApp, Signal, Telegram, Nachrichten, Telefon, FaceTime u. a. (vorher Sozial). claude.ai und konstismile.github.io → Lernen/Uni, Web/Chrome/Safari → Werkzeuge, Colonist → Unterhaltung.

## Version 4.26 (29.11.2026)
- 4.25 zurückgenommen: Bildschirmzeit bleibt nur beim Tag, zu dem sie gehört (Vortag des Health-Laufs).

## Version 4.24 (29.11.2026) – Bildschirmzeit als eigene Karte
- Neue Karte „Bildschirm“ (Bereich `a-screen`, Schiefer → Violett, Kachel `screen`) direkt nach dem Schlaf, nur wenn `day.screen` oder `day.apps` da ist. Aus der Schlaf-Karte entfernt (Zeile und „Meistgenutzte Apps“).
- Kategorien (Variante B, Zeilen mit Balken, aufklappbar zu den Apps): KI · Lernen/Uni · Sozial · Unterhaltung · Mobilität · Werkzeuge · Andere (`BZ_CAT`, Farben `.h-*`). Standardliste `BZ_DEF` (App-Namen und Domains, kleingeschrieben), eigene Zuordnung in `DB.cfg.appcat` hat Vorrang. App antippen → Kategorie-Chips; Wahl gleich Standard löscht den Eintrag. „Andere“ steht immer unten.
- `hlApps` speichert jetzt bis zu 40 Apps (vorher 15), damit die Kategorien vollständiger sind. Test t22 erweitert.

## Version 4.23 (29.11.2026)
- `hlApps` liest das echte iOS-Format „Claude (1h 5min);65,199 Min.“: Dauer in Klammern am Namen und „Min.“ werden entfernt.

## Version 4.22 (29.11.2026) – Meistgenutzte Apps
- Kurzbefehl schickt zusätzlich `apps_y` = Zeilen „Name;Minuten“ (Wiederholen über die Aktivitäten von gestern, Dauer in Minuten). `hlApps` fasst gleiche Namen zusammen, rundet, sortiert absteigend, speichert höchstens 15 als `day.apps` beim Vortag (Merker `ba`). Schlaf-Karte: aufklappbar „Meistgenutzte Apps“ mit Top 5 und Balken. Websites stehen getrennt neben der App, in der sie liefen. Test t22.

## Version 4.21 (29.11.2026) – Bildschirmzeit
- Kurzbefehl „Tracker Health“ schickt zusätzlich `screen_y` = Bildschirmzeit von gestern in Minuten (Aktion „App- & Websiteaktivität abrufen“, Gestern, Gerät iPhone, Typ **Apps & Websites** → Summe von Dauer (Sekunden) ÷ 60, gerundet). Typ „Apps“ lag 56 min unter, „Apps & Websites“ 15 min über der Anzeige in den Einstellungen (Test 28.11.: 5:51 / 7:02 / 6:47 h) – Websites zählen teils doppelt, bewusst in Kauf genommen.
- Supabase unverändert (`screen_y` landet im heutigen Health-Eintrag). `hlFill` ordnet es dem Vortag zu (`day.screen`, Merker `bz` in `hlf`), Anzeige in der Zeile unter dem Schlaf: „Bildschirm 7:02 h“. Test t22.

## Version 4.20 (28.11.2026) – Ausgabe in Geld'n Stuff
- Bauauftrag `docs/geld-eingabe.md`. Dezentes Plus rechts in der Leiste (nur wenn Adresse und Passwort eingetragen sind) öffnet das Blatt „Ausgabe“: Bereich (Essen / Sonstige Ausgabe) → Kategorie (Dreier-Kacheln) → Betrag (Zahlentastatur, Komma), Notiz mit bis zu 5 Vorschlägen, Datum Heute / Gestern / anderes (keine Zukunft) → Speichern. Meldung „✓ 12,50 € · Kategorie gespeichert“ mit Rückgängig (7 s).
- Symbole: neue Linien-Glyphen `g_*` in `icons.js`, je Kategorie in farbigem Kreis (`.gci.h-o/y/g/p/v/r/n`). Unbekannte Kategorie → Punkt.
- Gegenstelle Apps Script „Geld Eingang“ (`a=lists` per GET, `save`/`undo` per POST als `text/plain`). Adresse/Passwort nur in localStorage `tracker-geld`, Kategorien zwischengespeichert in `tracker-geld-lists` (sofort anzeigen, im Hintergrund erneuern). Einstellungen → Verbindungen → Geld'n Stuff, mit „Verbindung testen“.
- Keine Offline-Warteschlange (bewusst vorerst weggelassen): offline erscheint ein Fehler, nichts wird gespeichert. Test t21.

## Version 4.19 (28.11.2026)
- Schlafverlauf neu gezeichnet (Variante B): abgerundete Kapseln je Phase auf vier Stufen, dünne Übergangsstriche zur nächsten Phase, Stundenraster gestrichelt, keine Zeilenhintergründe mehr. Verworfen: Höhenprofil, weiche Kurve, feine Linien, Farbstreifen, Ring, Säulen.

## Version 4.18 (28.11.2026)
- Schlafscore als Ring mit Zahl (`scoreRing`), Ring zeigt den Anteil an 100. Farbe: unter 55 rot · ab 55 orange · ab 70 gelbgrün · ab 85 grün. Im Kopf der zugeklappten Karte ersetzt der Ring „Score x“.

## Version 4.17 (28.11.2026)
- Schlafscore 0–100 in der Schlaf-Karte (aufklappbar mit Teilen), zugeklappt im Kopf „· Score x“. Nur Uhrdaten, berechnet statt gespeichert (rückwirkend): Dauer 35 (7–9 h voll, 4 h = 0) · Schlafphasen 20 (Tief 13–23 %, REM 20–25 % des Schlafs) · Ruhe 15 (Wachminuten 5–40, −1 je Wachphase über 2) · Regelmäßigkeit 15 (Abweichung Einschlafzeit vom 14-Tage-Schnitt, 30–120 min) · Körper 15 (HRV/Schnitt 0,8–1,1; Ruhepuls −2 bis +6 zum Schnitt). Schnitt braucht ≥ 5 Nächte in 14 Tagen, sonst „vorläufig“ und Hochrechnung auf vorhandene Teile. Morgen-Antworten und Ursachen (Koffein, Sport …) bewusst nicht im Score. Test t20.

## Version 4.16 (28.11.2026)
- Schlaf-Karte: Schlafverlauf als Diagramm (Wach · REM · Kern · Tief über die Nacht) mit Legende in Stunden. Quelle sind die Health-Rohdaten (`tracker-health`, jede Phase mit Start/Ende) – Kurzbefehl unverändert. Ohne Rohdaten oder ohne Phasen bleibt die bisherige Zeile. Test t19.

## Version 4.15 (28.11.2026)
- Gewohnheiten: neuer zugeklappter Bereich „Supplemente · x von 4“ zwischen Negativ und Automatisch. Kacheln wie im Abend-Check-in (gleiche Daten `sup`), „Alle genommen“, Kreatin-Regler. Neues Symbol `pille`. Test t18.

## Version 4.14 (27.11.2026)
- Unter der schwebenden Leiste verschwimmt der Inhalt und blendet weich aus (`html::after`, Unschärfe + Verlauf). Hinweis Schlaf-Rhythmus ohne Import-Verweis.
