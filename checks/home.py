"""One sign-in, Home buttons and the team page, with a pretend Firebase and pretend people. Start it like checks/site.py. ENGINE=webkit for the iPhone engine."""
import os, sys, time
sys.path.insert(0, os.environ['DUTY'] + '/checks'); os.environ['PORT'] = '5174'
from common import *
SITE = 'http://127.0.0.1:5174'; SHOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'; os.makedirs(SHOT, exist_ok=True); WK = os.environ.get('ENGINE') == 'webkit'
SEED = """async (P) => { const B = await import('/sinulog-duty/lib/bridge.js'); await B.signIn('owner'); await B.access(); await B.saveOfficers([{ email: 'tester@example.com', name: 'Pretend Officer', active: true, manage: false }]); await B.savePeople(P); }"""
def until(f, ms=20000):
    t = time.time()
    while time.time() - t < ms / 1000:
        try:
            if f(): return True
        except Exception: pass
        time.sleep(.1)
    return False
with sync_playwright() as p:
    b = (p.webkit if WK else p.chromium).launch(); wipe(); hc, hub = device(b); hub.goto(SITE + '/sinulog-duty/privacy.html'); hub.evaluate(SEED, PEOPLE)
    officers = lambda l: hub.evaluate("async (l) => { const B = await import('/sinulog-duty/lib/bridge.js'); await B.saveOfficers(l); }", l)
    ph = lambda w=390, h=844: device(b, viewport={'width': w, 'height': h}); tx = lambda pg, q='body': pg.inner_text(q); ready = lambda pg: until(lambda: pg.evaluate('!!(data && data.roster) && !session === false'), 30000)
    # one sign-in, on the team page
    c, a = ph(); a.goto(SITE + '/team/?as=tester'); ok('Team page: one sign-in button', until(lambda: a.is_visible('#win')) and a.is_hidden('#inside') and not a.is_visible('.dock')); a.screenshot(path=SHOT + '/team-out.png', full_page=True); a.click('#win'); ok('Signed in, with the name', until(lambda: 'Pretend Officer' in tx(a, '#say')) and a.is_hidden('#wall') and a.is_hidden('#boss') and a.is_hidden('#asked')); a.screenshot(path=SHOT + '/team-in.png', full_page=True)
    seen = []; a.click('text=Scanner'); t = time.time()
    until(lambda: a.evaluate('location.pathname').endswith('/scanner/'))
    while time.time() - t < 25:
        try:
            if a.evaluate("!!document.querySelector('#gbtn button')"): seen.append(1)
            if a.evaluate("!!(data && data.roster)"): break
        except Exception: pass
        time.sleep(.05)
    a.wait_for_timeout(300); ok('Scanner: opens signed in, no button on the way', ready(a) and not seen, seen); a.wait_for_timeout(3200); a.evaluate('closeSheet()'); a.screenshot(path=SHOT + '/scanner.png'); r = a.evaluate("(() => { const r = document.getElementById('btn-home').getBoundingClientRect(); return [r.width >= 40 && r.height >= 40, r.right <= innerWidth, document.documentElement.scrollWidth <= innerWidth]; })()"); ok('Home button: big enough, fits', all(r), r)
    # scans that wait are safe when Home is pressed
    a.wait_for_timeout(1500); c.set_offline(True); a.evaluate("record('@2027-SLV101', '@2027-SLV101', Date.now(), 'In', '')"); n = a.evaluate('pending()')
    WK and c.set_offline(False); a.click('#btn-home'); a.wait_for_timeout(1500)
    if WK: pass          # its offline files can't be tried here
    elif '/team/' not in a.url: ok('No internet and nothing kept: it stays and says so', 'No internet' in tx(a)); 
    else: ok('No internet: the kept team page opens', 'Tour of Duty' in tx(a) and a.is_visible('.tiles'))
    c.set_offline(False); a.goto(SITE + '/team/'); ok('Back on the team page, the scan still waits or was sent', n == 1); a.click('text=Scanner'); ok('It is sent once there is internet', until(lambda: a.evaluate("pending() === 0 && data.people.some((x) => x.id === '@2027-SLV101')"), 40000))
    if not WK:
        until(lambda: a.evaluate("caches.match('/team/').then((x) => !!x)")); a.reload(); ready(a); a.wait_for_timeout(3500); a.evaluate('closeSheet()'); a.wait_for_timeout(500); c.set_offline(True); a.wait_for_timeout(500); a.click('#btn-home'); ok('No internet: Home opens the kept team page', until(lambda: a.is_visible('.tiles')), a.url); a.click('text=Scanner'); ok('And back to the scanner, still signed in', until(lambda: a.is_visible('#btn-cam'))); c.set_offline(False)
    # the same sign-in on the other pages
    c.close(); c, a = ph(1366, 768); a.goto(SITE + '/account/?as=tester'); until(lambda: a.is_visible('#in')); a.click('#in'); until(lambda: a.is_visible('#may')); a.goto(SITE + '/sinulog-duty/dashboard/'); ok('Duty map: opens signed in', ready(a)); a.wait_for_timeout(3500); a.evaluate("closeSheet()"); a.screenshot(path=SHOT + '/dash.png'); r = a.evaluate("(() => { const r = document.getElementById('btn-home').getBoundingClientRect(), h = document.querySelector('header').getBoundingClientRect(); return [r.top >= 0 && r.right < 300, h.height, h.right <= innerWidth]; })()"); ok('Home on the duty map', r[0] and r[2], r); a.click('#btn-home'); ok('It opens the team page', until(lambda: a.is_visible('.tiles')))
    a.goto(SITE + '/logistics/'); ok('Logistics: no second sign-in', until(lambda: 'Pretend Officer' in tx(a, '#say')) and a.is_hidden('#in')); a.goto(SITE + '/sinulog-duty/'); ok('Admin page: signed in, no sign-in button', until(lambda: a.is_visible('#apps')) and a.is_hidden('#in')); a.screenshot(path=SHOT + '/start.png'); a.click('a.home'); ok('Home there too', until(lambda: a.is_visible('.tiles'))); a.goto(SITE + '/sinulog-duty/guide/'); a.screenshot(path=SHOT + '/guide.png'); a.click('a.home'); ok('Home in the guide', until(lambda: a.is_visible('.tiles')))
    tv = c.new_page(); tv.goto(SITE + '/sinulog-duty/dashboard/?tv'); tv.wait_for_timeout(1500); ok('No Home button on the TV', not tv.is_visible('#btn-home')); tv.close()
    # access taken away, and strangers: a clear answer and no second sign-in
    a.goto(SITE + '/sinulog-duty/scanner/'); ready(a); officers([{'email': 'tester@example.com', 'name': 'Pretend Officer', 'active': False, 'manage': False}]); a.evaluate('syncNow(true)'); ok('Access taken away: told so, list erased, no sign-in button', until(lambda: "don't have access" in tx(a)) and not a.query_selector('text=Sign in with Google') and a.evaluate('data === null') and 'tester@example.com' in tx(a, '#gate-text'), tx(a, '#screen-gate')); a.screenshot(path=SHOT + '/noaccess.png')
    a.click('#na-again'); a.wait_for_timeout(3000); ok('Check again: still no', "don't have access" in tx(a)); a.reload(); ok('Also after opening it again', until(lambda: "don't have access" in tx(a), 25000) and not a.query_selector('text=Sign in with Google')); officers([{'email': 'tester@example.com', 'name': 'Pretend Officer', 'active': True, 'manage': False}]); until(lambda: a.query_selector('#na-again')); a.click('#na-again'); ok('Approved again: Check again opens it', ready(a))
    c2, s = ph(); s.goto(SITE + '/team/?as=stranger'); until(lambda: s.is_visible('#win')); s.click('#win'); ok('A stranger: the wall stays, told so', until(lambda: 'have access' in tx(s, '#wbad')) and s.is_hidden('#win') and s.is_hidden('#inside')); s.screenshot(path=SHOT + '/team-stranger.png', full_page=True)
    for u in ('scanner', 'dashboard'): s.goto(SITE + '/sinulog-duty/' + u + '/'); ok('A stranger in the ' + u + ': told so, no sign-in button', until(lambda: "don't have access" in tx(s), 25000) and not s.query_selector('text=Sign in with Google'), tx(s, '#gbtn'))
    s.click('text=Open your account'); ok('Wrong account: the Account page can change it', until(lambda: s.is_visible('#other'))); s.goto(SITE + '/account/?as=tester'); until(lambda: s.is_visible('#other')); s.click('#other'); ok('Changed', until(lambda: s.is_visible('#may'))); s.goto(SITE + '/sinulog-duty/scanner/'); ok('And the scanner opens', ready(s))
    s.goto(SITE + '/'); ok('Wall: open for an officer', until(lambda: s.is_hidden('#wall') and s.is_visible('#inside'))); s.goto(SITE + '/account/'); until(lambda: s.is_visible('#out')); s.click('#out'); until(lambda: 'Nobody' in tx(s, '#say'))
    for u in ('/', '/team/', '/sinulog/'): s.goto(SITE + u); ok('Wall: ' + u + ' closed after sign out', until(lambda: s.is_visible('#win')) and s.is_hidden('#inside'))
    for u in ('/guides/', '/sinulog-duty/guide/', '/sinulog-duty/privacy.html'): s.goto(SITE + u); s.wait_for_timeout(400); ok('Open without sign-in: ' + u, 'Sign in with Google' not in s.inner_text('main').split('Install')[0][:60] and len(s.inner_text('main')) > 300)
    s.goto(SITE + '/account/?as=tester'); until(lambda: s.is_visible('#in')); s.click('#in'); until(lambda: s.is_visible('#may')); s.goto(SITE + '/sinulog-duty/scanner/'); ready(s)
    # sign out and erase: signed out everywhere, and not signed in again by itself
    s.wait_for_timeout(3200); s.evaluate("wipe('manual')"); s.wait_for_timeout(2500); s.reload(); ok('Erase: signed out, the sign-in button is back', until(lambda: s.query_selector('#gbtn button'), 15000)); s.goto(SITE + '/account/'); ok('Signed out on the whole site', until(lambda: 'Nobody' in tx(s, '#say')))
    # nobody signed in: the app's own button still works (the first sign-in may be there)
    s.goto(SITE + '/sinulog-duty/scanner/'); s.wait_for_selector('#gbtn button'); s.click('#gbtn button'); ok('First sign-in from the scanner itself', ready(s)); s.goto(SITE + '/team/'); ok('Known on the team page too', until(lambda: 'Pretend Officer' in tx(s, '#say')))
    ok('No page errors', not [x for x in a.errs + s.errs if 'access control checks' not in x], a.errs + s.errs); b.close(); print('BAD', getattr(ok, 'bad', 0)); sys.exit(1 if getattr(ok, 'bad', 0) else 0)
