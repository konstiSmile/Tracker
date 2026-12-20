// Prüft die Logik des Schlaf-Widgets (Version A) und lässt den Scriptable-Teil mit nachgebauten Objekten einmal laufen. Start: node tests/t_schlaf.js
const fs = require('fs'), path = require('path');
const SRC = fs.readFileSync(path.join(__dirname, '../widget/Schlaf.js'), 'utf8');
const [LOGIK, SCR] = SRC.split('// ---------- Scriptable-Teil');
const W = (() => { const m = { exports: {} }; new Function('module', LOGIK)(m); return m.exports; })();
let n = 0, bad = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log('FEHLER', m); } };
// So 20.12.2026 (Wochenende), Ziel 8:00 + 30
const days = {
  '2026-12-14': { sleep: { bed: '23:40', wake: '07:02' } }, '2026-12-15': { sleep: { bed: '00:15', wake: '06:58' } },
  '2026-12-16': { sleep: { bed: '23:20', wake: '07:05' } }, '2026-12-17': { sleep: { bed: '00:50', wake: '07:40' } },
  '2026-12-18': { sleep: { bed: '23:55', wake: '06:55' } }, '2026-12-19': { sleep: { bed: '01:10', wake: '08:20' } },
  '2026-12-20': { sleep: { bed: '00:05', wake: '07:58' }, mood: { log: [{ t: '09:00', v: 4 }] } } };
const db = { days };
const at = (d, h, m) => new Date(2026, 11, d, h, m || 0);
ok(W.zielAuf('2026-12-19') === 480 && W.zielAuf('2026-12-18') === 420, 'ziele');
ok(W.puenktlich(db, '2026-12-17') === false && W.puenktlich(db, '2026-12-19') === true && W.puenktlich(db, '2026-12-13') === null, 'pünktlich');
ok(W.serie(db, '2026-12-20').n === 3, 'serie 3 (Fr, Sa, So)');
ok(W.serie(db, '2026-12-21').n === 3, 'heute ohne Daten bricht nicht');
const nn = W.naechte(db, '2026-12-20');
ok(nn.length === 7 && nn[0].tag === '2026-12-14' && nn[3].ok === false && nn[0].bett === 340 && nn[0].auf === 782, 'nächte ' + JSON.stringify(nn[0]));
let l = W.lage(db, at(20, 8, 30));
ok(!l.abend && l.auf === 478 && l.pkt && l.zu === -2 && l.dauer === 473, 'morgen bilanz');
ok(l.hinweis === 'Morgen-Check-in offen', 'hinweis morgen ' + l.hinweis);
days['2026-12-20'].mo = 1; l = W.lage(db, at(20, 15));
ok(l.hinweis === 'Stimmung seit 6 h offen', 'stimmung ' + l.hinweis);
l = W.lage(db, at(20, 21, 48));
ok(l.abend && l.hinweis === 'Abend-Check-in offen' && l.ziel.getTime() === at(20, 23).getTime(), 'abend');
days['2026-12-20'].ci = 1; l = W.lage(db, at(21, 1, 0));
ok(l.abend && l.abendTag === '2026-12-20' && l.ziel.getTime() === at(20, 23).getTime() && l.hinweis === null, 'nach mitternacht ' + l.hinweis);
l = W.lage({ days: {} }, at(21, 7));
ok(l.auf === null && l.hinweis === 'Uhrdaten fehlen' && l.serie.n === 0, 'leer');
ok(W.dauerTxt(473) === '7 h 53' && W.dauerTxt(38) === '38 min' && W.hm(478) === '7:58', 'format');
// Scriptable-Teil mit Attrappen
const calls = [];
class Stack { constructor() { this.kids = []; } addStack() { const s = new Stack(); this.kids.push(s); return s; } addText(t) { calls.push(['text', t]); const x = { t }; this.kids.push(x); return x; } addDate(d) { calls.push(['date', d]); return { applyTimerStyle() {} }; }
  addImage(i) { return {}; } addSpacer() {} layoutVertically() {} layoutHorizontally() {} centerAlignContent() {} setPadding() {} }
class ListWidget extends Stack { async presentMedium() {} async presentSmall() {} }
class DrawContext { fillRect() {} fillEllipse() {} addPath() {} fillPath() {} setFillColor() {} setFont() {} setTextColor() {} setTextAlignedCenter() {} drawTextInRect(t) { calls.push(['g', t]); } getImage() { return {}; } }
class Path { addRoundedRect() {} }
const G = { ListWidget, DrawContext, Path, Size: class {}, Rect: class {}, Color: class {}, Font: new Proxy({}, { get: () => () => ({}) }),
  Script: { name: () => 'Schlaf', setWidget(w) { G.out = w; }, complete() {} }, config: { runsInWidget: true, widgetFamily: 'medium' }, args: { queryParameters: {} },
  Keychain: { contains: () => true, get: () => 'X' }, FileManager: { local: () => ({ joinPath: (a, b) => b, documentsDirectory: () => '', writeString() {}, fileExists: () => false, readString() {} }) },
  Request: class { async loadString() { return JSON.stringify({ days, stand: 'x' }); } }, Alert: class {}, App: { close() {} } };
const run = async (fam, date) => { G.config.widgetFamily = fam; const RD = global.Date; global.Date = class extends RD { constructor(...a) { if (a.length) super(...a); else super(date); } static now() { return date.getTime(); } };
  try { await new Function(...Object.keys(G), 'return (async () => {' + LOGIK + '//' + SCR + '})()')(...Object.values(G)); } finally { global.Date = RD; } };
(async () => {
  for (const [fam, d] of [['medium', at(20, 8, 30)], ['medium', at(20, 21)], ['small', at(20, 8)], ['small', at(20, 21, 30)], ['accessoryRectangular', at(20, 22)], ['accessoryInline', at(20, 9)]]) {
    calls.length = 0; try { await run(fam, d); ok(!!G.out, 'lauf ' + fam); } catch (e) { ok(false, 'lauf ' + fam + ': ' + e.stack); }
    if (fam === 'medium' && d.getHours() === 8) ok(calls.some(c => c[1] === '7:58') && calls.some(c => /pünktlich · 7 h 53/.test(c[1])) && calls.filter(c => c[0] === 'g').length === 7, 'medium morgen inhalt ' + JSON.stringify(calls.filter(c => c[0] === 'text')));
    if (fam === 'small' && d.getHours() === 8) ok(calls.filter(c => c[0] === 'g').length === 7 && calls.some(c => c[1] === 'pünktlich') && calls.some(c => c[1] === 'Serie 3 Tage'), 'klein inhalt ' + JSON.stringify(calls.filter(c => c[0] === 'text')));
    if (fam === 'medium' && d.getHours() === 21) ok(calls.some(c => c[0] === 'date') && calls.some(c => c[1] === 'Handy weg in'), 'medium abend');
  }
  console.log(bad ? bad + ' von ' + n + ' FEHLER' : 'alle ' + n + ' ok');
})();
