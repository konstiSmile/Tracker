# 4.21/4.24: Bildschirmzeit landet beim Vortag; eigene Karte mit Kategorien, Zuordnung per Antippen.
import subprocess, time, datetime, json
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3', '-m', 'http.server', '8771'], cwd='/home/claude/tracker', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
res = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 780}, service_workers='block', timezone_id='Europe/Berlin')
    ctx.add_init_script("if(!localStorage.getItem('x')){localStorage.setItem('x',1);localStorage.setItem('tracker-fb-off','1');localStorage.setItem('tracker-v1',JSON.stringify({v:1,days:{},cfg:{v:10}}));localStorage.setItem('tracker-health',JSON.stringify({'2026-11-29':{rhr:'55',screen_y:422,apps_y:'Claude (1h 5min);65,199 Min.\\nWeb (54min);54,542 Min.\\nClash Royale (48min);48,64 Min.\\nkonstismile.github.io (42min);42,858 Min.\\nChrome (21min);21,3 Min.\\nUhr (0min);0,4 Min.\\nKarten (2h);3 Min.'}}))}")
    ctx.route('https://api.open-meteo.com/**', lambda r: r.fulfill(status=500, body=''))
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 11, 29, 16, 0))
    pg.goto('http://localhost:8771/'); pg.wait_for_timeout(600)
    pg.evaluate("hlFill(); save(); render()")
    res.append(('Vortag', pg.evaluate("day('2026-11-28').screen") == 422 and not pg.evaluate("day('2026-11-29').screen")))
    pg.evaluate("S.date='2026-11-28'; render()")
    res.append(('Karte', pg.locator('.card.a-screen').count() == 1 and '7:02' in pg.inner_text('.card.a-screen')))
    res.append(('nicht mehr im Schlaf', 'Bildschirm' not in pg.inner_text('.card.a-sleep')))
    res.append(('Apps', pg.evaluate("JSON.stringify(day('2026-11-28').apps)") == '[["Claude",65],["Web",55],["Clash Royale",49],["konstismile.github.io",43],["Chrome",21],["Karten",3]]', pg.evaluate("JSON.stringify(day('2026-11-28').apps)")))
    t = pg.inner_text('.bzcats')
    res.append(('Kategorien', all(x in t for x in ['KI', 'Unterhaltung', 'Mobilität', 'Werkzeuge', 'Lernen/Uni']), t))
    t = pg.inner_text('.bzcats')
    res.append(('Zuordnung 4.27', pg.evaluate("[bzCat('claude.ai'), bzCat('konstismile.github.io'), bzCat('Web'), bzCat('Chrome'), bzCat('Colonist'), bzCat('Signal'), bzCat('WhatsApp'), bzCat('Claude'), bzCat('script.google.com')].join()") == 'uni,uni,wz,wz,unt,kom,kom,ki,wz'))
    res.append(('Andere', 'Karten' not in t and 'Web' not in t, t))
    pg.click('[data-k=bz_wz]'); res.append(('Web ausgeblendet', 'Chrome' in pg.inner_text('.bzapps') and 'Web' not in pg.inner_text('.bzapps') and '21 min' in pg.inner_text('.bzcats'))); pg.click('[data-k=bz_wz]')
    pg.click('[data-k=bz_unt]'); pg.click('.bzapp[data-n="Clash Royale"]'); pg.click('.bzpick [data-c=and]')
    res.append(('zuordnen', pg.evaluate("DB.cfg.appcat['Clash Royale']") == 'and' and 'Andere' in pg.inner_text('.bzcats')))
    pg.click('[data-k=bz_ki]')
    pg.locator('.card.a-screen').screenshot(path='/tmp/bz.png')
    pg.evaluate("S.open.bz_and=0; S.open.bz_ki=0; S.open.bz_unt=0; render()")
    pg.click('[data-k=bz_and]'); pg.click('.bzapp[data-n="Clash Royale"]'); pg.click('.bzpick [data-c=unt]')
    res.append(('zurück auf Standard', not ('Clash Royale' in (pg.evaluate("DB.cfg.appcat") or {}))))
    pg.evaluate("delete day('2026-11-28').screen; hlFill(); render()")
    res.append(('nach Löschen nicht wieder', not pg.evaluate("day('2026-11-28').screen")))
    A = pg.evaluate("""(() => { const r = []; const set = L => { DB.days['2026-11-20'] = {apps: L}; return ['a_soz','a_unt','a_uni'].map(id => { const a = AUTO_H.find(x => x.id === id); return [a.f('2026-11-20'), a.sub('2026-11-20'), a.mid('2026-11-20')]; }); };
      r.push(set([['Instagram', 20], ['YouTube', 50], ['Moodle', 130]]));
      r.push(set([['Instagram', 45], ['YouTube', 150], ['claude.ai', 40]]));
      r.push(set([['Instagram', 70], ['YouTube', 200], ['Moodle', 10]]));
      r.push(AUTO_H.find(x => x.id === 'a_soz').f('2026-11-30')); delete DB.days['2026-11-20']; return r; })()""")
    res.append(('Kategorie-Stufen', A == [[[True, 'unter 30 min', False], [True, 'unter 1 h', False], [True, 'ab 2 h', False]], [[True, 'unter 1 h', True], [True, 'unter 3 h', True], [True, 'ab 30 min', True]], [[False, 'über 1 h', False], [False, 'über 3 h', False], [False, 'unter 30 min', False]], None], A))
    res.append(('fehler', not errs, errs))
    b.close()
srv.kill()
for r in res: print('OK ' if r[1] else 'FEHLER', r[0], '' if r[1] else r[2:])
