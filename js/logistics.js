/*
 * logistics.js: Logistics as a section of its own, on a phone or a computer. The records, the screens and the locks are the ones of Sinulog Duty
 * (/sinulog-duty/logistics/ and /sinulog-duty/lib/logistics.js): there is one stockpile, and the Base laptop sees the same.
 *  - Officers only. Firebase's access rules check that on every reading and saving, and that a maintainer has turned Logistics ON.
 *  - Nothing is loaded before the sign-in was checked. When the person signs out, loses access, or Logistics is turned OFF, the screen is emptied at once.
 *  - It reads the list of people for the names only. It never reads health details, patients or scans.
 *  - Sending a kit to a station stays on the Base laptop: only its map knows which places are Active.
 */
import { bridge, who, signIn, signOut, onLeave } from './door.js';
const $ = (id) => document.getElementById(id), esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
// Names of the places, for things that are at one. Not offered here as a place to send to (active: false).
const PLACES = Object.fromEntries([['BASE', 'Base'], ['S1', 'Station 1'], ['S2', 'Station 2'], ['S3', 'Station 3'], ['S4', 'Station 4'], ['S5', 'Station 5'], ['S6', 'Station 6'], ['S7', 'Station 7'], ['S8', 'Station 8'], ['CA', 'Center Aisle'], ['SP1', 'Spotter 1'], ['SP2', 'Spotter 2'], ['SP3', 'Spotter 3'], ['SP4', 'Spotter 4'], ['PM', 'Porta Mayor'], ['RV1', 'Roving 1']].map(([code, name]) => [code, { code, name, active: false }]));
let ui = null, store = null, offs = [], turn = 0, timer = 0;

function toast(t) { const e = $('toast'); e.textContent = t; e.hidden = false; clearTimeout(timer); timer = setTimeout(() => { e.hidden = true; }, 4500); }
const openSheet = (html) => { $('sheet').innerHTML = html; $('modal').hidden = false; }, closeSheet = () => { $('modal').hidden = true; $('sheet').innerHTML = ''; };

/** Empties the screen and the memory. text = why, for the person. */
function lock(text) {
  turn++; offs.forEach((f) => f()); offs = []; closeSheet(); if (ui) ui.show(false); if (store) store.close(); ui = store = null;
  const still = text && text !== 'Signed out.';          // still signed in: no second sign-in button
  say({ text: text || '', in: !still, again: still, other: /access/.test(text || '') });
}
function say(o) { $('say').textContent = o.say || 'Only approved officers can open Logistics.'; $('bad').textContent = o.text || ''; $('in').hidden = !o.in; $('open').hidden = !o.open; $('again').hidden = !o.again; $('out').hidden = !o.out; $('other').hidden = !o.other; $('sending').hidden = !o.open; }

async function start(openNow) {
  const my = ++turn; say({ say: 'Checking your access…' });
  const w = await who(); if (my !== turn) return;
  if (w.state === 'out') return say({ in: true });
  if (w.state !== 'yes') return say({ say: w.email ? 'Signed in as ' + w.email : '', text: w.text, again: true, other: w.state === 'no' });
  const name = 'Signed in as ' + (w.name || w.email);
  try {
    const b = await bridge(), t = await b.logisticsTools(); if (my !== turn) return;
    if (!t.cfg || t.cfg.on !== true) return say({ say: name, text: 'Logistics is turned off. A maintainer can turn it on: People and access, then Logistics.', again: true, out: true });
    const { F, db } = t.T, people = ((t.people || {}).ids || []).filter((p) => p.Type !== 'Spare ID').map((p) => ({ id: p.ID, name: p.Name }));
    const m = await import('/sinulog-duty/logistics/logistics.js?v=' + b.VERSION); if (my !== turn) return;
    store = t.m.connect(t.T);
    const api = { logiLoad: (d) => store.load(d), logiSave: (d) => store.save(d), logiPic: (d) => store.pic(d.id) };
    const call = async (a, d) => { if (my !== turn || !store) throw new Error('Closed. Sign in again.'); try { return await api[a](d); } catch (e) { if (e.code === 'NOT_OFFICER') lock('This account no longer has access.'); throw e; } };
    ui = m.connect({ canSend: false, $, esc, toast, call, online: () => navigator.onLine, places: () => PLACES, status: () => 'Inactive', people: () => people, state: () => [], openSheet, closeSheet, repSay() {}, renderRep() {}, me: () => w.email });
    ui.show(true);
    // Closed at once when access is taken away, Logistics is turned off, or someone signs out in another window of this browser.
    const gone = (text) => { if (my === turn) lock(text); };
    offs.push(await onLeave(w.email, () => gone('Signed out.')));
    offs.push(F.onSnapshot(F.doc(db, 'officers', w.email), (s) => { if (!s.metadata.fromCache && !(s.exists() && s.data().active === true)) gone('This account no longer has access.'); }, () => gone('This account no longer has access.')));
    offs.push(F.onSnapshot(F.doc(db, 'settings', 'main'), (s) => { if (!s.metadata.fromCache && !((s.data() || {}).logistics || {}).on) gone('Logistics was turned off by a maintainer.'); }, () => gone('Your access could not be checked.')));
    if (my !== turn) return;
    say({ say: name, open: true, out: true }); if (openNow) ui.open();
  } catch (e) { if (my === turn) { if (store) store.close(); ui = store = null; say({ say: name, text: e.message || 'Logistics could not load. Check the internet.', again: true, out: true }); } }
}
const run = (id, fn) => { $(id).onclick = async () => { $(id).disabled = true; $('bad').textContent = ''; try { await fn(); } catch (e) { $('bad').textContent = e.message || 'That did not work. Try again.'; } $(id).disabled = false; }; };
run('in', async () => { await signIn(); await start(true); }); run('open', async () => { if (ui) ui.open(); }); run('again', () => start(false));
run('out', async () => { lock(); await signOut(); });
start(false);
