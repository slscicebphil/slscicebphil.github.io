"""The whole site with a pretend Firebase and pretend people: doors, locks, Logistics, no signal, phone and laptop. Nothing real is touched.
Start: the pretend Firebase (see checks/README.md of Sinulog Duty), python3 checks/serve.py <sinulog-duty>, then FB=<work folder> DUTY=<sinulog-duty> python3 checks/site.py [folder for pictures]. ENGINE=webkit for the iPhone engine."""
import os, sys, time
sys.path.insert(0, os.environ['DUTY'] + '/checks'); os.environ['PORT'] = '5174'
from common import *
SITE = 'http://127.0.0.1:5174'; SHOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'; os.makedirs(SHOT, exist_ok=True); WK = os.environ.get('ENGINE') == 'webkit'
SEED = """async (P) => { const B = await import('/sinulog-duty/lib/bridge.js'); await B.signIn('owner'); await B.access(); await B.saveOfficers([{ email: 'tester@example.com', name: 'Pretend Officer', active: true, manage: false }]); await B.savePeople(P); }"""
def until(f, ms=15000):
    t = time.time()
    while time.time() - t < ms / 1000:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.1)
    return False
with sync_playwright() as p:
    b = (p.webkit if WK else p.chromium).launch(); wipe(); hc, hub = device(b); hub.goto(SITE + '/sinulog-duty/privacy.html'); hub.evaluate(SEED, PEOPLE)
    H = lambda f, *a: hub.evaluate("async (a) => { const B = await import('/sinulog-duty/lib/bridge.js'); const F = await import('/sinulog-duty/lib/fb/firebase-firestore.js'); return (" + f + ")(B, F, ...a); }", list(a))
    logi = lambda on: H("(B, F, on) => B.saveSettings({ logistics: { on } })", on)
    # every page, both sizes: opens, no error, nothing wider than the screen, every link leads somewhere
    seen = set()
    for size, w, h in (('phone', 390, 844), ('small', 320, 600), ('tablet', 820, 1100), ('laptop', 1440, 900)):
        c, pg = device(b, viewport={'width': w, 'height': h}); pg.goto(SITE + '/account/?as=tester'); until(lambda: pg.is_visible('#in')); pg.click('#in'); until(lambda: pg.is_visible('#may')); bad = []; pg.on('console', lambda m: bad.append(m.text) if m.type == 'error' and 'access control checks' not in m.text else None)
        for u in ('/', '/team/', '/sinulog/', '/logistics/', '/guides/', '/account/'):
            pg.goto(SITE + u); pg.wait_for_timeout(700); wide = pg.evaluate('document.documentElement.scrollWidth - innerWidth'); ok(size + ' ' + u, wide <= 0 and not [x for x in pg.errs if 'access control checks' not in x] and not bad, [wide, pg.errs, bad][: 3] if wide > 0 or pg.errs or bad else '')
            seen |= set(pg.evaluate("[...document.links].map((a) => a.href)")); pg.screenshot(path=f"{SHOT}/{size}{u.replace('/', '-')}.png", full_page=True); bad.clear()
        c.close()
    r = [u for u in sorted(seen) if hub.request.get(u).status != 200]; ok('Every link opens', not r and len(seen) > 10, r or len(seen))
    own = [f for d, _, l in os.walk(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if '.git' not in d and 'checks' not in d for f in [os.path.join(d, x) for x in l] if f.endswith(('.html', '.js', '.css', '.py'))]; t = ''.join(open(f).read() for f in own); ok('No email, ID or key in the files', not re.search(r'[\w.]+@[\w]+\.\w|@\d{4}-SLV|AIza', t), re.findall(r'[\w.]+@[\w]+\.\w+|@\d{4}-SLV\w*|AIza', t))
    ph = lambda: device(b, viewport={'width': 390, 'height': 844}, has_touch=True)
    go = lambda pg, a='tester': (pg.goto(SITE + '/logistics/?as=' + a), pg.wait_for_selector('#in:visible'))
    # the lock
    logi(True); c1, a = ph(); asked = []; c1.on('request', lambda q: asked.append(q.url)); go(a); ok('Signed out: only the sign-in, and the Logistics screens are not loaded', a.is_hidden('#open') and not a.query_selector('#lg') and not [u for u in asked if '/sinulog-duty/logistics/' in u or 'documents' in u])
    c2, s = ph(); go(s, 'stranger'); s.click('#in'); ok('A stranger: refused, nothing opens', until(lambda: 'have access' in s.inner_text('#bad')) and s.is_hidden('#open') and not s.query_selector('#lg'), s.inner_text('#bad'))
    r = s.evaluate("""async () => { const B = await import('/sinulog-duty/lib/bridge.js'), F = await import('/sinulog-duty/lib/fb/firebase-firestore.js'), o = {}; for (const n of ['logi', 'logipics', 'roster', 'officers', 'health', 'events']) { try { await F.getDocs(F.collection(B.db, n)); o[n] = 'OPEN'; } catch (e) { o[n] = 'shut'; } } try { await F.setDoc(F.doc(B.db, 'logi', 'abcdef1'), { kind: 'set', d: '{}', by: B.me(), srv: F.serverTimestamp() }); o.write = 'OPEN'; } catch (e) { o.write = 'shut'; } return o; }"""); ok('Even past the page, Firebase refuses the stranger', set(r.values()) == {'shut'}, r)
    s.goto(SITE + '/account/'); ok('Your account: says not approved, offers no door', until(lambda: 'have access' in s.inner_text('#bad')) and s.is_hidden('#may') and s.is_hidden('#in')); s.click('#out'); ok('Sign out works', until(lambda: 'Nobody' in s.inner_text('#say')))
    logi(False); a.click('#in'); ok('Logistics OFF: an officer is told so', until(lambda: 'turned off' in a.inner_text('#bad')) and a.is_hidden('#open'), a.inner_text('#bad')); logi(True); a.click('#again'); ok('Turned ON: Try again opens it', until(lambda: a.is_visible('#open'))); a.click('#open'); a.wait_for_selector('#lg'); ok('Blank at first', until(lambda: 'In this order' in a.inner_text('#lg')))
    ok('Health details were never asked for', not [u for u in asked if 'health' in u])
    tx = lambda q='#lg', pg=None: (pg or a).inner_text(q); shut = lambda: until(lambda: not a.query_selector('#lg-f')); ok('It fits the phone', a.evaluate('document.documentElement.scrollWidth <= innerWidth')); a.screenshot(path=SHOT + '/lg-setup.png'); r = a.evaluate("[...document.querySelectorAll('#lg .tabs button')].map((b) => { const r = b.getBoundingClientRect(); return [r.top < 190 && r.right <= innerWidth && r.left >= 0, document.elementFromPoint(r.left + 9, r.top + 9) === b]; })"); ok('All six tabs are at the top and can be pressed', len(r) == 6 and all(x and y for x, y in r), r)
    # a normal use on a phone
    a.click('#lg .say [data-a=usual]'); ok('The four usual ways', until(lambda: 'Consumable' in tx() and 'Rotable' in tx()))
    for n, w in (('Gauze', 'Expendable'), ('Alcohol', 'Consumable')): a.click('#lg [data-a=item] >> nth=0'); a.fill('#f-n', n); a.select_option('#f-w', label=w); a.screenshot(path=SHOT + '/lg-form.png'); a.click('#lg-save'); ok('Item ' + n, shut())
    a.click('#lg .tabs [data-t=stock]'); a.click('#lg [data-a=receive]'); a.fill('#lg-f [data-n] >> nth=0', '12'); a.fill('#lg-f [data-n] >> nth=1', '30'); a.click('#lg-save'); ok('30 came in', shut() and until(lambda: '30' in tx() and '12' in tx())); a.screenshot(path=SHOT + '/lg-stock.png')
    a.click('#lg .tabs [data-t=setup]'); a.click('#lg [data-a=kitnew] >> nth=0'); a.fill('#f-n', 'Red bag'); a.fill('#lg-f [data-n] >> nth=0', '2'); a.click('#lg-save'); ok('A kit', shut()); a.click('#lg .tabs [data-t=kits]'); ok('Sending to a station is not offered here', until(lambda: 'Red bag' in tx()) and not [x for x in a.query_selector_all('[data-a=send]') if x.is_visible()]); a.screenshot(path=SHOT + '/lg-kits.png'); a.click('#lg [data-a=topup]'); a.click('#lg-save'); ok('Topped up from the stockpile', shut())
    a.click('#lg .tabs [data-t=stock]'); a.click('#lg [data-a=move]'); l = a.evaluate("[...document.querySelectorAll('#lg-to option')].map((o) => o.textContent)"); ok('Move: no station in the list', not [x for x in l if 'Station' in x], l); a.click('#lg-f [data-a=shut]')
    # the Base laptop sees the same
    c3, d = device(b, viewport={'width': 1366, 'height': 768}); d.goto(SITE + '/sinulog-duty/dashboard/'); d.wait_for_selector('#gbtn button'); d.wait_for_timeout(2500); d.click('#gbtn button'); d.wait_for_function('data && data.board && data.roster', timeout=30000); ok('The duty map still works, with its own sign-in', until(lambda: d.query_selector('#m-logi'), 25000)); d.evaluate("document.getElementById('m-logi').click()"); ok('One stockpile: the Base laptop shows the same', until(lambda: 'Red bag' in tx('#lg', d)))
    # no signal
    if a.is_visible('#lg [data-a=receive]'): a.click('#lg [data-a=receive]')
    a.fill('#lg-f [data-n] >> nth=0', '5'); c1.set_offline(True); a.click('#lg-save'); ok('No signal: NOT saved, and it says so', until(lambda: 'NOT saved' in tx('#lg-e')), tx('#lg-e')); c1.set_offline(False); a.click('#lg-save'); ok('Pressed again with signal: saved once', until(lambda: not a.query_selector('#lg-f'), 40000) and H("async (B, F) => (await F.getDocs(F.collection(B.db, 'logi'))).docs.filter((x) => /\\\"n\\\":5/.test(x.data().d)).length") == 1)
    # the lock closes while it is open
    a.click('#lg [data-a=close]'); ok('Close: back on the page', not a.query_selector('#lg') and a.is_visible('#open')); a.click('#open'); a.wait_for_selector('#lg'); logi(False); ok('Turned OFF by a maintainer: the screen closes by itself', until(lambda: not a.query_selector('#lg') and 'turned off' in a.inner_text('#bad'))); logi(True)
    a.reload(); ok('After a reload still signed in', until(lambda: a.is_visible('#open'))); a.click('#open'); a.wait_for_selector('#lg'); H("(B) => B.saveOfficers([{ email: 'tester@example.com', name: 'Pretend Officer', active: false, manage: false }])"); ok('Access taken away: the screen closes by itself', until(lambda: not a.query_selector('#lg') and 'no longer has access' in a.inner_text('#bad')), a.inner_text('#bad')); a.click('#in') if a.is_visible('#in') else None
    H("(B) => B.saveOfficers([{ email: 'tester@example.com', name: 'Pretend Officer', active: true, manage: false }])"); a.goto(SITE + '/logistics/?as=tester'); until(lambda: a.is_visible('#open') or a.is_visible('#in')); a.is_visible('#in') and a.click('#in'); until(lambda: a.query_selector('#lg') or a.is_visible('#open')); a.query_selector('#lg') or a.click('#open'); a.wait_for_selector('#lg')
    o = c1.new_page(); o.goto(SITE + '/account/'); ok('Your account: approved', until(lambda: o.is_visible('#may')) and 'Pretend Officer' in o.inner_text('#say') and o.is_hidden('#boss'), o.inner_text('#say')); o.screenshot(path=SHOT + '/account.png'); o.click('#out'); ok('Signed out in another window: Logistics closes here too', until(lambda: not a.query_selector('#lg') and a.is_visible('#in')), a.inner_text('#bad')); ok('Nothing of Logistics is kept on the phone', 'Red bag' not in a.evaluate('JSON.stringify(localStorage) + JSON.stringify(sessionStorage)'))
    # no signal at all: the site and the scanner open; other apps' offline files are left alone
    if not WK:          # the pretend iPhone engine has no offline files here
        c4, z = ph(); z.goto(SITE + '/?as=tester'); until(lambda: z.is_visible('#win')); z.click('#win'); until(lambda: z.is_visible('#inside')); until(lambda: z.evaluate('!!navigator.serviceWorker.controller'), 20000); z.goto(SITE + '/sinulog-duty/scanner/'); z.wait_for_timeout(4000); n = z.evaluate("caches.keys()"); ok('Two sets of offline files, side by side', any(x.startswith('slsci-site-') for x in n) and any(x.startswith('duty-scan-') for x in n), n)
        ok('The scanner is served by its own offline file', until(lambda: z.reload() and '/sinulog-duty/scanner/sw.js' in z.evaluate("navigator.serviceWorker.controller.scriptURL")))
        c4.set_offline(True)
        for u in ('/', '/team/', '/sinulog/', '/guides/', '/logistics/', '/account/'): z.goto(SITE + u); ok('No signal: ' + u + ' opens', until(lambda: z.is_visible('main') and (z.query_selector('#inside') is None or z.is_visible('#inside')), 6000))
        z.goto(SITE + '/logistics/'); ok('No signal: Logistics says it needs internet', until(lambda: 'needs internet' in z.inner_text('#bad')), z.inner_text('#bad')); z.goto(SITE + '/sinulog/'); z.click('text=Open the scanner'); ok('No signal: the scanner opens from the site', until(lambda: '/scanner/' in z.url and 'Start scanning' in z.content()), z.title())
        c4.set_offline(False); z.goto(SITE + '/sinulog-duty/'); z.wait_for_timeout(600); ok('The maintainer page is not kept by the site', not [u for u in z.evaluate("(async () => (await Promise.all((await caches.keys()).filter((k) => k.startsWith('slsci')).map(async (k) => (await (await caches.open(k)).keys()).map((r) => r.url)))).flat())()") if 'sinulog-duty' in u])
    er = [x for x in a.errs + s.errs + d.errs if 'access control checks' not in x]          # the iPhone engine says that when the signal is cut
    ok('No page errors', not er, er); b.close(); print('BAD', getattr(ok, 'bad', 0)); sys.exit(1 if getattr(ok, 'bad', 0) else 0)
