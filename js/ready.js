/*
 * ready.js: on the home page (/, where the icon on a phone opens) and the Sinulog page (/team/). Once, after the sign-in and with internet, it makes this device
 * ready for no signal: the scanner and the duty map are opened unseen, one after the other, so that each keeps its own files and the list of people.
 * Then the page says what works with no signal and what does not. Nothing is opened again when it is already kept. It says "Ready" only after
 * looking at what is really on the device. To take it out: remove this file, its name in sw.js, and ready.js, #ready and SELF in tools/build.py.
 */
const box = document.getElementById('ready'), DUTY = '/sinulog-duty/';
const APPS = [{ name: 'Scanner', path: DUTY + 'scanner/', cache: 'duty-scan-', keys: ['duty.scan.'] }, { name: 'Duty map', path: DUTY + 'dashboard/', cache: 'duty-dash-', keys: ['duty.dash.', 'duty.view.'] }];
const WAIT = 90000, nap = (ms) => new Promise((ok) => setTimeout(ok, ms)), get = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
let busy = false;
/** The list of people of this app is kept here, and when it was fetched (0 = not kept). */
function list(a) { for (const k of a.keys) { try { const d = JSON.parse(get(k + 'data') || 'null'); if (d && Array.isArray(d.roster) && d.roster.length) return +(d.syncedAt || d.fetchedAt) || 1; } catch (e) { /* not kept */ } } return 0; }
async function files(a) { try { for (const n of await caches.keys()) if (n.startsWith(a.cache) && await (await caches.open(n)).match(a.path)) return true; } catch (e) { /* no offline files in this browser */ } return false; }
const kept = async (a) => list(a) > 0 && await files(a);
const site = async () => { try { return !!(await caches.match('/')) && !!(await caches.match('/team/')) && !!(await caches.match('/guides/questions/')); } catch (e) { return false; } };
function say(cls, title, text, again) {
  box.hidden = false; box.className = 'ready ' + cls; box.textContent = '';
  const b = document.createElement('b'), p = document.createElement('p'); b.textContent = title; p.textContent = text; box.append(b, p);
  if (again) { const x = document.createElement('button'); x.textContent = 'Try again'; x.onclick = run; box.append(x); }
}
const when = (t) => new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Manila', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit', hour12: true }).format(new Date(t));
/** Opens one app where nobody sees it, until its files and its list are kept. Its guide of the day must still show when the person opens it. */
async function open(a) {
  const day = a.keys.map((k) => [k + 'guideDay', get(k + 'guideDay')]), f = document.createElement('iframe');
  f.title = 'Getting ready'; f.tabIndex = -1; f.inert = true; f.setAttribute('aria-hidden', 'true'); f.className = 'unseen'; f.src = a.path; document.body.append(f);
  for (const end = Date.now() + WAIT; Date.now() < end && navigator.onLine !== false && !(await kept(a));) await nap(700);
  await nap(500); f.remove(); day.forEach(([k, v]) => { try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) { /* no storage */ } });
  return kept(a);
}
async function run() {
  if (busy || !box || !window.caches || !('serviceWorker' in navigator)) return; busy = true;
  try {
    const need = []; for (const a of APPS) if (!await kept(a)) need.push(a);
    if (need.length && navigator.onLine !== false && window.siteIn) {
      say('wait', 'Getting this device ready for no signal…', 'Keep this page open for a minute. You need to do this only once.');
      try { if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {}); navigator.serviceWorker.register(DUTY + 'my-qr/sw.js', { scope: DUTY + 'my-qr/' }).catch(() => {}); } catch (e) { /* not needed */ }
      for (const a of need) await open(a);
      for (let i = 0; i < 20 && !await site(); i++) await nap(500);
    }
    const miss = []; for (const a of APPS) if (!await kept(a)) miss.push(a.name);
    if (!await site()) miss.push('This page');
    if (miss.length) say('no', 'Not ready for no signal yet', navigator.onLine === false ? 'Connect to the internet, then open this page again. Missing: ' + miss.join(', ') + '.' : 'Missing: ' + miss.join(', ') + '. Press Try again, and keep this page open.', navigator.onLine !== false);
    else say('yes', 'Ready for no signal', 'The scanner, the duty map, the guides and the questions open without internet. List of people from ' + when(Math.min(...APPS.map(list))) + '. Patient records, Logistics, Files and People need internet.');
  } finally { busy = false; }
}
addEventListener('site-in', run); addEventListener('offline', run); addEventListener('online', run);
if (window.siteIn || (get('slsci.site.in') && navigator.onLine === false)) run();
