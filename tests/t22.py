# 4.21: Bildschirmzeit (screen_y, Minuten) aus dem Health-Lauf landet beim Vortag und steht in der Zeile unter dem Schlaf.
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
    res.append(('Anzeige', 'Bildschirm 7:02 h' in pg.inner_text('#app').replace(' ', ' ')))
    res.append(('Apps', pg.evaluate("JSON.stringify(day('2026-11-28').apps)") == '[["Claude",65],["Web",55],["Clash Royale",49],["konstismile.github.io",43],["Chrome",21],["Karten",3]]', pg.evaluate("JSON.stringify(day('2026-11-28').apps)")))
    pg.click('[data-k=bzapps]')
    t = pg.inner_text('.bzl')
    res.append(('Top 5', 'Claude' in t and '1:05 h' in t and 'Chrome' in t and 'Karten' not in t, t))
    pg.locator('.card.a-sleep').screenshot(path='/tmp/bz.png')
    pg.evaluate("delete day('2026-11-28').screen; hlFill(); render()")
    res.append(('nach Löschen nicht wieder', not pg.evaluate("day('2026-11-28').screen")))
    res.append(('fehler', not errs, errs))
    b.close()
srv.kill()
for r in res: print('OK ' if r[1] else 'FEHLER', r[0], '' if r[1] else r[2:])
