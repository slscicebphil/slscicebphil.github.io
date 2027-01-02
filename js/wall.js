/*
 * wall.js: the login wall. The page stays covered until Firebase says that this account is an approved officer.
 * IT IS NOT THE LOCK: these are public files, so nothing private may be in them. What is private is in Firebase, behind its access rules.
 * This device remembers the last yes, so the site also opens with no signal. It is checked again each time there is internet, and covered at once on a no.
 */
import { who, signIn, bridge } from './door.js';
const $ = (id) => document.getElementById(id), KEY = 'slsci.site.in';
const kept = () => { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }, keep = (v) => { try { if (v) localStorage.setItem(KEY, JSON.stringify(v)); else localStorage.removeItem(KEY); } catch (e) { /* no storage */ } };
function open(w) { $('wall').hidden = true; $('inside').hidden = false; document.body.classList.remove('shut'); if ($('say')) $('say').textContent = 'Signed in as ' + w.name; ['boss', 'asked'].forEach((x) => { if ($(x)) $(x).hidden = !w.manage; }); }
function shut(o) {
  $('wall').hidden = false; $('inside').hidden = true; document.body.classList.add('shut');
  $('wsay').textContent = o.say; $('wbad').textContent = o.bad || ''; $('win').hidden = !o.in; $('wagain').hidden = !o.again; $('wother').hidden = !o.other;
}
/** An Admin with this page open at 6 PM on the day before duty: the app clears practice and does the final check (Sinulog Duty, lib/auto-ready.js). */
let evening = false;
function lastEvening() { if (evening) return; evening = true; import('/sinulog-duty/lib/auto-ready.js').then((m) => m.watchReady(bridge)).catch(() => { evening = false; }); }
async function check() {
  const k = kept(); if (k) open(k); else shut({ say: 'One moment…' });
  if (navigator.onLine === false) { if (!k) shut({ say: 'No internet. Connect to sign in.', again: true }); return; }
  const w = await who();
  if (w.state === 'yes') { const v = { name: w.name || w.email, manage: !!w.manage }; keep(v); open(v); window.siteIn = v; dispatchEvent(new Event('site-in')); if (v.manage) lastEvening(); }
  else if (w.state === 'out') { keep(null); shut({ say: 'For our officers. Sign in once, and every app here knows you.', in: true }); }
  else if (w.state === 'no') { keep(null); shut({ say: 'Signed in as ' + w.email, bad: w.text, again: true, other: true }); }
  else if (!k) shut({ say: 'Your sign-in could not be checked.', bad: w.text, again: true });
}
const run = (id, fn) => { $(id).onclick = async () => { $(id).disabled = true; $('wbad').textContent = ''; try { await fn(); await check(); } catch (e) { $('wbad').textContent = e.message || 'That did not work. Try again.'; } $(id).disabled = false; }; };
run('win', signIn); run('wagain', async () => {}); addEventListener('online', () => check()); addEventListener('pageshow', (e) => { if (e.persisted) check(); });
check();
