/*
 * manage.js: /guides/questions/manage/, where Admins answer what people asked. The locks are in Firebase's access rules (faq, faqpub), not here.
 * asked > check ("To check") > official (a copy goes to faqpub, which everyone reads), and closed. Taking an official one back leaves an empty record
 * in faqpub ("gone"), so that the devices that kept the answer drop it.
 */
import { bridge, who } from './door.js';
import { finder } from './search.js';
const $ = (id) => document.getElementById(id), el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
const TABS = [['asked', 'Asked', 'New questions. Nobody sees them but Admins and the one who asked.'], ['check', 'To check', 'Answers that wait for one more look. Not shown to anyone yet.'], ['official', 'Official', 'Shown to everyone on the questions page.'], ['closed', 'Closed', 'Closed, or linked to an answer that was already there.']];
let B, F, me, tab = 'asked', list = [], open = '', sure = '', busy = false, S = null, fixed = [], off = null;
const late = (p) => { let t; return Promise.race([p, new Promise((_, no) => { t = setTimeout(() => no(new Error('No answer from the internet. What you typed is still here. Press the button again.')), 20000); })]).finally(() => clearTimeout(t)); };
const words = (e) => (e.code === 'permission-denied' ? 'Not saved: this account is not an Admin.' : e.code === 'unavailable' ? 'NOT saved. No internet. What you typed is still here.' : e.code ? 'NOT saved. Check the internet, then try again. What you typed is still here.' : e.message);
const say = (t, bad) => { $('msay').textContent = bad ? '' : t || ''; $('mbad').textContent = bad ? t : ''; };
const when = (t) => (t && t.toDate ? new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Manila', day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit', hour12: true }).format(t.toDate()) : '');
const same = (o) => JSON.stringify(['state', 'q', 'a', 'link', 'words'].map((k) => o[k] || ''));

async function load(quiet) {
  if (!quiet) say('Loading…');
  const s = await late(F.getDocsFromServer(F.query(F.collection(B.db, 'faq'), F.orderBy('at', 'desc'), F.limit(300)))); if (B.counted) B.counted(Math.max(1, s.size), 0);
  const w = {}; (await late(F.getDocsFromServer(F.collection(B.db, 'faqby')))).forEach((d) => { w[d.id] = d.data(); });          // which Admin answered: kept apart, so that the one who asked never reads it
  list = s.docs.map((d) => Object.assign({ a: '', words: '', link: '' }, d.data(), w[d.id] ? { answeredBy: w[d.id].name, answeredAt: w[d.id].answered } : {}, { id: d.id })); if (!quiet) say(''); draw();
}
/** Read again right before saving, so two Admins never lose each other's answer. pub: what everyone reads ('gone' = nothing). */
async function save(x, set, pub) {
  const ref = F.doc(B.db, 'faq', x.id), want = Object.assign({}, x, set);
  await late(F.runTransaction(B.db, async (t) => {
    const s = await t.get(ref); if (!s.exists()) throw new Error('This question is not there any more. Press Load again.');
    if (same(s.data()) === same(want)) return;                                // it was saved, only the answer got lost
    if (same(s.data()) !== same(x)) throw new Error('Another Admin changed this question a moment ago. Copy what you typed, then press Load again.');
    const who = Object.assign({ by: B.me(), at: F.serverTimestamp() }, set.answeredBy ? { name: set.answeredBy, answered: F.serverTimestamp() } : {}), plain = Object.assign({}, set); delete plain.answeredBy; delete plain.answeredAt; t.set(F.doc(B.db, 'faqby', x.id), who, { merge: true });
    t.update(ref, plain); if (pub) t.set(F.doc(B.db, 'faqpub', x.id), Object.assign(pub === 'gone' ? { q: '', a: '', words: '', gone: true } : pub, { at: F.serverTimestamp() }));
  }));
  try { const p = JSON.parse(localStorage.getItem('slsci.faq.pub') || 'null'); if (p) { p.tried = 0; localStorage.setItem('slsci.faq.pub', JSON.stringify(p)); } } catch (e) { /* no storage */ }
}
async function run(bad, fn) {
  if (busy) return; busy = true; $('mlist').querySelectorAll('button').forEach((b) => { b.disabled = true; }); bad.textContent = '';
  try { await fn(); } catch (e) { bad.textContent = words(e); } finally { busy = false; $('mlist').querySelectorAll('button').forEach((b) => { b.disabled = false; }); }
}
/** The questions of the page itself, to link to. */
async function page() {
  if (S) return; const d = new DOMParser().parseFromString(await (await late(fetch('/guides/questions/'))).text(), 'text/html'), f = finder(d.getElementById('find'));
  fixed = [...d.querySelectorAll('details.ask')].map((e) => f.entry(e.querySelector('summary').textContent, e.querySelector('p').textContent, e.dataset.also, { id: e.id, title: e.querySelector('summary').textContent, a: e.querySelector('p').textContent })); S = f;
}
const official = () => list.filter((x) => x.state === 'official').map((x) => S.entry(x.q, x.a, x.words, { id: 'a-' + x.id, title: x.q, a: x.a }));

function card(x) {
  const li = el('li'); li.append(el('h3', x.q), el('p', (x.name ? 'From ' + x.name : 'No name') + ', ' + when(x.at), 'meta')); if (x.a) li.append(el('p', x.a, 'said')); if (x.answeredBy) li.append(el('p', 'Answered by ' + x.answeredBy + ', ' + when(x.answeredAt), 'meta')); if (x.link) li.append(el('p', 'Linked to an answer that was already there', 'meta'));
  const row = el('div', '', 'row');
  if (x.state === 'closed') { const bad = el('p', '', 'bad'), b = el('button', 'Open it again', 'line'); b.onclick = () => run(bad, async () => { await save(x, { state: x.a && !x.link ? 'check' : 'asked', link: '', a: x.link ? '' : x.a }); await load(true); say('Opened again'); }); row.append(b); li.append(bad, row); return li; }
  const b = el('button', x.state === 'asked' ? 'Answer' : 'Open'); b.onclick = () => { open = x.id; sure = ''; say(''); draw(); const t = $('fa'); if (t) { t.focus({ preventScroll: true }); t.closest('li').scrollIntoView({ block: 'start' }); } }; row.append(b); li.append(row); return li;
}
function form(x) {
  const bad = el('p', '', 'bad'), li = el('li'), field = (id, label, tag, v, max, rows) => { const l = el('label', label), i = el(tag); l.htmlFor = i.id = id; i.maxLength = max; if (rows) i.rows = rows; else i.autocomplete = 'off'; i.value = v || ''; i.oninput = () => { bad.textContent = ''; }; li.append(l, i); return i; };
  li.append(el('p', (x.name ? 'From ' + x.name : 'No name') + ', ' + when(x.at), 'meta'));
  const q = field('fq', 'Question', 'textarea', x.q, 300, 2), a = field('fa', 'Answer', 'textarea', x.a, 1500, 5), w = field('fw', 'Other words people may search for (you can leave this empty)', 'input', x.words, 200), row = el('div', '', 'row'), links = el('div'); bad.setAttribute('role', 'alert');
  const now = (need) => { const v = { q: q.value.trim(), a: a.value.trim(), words: w.value.trim() }; if (v.q.length < 5) throw new Error('The question is empty.'); if (need && !v.a) throw new Error('Write the answer first.'); return v; };
  const mark = (v) => (v.a && v.a !== x.a ? { answeredBy: me.name || me.email, answeredAt: F.serverTimestamp() } : {});
  const done = async (t) => { open = ''; await load(true); say(t); };
  const button = (key, label, cls, fn) => { const b = el('button', label, cls), first = 'Really? ' + label; b.onclick = () => { if (key && sure !== key) { sure = key; row.querySelectorAll('button').forEach((o) => { o.textContent = o.dataset.t; }); b.textContent = first; return; } sure = ''; b.textContent = label; run(bad, fn); }; b.dataset.t = label; row.append(b); return b; };
  if (x.state === 'official') button('', 'Save the change', '', async () => { const v = now(true); await save(x, Object.assign({}, v, mark(v)), v); await done('Saved. Everyone sees the new words.'); });
  else {
    button('', 'Save under To check', x.state === 'asked' ? '' : 'line', async () => { const v = now(true); await save(x, Object.assign({ state: 'check' }, v, mark(v))); await done('Saved under To check'); });
    button('yes', 'Make it official', x.state === 'asked' ? 'line' : '', async () => { const v = now(true); await save(x, Object.assign({ state: 'official', link: '' }, v, mark(v)), v); await done('Official. Everyone can read it now.'); });
    button('', 'It was already answered', 'line', async () => { await page(); link(x, links, bad, done); });
  }
  if (x.state === 'official') button('back', 'Take it back', 'line', async () => { const v = now(true); await save(x, Object.assign({ state: 'check' }, v, mark(v)), 'gone'); await done('Taken back. It is under To check now.'); });
  button('close', 'Close it', 'line', async () => { const v = now(); await save(x, Object.assign({ state: 'closed' }, v, mark(v)), x.state === 'official' ? 'gone' : null); await done('Closed'); });
  const no = el('button', 'Cancel', 'line'); no.onclick = () => { open = ''; sure = ''; draw(); }; row.append(no); li.append(bad, row, links); return li;
}
/** Instead of a new answer: the one that is there. The one who asked gets to see it. */
function link(x, out, bad, done) {
  const l = el('label', 'Which answer is it? Search by a word'), i = el('input'), r = el('div'); l.htmlFor = i.id = 'fl'; i.type = 'search'; i.autocomplete = 'off'; out.replaceChildren(l, i, r); const all = official().concat(fixed);
  const show = () => { const hits = S.near(all, i.value || x.q, 8); r.replaceChildren(...(hits.length ? hits.map((h) => { const b = el('button', h.title, 'line pick'); b.onclick = () => run(bad, async () => { await save(x, { state: 'closed', link: h.id, a: h.a, answeredBy: me.name || me.email, answeredAt: F.serverTimestamp() }); await done('Linked. The one who asked now sees that answer.'); }); return b; }) : [el('p', 'Nothing found. Try another word.')])); };
  i.oninput = show; show(); i.focus();
}
function draw() {
  $('mall').hidden = false; $('mwhat').textContent = TABS.find((t) => t[0] === tab)[2];
  $('mtabs').replaceChildren(...TABS.map(([k, t]) => { const b = el('button', t + ' (' + list.filter((x) => x.state === k).length + ')'); b.setAttribute('aria-pressed', String(k === tab)); b.onclick = () => { if (busy) return; tab = k; open = ''; sure = ''; say(''); draw(); }; return b; }));
  const l = list.filter((x) => x.state === tab); $('mlist').replaceChildren(...(l.length ? l.map((x) => (x.id === open ? form(x) : card(x))) : [el('p', 'Nothing here.')]));
}
async function start() {
  if (open) return;                                                           // someone is typing
  try {
    const w = await who(); if (w.state !== 'yes') return say(w.state === 'out' ? '' : w.text || 'This page needs internet.', true);
    if (!w.manage) return say('Only Admins can open this page. Ask an Admin if you should be one.', true);
    B = await bridge(); F = await import('/sinulog-duty/lib/fb/firebase-firestore.js'); me = w; await load();
    if (off) off(); off = B.auth.onAuthStateChanged((u) => { if (!u || String(u.email).toLowerCase() !== w.email) { list = []; open = ''; $('mlist').replaceChildren(); $('mall').hidden = true; } });
  } catch (e) { say('Not loaded. ' + (e.code === 'permission-denied' ? 'This account is not an Admin.' : 'Check the internet, then press Check again.'), true); $('mall').hidden = !list.length; if (!list.length) again(); }
}
function again() { const b = el('button', 'Check again', 'line'); b.onclick = () => { b.remove(); start(); }; $('mbad').after(b); }
$('magain').onclick = () => { open = ''; load().catch((e) => say('Not loaded. Check the internet, then try again.', true)); };
addEventListener('site-in', start); if (window.siteIn) start();
