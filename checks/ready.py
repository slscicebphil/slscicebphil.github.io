"""The officers' home page makes a new phone ready for no signal by itself (js/ready.js), and everything that should open offline does. Start it like checks/site.py."""
import os, sys, time
sys.path.insert(0, os.environ['DUTY'] + '/checks'); os.environ['PORT'] = '5174'
from common import *
SITE = 'http://127.0.0.1:5174'; SHOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'; os.makedirs(SHOT, exist_ok=True); WK = os.environ.get('ENGINE') == 'webkit'
SEED = """async (P) => { const B = await import('/sinulog-duty/lib/bridge.js'); await B.signIn('owner'); await B.access(); await B.saveOfficers([{ email: 'tester@example.com', name: 'Pretend Officer', active: true, manage: false }, { email: 'mapper@example.com', name: 'Pretend Mapper', active: true, map: true }]); await B.savePeople(P); }"""
def until(f, ms=20000):
    t = time.time()
    while time.time() - t < ms / 1000:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.15)
    return False
with sync_playwright() as p:
    b = (p.webkit if WK else p.chromium).launch(); wipe(); hc, hub = device(b); hub.goto(SITE + '/sinulog-duty/privacy.html'); hub.evaluate(SEED, PEOPLE)
    tx = lambda pg, q='body': pg.inner_text(q)
    def phone(who): c, a = device(b, viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); a.goto(SITE + '/?as=' + who); until(lambda: a.is_visible('#win')); a.click('#win'); until(lambda: a.is_visible('.hero')); return c, a
    import json
    m = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'manifest.webmanifest'))); ok('The icon opens the home page', m['start_url'] == '/' and m['scope'] == '/')
    c, a = phone('tester'); ok('It says that it is getting ready', until(lambda: 'Getting this device ready' in tx(a, '#ready'), 8000)); a.screenshot(path=SHOT + '/1-getting.png')
    if WK:
        ok('iPhone engine: both lists were fetched unseen', until(lambda: a.evaluate("['scan','dash'].every((k) => (JSON.parse(localStorage.getItem('duty.' + k + '.data') || '{}').roster || []).length > 0)"), 200000)); e = [x for x in a.errs if 'access control checks' not in x]; ok('No page errors', not e, e); b.close(); print('BAD', getattr(ok, 'bad', 0)); sys.exit(1 if getattr(ok, 'bad', 0) else 0)
    t = time.time(); ok('Ready for no signal, by itself', until(lambda: a.inner_text('#ready b') == 'Ready for no signal', 200000), '%d s' % (time.time() - t)); a.screenshot(path=SHOT + '/2-ready.png', full_page=True)
    ok('The unseen pages are gone', a.evaluate("document.querySelectorAll('iframe.unseen').length") == 0); ok('Today’s guides were not used up', a.evaluate("!localStorage.getItem('duty.scan.guideDay') && !localStorage.getItem('duty.dash.guideDay')")); ok('Nothing was recorded', a.evaluate("!(JSON.parse(localStorage.getItem('duty.scan.queue') || '{}').scans || []).length"))
    a.reload(); ok('The next time it is ready at once, nothing is opened again', until(lambda: a.inner_text('#ready b') == 'Ready for no signal', 5000)); ok('Fits the phone', a.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    # no signal, and the app closed and opened again from its icon: every door
    a.goto(SITE + '/sinulog-duty/my-qr/'); a.evaluate("localStorage.setItem('duty.myqr', JSON.stringify({ id: '@2027-SLV101', name: 'Pretend000, Ana' }))"); a.goto('about:blank'); c.set_offline(True); a.close(); a = c.new_page(); a.errs = []; a.on('pageerror', lambda e: a.errs.append(str(e)))
    a.goto(SITE + '/'); ok('No signal: the home page opens', until(lambda: a.is_visible('.hero')) and until(lambda: 'Ready for no signal' in tx(a, '#ready'))); a.screenshot(path=SHOT + '/3-offline.png'); a.click('article.big.s a'); ok('And from it the Sinulog page', until(lambda: a.is_visible('.tiles')) and until(lambda: 'Ready for no signal' in tx(a, '#ready')))
    a.click('.tiles >> text=Scanner'); ok('No signal: the scanner opens with the people, never opened before', until(lambda: a.evaluate("data.roster.length") > 50, 30000) and until(lambda: a.is_visible('#app'))); a.screenshot(path=SHOT + "/4-scanner.png")
    ok('The guide of the day shows', 'How the scanner works' in tx(a) or until(lambda: 'How the scanner works' in tx(a), 6000)); a.evaluate("closeSheet(); record('@2027-SLV101', '@2027-SLV101', Date.now(), 'In', '')"); ok('A scan is kept', a.evaluate('pending()') == 1)
    a.goto(SITE + '/team/'); a.click('.tiles >> text=Duty map'); ok('No signal: the duty map opens with the people', until(lambda: a.evaluate("data.roster.length") > 50, 30000)); a.wait_for_timeout(3500); a.screenshot(path=SHOT + '/5-map.png')
    for u, w in (('/guides/', 'Guides and help'), ('/guides/questions/', 'Questions'), ('/', 'Every operation'), ('/sinulog-duty/my-qr/', 'On duty'), ('/logistics/', 'Logistics'), ('/files/', 'Files')): a.goto(SITE + u); a.wait_for_timeout(700); ok('No signal: ' + u, w in tx(a), tx(a)[:90].replace('\n', ' ') if w not in tx(a) else '')
    a.goto(SITE + '/sinulog-duty/my-qr/'); ok('No signal: my own QR code shows', until(lambda: a.is_visible('#pic')))
    c.set_offline(False); a.goto(SITE + '/sinulog-duty/scanner/'); ok('Signal back: the scan is sent', until(lambda: a.evaluate("data && pending() === 0"), 60000)); ok('No page errors', not a.errs, a.errs)
    # losing the signal in the middle, then Try again
    c2, s = phone('mapper'); until(lambda: 'Getting' in tx(s, '#ready')); c2.set_offline(True); ok('Lost in the middle: it says Not ready, never Ready', until(lambda: 'Not ready' in tx(s, '#ready'), 110000), tx(s, '#ready')); s.screenshot(path=SHOT + '/6-not.png'); c2.set_offline(False); ok('When it is back: ready by itself', until(lambda: s.inner_text('#ready b') == 'Ready for no signal', 200000))
    b.close(); print('BAD', getattr(ok, 'bad', 0)); sys.exit(1 if getattr(ok, 'bad', 0) else 0)
