"""The questions with their search, and the Files page with its two lists, with a pretend Firebase and pretend people. Start it like checks/site.py. ENGINE=webkit for the iPhone engine."""
import os, sys, time
sys.path.insert(0, os.environ['DUTY'] + '/checks'); os.environ['PORT'] = '5174'
from common import *
SITE = 'http://127.0.0.1:5174'; SHOT = sys.argv[1] if len(sys.argv) > 1 else '/tmp'; os.makedirs(SHOT, exist_ok=True); WK = os.environ.get('ENGINE') == 'webkit'
SEED = """async (P) => { const B = await import('/sinulog-duty/lib/bridge.js'); await B.signIn('owner'); await B.access(); await B.saveOfficers([{ email: 'tester@example.com', name: 'Pretend Officer', active: true, manage: false }, { email: 'mia@example.com', name: 'Pretend Admin', active: true, manage: true }]); await B.savePeople(P); }"""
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
    ph = lambda w=390, h=844: device(b, viewport={'width': w, 'height': h})
    # questions: open to anyone
    c, q = ph(); asked = []; c.on('request', lambda r: asked.append(r.url)); q.goto(SITE + '/guides/questions/'); n = q.locator('details.ask').count(); ok('Every question is there, with no sign-in', n > 65 and '%d questions' % n in q.inner_text('#found'), n); q.screenshot(path=SHOT + '/questions.png')
    vis = lambda: [x for x in q.evaluate("[...document.querySelectorAll('details.ask')].filter((d) => d.offsetParent).map((d) => d.querySelector('summary').textContent)")]
    for typed, want in (('late', 'Does the app judge me for being late?'), ('LOST card', 'I forgot or lost my card. Can I still go on duty?'), ('cr', 'Do I need to be excused to use the toilet or to eat?'), ('how do i time out', 'How do I time out?'), ('form a', 'What is Form A, and do I need it?'), ('waiver', 'What is Form A, and do I need it?'), ('certif', 'Will I get a certificate?'), ("doesn't scan", None), ('hurt', 'What if I get sick or hurt on duty?'), ('wifi', 'What if there is no internet?')):
        q.fill('#q', typed); v = vis()
        if want: ok('Search: ' + typed, want in v and len(v) < 30, [len(v), v[:4]])
    q.fill('#q', 'spelled'); ok('One answer opens by itself', len(vis()) == 1 and 'An Admin can correct it' in q.inner_text('main')); q.screenshot(path=SHOT + '/questions-one.png'); q.fill('#q', 'zzzz'); ok('Nothing found: it says what to do', vis() == [] and q.is_visible('#none')); q.fill('#q', ''); ok('Emptied: all are back', len(vis()) == n and q.is_hidden('#none'))
    ok('What is typed is sent nowhere', not [u for u in asked if 'late' in u or 'waiver' in u or not (u.startswith(SITE) or 'runQuery' in u)], asked[-3:])
    # files: an Admin makes the lists
    def enter(pg, who): pg.goto(SITE + '/files/?as=' + who); until(lambda: pg.is_visible('#win')); pg.click('#win'); return until(lambda: pg.is_visible('#inside'))
    mc, m = ph(1100, 900); ok('An Admin opens Files', enter(m, 'mia') and until(lambda: 'Admins only' in m.inner_text('#lists')), m.inner_text('main')[:200])
    def add(t, u, k, note=''): m.click('#add'); m.fill('#xt', t); m.fill('#xn', note); m.fill('#xu', u); m.select_option('#xk', k); m.click('#xok')
    m.click('#edit'); add('Bad', 'javascript:alert(1)', 'officers'); ok('Not a link: refused', until(lambda: 'https://' in m.inner_text('#xbad'))); m.click('#xno')
    add('Pretend tracker', 'https://example.com/tracker', 'maintainers', 'The register'); ok('Saved for Admins', until(lambda: 'Pretend tracker' in m.inner_text('#lists'))); add('<b>Schedule</b>', 'https://example.com/plan', 'officers'); ok('Saved for officers, signs stay as typed', until(lambda: '<b>Schedule</b>' in m.inner_text('#lists'))); m.screenshot(path=SHOT + '/files-edit.png', full_page=True); m.click('#edit'); ok('Open buttons lead to the links', sorted(m.evaluate("[...document.querySelectorAll('#lists a')].map((a) => a.href)")) == ['https://example.com/plan', 'https://example.com/tracker']); m.screenshot(path=SHOT + '/files.png', full_page=True)
    # an officer sees only the first list, also past the page
    c2, o = ph(); ok('An officer opens Files', enter(o, 'tester') and until(lambda: 'Schedule' in o.inner_text('#lists'))); ok('No tracker, no Change button', 'tracker' not in o.inner_text('main').split('Good to know')[0] and o.is_hidden('#tools')); o.screenshot(path=SHOT + '/files-officer.png', full_page=True)
    r = o.evaluate("async () => { const B = await import('/sinulog-duty/lib/bridge.js'), F = await import('/sinulog-duty/lib/fb/firebase-firestore.js'), o = []; for (const f of [() => F.getDocFromServer(F.doc(B.db, 'files', 'maintainers')), () => F.setDoc(F.doc(B.db, 'files', 'officers'), { list: [], by: B.me(), srv: F.serverTimestamp() })]) try { await f(); o.push('OPEN'); } catch (e) { o.push(e.code); } return o; }"); ok('Even past the page, Firebase refuses', r == ['permission-denied'] * 2, r)
    # moved to the other list, removed, no signal
    m.click('#edit'); m.click('#lists li:has-text("Pretend tracker") button >> nth=0'); m.select_option('#xk', 'officers'); m.fill('#xt', 'Pretend plan'); m.click('#xok'); ok('Moved to the officers', until(lambda: 'Nothing here yet' in m.inner_text('#lists') and 'Pretend plan' in m.inner_text('#lists'))); m.click('#lists li:has-text("Pretend plan") button >> nth=1'); ok('Remove asks first', 'Really remove?' in m.inner_text('#lists')); m.click('text=Really remove?'); ok('Removed', until(lambda: 'Pretend plan' not in m.inner_text('#lists')))
    o.click('#fagain'); ok('The officer sees the newest', until(lambda: o.locator('#lists li').count() == 1)); mc.set_offline(True); m.click('#add'); m.fill('#xt', 'X'); m.fill('#xu', 'https://example.com/x'); m.click('#xok'); ok('No signal: not saved, and it says so', until(lambda: 'internet' in m.inner_text('#xbad'), 25000), m.inner_text('#xbad')); mc.set_offline(False); m.click('#xno')
    o2 = c2.new_page(); o2.goto(SITE + '/account/'); until(lambda: o2.is_visible('#out')); o2.click('#out'); ok('Signed out in another window: the links go', until(lambda: 'Schedule' not in o.content())); ok('No link is kept on the device', 'example.com/plan' not in o.evaluate('JSON.stringify(localStorage)'))
    er = [x for x in q.errs + m.errs + o.errs if 'access control checks' not in x]; ok('No page errors', not er, er); b.close(); print('BAD', getattr(ok, 'bad', 0)); sys.exit(1 if getattr(ok, 'bad', 0) else 0)
