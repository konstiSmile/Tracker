// Schlaf-Widget (Scriptable), Version A „Geteilt“ – mittleres Widget
// Links: die letzten 7 Nächte (Einschlafen bis Aufwachen). Rechts: morgens die Bilanz der Nacht, ab 16 Uhr Countdown bis 23 Uhr.
// Darunter die Serie „pünktlich auf“, unten ein Hinweis (Check-in offen …) und das Plus für Ausgaben in Geld'n Stuff.
// Daten aus Supabase (tr_widget) mit dem Sync-Code im Schlüsselbund (tracker_code, wie beim Tracker-Widget).
// Ausgaben gehen an „Geld Eingang“: Adresse und Passwort liegen im Schlüsselbund (geld_url, geld_key), nie im Skript.

// ================= EINSTELLUNGEN =================
const CONFIG = {
  aufWerktag: "07:00",   // Ziel Aufstehen Mo–Fr
  aufWochenende: "08:00",// Ziel Aufstehen Sa/So
  toleranz: 30,          // Minuten nach dem Ziel zählen noch als pünktlich
  handyWeg: "23:00",     // Countdown-Ziel am Abend
  abendAb: 16,           // ab dieser Stunde Abend-Ansicht (bis 4 Uhr)
  checkinAb: 18,         // ab dann „Abend-Check-in offen“
  stimmungNach: 5,       // Stunden ohne Stimmung → Hinweis (9–21 Uhr)
  trackerUrl: "https://konstismile.github.io/Tracker/"
};
// =================================================

// ---------- reine Logik (testbar) ----------
const pad2 = n => String(n).padStart(2, "0");
const tagStr = d => d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate());
const plusTage = (tag, n) => { const a = tag.split("-").map(Number); return tagStr(new Date(a[0], a[1] - 1, a[2] + n)); };
const tmin = s => { const t = String(s || "").split(":").map(Number); return t[0] * 60 + (t[1] || 0); };
const hm = m => { m = ((Math.round(m) % 1440) + 1440) % 1440; return Math.floor(m / 60) + ":" + pad2(m % 60); };
const dauerTxt = m => m < 60 ? m + " min" : Math.floor(m / 60) + " h" + (m % 60 ? " " + pad2(m % 60) : "");
const wochenende = tag => { const a = tag.split("-").map(Number), w = new Date(a[0], a[1] - 1, a[2]).getDay(); return w === 0 || w === 6; };
const zielAuf = tag => tmin(wochenende(tag) ? CONFIG.aufWochenende : CONFIG.aufWerktag);
const schlafDauer = s => { if (!s) return null; if (s.bed && s.wake) { let d = tmin(s.wake) - tmin(s.bed); if (d <= 0) d += 1440; return d; } return s.dur || null; };

// Pünktlich aufgewacht? true/false, null ohne Uhrdaten
function puenktlich(db, tag) {
  const s = ((db.days || {})[tag] || {}).sleep || {};
  return s.wake ? tmin(s.wake) <= zielAuf(tag) + CONFIG.toleranz : null;
}
// Serie: Tage in Folge pünktlich. Heute ohne Daten zählt nicht und bricht nichts ab.
function serie(db, heute) {
  let t = puenktlich(db, heute) === null ? plusTage(heute, -1) : heute, n = 0;
  while (puenktlich(db, t) === true && n < 60) { n++; t = plusTage(t, -1); }
  const geladen = Object.keys(db.days || {}).sort()[0];
  return { n, mehr: !!geladen && t < geladen };   // mehr: reicht bis an den Anfang der geladenen Tage
}
// Graph: die letzten 7 Tage bis heute. bett/auf in Minuten ab 18 Uhr (Mitternacht = 360)
function naechte(db, heute) {
  return Array.from({ length: 7 }, (_, i) => {
    const tag = plusTage(heute, i - 6), s = ((db.days || {})[tag] || {}).sleep || {};
    const ab18 = m => (m - 1080 + 1440) % 1440;
    return { tag, bett: s.bed ? ab18(tmin(s.bed)) : null, auf: s.wake ? ab18(tmin(s.wake)) : null, ok: puenktlich(db, tag) };
  });
}
function lage(db, jetzt) {
  const heute = tagStr(jetzt), d = (db.days || {})[heute] || {}, s = d.sleep || {}, min = jetzt.getHours() * 60 + jetzt.getMinutes();
  const abend = jetzt.getHours() >= CONFIG.abendAb || jetzt.getHours() < 4;
  const abendTag = jetzt.getHours() < 4 ? plusTage(heute, -1) : heute;   // nach Mitternacht gehört der Abend zum Vortag
  const ziel = new Date(jetzt.getFullYear(), jetzt.getMonth(), jetzt.getDate() - (jetzt.getHours() < 4 ? 1 : 0), 0, tmin(CONFIG.handyWeg));
  const auf = s.wake ? tmin(s.wake) : null, zu = auf == null ? null : auf - zielAuf(heute), dauer = schlafDauer(s);
  return { heute, abend, abendTag, ziel, auf, zu, dauer, pkt: auf == null ? null : zu <= CONFIG.toleranz, serie: serie(db, heute), naechte: naechte(db, heute), hinweis: hinweis(db, jetzt, abendTag), min };
}
// Wichtigster offener Punkt, sonst null
function hinweis(db, jetzt, abendTag) {
  const h = jetzt.getHours(), heute = tagStr(jetzt), d = (db.days || {})[heute] || {}, da = (db.days || {})[abendTag] || {};
  if ((h >= CONFIG.checkinAb || h < 4) && !da.ci) return "Abend-Check-in offen";
  if (h >= 5 && h < 16 && !(d.sleep || {}).wake) return "Uhrdaten fehlen";
  if (h >= 5 && h < 16 && !d.mo) return "Morgen-Check-in offen";
  if (h >= 9 && h < 21) {
    const log = ((d.mood || {}).log || []).filter(x => x.t).map(x => tmin(x.t)).sort((a, b) => a - b), min = h * 60 + jetzt.getMinutes();
    if (!log.length && !(d.mood || {}).v) return "Stimmung noch offen";
    if (log.length && min - log[log.length - 1] >= CONFIG.stimmungNach * 60) return "Stimmung seit " + Math.floor((min - log[log.length - 1]) / 60) + " h offen";
  }
  return null;
}
function leseAntwort(text) {
  let o;
  try { o = JSON.parse(text); } catch (e) { throw new Error("Keine Daten. Internet da? Sync-Code richtig?"); }
  if (o && o.message) throw new Error("Sync-Code ungültig");
  if (!o || !o.days) throw new Error("Keine Daten");
  return { days: o.days, stand: o.stand || "" };
}
const euro = v => Number(v).toFixed(2).replace(".", ",") + " €";

if (typeof module !== "undefined") module.exports = { CONFIG, tagStr, plusTage, tmin, hm, dauerTxt, zielAuf, puenktlich, serie, naechte, lage, hinweis, leseAntwort };

// ---------- Scriptable-Teil ----------
if (typeof Script !== "undefined") {
  const SB_URL = "https://qbdpzamygonpruaafcrt.supabase.co", SB_KEY = "sb_publishable_A7zukzk82Suux8jteQvLGA_WmXnZb14";
  const K_CODE = "tracker_code", K_GURL = "geld_url", K_GKEY = "geld_key";
  const fm = FileManager.local(), pfad = n => fm.joinPath(fm.documentsDirectory(), n);
  const F = {
    grund: new Color("#221B1E"), well: new Color("#2E2428"), text: new Color("#F3E9DB"), neben: new Color("#F3E9DB", 0.6),
    linie: new Color("#F3E9DB", 0.25), gut: new Color("#9CCB96"), rosa: new Color("#E08E9A")
  };

  // ---- Daten ----
  async function holeDaten() {
    const r = new Request(SB_URL + "/rest/v1/rpc/tr_widget");
    r.method = "POST"; r.headers = { apikey: SB_KEY, "Content-Type": "application/json" };
    r.body = JSON.stringify({ p_code: Keychain.get(K_CODE) }); r.timeoutInterval = 20;
    return leseAntwort(await r.loadString());
  }
  async function datenHolen() {
    try { const db = await holeDaten(); db.geholt = Date.now(); fm.writeString(pfad("schlaf_cache.json"), JSON.stringify(db)); return db; }
    catch (e) {
      if (fm.fileExists(pfad("schlaf_cache.json"))) { const c = JSON.parse(fm.readString(pfad("schlaf_cache.json"))); c.alt = true; return c; }
      return { days: {}, leer: true, fehler: String(e.message || e) };
    }
  }

  // ---- Graph der 7 Nächte ----
  function graph(liste, w, h) {
    const dc = new DrawContext(); dc.size = new Size(w, h); dc.opaque = false; dc.respectScreenScale = true;
    const oben = 4 * 60, unten = 15 * 60, lab = 14, gh = h - lab;   // 22:00 bis 9:00 (Minuten ab 18 Uhr)
    const y = m => Math.max(0, Math.min(gh, (m - oben) / (unten - oben) * gh));
    const strich = m => { dc.setFillColor(F.linie); for (let x = 0; x < w; x += 6) dc.fillRect(new Rect(x, y(m), 3, 1)); };
    strich(tmin(CONFIG.handyWeg) - 1080); strich(tmin(CONFIG.aufWerktag) + 360);
    const sp = w / 7, bw = Math.min(12, sp - 7);
    liste.forEach((n, i) => {
      const x = i * sp + (sp - bw) / 2;
      if (n.bett != null && n.auf != null && n.auf > n.bett) {
        const p = new Path(); const a = y(n.bett), b = Math.max(y(n.auf), a + bw);
        p.addRoundedRect(new Rect(x, a, bw, b - a), bw / 2, bw / 2); dc.addPath(p); dc.setFillColor(n.ok === false ? F.rosa : F.gut); dc.fillPath();
      } else { dc.setFillColor(F.linie); dc.fillEllipse(new Rect(x + bw / 2 - 2, gh / 2 - 2, 4, 4)); }
      const a = n.tag.split("-").map(Number), wt = "SMDMDFS"[new Date(a[0], a[1] - 1, a[2]).getDay()];
      dc.setFont(Font.systemFont(9)); dc.setTextColor(F.neben); dc.setTextAlignedCenter();
      dc.drawTextInRect(wt, new Rect(i * sp, gh + 2, sp, 12));
    });
    return dc.getImage();
  }
  function plusBild() {
    const s = 30, dc = new DrawContext(); dc.size = new Size(s, s); dc.opaque = false; dc.respectScreenScale = true;
    dc.setFillColor(F.well); dc.fillEllipse(new Rect(0, 0, s, s));
    dc.setFillColor(F.text); dc.fillRect(new Rect(s / 2 - 1, 9, 2, 12)); dc.fillRect(new Rect(9, s / 2 - 1, 12, 2));
    return dc.getImage();
  }
  const txt = (st, t, font, farbe) => { const x = st.addText(t); x.font = font; x.textColor = farbe; x.lineLimit = 1; x.minimumScaleFactor = 0.7; return x; };

  // ---- Widget ----
  function baueWidget(db, fam) {
    const w = new ListWidget(), jetzt = new Date();
    w.backgroundColor = F.grund; w.url = CONFIG.trackerUrl; w.setPadding(14, 16, 12, 14);
    // nächster Wechsel: 4, 16, 23 Uhr – spätestens nach 15 min neu laden
    w.refreshAfterDate = new Date(Date.now() + 15 * 60000);
    if (db.leer) { txt(w, "Schlaf: " + (db.fehler || "keine Daten"), Font.systemFont(13), F.rosa); return w; }
    const l = lage(db, jetzt);

    if (fam.indexOf("accessory") === 0) {
      const a = l.abend ? "Handy weg um " + CONFIG.handyWeg : l.auf == null ? "Uhrdaten fehlen" : "Auf " + hm(l.auf) + (l.pkt ? " · pünktlich" : " · zu spät");
      if (fam === "accessoryInline") { w.addText(a); return w; }
      const t1 = w.addText(l.abend ? "Handy weg in" : "Aufgewacht"); t1.font = Font.semiboldSystemFont(13);
      if (l.abend) { const d = w.addDate(l.ziel); d.applyTimerStyle(); d.font = Font.boldSystemFont(15); }
      else { const t2 = w.addText(l.auf == null ? "–" : hm(l.auf)); t2.font = Font.boldSystemFont(15); }
      const t3 = w.addText("Pünktlich auf: " + l.serie.n + (l.serie.mehr ? "+" : "") + " Tage"); t3.font = Font.systemFont(12);
      return w;
    }

    // rechte Spalte (bei klein: alles)
    const rechts = (st, klein) => {
      if (l.abend) {
        txt(st, jetzt.getHours() < 4 || l.min >= tmin(CONFIG.handyWeg) ? "Handy weg, seit " + CONFIG.handyWeg.replace(":00", "") + " Uhr" : "Handy weg in", Font.systemFont(12), F.neben);
        const d = st.addDate(l.ziel); d.applyTimerStyle(); d.font = Font.boldRoundedSystemFont(klein ? 26 : 30); d.textColor = F.text; d.lineLimit = 1; d.minimumScaleFactor = 0.6;
        txt(st, "bis " + CONFIG.handyWeg, Font.systemFont(12), F.neben);
      } else {
        txt(st, "Aufgewacht", Font.systemFont(12), F.neben);
        txt(st, l.auf == null ? "–" : hm(l.auf), Font.boldRoundedSystemFont(klein ? 26 : 30), F.text);
        const v = l.auf == null ? "noch keine Uhrdaten" : (l.zu <= 0 ? "pünktlich" : l.pkt ? dauerTxt(l.zu) + " nach Ziel" : dauerTxt(l.zu) + " zu spät") + (l.dauer ? " · " + dauerTxt(l.dauer) : "");
        txt(st, v, Font.systemFont(12), l.auf == null ? F.neben : l.pkt ? F.gut : F.rosa);
      }
      st.addSpacer(6);
      const r = st.addStack(); r.centerAlignContent();
      txt(r, "Pünktlich auf", Font.systemFont(11), F.neben); r.addSpacer(6);
      txt(r, l.serie.n + (l.serie.mehr ? "+" : "") + (l.serie.n === 1 ? " Tag" : " Tage"), Font.semiboldSystemFont(12), F.text);
    };

    // klein (Variante 2): oben die 7 Nächte, darunter Zeit bzw. Countdown, unten Serie oder Hinweis
    if (fam === "small") {
      w.setPadding(14, 14, 12, 14);
      const bild = w.addImage(graph(l.naechte, 134, 60)); bild.imageSize = new Size(134, 60);
      w.addSpacer();
      const k = w.addStack(); k.centerAlignContent();
      if (l.abend) txt(k, l.min >= tmin(CONFIG.handyWeg) || jetzt.getHours() < 4 ? "Handy weg seit" : "Handy weg in", Font.systemFont(11), F.neben);
      else {
        txt(k, "Aufgewacht", Font.systemFont(11), F.neben);
        if (l.auf != null) { txt(k, " · ", Font.systemFont(11), F.neben); txt(k, l.pkt ? "pünktlich" : "zu spät", Font.systemFont(11), l.pkt ? F.gut : F.rosa); }
      }
      if (l.abend) { const d = w.addDate(l.ziel); d.applyTimerStyle(); d.font = Font.boldRoundedSystemFont(28); d.textColor = F.text; d.lineLimit = 1; d.minimumScaleFactor = 0.6; }
      else txt(w, l.auf == null ? "–" : hm(l.auf), Font.boldRoundedSystemFont(28), F.text);
      const s2 = l.serie.n + (l.serie.mehr ? "+" : "") + (l.serie.n === 1 ? " Tag" : " Tage");
      if (l.hinweis && (l.abend || l.auf == null)) txt(w, l.hinweis, Font.systemFont(11), F.rosa);
      else txt(w, "Serie " + s2, Font.systemFont(11), F.neben);
      return w;
    }

    const zeile = w.addStack(); zeile.layoutHorizontally();
    const li = zeile.addStack(); li.layoutVertically(); li.size = new Size(128, 0);
    txt(li, "7 Nächte", Font.systemFont(11), F.neben); li.addSpacer(4);
    const bild = li.addImage(graph(l.naechte, 128, 96)); bild.imageSize = new Size(128, 96);
    zeile.addSpacer(14);
    const re = zeile.addStack(); re.layoutVertically();
    rechts(re, false); re.addSpacer();
    const unten = re.addStack(); unten.centerAlignContent();
    txt(unten, l.hinweis || "Alles eingetragen", Font.systemFont(12), l.hinweis ? F.rosa : F.gut); unten.addSpacer();
    const pl = unten.addImage(plusBild()); pl.imageSize = new Size(30, 30);
    pl.url = "scriptable:///run/" + encodeURIComponent(Script.name()) + "?aktion=ausgabe";
    if (db.alt) { re.addSpacer(2); txt(re, "offline", Font.systemFont(9), F.neben); }
    return w;
  }

  // ---- Ausgabe eintragen (Tipp aufs Plus) ----
  async function geldZugang(neu) {
    if (!neu && Keychain.contains(K_GURL) && Keychain.contains(K_GKEY)) return true;
    const a = new Alert(); a.title = "Geld'n Stuff";
    a.message = "Adresse der Web-App „Geld Eingang“ (endet auf /exec) und ihr Passwort. Beides bleibt im Schlüsselbund dieses iPhones.";
    a.addTextField("https://script.google.com/…/exec", Keychain.contains(K_GURL) ? Keychain.get(K_GURL) : "");
    a.addSecureTextField("Passwort", ""); a.addAction("Speichern"); a.addCancelAction("Abbrechen");
    if ((await a.present()) !== 0) return false;
    const u = a.textFieldValue(0).trim(), k = a.textFieldValue(1);
    if (!/^https:\/\/script\.google\.com\/.+\/exec$/.test(u) || !k) { await meldung("Adresse oder Passwort fehlt."); return false; }
    Keychain.set(K_GURL, u); Keychain.set(K_GKEY, k); return true;
  }
  async function meldung(t, titel) { const a = new Alert(); a.title = titel || "Ausgabe"; a.message = t; a.addAction("OK"); await a.present(); }
  async function geld(body) {
    const url = Keychain.get(K_GURL), key = Keychain.get(K_GKEY);
    const r = new Request(body ? url : url + "?key=" + encodeURIComponent(key) + "&a=lists");
    r.timeoutInterval = 25;
    if (body) { r.method = "POST"; r.headers = { "Content-Type": "text/plain;charset=utf-8" }; r.body = JSON.stringify(Object.assign({ key }, body)); }
    let j; try { j = JSON.parse(await r.loadString()); } catch (e) { throw new Error("Keine Antwort von Geld'n Stuff. Internet da?"); }
    if (!j.ok) throw new Error(j.err || "Fehler");
    return j;
  }
  async function ausgabe() {
    if (!(await geldZugang(false))) return;
    let L;
    try { L = await geld(null); fm.writeString(pfad("geld_listen.json"), JSON.stringify(L)); }
    catch (e) { if (fm.fileExists(pfad("geld_listen.json"))) L = JSON.parse(fm.readString(pfad("geld_listen.json"))); else { await meldung(e.message); return; } }
    const wahl = async (titel, liste) => { const a = new Alert(); a.title = titel; liste.forEach(x => a.addAction(x)); a.addCancelAction("Abbrechen"); const i = await a.presentSheet(); return i < 0 ? null : liste[i]; };
    const b = await wahl("Ausgabe", Object.keys(L.bereiche || {})); if (!b) return;
    const k = await wahl(b, L.bereiche[b]); if (!k) return;
    const vor = ((L.notizen || {})[b + "|" + k] || (L.notizen || {})[b] || []).slice(0, 3);
    const a = new Alert(); a.title = k; a.message = vor.length ? "Häufig: " + vor.join(", ") : "";
    a.addTextField("Betrag, z. B. 12,50", ""); a.addTextField("Notiz (optional)", "");
    a.addAction("Speichern"); a.addAction("Speichern für gestern"); a.addCancelAction("Abbrechen");
    const i = await a.present(); if (i < 0) return;
    const betrag = a.textFieldValue(0).replace(/\s/g, "").replace(".", ",");
    if (!(Number(betrag.replace(",", ".")) > 0)) { await meldung("Bitte einen Betrag eingeben."); return; }
    const d = new Date(); if (i === 1) d.setDate(d.getDate() - 1);
    try {
      const j = await geld({ a: "save", e: { bereich: b, kategorie: k, betrag, notiz: a.textFieldValue(1).trim(), datum: tagStr(d) } });
      const ok = new Alert(); ok.title = "Gespeichert"; ok.message = euro(betrag.replace(",", ".")) + " · " + k + (i === 1 ? " (gestern)" : "");
      ok.addAction("OK"); ok.addDestructiveAction("Rückgängig");
      if ((await ok.present()) === 1) { await geld({ a: "undo", jahr: j.jahr, row: j.row, sig: j.sig }); await meldung("Eintrag entfernt."); }
    } catch (e) { await meldung(e.message); }
  }

  // ---- Start ----
  const q = (args && args.queryParameters) || {};
  if (config.runsInWidget) {
    let w;
    if (!Keychain.contains(K_CODE)) { w = new ListWidget(); w.addText("Skript in Scriptable öffnen und Sync-Code eingeben"); }
    else w = baueWidget(await datenHolen(), config.widgetFamily || "medium");
    Script.setWidget(w);
  } else if (q.aktion === "ausgabe") {
    await ausgabe();
    App.close();
  } else {
    const m = new Alert(); m.title = "Schlaf-Widget";
    ["Vorschau (mittel)", "Vorschau (klein)", "Ausgabe eintragen", "Sync-Code eingeben", "Geld'n-Stuff-Zugang ändern"].forEach(t => m.addAction(t));
    m.addCancelAction("Schließen");
    const c = await m.presentSheet();
    if (c === 3) {
      const a = new Alert(); a.title = "Sync-Code"; a.message = "Aus der Tracker-App: Einstellungen → Sync zwischen Geräten → Code anzeigen. Bleibt im Schlüsselbund.";
      a.addSecureTextField("XXXX-XXXX-XXXX-XXXX-XXXX", ""); a.addAction("Speichern"); a.addCancelAction("Abbrechen");
      if ((await a.present()) === 0) { const v = a.textFieldValue(0).toUpperCase().replace(/[^A-Z0-9]/g, ""); if (v.length === 20) Keychain.set(K_CODE, v); else await meldung("Der Code hat 20 Zeichen.", "Sync-Code"); }
    } else if (c === 4) await geldZugang(true);
    else if (c === 2) await ausgabe();
    else if (c === 0 || c === 1) {
      if (!Keychain.contains(K_CODE)) await meldung("Bitte zuerst den Sync-Code eingeben.", "Schlaf-Widget");
      else { const w = baueWidget(await datenHolen(), c === 0 ? "medium" : "small"); if (c === 0) await w.presentMedium(); else await w.presentSmall(); }
    }
  }
  Script.complete();
}
