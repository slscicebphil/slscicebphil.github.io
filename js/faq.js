/*
 * faq.js: the questions that people ask on /guides/questions/, without an account. The screens are in questions.js. To take asking out: see README.md.
 *  - The answers that an Admin permitted (Firebase, faqpub) are read by anyone. Only what is new since the last time is asked for, at most every 10 minutes,
 *    without loading Firebase's own code, and kept on the device for no signal.
 *  - A question is kept on the device first, then sent (Firebase, faq). Only then this page loads Firebase and signs in without a name ("Anonymous sign-in").
 *    That is a connection of its own, named faq: an officer who is signed in on the same browser stays signed in.
 *  - The locks and the limits (5 a day for a device, 100 together) are in Firebase's access rules, not here.
 */
const LOCAL = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);          // checks on a developer's own computer use a pretend Firebase
const PUB = 'slsci.faq.pub', MINE = 'slsci.faq.mine', LIB = '/sinulog-duty/lib/', WAIT = 20000, EVERY = 600000, WEEK = 604800000;
export const LIMIT = 5;
const memory = {};                                                            // when the browser keeps nothing
const read = (k, none) => { try { const s = localStorage.getItem(k); if (s) return JSON.parse(s); } catch (e) { /* see memory */ } return memory[k] || none; };
const write = (k, v) => { memory[k] = v; try { localStorage.setItem(k, JSON.stringify(v)); delete memory[k]; return true; } catch (e) { return false; } };
const day = () => new Date(Date.now() + 28800000).toISOString().slice(0, 10);
const late = (p) => { let t; return Promise.race([p, new Promise((_, no) => { t = setTimeout(() => no(Object.assign(new Error('No answer'), { code: 'unavailable' })), WAIT); })]).finally(() => clearTimeout(t)); };
const config = async () => (LOCAL ? { apiKey: 'demo', projectId: 'demo-sinulog-duty', authDomain: 'demo.invalid' } : (await import(LIB + 'config.js')).FIREBASE);

// ---------- What everyone reads ----------
export function published() { const l = read(PUB, {}).list || {}; return Object.keys(l).map((id) => Object.assign({ id }, l[id])).sort((a, b) => (a.at < b.at ? 1 : -1)); }
/** True when something changed. It never fails: without internet the kept list stays. */
export async function refresh(now) {
  let p = read(PUB, {}); if (navigator.onLine === false || (!now && Date.now() - (p.tried || 0) < EVERY && Date.now() >= (p.tried || 0))) return false;
  const whole = !p.last || Date.now() - (p.whole || 0) > WEEK, c = await config().catch(() => null); if (!c) return false;
  p.tried = Date.now(); write(PUB, p);
  const q = { from: [{ collectionId: 'faqpub' }], orderBy: [{ field: { fieldPath: 'at' } }], limit: 300 };
  if (!whole) q.where = { fieldFilter: { field: { fieldPath: 'at' }, op: 'GREATER_THAN', value: { timestampValue: p.last } } };
  try {
    const r = await late(fetch((LOCAL ? 'http://127.0.0.1:8088' : 'https://firestore.googleapis.com') + '/v1/projects/' + c.projectId + '/databases/(default)/documents:runQuery?key=' + c.apiKey, { method: 'POST', body: JSON.stringify({ structuredQuery: q }) }));
    if (!r.ok) return false; const rows = (await late(r.json())).filter((x) => x.document), before = JSON.stringify(p.list || {}); p = read(PUB, {}); const list = whole ? {} : p.list || {};
    rows.forEach((x) => { const f = x.document.fields || {}, s = (k) => (f[k] && f[k].stringValue) || '', id = x.document.name.split('/').pop(), at = (f.at && f.at.timestampValue) || ''; if (at) p.last = at; if ((f.gone && f.gone.booleanValue) || !s('q') || !s('a')) delete list[id]; else list[id] = { q: s('q'), a: s('a'), w: s('words'), at }; });
    p.list = list; if (whole) p.whole = Date.now(); write(PUB, p); return JSON.stringify(list) !== before;
  } catch (e) { return false; }
}

// ---------- Your own questions, on this device ----------
export const mine = () => read(MINE, []);
const put = (x) => { const l = mine(), i = l.findIndex((y) => y.id === x.id); if (i < 0) return true; l[i] = Object.assign(l[i], x); return write(MINE, l); };
export const forget = (id) => write(MINE, mine().filter((x) => x.id !== id));
/** Keeps it here before anything is sent. False: this browser keeps nothing, so the page must stay open. */
export function keep(q, name) {
  const id = 'Q' + Date.now().toString(36) + [...crypto.getRandomValues(new Uint8Array(6))].map((n) => (n % 36).toString(36)).join('');
  return { id, kept: write(MINE, [{ id, q, name, at: Date.now(), sent: 0, why: '' }].concat(mine()).slice(0, 60)) };
}
let fb = null;
async function connect() {
  if (fb) return fb;
  const c = await config(), [A, U, F] = await Promise.all(['app', 'auth', 'firestore'].map((n) => import(LIB + 'fb/firebase-' + n + '.js')));
  const app = A.initializeApp(c, 'faq'), auth = U.initializeAuth(app, { persistence: [U.indexedDBLocalPersistence, U.browserLocalPersistence] }), db = F.initializeFirestore(app, { localCache: F.memoryLocalCache() });
  if (LOCAL) { U.connectAuthEmulator(auth, 'http://127.0.0.1:9099', { disableWarnings: true }); F.connectFirestoreEmulator(db, '127.0.0.1', 8088); }
  return (fb = { U, F, auth, db });
}
async function me() { const c = await connect(); await late(c.auth.authStateReady()); if (!c.auth.currentUser) await late(c.U.signInAnonymously(c.auth)); return c.auth.currentUser.uid; }
const there = async (id) => { try { return (await late(fb.F.getDocFromServer(fb.F.doc(fb.db, 'faq', id)))).exists(); } catch (e) { if (e.code === 'permission-denied') return false; throw e; } };
async function send(x) {
  const uid = await me(), { F, db } = fb;
  if (x.tried && await there(x.id)) return;                                   // it had arrived, only the answer was lost
  put({ id: x.id, tried: 1 });
  for (let i = 0; ; i++) {
    const d = day(), dev = F.doc(db, 'faqdev', uid), all = F.doc(db, 'faqday', d);
    try {
      return await late(F.runTransaction(db, async (t) => {
        const a = await t.get(dev), b = await t.get(all), n = a.exists() && a.data().day === d ? a.data().n : 0, m = b.exists() ? b.data().n : 0;
        if (n >= LIMIT) throw Object.assign(new Error('limit'), { code: 'device' }); if (m >= 100) throw Object.assign(new Error('limit'), { code: 'all' });
        t.set(F.doc(db, 'faq', x.id), { q: x.q, name: x.name, state: 'asked', uid, day: d, at: F.serverTimestamp() }); t.set(dev, { day: d, n: n + 1, last: x.id }); t.set(all, { n: m + 1, last: x.id });
      }));
    } catch (e) {
      if (/^(device|all|permission-denied)$/.test(e.code) && await there(x.id)) return;
      if (e.code !== 'permission-denied' || i >= 3) throw e;                   // somebody else asked at the same moment: count again
      await new Promise((r) => setTimeout(r, 300 + Math.random() * 900 * (i + 1)));
    }
  }
}
const reason = (e) => { const c = String((e && e.code) || ''); return c === 'device' || c === 'all' ? c : /operation-not-allowed|admin-restricted/.test(c) ? 'off' : /resource-exhausted|quota|too-many/.test(c) ? 'all' : /permission-denied/.test(c) ? 'no' : 'net'; };
let busy = false;
/** Sends what waits. tell() is called after each one. */
export async function flush(tell) {
  if (busy) return; busy = true; const done = new Set();
  try {
    for (let x; (x = mine().reverse().find((y) => !y.sent && !done.has(y.id)));) {
      done.add(x.id);
      if ((x.why === 'device' || x.why === 'all') && x.on === day()) continue;
      if (navigator.onLine === false) { put({ id: x.id, why: 'net' }); tell(); continue; }
      try { await send(x); put({ id: x.id, sent: Date.now(), state: 'asked', why: '' }); tell(); }
      catch (e) { const why = reason(e); put({ id: x.id, why, on: day() }); tell(); if (why !== 'no') break; }
    }
  } finally { busy = false; }
}
export const waits = () => mine().some((x) => !x.sent);
/** Asks if there is an answer to your own questions, at most every 10 minutes. */
let asked = 0;
export async function answers(tell, now) {
  const l = mine().filter((x) => x.sent).slice(0, 10); if (!l.length || navigator.onLine === false || (!now && Date.now() - asked < EVERY)) return true;
  asked = Date.now();
  try {
    await me(); for (const x of l) { try { const s = await late(fb.F.getDocFromServer(fb.F.doc(fb.db, 'faq', x.id))), v = s.data(); if (v) put({ id: x.id, state: v.state, a: v.state === 'official' || (v.state === 'closed' && v.link) ? v.a || '' : '', link: v.link || '' }); } catch (e) { if (e.code !== 'permission-denied') throw e; } }
    tell(); return true;
  } catch (e) { asked = 0; return false; }
}
