# 4.34: Ausgaben bearbeiten/löschen (Wischen, Tippen), nur mit caps der Gegenstelle.
import subprocess, time, datetime, json
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3', '-m', 'http.server', '8774'], cwd='/home/claude/tracker', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
LISTS = {'ok': True, 'jahr': 2026, 'caps': ['edit', 'delete'], 'bereiche': {'Essen': ['Restaurant', 'Einkaufen'], 'Sonstige Ausgabe': ['Drogerie']}, 'notizen': {}}
LOG = [{'b':'Essen','k':'Restaurant','v':'12.5','n':'Pizza','d':'2026-12-15','jahr':2026,'row':40,'sig':'s40'},
       {'b':'Essen','k':'Einkaufen','v':'23.84','n':'Rewe','d':'2026-12-14','jahr':2026,'row':39,'sig':'s39'},
       {'b':'Sonstige Ausgabe','k':'Drogerie','v':'0.01','n':'Test','d':'2026-12-14','jahr':2026,'row':38}]
calls = []; mode = {'caps': False, 'delfail': False}
def handle(r):
    q = r.request
    if q.method == 'GET':
        L = dict(LISTS);
        if not mode['caps']: L.pop('caps')
        return r.fulfill(status=200, content_type='application/json', body=json.dumps(L))
    b = json.loads(q.post_data); calls.append(b)
    if b['a'] == 'edit': return r.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'msg': 'Geändert', 'jahr': 2026, 'row': b['row'], 'sig': 'neu'}))
    if b['a'] == 'delete' and mode['delfail']: return r.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': False, 'err': 'Der Eintrag hat sich in der Tabelle verändert.'}))
    return r.fulfill(status=200, content_type='application/json', body=json.dumps({'ok': True, 'msg': 'Eintrag entfernt'}))
res = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', timezone_id='Europe/Berlin', device_scale_factor=2, has_touch=True, is_mobile=True)
    ctx.add_init_script("if(!localStorage.getItem('x')){localStorage.setItem('x',1);localStorage.setItem('tracker-fb-off','1');localStorage.setItem('tracker-v1',JSON.stringify({v:1,days:{},cfg:{v:10,theme:'dark'}}));localStorage.setItem('tracker-geld',JSON.stringify({url:'https://script.google.com/macros/s/T/exec',key:'pw'}));localStorage.setItem('tracker-geld-log',JSON.stringify(%s))}" % json.dumps(LOG))
    ctx.route('https://api.open-meteo.com/**', lambda r: r.fulfill(status=500, body=''))
    ctx.route('https://script.google.com/**', handle)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 12, 15, 20, 0))
    pg.goto('http://localhost:8774/'); pg.wait_for_timeout(800)
    cdp = ctx.new_cdp_session(pg)
    def swipe(sel, dx):
        bb = pg.locator(sel).bounding_box(); x, y = bb['x'] + bb['width'] - 30, bb['y'] + bb['height'] / 2
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
        for i in range(1, 9): cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * i / 8, 'y': y + 2}]})
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); pg.wait_for_timeout(300)
    pg.evaluate("A.gopen()"); pg.wait_for_timeout(500)
    res.append(('ohne caps keine knöpfe', pg.locator('#sbody .glsw').count() == 0 and pg.locator('#sbody .glrow').count() == 3))
    mode['caps'] = True; pg.evaluate("closeSheet(); A.gopen()"); pg.wait_for_timeout(600)
    res.append(('mit caps', pg.locator('#sbody .glsw').count() == 3))
    swipe('#sbody .glsw[data-id="2026-40"] .glrow', -150)
    res.append(('wischen öffnet', pg.evaluate("document.querySelector('.glsw[data-id=\"2026-40\"]').classList.contains('open')")))
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/t24_swipe.png')
    swipe('#sbody .glsw[data-id="2026-39"] .glrow', -150)
    res.append(('nur eine offen', pg.locator('#sbody .glsw.open').count() == 1))
    pg.locator('#sbody .glsw[data-id="2026-39"] .glrow').tap(); pg.wait_for_timeout(300)
    res.append(('tippen schließt', pg.locator('#sbody .glsw.open').count() == 0))
    pg.locator('#sbody .glsw[data-id="2026-40"] .glrow').tap(); pg.wait_for_timeout(300)
    res.append(('tippen öffnet', pg.locator('#sbody .glsw.open').count() == 1))
    pg.locator('#sbody .glsw[data-id="2026-40"] [data-act=gedit]').tap(); pg.wait_for_timeout(200)
    res.append(('bearbeiten vorbefüllt', pg.input_value('#gbetrag') == '12,50' and pg.input_value('#gnotiz') == 'Pizza' and 'Änderung speichern' in pg.inner_text('#sbody')))
    pg.locator('#sheet .sheet-body').screenshot(path='/tmp/t24_edit.png')
    pg.fill('#gbetrag', '14'); pg.locator('#sbody [data-act=gsave]').tap(); pg.wait_for_timeout(400)
    res.append(('edit gesendet', calls[-1] == {'key': 'pw', 'a': 'edit', 'jahr': 2026, 'row': 40, 'sig': 's40', 'e': {'bereich': 'Essen', 'kategorie': 'Restaurant', 'betrag': '14', 'notiz': 'Pizza', 'datum': '2026-12-15'}}, calls[-1]))
    l = pg.evaluate("geLog()")
    res.append(('log aktualisiert', l[0]['v'] == '14' and l[0]['sig'] == 'neu' and '14,00 €' in pg.inner_text('#sbody'), l[0]))
    # löschen mit Rückfrage
    swipe('#sbody .glsw[data-id="2026-39"] .glrow', -150)
    pg.locator('#sbody .glsw[data-id="2026-39"] [data-act=gdel]').tap(); pg.wait_for_timeout(100)
    res.append(('rückfrage', 'Wirklich?' in pg.inner_text('#sbody .glsw[data-id="2026-39"]') and calls[-1]['a'] == 'edit'))
    pg.locator('#sbody .glsw[data-id="2026-39"] [data-act=gdel]').tap(); pg.wait_for_timeout(400)
    res.append(('gelöscht', calls[-1] == {'key': 'pw', 'a': 'delete', 'jahr': 2026, 'row': 39, 'sig': 's39'} and pg.locator('#sbody .glsw[data-id="2026-39"]').count() == 0 and 'Gelöscht' in pg.inner_text('#toast')))
    # alter Eintrag ohne sig
    swipe('#sbody .glsw[data-id="2026-38"] .glrow', -150)
    pg.locator('#sbody .glsw[data-id="2026-38"] [data-act=gedit]').tap(); pg.wait_for_timeout(200)
    res.append(('alt nicht bearbeitbar', 'Älterer Eintrag' in pg.inner_text('#toast')))
    pg.locator('#sbody .glsw[data-id="2026-38"] [data-act=gdel]').tap(); pg.locator('#sbody .glsw[data-id="2026-38"] [data-act=gdel]').tap(); pg.wait_for_timeout(300)
    res.append(('alt nur aus liste', pg.locator('#sbody .glsw[data-id="2026-38"]').count() == 0 and calls[-1]['a'] == 'delete' and calls[-1]['row'] == 39))
    # Fehler beim Löschen
    mode['delfail'] = True
    swipe('#sbody .glsw[data-id="2026-40"] .glrow', -150)
    pg.locator('#sbody .glsw[data-id="2026-40"] [data-act=gdel]').tap(); pg.locator('#sbody .glsw[data-id="2026-40"] [data-act=gdel]').tap(); pg.wait_for_timeout(400)
    res.append(('fehler meldung', 'verändert' in pg.inner_text('#toast') and pg.locator('#sbody .glsw[data-id="2026-40"]').count() == 1))
    pg.locator('#toast [data-act=grm]').tap(); pg.wait_for_timeout(200)
    res.append(('aus liste entfernen', pg.evaluate("geLog().length") == 0))
    res.append(('keine fehler', not errs, errs))
    b.close()
srv.terminate()
for r in res: print('OK ' if r[1] else 'FEHLER', *[x for x in r if not isinstance(x, bool)])
