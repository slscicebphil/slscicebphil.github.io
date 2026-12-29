#!/usr/bin/env python3
"""Makes the pages of the site: python3 tools/build.py. Change the words here, raise VERSION, run it, then upload.
The pages share one top bar and one footer, so they are written once, here. No names, emails or IDs may ever be typed in this file."""
import os, re
VERSION, YEAR = '0.4.0', '2027'          # YEAR: also TOUR in js/site.js
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DUTY = '/sinulog-duty/'
I = {'home':'<path d="M3 11l9-8 9 8M5 9.500V21h14V9.500M10 21v-6h4v6"/>','flag':'<path d="M5 21V4M5 4c4-2 7 2 14 0v10c-7 2-10-2-14 0M5 9c4-2 7 2 14 0"/>','box':'<path d="M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8"/>','book':'<path d="M12 6c-2-2-5-2-9-2v15c4 0 7 0 9 2 2-2 5-2 9-2V4c-4 0-7 0-9 2zM12 6v15"/>',
 'ask':'<circle cx="12" cy="12" r="9"/><path d="M9.300 9.500a2.800 2.800 0 1 1 3.900 2.600c-.8.4-1.200.9-1.200 1.900M12 17v.1"/>','folder':'<path d="M3 6h6l2 2h10v11H3z"/>','print':'<path d="M7 9V3h10v6M7 17H4v-8h16v8h-3M7 14h10v7H7z"/>',
 'scan':'<path d="M3 8V4h4M17 4h4v4M21 16v4h-4M7 20H3v-4M7 12h10"/>','pin':'<path d="M12 21s7-6.2 7-11.500A7 7 0 0 0 5 9.500C5 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>','cross':'<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>','page':'<path d="M6 3h9l4 4v14H6zM9 12h7M9 16h7"/>',
 'kit':'<path d="M3 8h18v12H3zM8 8V4h8v4M12 11v6M9 14h6"/>','radio':'<path d="M7 9h10v12H7zM9 9V3M10 13h4M10 17h4"/>','list':'<path d="M4 6l2 2 3-3M4 13l2 2 3-3M4 20l2 2 3-3M13 7h7M13 14h7M13 21h7"/>','people':'<circle cx="9" cy="8" r="3.500"/><path d="M2.500 20c0-4 3-6 6.500-6s6.500 2 6.500 6M16 5a3.500 3.500 0 0 1 0 6.500M18 14.500c2.200.8 3.500 2.700 3.500 5.500"/>','go':'<path d="M9 5l7 7-7 7"/>'}
ic = lambda n: '<svg class="ic" aria-hidden="true" viewBox="0 0 24 24">' + I[n] + '</svg>'
CSP = "default-src 'none'; script-src 'self'%s; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src blob: mediastream:; font-src 'self'; manifest-src 'self'; worker-src 'self'; connect-src 'self'%s;%s form-action 'none'; base-uri 'none'"
PLAIN = CSP % ('', '', '')
DOOR = CSP % (' https://apis.google.com', ' https://firestore.googleapis.com https://identitytoolkit.googleapis.com https://securetoken.googleapis.com', ' frame-src https://sinulog-duty.firebaseapp.com;')
TABS = [('/team/', 'Team', 'home'), ('/sinulog/', 'Sinulog', 'flag'), ('/logistics/', 'Logistics', 'box'), ('/guides/', 'Guides', 'book')]
# The login wall: these pages show a sign-in until Firebase says the account is an approved officer (js/wall.js). It hides the words on the screen only.
# The real locks are in Firebase. The guides and the Privacy Notice stay open: volunteers read them, and they have no account here.
WALL = '''<div id="wall" class="wrap body"><div class="gate"><img src="/img/logo.png" width="110" height="110" alt=""><h1>Surf Life Saving Cebu Inc.</h1><p id="wsay" aria-live="polite">One moment…</p><p class="bad" id="wbad" role="alert"></p>
<div class="row"><button id="win" hidden>Sign in with Google</button><button id="wagain" hidden>Check again</button></div><p id="wother" hidden><a href="/account/">Wrong Google Account? Open your account</a></p>
<p class="small"><a href="/guides/">Guides</a> <a href="/sinulog-duty/privacy.html">Privacy notice</a></p><noscript><p>This site needs JavaScript.</p></noscript></div></div>
<div id="inside" hidden>
%s
</div>'''
def walled(path, title, body, extra=''): page(path, title, WALL % body, DOOR, '\n<script type="module" src="/js/wall.js"></script>' + extra, ' class="shut"')
def page(path, title, body, csp=PLAIN, extra='', cls=''):
    cur = lambda u: ' aria-current="page"' if u == path else ''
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
<body{cls}>
<a class="skip" href="#main">Skip to the page</a>
<header class="top"><div class="wrap">
<a class="brand" href="/"><img src="/img/logo.png" width="58" height="58" alt=""><span>Surf Life Saving<br>Cebu Inc.</span></a>
<nav class="nav" aria-label="Main"><a href="/"{cur('/')}>Home</a>{''.join(f'<a href="{u}"{cur(u)}>{t}</a>' for u, t, _ in TABS)}<a href="{DUTY}">People</a><a class="btn" href="/account/"{cur('/account/')}>Account</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap"><div><p><b>Surf Life Saving Cebu Inc.</b></p><p>For our officers and volunteers only</p></div><div><a href="{DUTY}privacy.html">Privacy notice</a><a href="/guides/#wrong">Get help</a></div></div></footer>
<nav class="dock" aria-label="Main, on a phone">{''.join(f'<a href="{u}"{cur(u)}>{ic(i)}{t}</a>' for u, t, i in TABS)}</nav>
<script src="/js/site.js"></script>{extra}
</body>
</html>
'''
    d = os.path.join(ROOT, path.strip('/')); os.makedirs(d, exist_ok=True); open(os.path.join(d, 'index.html'), 'w').write(html)
li = lambda i, t: f'<li>{ic(i)}{t}</li>'
def door(i, title, text, lock, href='', label='', line=False):
    return f'<li>{ic(i)}<div><h3>{title}</h3><p>{text}</p><p class="lock">{lock}</p></div>' + (f'<a class="btn{" line" if line else ""}" href="{href}">{label}</a>' if href else '') + '</li>'
WIDE = open(os.path.join(ROOT, 'tools/beach-wide.svg')).read().strip(); SMALL = open(os.path.join(ROOT, 'tools/beach-small.svg')).read().strip()

# ---------- The home page of the group ----------
# HOME holds the words that the group still has to write. '' = the page shows a marked empty place that says what belongs there. Type the text between the quotes and build again.
# Never invent facts here. No names, numbers or emails of people without their yes: anyone who has the address of this file can read it.
HOME = {
  'line':    ('', 'One sentence: what Surf Life Saving Cebu is'),
  'who':     ('', 'Who we are: when the group began, who it is for, what it believes in. About 80 words'),
  'mission': ('', 'Our mission, one or two sentences'),
  'vision':  ('', 'Our vision, one or two sentences'),
  'do1':     ('', 'First thing we do: a name and one sentence, for example training'),
  'do2':     ('', 'Second thing we do: a name and one sentence'),
  'do3':     ('', 'Third thing we do: a name and one sentence'),
  'people':  ('', 'Our officers: names and roles, only with the yes of each person'),
  'photos':  ('', 'Three to six photos of the group at work, with the yes of the people in them'),
  'join':    ('', 'How to join or ask for help: what to do, and whom to write to'),
}
def words(k): t, need = HOME[k]; return f'<p>{t}</p>' if t else f'<p class="todo"><b>To be written</b>{need}</p>'
walled('/', 'Surf Life Saving Cebu', f'''<section class="hero">{WIDE}{SMALL}
<div class="wrap"><div class="in"><h1>Surf Life Saving Cebu Inc.</h1>{words('line')}
<div class="row"><a class="btn red" href="/team/">Open the team page</a></div></div></div></section>
<section class="wrap body home"><h2>Who we are</h2>{words('who')}<div class="three"><div><h3>Our mission</h3>{words('mission')}</div><div><h3>Our vision</h3>{words('vision')}</div></div>
<h2>What we do</h2><div class="three"><div>{words('do1')}</div><div>{words('do2')}</div><div>{words('do3')}</div></div>
<h2>Our operations</h2>
<article class="big s one"><div><h2>Sinulog Tour of Duty {YEAR}</h2><p class="when" data-tour>First duty day: Thursday, 7 January 2027</p></div><p class="long">Our volunteers on duty at the Basilica Minore del Santo Niño de Cebu.</p><p class="short">At the Basilica Minore del Santo Niño de Cebu</p><span class="go">{ic('go')}</span><a class="btn white" href="/sinulog/">Open Sinulog {YEAR}</a></article>
<h2>Our people</h2>{words('people')}<h2>Photos</h2>{words('photos')}<h2>Join us, or ask for help</h2>{words('join')}</section>''')

tile = lambda i, t, s, u, more='': f'<li{more}><a href="{u}">{ic(i)}<b>{t}</b><span>{s}</span></a></li>'
walled('/team/', 'Team page · Surf Life Saving Cebu', f'''<div class="head"><div class="wrap"><h1>Team page</h1><p class="when" data-tour>First duty day: Thursday, 7 January 2027</p></div></div>
<div class="wrap body"><p class="who" id="say"></p>
<ul class="tiles">{tile('scan','Scanner','Time volunteers in and out',DUTY + 'scanner/')}{tile('pin','Duty map','Who is where, on the Base laptop',DUTY + 'dashboard/')}{tile('box','Logistics','Stockpile, kits and equipment','/logistics/')}{tile('book','Guides','Step cards and help','/guides/')}{tile('ask','Questions','What volunteers ask, with a search','/guides/questions/')}{tile('folder','Files','Spreadsheets and folders of the group','/files/')}{tile('people','People','Officers, hours and backups',DUTY,' id="boss" hidden')}{tile('page','Account','Who is signed in here','/account/')}</ul>
<p class="note">Sign in once on this device. The scanner, the duty map, Logistics and the maintainer page then know who you are. The guides and the Privacy Notice need no sign-in.</p></div>''')

walled('/sinulog/', 'Sinulog ' + YEAR, f'''<div class="head"><div class="wrap"><h1>Sinulog {YEAR}</h1><p class="when" data-tour>First duty day: Thursday, 7 January 2027</p><p>The Tour of Duty at the Basilica Minore del Santo Niño de Cebu.</p></div></div>
<div class="wrap body"><ul class="doors">
{door('scan','Scanner','Time volunteers in and out with your phone. It works with no signal after you have signed in once.','Approved officers only','' + DUTY + 'scanner/','Open the scanner')}
{door('pin','Duty map','Who is where, sending people to stations, Standby Teams and radio calls. Use it on the Base laptop.','Approved officers, and the person with the one-day pass',DUTY + 'dashboard/','Open the duty map')}
{door('page','Daily report','On the duty map, open Menu, then Daily report. Use it after everyone has timed out.','Approved officers only')}
{door('cross','Patient records','Used only when a maintainer has turned them on. Scribes open them with the QR code at Base. Officers open them on the duty map: Menu, then Patients and papers.','Approved officers, and the Scribes of that day')}
{door('people','People, hours and backups','Load the people, correct details, see the hours and save backups.','Maintainers only',DUTY,'Open the maintainer page',True)}
</ul></div>''')

page('/logistics/', 'Logistics', '''<div class="head l"><div class="wrap"><h1>Logistics</h1><p>The stockpile, the first aid kits and the equipment of Surf Life Saving Cebu, all year.</p></div></div>
<div class="wrap body"><div class="card"><h2>Open Logistics</h2><p id="say" aria-live="polite">Checking your access…</p><p class="bad" id="bad" role="alert"></p>
<div class="row"><button id="in" hidden>Sign in with Google</button><button id="open" hidden>Open Logistics</button><button id="again" hidden>Try again</button><button class="line" id="out" hidden>Sign out</button></div><p id="other" hidden><a href="/account/">Wrong Google Account? Open your account</a></p>
<p id="sending" hidden>To send a kit to a station, use the duty map on the Base laptop: Menu, then Logistics. Only the map knows which places are active.</p></div>
<h2>Good to know</h2><ul class="steps"><li>The first time, start under Set up. The <a href="/sinulog-duty/guide/">guide</a> has step cards.</li><li>It needs internet. If a save fails, the screen says NOT saved. Press Save again, or write it on paper.</li><li>Every change is kept with the email of the person who made it. A mistake can be undone under History.</li><li>Never type a patient’s name here.</li></ul></div>
<div class="app-modal" id="modal" hidden><div class="sheet" id="sheet" role="dialog" aria-modal="true" aria-label="Logistics form"></div></div><div id="toast" role="status" hidden></div><div hidden><div id="menu"><button id="m-rep" tabindex="-1"></button></div></div>''', DOOR, '\n<link rel="stylesheet" href="/css/logistics.css"><script type="module" src="/js/logistics.js"></script>')

page('/guides/', 'Guides and help', f'''<div class="head p"><div class="wrap"><h1>Guides and help</h1><p>How to do every job, step by step.</p></div></div>
<div class="wrap body"><ul class="doors">{door('book','Sinulog Duty guide','Step cards for the scanner, the Base laptop, the daily report and the maintainers.','Anyone on the team',DUTY + 'guide/','Open the guide')}
{door('ask','Questions volunteers ask','Search by a word: card, late, toilet, hours, certificate. It works with no signal too.','Anyone',"/guides/questions/",'Search the questions')}
{door('print','At the Base laptop, one page','To print and keep beside the laptop: opening, scanning, sending people, closing.','Anyone','/guides/base-laptop.pdf','Open the page',True)}
{door('print','If something goes wrong on duty, one page','To print and keep beside the laptop: no internet, a dead phone, a wrong time out, nothing works.','Anyone','/guides/if-something-goes-wrong.pdf','Open the page',True)}</ul>
<h2 id="install">Put this site on your phone</h2>
<h3>iPhone</h3><ol class="steps"><li>Open the <a href="/team/">team page</a> in Safari, not in Messenger’s own browser.</li><li>Tap the Share button, then <b>Add to Home Screen</b>, then <b>Add</b>.</li><li>Open it from the new icon and sign in once, while you have internet. Then open the scanner once, so it also works with no signal.</li></ol>
<h3>Android</h3><ol class="steps"><li>Open the <a href="/team/">team page</a> in Chrome, not in Messenger’s own browser.</li><li>Tap the three dots, then <b>Add to Home screen</b> or <b>Install app</b>.</li><li>Open it from the new icon and sign in once, while you have internet. Then open the scanner once, so it also works with no signal.</li></ol>
<p><b>Is the old scanner icon on your phone?</b> Open it first, go to Sync and wait for Everything is sent. Then remove the old icon and use only the new one.</p>
<h2 id="wrong">When something goes wrong</h2><ul class="steps"><li><b>No signal:</b> keep scanning. The phone keeps every scan and sends it later.</li><li><b>Not approved:</b> ask a maintainer to check the exact email of your Google Account.</li><li><b>Never</b> tap Erase, clear the browser’s data or remove the icon while scans are waiting.</li><li><b>Nothing works:</b> write the name, the ID, the time, in or out, and the station on paper. Then call a maintainer.</li></ul></div>''')

page('/account/', 'Your account', f'''<div class="head p"><div class="wrap"><h1>Your account</h1></div></div><div class="wrap body"><div class="card"><p id="say" aria-live="polite">Checking…</p><p class="bad" id="bad" role="alert"></p>
<div class="row"><button id="in" hidden>Sign in with Google</button><button id="again" hidden>Try again</button><button class="line" id="other" hidden>Change account</button><button class="line" id="out" hidden>Sign out</button></div>
<div id="may" hidden><p><b>This account can open:</b></p><ul class="steps"><li>The scanner and the duty map</li><li>Logistics, when it is turned on</li><li id="boss" hidden>People and access, as a maintainer</li></ul></div></div>
<h2>Good to know</h2><ul class="steps"><li>One sign-in is enough for the whole site: the scanner, the duty map, Logistics and the maintainer page.</li><li>Don’t sign out or change the account here on the Base laptop during duty. It also changes the duty map.</li><li>On a phone, scans that wait stay on the phone when you change the account.</li><li>This site never asks for a password. You type it only in Google’s own window.</li></ul></div>''', DOOR, '\n<script type="module" src="/js/account.js"></script>')

def asks():
    """tools/questions.txt -> the page. [words](address) becomes a link."""
    e = lambda t: t.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;'); out, q = [], None
    for n, l in enumerate(open(os.path.join(ROOT, 'tools/questions.txt'))):
        k, t = l[:2], l[2:].strip()
        if k == '# ': out.append([t, []])
        elif k == '? ': q = [t, '', '']; out[-1][1].append(q)
        elif k == '= ': assert not q[1], n + 1; q[1] = re.sub(r'\[([^\]]+)\]\((/[^)]+)\)', r'<a href="\2">\1</a>', e(t))
        elif k == '+ ': q[2] = e(t)
    assert all(q[1] for _, g in out for q in g), 'A question has no answer'
    return '\n'.join(f'<section class="asks"><h2>{e(h)}</h2>' + ''.join(f'<details class="ask" data-also="{a}"><summary>{e(q)}</summary><p>{x}</p></details>' for q, x, a in g) + '</section>' for h, g in out)
page('/guides/questions/', 'Questions volunteers ask', f'''<div class="head p"><div class="wrap"><h1>Questions volunteers ask</h1><p>An officer scans your card when you arrive and when you go home. One time in and one time out a day. If you must leave for a while, talk to the Incident Commander first.</p></div></div>
<div class="wrap body narrow"><div class="find" id="find" hidden><label for="q">Search</label><input id="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="A word, for example: late"><p id="found" role="status"></p></div>
<p id="none" hidden><b>Nothing found.</b> Try one other word, or ask your Station Team Leader.</p>
{asks()}</div>''', PLAIN, '\n<script src="/js/questions.js"></script>')

walled('/files/', 'Files', '''<div class="head p"><div class="wrap"><h1>Files</h1><p>The spreadsheets, folders and documents of the group. Google still asks if your account may open them.</p></div></div>
<div class="wrap body"><p id="fsay" role="status"></p><p class="bad" id="fbad" role="alert"></p><div id="lists"></div>
<div class="row" id="tools" hidden><button class="line" id="edit">Change the list</button><button id="add" hidden>Add a link</button></div>
<div class="card" id="form" hidden><h2 id="ft">Add a link</h2><label for="xt">Name</label><input id="xt" maxlength="80" autocomplete="off"><label for="xn">What it is for (you can leave this empty)</label><input id="xn" maxlength="200" autocomplete="off"><label for="xu">Link</label><input id="xu" type="url" inputmode="url" autocomplete="off" placeholder="https://"><label for="xk">Who can see it here</label><select id="xk"><option value="maintainers">Maintainers only</option><option value="officers">Every officer</option></select><p class="bad" id="xbad" role="alert"></p><div class="row"><button id="xok">Save</button><button class="line" id="xno">Cancel</button></div></div>
<h2>Good to know</h2><ul class="steps"><li>The links are kept in the group’s private database, not in this page. They need internet. <button class="small" id="fagain">Load again</button></li><li>Never share the tracker, the masterlist or a backup outside the maintainers: they have names and private details.</li></ul></div>''', '\n<script type="module" src="/js/files.js"></script>')

sw = os.path.join(ROOT, 'sw.js'); t = open(sw).read(); open(sw, 'w').write(re.sub(r"PREFIX \+ '[\d.]+'", f"PREFIX + '{VERSION}'", t))
print('Site', VERSION, 'made')
