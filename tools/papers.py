#!/usr/bin/env python3
"""Makes the two one-page papers that are printed for Base: python3 tools/papers.py <folder of sinulog-duty> [folder for the design files]
It writes guides/base-laptop.pdf and guides/if-something-goes-wrong.pdf (A4). Change the words here. No names, numbers or emails may be typed here: they are written by hand on the print."""
import os, sys, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DUTY = os.path.abspath(sys.argv[1]); OUT = sys.argv[2] if len(sys.argv) > 2 else ''
SITE = 'https://slscicebphil.github.io'
CSS = 'body{margin:0}h1,h2{font-family:Archivo,sans-serif;font-weight:800;line-height:1.08;margin:0}ol,ul{margin:0;padding-left:21px}li{margin:0 0 4px}a{color:#0B57A4}a:hover{color:#0A2A54}'
def sheet(title, body, size=36):
    return f'''<div style="width: 794px; height: 1123px; box-sizing: border-box; background: #ffffff; color: #0A2A54; font-family: Archivo, sans-serif; font-size: 15.5px; line-height: 1.36; display: flex; flex-direction: column">
<div style="background: #0A2A54; color: #ffffff; padding: 26px 44px 18px; display: flex; justify-content: space-between; align-items: flex-end; gap: 24px">
<h1 style="font-size: {size}px; white-space: nowrap">{title}</h1>
<div style="font-size: 15px; text-align: right; flex: none">Surf Life Saving Cebu<br>Sinulog Tour of Duty</div>
</div>
<div style="display: flex; height: 8px; flex: none"><div style="flex: 1; background: #FFD21F"></div><div style="flex: 1; background: #0B57A4"></div><div style="flex: 1; background: #C4141F"></div></div>
<div style="padding: 20px 44px 26px; display: flex; flex-direction: column; justify-content: space-between; flex-grow: 1">
{body}
</div>
</div>'''
h2 = lambda t: f'<h2 style="font-size: 21px; margin-bottom: 7px">{t}</h2>'
ol = lambda *x: '<ol>' + ''.join(f'<li>{i}</li>' for i in x) + '</ol>'
ul = lambda *x: '<ul>' + ''.join(f'<li>{i}</li>' for i in x) + '</ul>'
two = lambda a, b: f'<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 30px">\n<div>{a}</div>\n<div>{b}</div>\n</div>'
td = lambda t, r=False: f'<td style="padding: 3px 14px 4px 0; border-bottom: 1px solid #9FB3C9; vertical-align: top{"; text-align: right" if r else ""}">{t}</td>'
th = lambda t, r=False: f'<th style="padding: 3px 14px 4px 0; border-bottom: 2px solid #0A2A54; text-align: {"right" if r else "left"}">{t}</th>'
row = lambda *c: '<tr>' + ''.join(c) + '</tr>'
state = lambda c, t, x: f'<div style="border: 3px solid {c}; border-radius: 8px; padding: 8px 13px"><h2 style="font-size: 19px; color: {c}">{t}</h2>{x}</div>'
code = lambda u, t, x: f'<div style="width: 92px; flex: none" data-qr="{u}" aria-label="QR code: {t}"></div><div style="flex: 1"><b>{t}</b><br>{x}</div>'
write = lambda t, f: f'<div style="flex: {f}; border-bottom: 1px solid #0A2A54; padding-bottom: 2px">{t}</div>'
PLACES = [('Station 1', 5, 'no limit', 'Station Team Leader, Medical Team Leader'), ('Stations 2 to 8', 3, 'no limit', 'Station Team Leader, Medical Team Leader'), ('Center Aisle', 6, 8, 'Team Leader'), ('Porta Mayor', 2, 6, 'None'), ('Each Spotter, and Roving', 2, 3, 'None')]
LAPTOP = sheet('At the Base laptop', '\n'.join([
 two(h2('Start of the day') + ol('Open the <b>duty map</b> and sign in. It must say <b>Online</b>.', 'Click each place that opens today and set it to <b>Active</b>. Every place starts the day Inactive.', 'Press <b>Menu</b>, then <b>Open TV view</b>, drag that window to the TV, press F11.', 'Time people in as they arrive, not hours later.'),
     h2('Time in and time out') + ul('<b>Scan the card.</b> A time in is saved at once.', '<b>No card?</b> Type the name and choose it. The laptop asks: time in or time out?', '<b>Card lost or a walk-in:</b> give a Spare ID and scan it.', '<b>One time out a day, and it is final.</b> Do it last, after the debriefing.')),
 two(h2('Send people to a place') + ol('Click the place, then <b>Deploy here…</b>', 'Tick the people and give each one a role.', 'Press <b>Deploy</b>. Undo shows for 10 seconds.') + '<div style="margin-top: 5px"><b>A role is empty?</b> Press <b>Assign…</b> beside it on the place’s card.</div>',
     h2('Someone leaves for a while') + ol('They ask the <b>Incident Commander</b> first.', 'Open their card: <b>Excuse for a while…</b>', 'When they return: <b>Back at Base, or more time…</b>') + '<div style="margin-top: 5px">1 hour 30 minutes at most, and never past 10 PM. If they don’t return, they are timed out.</div>'),
 '<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px">' + state('#177A43', 'Active', 'Our team runs it today.') + state('#0B57A4', 'Occupied', 'Another group’s. Ours: Support.') + state('#C4141F', 'Inactive', 'Nobody is sent there.') + '</div>',
 '<div>' + h2('Nobody works alone') + '<table style="width: 100%; border-collapse: collapse; font-size: 15.5px"><thead>' + row(th('Place'), th('At least', True), th('At most', True), th('Leaders needed')) + '</thead><tbody>' + ''.join(row(td(a), td(b, True), td(c, True), td(d)) for a, b, c, d in PLACES) + '</tbody></table><div style="margin-top: 5px">Runners also go in twos. A stand-in <b>Incident Commander</b> is possible only while the main one is away.</div></div>',
 '<div>' + h2('Before closing') + '<ul style="columns: 2; column-gap: 30px"><li>Everyone is timed out.</li><li>Every Spare ID is back, or marked as lost.</li><li>Every phone says <b>Everything is sent</b>.</li><li>The <b>Daily report</b> and a backup are saved.</li></ul></div>',
 '<div style="border: 2px solid #0A2A54; border-radius: 8px; padding: 10px 15px"><b>Something goes wrong?</b> Turn to the page “If something goes wrong on duty”.<div style="display: flex; gap: 20px; margin-top: 14px">' + write('Admin on duty:', 3) + write('Mobile:', 2) + '</div></div>',
 '<div style="display: flex; gap: 20px; align-items: center">' + code(SITE + '/team/', 'All the apps', 'Officers only. Sign in once, with internet.') + code(SITE + '/sinulog-duty/guide/', 'Full guide', 'Step cards for every job. Needs internet.') + '</div>']))
WRONG = [('No internet', '<b>Keep going.</b> Phones and the laptop keep every scan with its real time. Connect each one again <b>before midnight</b> and wait for Everything is sent.'),
 ('A phone died', 'Another officer scans. The first phone still holds its scans: charge it, then check <b>Sync</b>.'),
 ('The laptop died', 'Phones keep scanning. Open the duty map on another computer or a phone: all that was sent is there.'),
 ('Timed out by mistake', 'On the laptop, open their card: <b>Timed out by mistake…</b> No time is lost.'),
 ('The wrong person was timed in', 'Tell an Admin the name and the time. Not coming today: <b>Lookup</b>, the person, <b>Manual Time Out</b>. It is final.'),
 ('Someone was never scanned', 'Time them in now. Write their name and real arrival time, and give it to an Admin.'),
 ('An orange Practice bar shows on a duty day', 'Keep scanning, nothing is lost. An Admin adds the missing date in the tracker and loads the people again.'),
 ('“You don’t have access”', 'An Admin checks the exact Google email under <b>Officers</b>. Scans that wait stay on the phone.'),
 ('Something is missing on one screen', 'Phone: tap <b>Sync now</b>, and <b>Tap to update</b> if it shows. Laptop: open the bell and press <b>Update now</b> if it is there.'),
 ('Everything stopped updating', 'Keep scanning. The free daily limit may be used up. It starts again at <b>4&nbsp;PM</b>.')]
BAD = sheet('If something goes wrong on duty', '\n'.join([
 '<div style="border: 3px solid #C4141F; border-radius: 8px; padding: 10px 15px"><b>Someone is hurt or sick?</b> People first, screens later. Stay with them and call Base by radio. The app does not call for help.</div>',
 '<table style="width: 100%; border-collapse: collapse; font-size: 15.5px"><thead>' + row(th('What you see'), th('What to do')) + '</thead><tbody>' + ''.join(row(td(f'<b>{a}</b>').replace('<td style="', '<td style="width: 31%; '), td(b)) for a, b in WRONG).replace('padding: 3px 14px 4px 0', 'padding: 5px 14px 6px 0') + '</tbody></table>',
 '<div style="background: #FFF3BF; border-radius: 8px; padding: 11px 15px"><h2 style="font-size: 19px; margin-bottom: 5px">Never, while scans are waiting to be sent</h2>' + 'Tap <b>Erase</b> on a phone, clear the browser’s data, remove the icon, or take away an officer’s access.' + '</div>',
 '<div style="border: 2px solid #0A2A54; border-radius: 8px; padding: 11px 15px"><h2 style="font-size: 19px; margin-bottom: 5px">Nothing works at all</h2>Write on paper: <b>name, ID, time, in or out, and the station</b>. Then call an Admin. Don’t start using another system in the middle of a duty day.<div style="display: flex; gap: 20px; margin-top: 18px">' + write('Admin 1:', 3) + write('Mobile:', 2) + '</div><div style="display: flex; gap: 20px; margin-top: 18px">' + write('Admin 2:', 3) + write('Mobile:', 2) + '</div></div>']), 31)
DC = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;700;800&amp;display=swap">
<style>
%s
</style>
</helmet>
%s
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":794,"height":1123}}'>
class Component extends DCLogic {
renderVals() { return {}; }
}
</script>
</body>
</html>
'''
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 794, 'height': 1123})
    for name, dc, title, html in (('base-laptop', 'Main', 'At the Base laptop', LAPTOP), ('if-something-goes-wrong', 'Laptop', 'If something goes wrong on duty', BAD)):
        import base64; font = base64.b64encode(open(ROOT + '/fonts/archivo.woff2', 'rb').read()).decode()
        pg.set_content(f'<!DOCTYPE html><html lang="en"><head><title>{title}</title><style>@page{{size:A4;margin:0}}@font-face{{font-family:Archivo;src:url(data:font/woff2;base64,{font});font-weight:100 900;font-stretch:62% 125%}}{CSS}</style></head><body>{html}</body></html>')
        pg.add_script_tag(path=DUTY + '/lib/qrcode.js')
        pg.evaluate("() => document.querySelectorAll('[data-qr]').forEach((e) => { const q = qrcode(0, 'M'); q.addData(e.dataset.qr); q.make(); const n = q.getModuleCount(); let d = ''; for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (q.isDark(r, c)) { let w = 1; while (c + w < n && q.isDark(r, c + w)) w++; d += 'M' + (c + 2) + ' ' + (r + 2) + 'h' + w + 'v1h-' + w + 'z'; c += w; } e.innerHTML = '<svg role=\"img\" aria-label=\"' + e.getAttribute('aria-label') + '\" viewBox=\"0 0 ' + (n + 4) + ' ' + (n + 4) + '\" style=\"width: 100%; display: block\" shape-rendering=\"crispEdges\"><path fill=\"#000000\" d=\"' + d + '\"></path></svg>'; e.removeAttribute('aria-label'); e.removeAttribute('data-qr'); })")
        pg.wait_for_timeout(300); body = pg.evaluate("document.body.firstElementChild.outerHTML")
        room = pg.evaluate("(() => { const w = document.body.firstElementChild, i = w.lastElementChild, k = [...i.children]; return Math.round(i.getBoundingClientRect().height - 46 - k.reduce((n, e) => n + e.getBoundingClientRect().height, 0)); })()"); print(name, 'free space', room); assert room >= 36 and pg.evaluate('document.documentElement.scrollHeight') <= 1123, 'Too much text for one page'
        pg.pdf(path=f'{ROOT}/guides/{name}.pdf', width='794px', height='1123px', print_background=True, tagged=True)
        if OUT: os.makedirs(OUT + '/project', exist_ok=True); open(f'{OUT}/project/{dc}.dc.html', 'w').write(DC % (title, CSS.replace('}', '}\n').strip(), body))
    b.close()
