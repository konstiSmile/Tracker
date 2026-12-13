# 4.31: Schlaf-Experiment – Morgen-Check-in (Warum spät, Aufgestanden, Schlafschiene), Aufstehzeit, Rhythmus, Schlafziele, Stimmungs-Blatt.
import subprocess, time, datetime, json
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3', '-m', 'http.server', '8771'], cwd='/home/claude/tracker', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
# Heute = Mo 14.12.2026, 8 Uhr. Woche davor: 7.–13.12.
days = {'2026-12-14': {'sleep': {'bed': '00:40', 'wake': '07:10'}},
        '2026-12-13': {'sleep': {'bed': '23:10', 'wake': '08:20', 'up': 'ohne'}},           # So, Ziel 8:00, +20 = innerhalb Toleranz
        '2026-12-12': {'sleep': {'bed': '01:30', 'wake': '09:00', 'up': 'spaet', 'why': ['vid', 'fr'], 'worth': 'ja'}},  # Sa, zu spät
        '2026-12-11': {'sleep': {'bed': '22:50', 'wake': '06:50', 'up': 'sofort', 'spl': 'ja'}},
        '2026-12-10': {'sleep': {'bed': '00:30', 'wake': '07:00', 'up': '15', 'why': ['vid'], 'worth': 'nein', 'spl': 'nein'}},
        '2026-12-09': {'sleep': {'bed': '23:20', 'wake': '06:40', 'up': 'sofort'}},
        '2026-12-02': {'sleep': {'bed': '00:09', 'wake': '08:00'}}, '2026-12-03': {'sleep': {'bed': '00:29', 'wake': '07:59'}}, '2026-12-04': {'sleep': {'bed': '00:50', 'wake': '07:10'}}}
res = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, service_workers='block', timezone_id='Europe/Berlin', device_scale_factor=2)
    ctx.add_init_script("if(!localStorage.getItem('x')){localStorage.setItem('x',1);localStorage.setItem('tracker-fb-off','1');localStorage.setItem('tracker-v1',JSON.stringify({v:1,days:%s,cfg:{v:10}}))}" % json.dumps(days))
    ctx.route('https://api.open-meteo.com/**', lambda r: r.fulfill(status=500, body=''))
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.clock.install(time=datetime.datetime(2026, 12, 14, 8, 0))
    pg.goto('http://localhost:8771/'); pg.wait_for_timeout(800); pg.add_style_tag(content='#fb{pointer-events:none}')
    # Automatische Gewohnheiten
    r = pg.evaluate("['a_wake','a_up'].map(id => { const a = AUTO_H.find(x => x.id === id); return ['2026-12-14','2026-12-13','2026-12-12','2026-12-11','2026-12-10','2026-12-09'].map(a.f).concat([autoStreak(a, '2026-12-11')]); })")
    res.append(('aufstehzeit', r[0] == [True, True, False, True, True, True, 3], r[0]))
    res.append(('direkt auf', r[1] == [None, None, False, True, True, True, 3], r[1]))
    pg.evaluate("day('2026-12-12').sleep.up='sofort'")
    res.append(('ohne wecker unterbricht nicht', pg.evaluate("autoStreak(AUTO_H.find(x => x.id === 'a_up'), '2026-12-13')") == 4))
    pg.evaluate("day('2026-12-12').sleep.up='spaet'")
    # Morgen-Check-in: spät (00:40) -> Warum-Frage
    pg.locator('#app .hlbig [data-act=moopen]').click(); pg.wait_for_timeout(200)
    t = pg.inner_text('#sbody')
    res.append(('fragen', 'Warum wurde es spät?' in t and 'eingeschlafen 00:40' in t and 'Schlafschiene getragen?' in t and 'Nach dem Wecker aufgestanden?' in t and 'Hat sich gelohnt' not in t, t[:400]))
    pg.click('#sbody [data-act=swhy][data-v=sm]'); pg.click('#sbody [data-act=swhy][data-v=sonst]'); pg.wait_for_timeout(100)
    pg.fill('#sbody [data-f="sleep.whyNote"]', 'Hausarbeit'); pg.locator('#sbody [data-f="sleep.whyNote"]').blur()
    pg.click('#sbody [data-act=sworth][data-v=nein]'); pg.click('#sbody [data-act=sup2][data-v="15"]'); pg.click('#sbody [data-act=sspl][data-v=ja]'); pg.wait_for_timeout(200)
    pg.screenshot(path='/tmp/t23_mo.png', full_page=False)
    pg.locator('#sheet').screenshot(path='/tmp/t23_mo_sheet.png')
    s = pg.evaluate("day('2026-12-14').sleep")
    res.append(('gespeichert', s.get('why') == ['sm', 'sonst'] and s.get('whyNote') == 'Hausarbeit' and s.get('worth') == 'nein' and s.get('up') == '15' and s.get('spl') == 'ja', s))
    pg.click('#sbody [data-act=swhy][data-v=sm]'); pg.click('#sbody [data-act=swhy][data-v=sonst]'); pg.wait_for_timeout(100)
    s = pg.evaluate("day('2026-12-14').sleep")
    res.append(('abwählen räumt auf', 'why' not in s and 'worth' not in s and 'whyNote' not in s, s))
    pg.click('#sbody [data-act=swhy][data-v=vid]'); pg.click('#sbody [data-act=modone]'); pg.wait_for_timeout(200)
    pg.evaluate("DB.cfg.fold={};render()")
    t = pg.inner_text('.card.a-sleep')
    res.append(('zusammenfassung', 'mit Schiene' in t and 'aufgestanden: bis 15 min' in t and 'Spät wegen: Serien / Videos' in t, t[-300:]))
    # Früh eingeschlafen -> keine Warum-Frage
    pg.evaluate("S.date='2026-12-11';S.mo=1;openSheet(moSheet())")
    res.append(('früh keine frage', 'Warum wurde es spät' not in pg.inner_text('#sbody')))
    pg.evaluate("closeSheet();S.date=todayStr();render()")
    # Rhythmus (Woche 7.–13.12.)
    rw = pg.evaluate("rhythmWeek(Array.from({length:7},(_, i) => addDays('2026-12-07', i)))")
    ok = all(x in rw for x in ['Aufstehzeit eingehalten', '4 von 5', 'Direkt aufgestanden', '3 von 4', 'Schlafschiene', '1 von 2', 'Vorwoche ±', 'Wochenende', 'Warum spät', 'Serien / Videos', '2×', 'gelohnt 1 von 2', 'Freunde / Partnerin'])
    res.append(('rhythmus', ok, rw))
    pg.evaluate("S.tab='verlauf';S.vtab='woche';S.week='2026-12-07';render()"); pg.wait_for_timeout(200)
    loc = pg.locator('.card', has_text='Rhythmus').last
    res.append(('verlauf woche', loc.count() == 1 and 'Ziele in Einstellungen' in loc.inner_text()))
    loc.screenshot(path='/tmp/t23_rhythmus.png')
    # Schlafziele
    pg.evaluate("S.tab='set';S.dk['g-erf']=1;S.dk['s-Schlafziele']=1;render()"); pg.wait_for_timeout(150)
    pg.click('[data-act=sltol][data-v="15"]'); pg.wait_for_timeout(100)
    res.append(('toleranz', pg.evaluate("slCfg().tol") == 15 and pg.evaluate("AUTO_H.find(x => x.id === 'a_wake').f('2026-12-13')") is False))
    pg.locator('details[data-k="s-Schlafziele"]').screenshot(path='/tmp/t23_ziele.png')
    # Stimmungs-Blatt aus der Mitteilung
    pg.evaluate("goTo('mood')"); pg.wait_for_timeout(200)
    t = pg.inner_text('#sbody')
    res.append(('stimmung blatt', "Wie geht's dir gerade?" in t and pg.evaluate("S.tab") == 'heute' and pg.locator('#sbody #mfield').count() == 1))
    f = pg.locator('#sbody #mfield').bounding_box(); pg.mouse.move(f['x'] + f['width'] * .7, f['y'] + f['height'] * .3); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(200)
    res.append(('stimmung gespeichert', len(pg.evaluate("day(todayStr()).mood.log")) == 1 and pg.evaluate("day(todayStr()).mo") == 1 and 'Wie fühlst du dich' not in pg.inner_text('#sbody') and pg.locator('#sbody [data-act=tag]').count() > 3))
    pg.locator('#sheet').screenshot(path='/tmp/t23_stimmung.png')
    pg.click('#sbody [data-act=sclose]')
    res.append(('breite', pg.evaluate('document.documentElement.scrollWidth') <= 390))
    res.append(('keine fehler', not errs, errs))
    b.close()
srv.terminate()
for r in res: print('OK ' if r[1] else 'FEHLER', *[x for x in r if not isinstance(x, bool)])
