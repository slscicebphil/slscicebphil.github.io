#!/usr/bin/env python3
"""Makes the pages of the site: python3 tools/build.py. Change the words here, raise VERSION, run it, then upload.
The pages share one top bar and one footer, so they are written once, here. No names, emails or IDs may ever be typed in this file."""
import os, re
VERSION = '0.8.1'          # No year is typed anywhere: js/site.js works out the year and the dates
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DUTY = '/sinulog-duty/'
I = {'home':'<path d="M3 11l9-8 9 8M5 9.500V21h14V9.500M10 21v-6h4v6"/>','flag':'<path d="M5 21V4M5 4c4-2 7 2 14 0v10c-7 2-10-2-14 0M5 9c4-2 7 2 14 0"/>','box':'<path d="M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8"/>','book':'<path d="M12 6c-2-2-5-2-9-2v15c4 0 7 0 9 2 2-2 5-2 9-2V4c-4 0-7 0-9 2zM12 6v15"/>',
 'ask':'<circle cx="12" cy="12" r="9"/><path d="M9.300 9.500a2.800 2.800 0 1 1 3.900 2.600c-.8.4-1.200.9-1.200 1.900M12 17v.1"/>','folder':'<path d="M3 6h6l2 2h10v11H3z"/>','print':'<path d="M7 9V3h10v6M7 17H4v-8h16v8h-3M7 14h10v7H7z"/>',
 'scan':'<path d="M3 8V4h4M17 4h4v4M21 16v4h-4M7 20H3v-4M7 12h10"/>','pin':'<path d="M12 21s7-6.2 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>','cross':'<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>','page':'<path d="M6 3h9l4 4v14H6zM9 12h7M9 16h7"/>',
 'kit':'<path d="M3 8h18v12H3zM8 8V4h8v4M12 11v6M9 14h6"/>','radio':'<path d="M7 9h10v12H7zM9 9V3M10 13h4M10 17h4"/>','list':'<path d="M4 6l2 2 3-3M4 13l2 2 3-3M4 20l2 2 3-3M13 7h7M13 14h7M13 21h7"/>','people':'<circle cx="9" cy="8" r="3.500"/><path d="M2.500 20c0-4 3-6 6.500-6s6.500 2 6.500 6M16 5a3.500 3.500 0 0 1 0 6.500M18 14.500c2.200.8 3.500 2.700 3.500 5.500"/>','go':'<path d="M9 5l7 7-7 7"/>'}
ic = lambda n: '<svg class="ic" aria-hidden="true" viewBox="0 0 24 24">' + I[n] + '</svg>'
CSP = "default-src 'none'; script-src 'self'%s; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src blob: mediastream:; font-src 'self'; manifest-src 'self'; worker-src 'self'; connect-src 'self'%s;%s form-action 'none'; base-uri 'none'"
PLAIN = CSP % ('', '', '')
ASK = CSP % ('', ' https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com', '')          # the questions: no Google window is ever opened there
DOOR = CSP % (' https://apis.google.com', ' https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com', ' frame-src https://sinulog-duty.firebaseapp.com;')
GROUP = 'https://www.slsciph.com'          # the group's own site; this one is only for the Sinulog Tour of Duty
TABS = [('/sinulog/', 'Sinulog', 'flag'), ('/logistics/', 'Logistics', 'box'), ('/guides/', 'Guides', 'book')]
# The login wall: these pages show a sign-in until Firebase says the account is an approved officer (js/wall.js). It hides the words on the screen only.
# The real locks are in Firebase. The guides and the Privacy Notice stay open: volunteers read them, and they have no account here.
WALL = '''<div id="wall" class="wrap body"><div class="gate"><img src="/img/logo.png" width="110" height="110" alt=""><h1>Surf Life Saving Cebu Inc.</h1><p id="wsay" aria-live="polite">One moment…</p><p class="bad" id="wbad" role="alert"></p>
<div class="row"><button id="win" hidden>Sign in with Google</button><button id="wagain" hidden>Check again</button></div><p id="wother" hidden><a href="/account/">Wrong Google Account? Open your account</a></p>
<p class="small"><a href="/guides/">Guides</a> <a href="/sinulog-duty/privacy.html">Privacy notice</a></p><noscript><p>This site needs JavaScript.</p></noscript></div></div>
<div id="inside" hidden>
%s
</div>'''
def walled(path, title, body, extra='', csp=None): page(path, title, WALL % body, csp or DOOR, '\n<script type="module" src="/js/wall.js"></script>' + extra, ' class="shut"')
SELF = DOOR.replace('frame-src ', "frame-src 'self' ")          # the officers' home page opens the scanner and the duty map once, unseen (js/ready.js)
def page(path, title, body, csp=PLAIN, extra='', cls=''):
    cur = lambda u: ' aria-current="page"' if u == {'/team/': '/sinulog/'}.get(path, path) else ''
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<meta name="google" content="notranslate">
<meta name="theme-color" content="#ffffff">
<title>{title}</title>
<!-- Made by tools/build.py. Change the words there, not here. Anyone with the address can read this page: nothing private may be on it. -->
<link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/img/icon-192.png"><link rel="apple-touch-icon" href="/img/apple.png"><meta name="apple-mobile-web-app-title" content="SLS Cebu">
<link rel="stylesheet" href="/css/site.css">
</head>
<body{cls}{'' if 'shut' in cls or path in ('/logistics/', '/account/', '/guides/questions/manage/') else ' data-count="all"'}>
<a class="skip" href="#main">Skip to the page</a>
<header class="top"><div class="wrap">
<a class="brand" href="/"><img src="/img/logo.png" width="58" height="58" alt=""><span>Surf Life Saving<br>Cebu Inc.</span></a>
<nav class="nav" aria-label="Main"><a href="/"{cur('/')}>Home</a>{''.join(f'<a href="{u}"{cur(u)}>{t}</a>' for u, t, _ in TABS)}<a href="{DUTY}">People</a><a class="btn" href="/account/"{cur('/account/')}>Account</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap"><div><p><b>Surf Life Saving Cebu Inc.</b></p><p>For our officers and volunteers only</p></div><div><a href="{GROUP}">www.slsciph.com</a><a href="{DUTY}privacy.html">Privacy notice</a><a href="/guides/#wrong">Get help</a></div></div></footer>
<nav class="dock" aria-label="Main, on a phone">{''.join(f'<a href="{u}"{cur(u)}>{ic(i)}{t}</a>' for u, t, i in [('/', 'Home', 'home')] + TABS)}</nav>
<script src="/js/site.js"></script>
<script src="/js/countdown.js"></script>{extra}
</body>
</html>
'''
    d = os.path.join(ROOT, path.strip('/')); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w').write(html)
li = lambda i, t: f'<li>{ic(i)}{t}</li>'
def door(i, title, text, lock, href='', label='', line=False):
    return f'<li>{ic(i)}<div><h3>{title}</h3><p>{text}</p><p class="lock">{lock}</p></div>' + (f'<a class="btn{" line" if line else ""}" href="{href}">{label}</a>' if href else '') + '</li>'
WIDE = open(os.path.join(ROOT, 'tools/beach-wide.svg')).read().strip(); SMALL = open(os.path.join(ROOT, 'tools/beach-small.svg')).read().strip()

walled('/', 'Sinulog Tour of Duty · Surf Life Saving Cebu', f'''<section class="hero">{WIDE}{SMALL}
<div class="wrap"><div class="in"><h1>Every operation starts here</h1><p class="long">The working site of our Sinulog Tour of Duty. The duty, our equipment, our guides and our people, in one place.</p><p class="short">The Sinulog Tour of Duty, in one place.</p>
<div class="row"><a class="btn red" href="/sinulog/">Open Sinulog&nbsp;<span data-year></span></a><a class="btn white" href="/logistics/">Open Logistics</a></div></div></div></section>
<div class="wrap"><div id="ready" role="status" hidden></div></div>
<section class="wrap two">
<article class="big s"><div><h2>Sinulog <span data-year></span></h2><p class="when" data-tour></p></div><p class="long">The Tour of Duty at the Basilica Minore del Santo Niño de Cebu. Officers run the whole duty day from here.</p><p class="short">Scanner, duty map, patient records and the daily report</p>
<ul>{li('scan','Scan ID cards')}{li('pin','Duty map')}{li('cross','Patient records')}{li('page','Daily report')}</ul><span class="go">{ic('go')}</span><a class="btn white" href="/sinulog/">Go to Sinulog</a></article>
<article class="big l"><div><h2>Logistics</h2><p class="when">Open all year, for every operation</p></div><p class="long">What we own, where it is and what must be replaced. It keeps going after the Sinulog, for the next deployment and the one after.</p><p class="short">Stockpile, first aid kits, radios and equipment, counts</p>
<ul>{li('box','Stockpile')}{li('kit','First aid kits')}{li('radio','Radios and equipment')}{li('list','Counts and history')}</ul><span class="go">{ic('go')}</span><a class="btn navy" href="/logistics/">Go to Logistics</a></article>
</section>
<section class="band"><div class="wrap"><h2>For the whole team</h2><div class="three">
<div><h3>Guides and help</h3><p>Step cards for every job, and what to do when something goes wrong.</p><a href="/guides/">Read the guides</a></div>
<div><h3>People and access</h3><p>Officers, volunteers, hours and backups. Only Admins can change these.</p><a href="{DUTY}">Manage people</a></div>
<div><h3>Your account</h3><p>See who is signed in on this device, and what that account can open.</p><a href="/account/">Open your account</a></div>
</div><p class="group">About our group: <a href="{GROUP}">www.slsciph.com</a></p></div></section>''', '\n<script type="module" src="/js/ready.js"></script>', SELF)

tile = lambda i, t, s, u, more='': f'<li{more}><a href="{u}">{ic(i)}<b>{t}</b><span>{s}</span></a></li>'
# One page at two addresses: /sinulog/ and /team/ (the phone icons, and the Home buttons of the apps, open /team/, also with no signal). Keep both.
SINULOG = f'''<div class="head"><div class="wrap"><h1>Sinulog <span data-year></span></h1><p class="when" data-tour></p><p>The Tour of Duty at the Basilica Minore del Santo Niño de Cebu.</p></div></div>
<div class="wrap body"><p class="who" id="say"></p>
<div id="ready" role="status" hidden></div>
<ul class="tiles">{tile('scan','My QR code','For volunteers: get your own code',DUTY + 'my-qr/')}{tile('scan','Scanner','Time volunteers in and out',DUTY + 'scanner/')}{tile('pin','Duty map','Who is where: laptop, tablet or phone',DUTY + 'dashboard/')}{tile('box','Logistics','Stockpile, kits and equipment','/logistics/')}{tile('ask','Answer questions','<span id="qn">What people asked on the site</span>','/guides/questions/manage/',' id="asked" hidden')}{tile('ask','Questions','What volunteers ask, with a search','/guides/questions/')}{tile('book','Guides','Step cards and help','/guides/')}{tile('folder','Files','Spreadsheets and folders of the group','/files/')}{tile('people','People','Officers, hours and backups',DUTY,' id="boss" hidden')}{tile('page','Account','Who is signed in here','/account/')}</ul>
<h2>On the duty map</h2><ul class="doors">
{door('page','Daily report','Open Menu, then Daily report. Finish it after everyone has timed out. Tour of Duty report, in the same menu, adds up all the days.','Approved officers only')}
{door('cross','Patient records','Used only when an Admin has turned them on. Scribes open them with the QR code at Base. Officers: Menu, then Patients and papers.','Approved officers, and the Scribes of that day')}
</ul>
<p class="note">Sign in once on this device. The scanner, the duty map, Logistics and the Admin page then know who you are. The guides, the questions and the Privacy Notice need no sign-in.</p></div>'''
for u in ('/sinulog/', '/team/'): walled(u, 'Sinulog · Surf Life Saving Cebu', SINULOG, '\n<script type="module" src="/js/team.js"></script>\n<script type="module" src="/js/ready.js"></script>', SELF)

page('/logistics/', 'Logistics', '''<div class="head l"><div class="wrap"><h1>Logistics</h1><p>The stockpile, the first aid kits and the equipment of Surf Life Saving Cebu, all year.</p></div></div>
<div class="wrap body"><div class="card"><h2>Open Logistics</h2><p id="say" aria-live="polite">Checking your access…</p><p class="bad" id="bad" role="alert"></p>
<div class="row"><button id="in" hidden>Sign in with Google</button><button id="open" hidden>Open Logistics</button><button id="again" hidden>Try again</button><button class="line" id="out" hidden>Sign out</button></div><p id="other" hidden><a href="/account/">Wrong Google Account? Open your account</a></p>
<p id="sending" hidden>To send a kit to a station, use the duty map on the Base laptop: Menu, then Logistics. Only the map knows which places are active.</p></div>
<h2>Good to know</h2><ul class="steps"><li>The first time, start under Set up. The <a href="/sinulog-duty/guide/">guide</a> has step cards.</li><li>It needs internet. If a save fails, the screen says NOT saved. Press Save again, or write it on paper.</li><li>Every change is kept with the email of the person who made it. A mistake can be undone under History.</li><li>Never type a patient’s name here.</li></ul></div>
<div class="app-modal" id="modal" hidden><div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-label="Logistics form"></div></div><div id="toast" role="status" hidden></div><div hidden><div id="menu"><button id="m-rep" tabindex="-1"></button></div></div>''', DOOR, '\n<link rel="stylesheet" href="/css/logistics.css"><script type="module" src="/js/logistics.js"></script>')

page('/guides/', 'Guides and help', f'''<div class="head p"><div class="wrap"><h1>Guides and help</h1><p>How to do every job, step by step.</p></div></div>
<div class="wrap body"><ul class="doors">{door('book','Sinulog Duty guide','Step cards for the scanner, the Base laptop, the daily report and the Admins.','Anyone on the team',DUTY + 'guide/','Open the guide')}
{door('scan','My QR code','For every volunteer: sign in with the email you registered with, and save your own QR code.','Volunteers, with their registration email',DUTY + 'my-qr/','Get my QR code')}
{door('ask','Questions volunteers ask','Search by a word: card, late, toilet, hours, certificate. It works with no signal too.','Anyone',"/guides/questions/",'Search the questions')}
{door('print','At the Base laptop, one page','To print and keep beside the laptop: opening, scanning, sending people, closing.','Anyone','/guides/base-laptop.pdf','Open the page',True)}
{door('print','If something goes wrong on duty, one page','To print and keep beside the laptop: no internet, a dead phone, a wrong time out, nothing works.','Anyone','/guides/if-something-goes-wrong.pdf','Open the page',True)}</ul>
<h2 id="install">Put this site on your phone</h2>
<h3>iPhone</h3><ol class="steps"><li>Open the <a href="/">home page</a> in Safari, not in Messenger’s own browser.</li><li>Tap the Share button, then <b>Add to Home Screen</b>, then <b>Add</b>.</li><li>Open it from the new icon and sign in once, while you have internet. Keep that page open until it says <b>Ready for no signal</b>.</li></ol>
<h3>Android</h3><ol class="steps"><li>Open the <a href="/">home page</a> in Chrome, not in Messenger’s own browser.</li><li>Tap the three dots, then <b>Add to Home screen</b> or <b>Install app</b>.</li><li>Open it from the new icon and sign in once, while you have internet. Keep that page open until it says <b>Ready for no signal</b>.</li></ol>
<p><b>Is the old scanner icon on your phone?</b> Open it first, go to Sync and wait for Everything is sent. Then remove the old icon and use only the new one.</p>
<h2 id="wrong">When something goes wrong</h2><ul class="steps"><li><b>No signal:</b> keep scanning. The phone keeps every scan and sends it later.</li><li><b>Not approved:</b> ask an Admin to check the exact email of your Google Account.</li><li><b>Never</b> tap Erase, clear the browser’s data or remove the icon while scans are waiting.</li><li><b>Nothing works:</b> write the name, the ID, the time, in or out, and the station on paper. Then call an Admin.</li></ul></div>''')

page('/account/', 'Your account', f'''<div class="head p"><div class="wrap"><h1>Your account</h1></div></div><div class="wrap body"><div class="card"><p id="say" aria-live="polite">Checking…</p><p class="bad" id="bad" role="alert"></p>
<div class="row"><button id="in" hidden>Sign in with Google</button><button id="again" hidden>Try again</button><button class="line" id="other" hidden>Change account</button><button class="line" id="out" hidden>Sign out</button></div>
<div id="may" hidden><p><b>This account can open:</b></p><ul class="steps"><li>The scanner and the duty map</li><li>Logistics, when it is turned on</li><li id="boss" hidden>People and access, as an Admin</li></ul></div></div>
<h2>Good to know</h2><ul class="steps"><li>One sign-in is enough for the whole site: the scanner, the duty map, Logistics and the Admin page.</li><li>Don’t sign out or change the account here on the Base laptop during duty. It also changes the duty map.</li><li>On a phone, scans that wait stay on the phone when you change the account.</li><li>This site never asks for a password. You type it only in Google’s own window.</li></ul></div>''', DOOR, '\n<script type="module" src="/js/account.js"></script>')

def asks():
    """tools/questions.txt -> the page. [words](address) becomes a link."""
    e = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;'); out, q, same, small = [], None, [], []
    tour = lambda t: t.replace('{tour}', '<span data-tour>The date is on the first page</span>'); key = lambda t: 'q-' + re.sub(r'[^a-z0-9]+', '-', re.sub('[’“”]', '', t.lower())).strip('-')[:60]
    for n, l in enumerate(open(os.path.join(ROOT, 'tools/questions.txt'))):
        k, t = l[:2], l[2:].strip()
        if k == '# ': out.append([t, []])
        elif k == '? ': q = [t, '', '']; out[-1][1].append(q)
        elif k == '= ': assert not q[1], n + 1; q[1] = re.sub(r'\[([^\]]+)\]\((/[^)]+)\)', r'<a href="\2">\1</a>', e(t))
        elif k == '+ ': q[2] = e(t)
        elif k == '~ ': a, w = t.split('='); same.append(','.join(x.strip() for x in a.split(',')) + '=' + ','.join(x.strip() for x in w.split(',')))
        elif k == '! ': small.append(t)
    assert all(q[1] for _, g in out for q in g), 'A question has no answer'
    ids = [key(q[0]) for _, g in out for q in g]; assert len(set(ids)) == len(ids), 'Two questions have the same address'
    return e('|'.join(same)), e(' '.join(small)), '\n'.join(f'<section class="asks"><h2>{e(h)}</h2>' + ''.join(f'<details class="ask" id="{key(q)}" data-also="{a}"><summary>{e(q)}</summary><p>{tour(x)}</p></details>' for q, x, a in g) + '</section>' for h, g in out)
SAME, FEW, ASKED = asks()
page('/guides/questions/', 'Questions volunteers ask', f'''<div class="head p"><div class="wrap"><h1>Questions volunteers ask</h1><p>An officer scans your card when you arrive and when you go home. One time in and one time out a day. If you must leave for a while, talk to the Incident Commander first.</p></div></div>
<div class="wrap body narrow"><div class="find" id="find" data-same="{SAME}" data-small="{FEW}" hidden><label for="q">Search</label><input id="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="A word, for example: late"><div class="count"><p id="found" role="status"></p><button class="line" id="askopen">Ask a question</button></div></div>
<p id="none" hidden><b>Nothing found.</b> Try one other word, or press Ask a question.</p>
<div class="card" id="askbox" hidden><h2>Ask a question</h2><p><b>Not for emergencies.</b> Tell your Station Team Leader or the nearest officer at once.</p><p>Never write the name of a patient here.</p>
<label for="aq">Your question</label><textarea id="aq" rows="3" maxlength="300"></textarea><p id="maybesay" hidden><b>Is it one of these?</b></p><div class="asks" id="maybe" hidden></div>
<label for="an">Your name (you can leave this empty)</label><input id="an" maxlength="40" autocomplete="off"><p class="small">Only our Admins see your name. If your question helps others, it is shown on this page without it.</p><p class="bad" id="askbad" role="alert"></p><div class="row"><button id="asksend">Send</button><button class="line" id="askno">Cancel</button></div></div>
<section id="mine" hidden><h2>Your questions on this device</h2><p id="asksaid" role="status"></p><ul id="mylist"></ul><div class="row"><button class="line" id="myagain">Look for answers</button></div><p id="mysay" role="status"></p></section>
<section class="asks" id="pub" hidden></section>
{ASKED}</div>''', ASK, '\n<script type="module" src="/js/questions.js"></script>')

walled('/guides/questions/manage/', 'Answer questions', f'''<div class="head p"><div class="wrap"><h1>Answer questions</h1><p>What people asked on the questions page. For Admins.</p></div></div>
<div class="wrap body"><p id="msay" role="status"></p><p class="bad" id="mbad" role="alert"></p><div id="mall" hidden><div class="tabs" id="mtabs"></div><p id="mwhat"></p><ul class="qs" id="mlist"></ul><div class="row"><button class="line" id="magain">Load again</button></div></div>
<h2>Good to know</h2><ul class="steps"><li>Only what you make official is shown to everyone. It then says “Answered by a Sinulog Admin”, never your name.</li><li>Before that, take out names and private details, and correct the spelling.</li><li>The one who asked sees the answer on the same device, on the <a href="/guides/questions/">questions page</a>.</li><li>This page needs internet.</li></ul></div>''', '\n<script type="module" src="/js/manage.js"></script>')

walled('/files/', 'Files', '''<div class="head p"><div class="wrap"><h1>Files</h1><p>The spreadsheets, folders and documents of the group. Google still asks if your account may open them.</p></div></div>
<div class="wrap body"><p id="fsay" role="status"></p><p class="bad" id="fbad" role="alert"></p><div id="lists"></div>
<div class="row" id="tools" hidden><button class="line" id="edit">Change the list</button><button id="add" hidden>Add a link</button></div>
<div class="card" id="form" hidden><h2 id="ft">Add a link</h2><label for="xt">Name</label><input id="xt" maxlength="80" autocomplete="off"><label for="xn">What it is for (you can leave this empty)</label><input id="xn" maxlength="200" autocomplete="off"><label for="xu">Link</label><input id="xu" type="url" inputmode="url" autocomplete="off" placeholder="https://"><label for="xk">Who can see it here</label><select id="xk"><option value="maintainers">Admins only</option><option value="officers">Every officer</option></select><p class="bad" id="xbad" role="alert"></p><div class="row"><button id="xok">Save</button><button class="line" id="xno">Cancel</button></div></div>
<h2>Good to know</h2><ul class="steps"><li>The links are kept in the group’s private database, not in this page. They need internet. <button class="small" id="fagain">Load again</button></li><li>Never share the tracker, the masterlist or a backup outside the Admins: they have names and private details.</li></ul></div>''', '\n<script type="module" src="/js/files.js"></script>')

sw = os.path.join(ROOT, 'sw.js'); t = open(sw).read(); open(sw, 'w').write(re.sub(r"PREFIX \+ '[\d.]+'", f"PREFIX + '{VERSION}'", t))
print('Site', VERSION, 'made')
