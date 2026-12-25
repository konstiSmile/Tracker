# 4.20: Ausgabe in Geld'n Stuff – Plus in der Leiste, Bereich → Kategorie → Betrag, Speichern, Rückgängig (Gegenstelle simuliert).
import subprocess, time, datetime, json
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3', '-m', 'http.server', '8771'], cwd='/home/claude/tracker', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
URL = 'https://script.google.com/macros/s/TEST/exec'
LISTS = {'ok': True, 'jahr': 2026, 'bereiche': {'Essen': ['Einkaufen', 'Bestellen', 'Mensa Essen', 'OnTheGo', 'Restaurant', 'Cafe und Kaffee', 'ToGoodToGo'], 'Sonstige Ausgabe': ['Haushalt', 'Drogerie', 'Kleidung', 'Sport und Fahrrad', 'Technik', 'Freizeit und Ausflüge', 'Mobilität', 'Geschenke', 'Urlaub', 'Uni', 'Sonstiges', 'Neu xy']},
         'notizen': {'Essen|Restaurant': ['Pizza', 'Sushi', 'Döner', 'Thai', 'Burger', 'Zuviel'], 'Essen': ['Rewe']}}
calls = []
def handle(r):
    q = r.request
    if q.method == 'GET':
        a = parse_qs(urlparse(q.url).query); calls.append(('GET', a.get('key', [''])[0], a.get('a', [''])[0]))
        return r.fulfill(status=200, content_type='application/json', body=json.dumps(LISTS if a.get('key') == ['pw'] else {'ok': False, 'err': 'Falsches Passwort'}))
    b = json.loads(q.post_data); calls.append(('POST', q.headers.get('content-type'), b))
    if b['a'] == 'save': return r.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'msg': 'Gespeichert', 'jahr': 2026, 'row': 123, 'sig': 'abc'}))
    return r.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'msg': 'Eintrag entfernt'}))
res = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 780}, service_workers='block', timezone_id='Europe/Berlin', device_scale_factor=2)
    ctx.add_init_script("if(!localStorage.getItem('x')){localStorage.setItem('x',1);localStorage.setItem('tracker-fb-off','1');localStorage.setItem('tracker-v1',JSON.stringify({v:1,days:{},cfg:{v:10}}))}")
    ctx.route('https://api.open-meteo.com/**', lambda r: r.fulfill(status=500, body=''))
    ctx.route('https://script.google.com/**', handle)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 11, 28, 15, 0))
    pg.goto('http://localhost:8771/'); pg.wait_for_timeout(800)
    res.append(('ohne Adresse kein Plus', pg.locator('#tabs .gplus').count() == 0))
    pg.evaluate(f"localStorage.setItem('tracker-geld', JSON.stringify({{url:'{URL}',key:'pw'}})); render()")
    res.append(('Plus da', pg.locator('#tabs .gplus').count() == 1 and pg.locator('#tabs button').count() == 4))
    pg.locator('#tabs').screenshot(path='/tmp/g_tabs.png')
    pg.click('#tabs .gplus'); pg.wait_for_selector('#sbody [data-act=gber]')
    res.append(('Bereiche', pg.locator('#sbody [data-act=gber]').count() == 2 and calls[0] == ('GET', 'pw', 'lists')))
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/g_ber.png')
    pg.click('#sbody [data-act=gber][data-v="Sonstige Ausgabe"]')
    res.append(('unbekannt Punkt', pg.locator('#sbody [data-v="Neu xy"] .gci.h-n').count() == 1))
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/g_kat2.png')
    pg.click('#sbody [data-act=gback]'); pg.click('#sbody [data-act=gber][data-v="Essen"]')
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/g_kat.png')
    pg.click('#sbody [data-act=gkat][data-v="Restaurant"]')
    res.append(('5 Vorschläge', pg.locator('#sbody .gtips .chip').count() == 5))
    pg.click('#sbody [data-act=gsave]')
    res.append(('Betrag Pflicht', 'Betrag prüfen' in pg.inner_text('#sbody') and not any(c[0] == 'POST' for c in calls)))
    pg.fill('#gbetrag', '12,5'); pg.click('#sbody [data-act=gnote][data-v=Pizza]'); pg.click('#sbody [data-act=gdat]:nth-of-type(2)')
    res.append(('Werte bleiben', pg.input_value('#gbetrag') == '12,5' and pg.input_value('#gnotiz') == 'Pizza'))
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/g_form.png')
    pg.click('#sbody [data-act=gsave]'); pg.wait_for_timeout(300)
    post = [c for c in calls if c[0] == 'POST']
    res.append(('gesendet', len(post) == 1 and post[0][1].startswith('text/plain') and post[0][2] == {'key': 'pw', 'a': 'save', 'e': {'bereich': 'Essen', 'kategorie': 'Restaurant', 'betrag': '12,5', 'notiz': 'Pizza', 'datum': '2026-11-27'}}, post))
    t = pg.inner_text('#toast')
    res.append(('Meldung', pg.is_hidden('#sheet') and '12,50 € · Restaurant gespeichert' in t and 'Rückgängig' in t, t))
    pg.screenshot(path='/tmp/g_toast.png')
    pg.evaluate("localStorage.setItem('tracker-geld-log', JSON.stringify(JSON.parse(localStorage.getItem('tracker-geld-log')).concat([{b:'Sonstige Ausgabe',k:'Drogerie',v:'3.95',n:'',d:'2026-11-20',jahr:2026,row:100}])))")
    pg.evaluate("A.gopen()"); pg.wait_for_timeout(200)
    t = pg.inner_text('#sbody')
    pg.evaluate("localStorage.setItem('tracker-geld-log-bak', localStorage.getItem('tracker-geld-log')); localStorage.setItem('tracker-geld-log', JSON.stringify([{b:'Sonstige Ausgabe',k:'Drogerie',v:'3.95',n:'dm',d:'2026-11-01',jahr:2026,row:90}]))")
    pg.evaluate("$('#sbody').innerHTML = gdSheet()"); t2 = pg.inner_text('#sbody')
    res.append(('woche leer → ältere', 'Zuletzt eingetragen' in t2 and 'Drogerie' in t2 and 'Letzte 7 Tage' not in t2, t2[-200:]))
    pg.evaluate("localStorage.setItem('tracker-geld-log', localStorage.getItem('tracker-geld-log-bak')); $('#sbody').innerHTML = gdSheet()")
    res.append(('letzte 7 tage', 'Letzte 7 Tage' in t and 'GESTERN' in t.upper() and 'Pizza' in t and '12,50 €' in t and 'Drogerie' not in t, t))
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/g_zuletzt.png')
    pg.evaluate("closeSheet()")
    pg.click('#toast [data-act=gundo]'); pg.wait_for_timeout(300)
    res.append(('undo aus liste', pg.evaluate("geLog().map(e => e.k)") == ['Drogerie']))
    post = [c for c in calls if c[0] == 'POST']
    res.append(('undo', len(post) == 2 and post[1][2] == {'key': 'pw', 'a': 'undo', 'jahr': 2026, 'row': 123, 'sig': 'abc'} and 'Eintrag entfernt' in pg.inner_text('#toast')))
    pg.click('#tabs .gplus'); pg.click('#sbody [data-act=gber][data-v="Essen"]'); pg.click('#sbody [data-act=gkat][data-v="Einkaufen"]')
    res.append(('Notiz Bereich', pg.inner_text('#sbody .gtips') == 'Rewe'))
    pg.evaluate("closeSheet(); S.tab='set'; S.dk['g-verb']=S.dk['s-Geld']=true; render()")
    res.append(('Einstellungen', pg.locator('[data-geld=url]').input_value() == URL))
    pg.locator('details[data-k="s-Geld"]').screenshot(path='/tmp/g_set.png')
    pg.evaluate("document.documentElement.dataset.theme='dark'; A.gopen(); A.gber({dataset:{v:'Essen'}})"); pg.wait_for_timeout(200)
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/g_kat_dark.png')
    res.append(('fehler', not errs, errs))
    b.close()
srv.kill()
for r in res: print('OK ' if r[1] else 'FEHLER', r[0], '' if r[1] else r[2:])
