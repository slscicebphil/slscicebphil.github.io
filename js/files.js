/*
 * files.js: the Files page. The links are NOT in this site's code: they are in the group's private database (Firebase), files/officers and files/maintainers.
 * The locks are its access rules: every approved officer reads the first list, only maintainers read the second one, and only maintainers change them.
 * A link here opens nothing by itself: Google still asks if that account may open the spreadsheet.
 */
import { bridge, who } from './door.js';
const $ = (id) => document.getElementById(id), LISTS = [['officers', 'For every officer'], ['maintainers', 'Maintainers only']];
let B, F, me, data = {}, edit = false, sure = '', busy = false;
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
const good = (u) => { try { const x = new URL(u); return x.protocol === 'https:' && !x.username; } catch (e) { return false; } };
const say = (t, bad) => { $('fsay').textContent = bad ? '' : t || ''; $('fbad').textContent = bad ? t : ''; };
const ref = (k) => F.doc(B.db, 'files', k), late = (p) => Promise.race([p, new Promise((_, no) => setTimeout(() => no(new Error('No answer. Check the internet, then try again.')), 15000))]);
const words = (e) => (e.code === 'permission-denied' ? 'This account may not open or change this list.' : e.code ? 'Not done. Check the internet, then try again.' : e.message);

async function load() {
  say('Loading…'); const mine = LISTS.filter(([k]) => k === 'officers' || me.manage);
  for (const [k] of mine) { const s = await late(F.getDocFromServer(ref(k))); data[k] = ((s.exists() && s.data().list) || []).filter((x) => x && good(x.u)); }
  say(''); draw();
}
/** change(list) gives the new list. Read again right before saving, so two maintainers never lose each other's change. */
async function save(k, change) {
  data[k] = await late(F.runTransaction(B.db, async (t) => { const s = await t.get(ref(k)), l = change(((s.exists() && s.data().list) || []).slice()); if (l.length > 60) throw new Error('60 links at most in one list.'); t.set(ref(k), { list: l, by: B.me(), srv: F.serverTimestamp() }); return l; }));
}
function draw() {
  const out = [];
  LISTS.forEach(([k, title]) => {
    if (!data[k]) return; out.push(el('h2', title)); if (!data[k].length) { out.push(el('p', me.manage ? 'Nothing here yet. Press Change the list, then Add a link.' : 'Nothing here yet.')); return; }
    const ul = el('ul', '', 'doors links');
    data[k].slice().sort((a, b) => a.t.localeCompare(b.t)).forEach((x) => {
      const li = el('li'), d = el('div'), h = el('h3', x.t); d.append(h); if (x.n) d.append(el('p', x.n)); li.append(d);
      if (edit) { const r = el('div', '', 'row'), c = el('button', 'Change', 'line'), z = el('button', sure === x.id ? 'Really remove?' : 'Remove', 'line'); c.onclick = () => form(k, x); z.onclick = () => (sure === x.id ? run(async () => { sure = ''; await save(k, (l) => l.filter((y) => y.id !== x.id)); say('Removed: ' + x.t); draw(); }) : ((sure = x.id), draw())); r.append(c, z); li.append(r); }
      else { const a = el('a', 'Open', 'btn'); a.href = x.u; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.setAttribute('aria-label', 'Open ' + x.t); li.append(a); }
      ul.append(li);
    });
    out.push(ul);
  });
  $('lists').replaceChildren(...out); $('tools').hidden = !me.manage; $('add').hidden = !edit; $('edit').textContent = edit ? 'Done' : 'Change the list';
}
async function run(fn) { if (busy) return; busy = true; try { await fn(); } catch (e) { const w = words(e); if ($('form').hidden) say(w, true); else $('xbad').textContent = w; } finally { busy = false; } }
function form(k, x) {
  const old = x || {}, f = $('form'); f.hidden = false; $('ft').textContent = x ? 'Change a link' : 'Add a link'; $('xt').value = old.t || ''; $('xn').value = old.n || ''; $('xu').value = old.u || ''; $('xk').value = k || 'maintainers'; $('xbad').textContent = ''; $('xt').focus(); f.scrollIntoView({ block: 'center' });
  $('xno').onclick = () => { f.hidden = true; };
  $('xok').onclick = () => run(async () => {
    const v = { id: old.id || 'F' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), t: $('xt').value.trim().slice(0, 80), n: $('xn').value.trim().slice(0, 200), u: $('xu').value.trim() }, to = $('xk').value;
    if (!v.t) throw new Error('Give it a name first.'); if (!good(v.u)) throw new Error('Paste the whole link. It starts with https://');
    // To another list: added there first, then taken off here. If the signal is lost in between, it is in both, never in none.
    await save(to, (l) => l.filter((y) => y.id !== v.id).concat(v)); if (k && k !== to) await save(k, (l) => l.filter((y) => y.id !== v.id)); f.hidden = true; say('Saved: ' + v.t); draw();
  });
}
async function start() {
  try {
    const w = await who(); if (w.state !== 'yes') return say(w.state === 'out' ? '' : w.text || 'The links need internet.', true);
    B = await bridge(); F = await import('/sinulog-duty/lib/fb/firebase-firestore.js'); me = w; data = {}; await load();
    B.auth.onAuthStateChanged((u) => { if (!u || String(u.email).toLowerCase() !== w.email) { data = {}; $('lists').replaceChildren(); $('tools').hidden = true; $('form').hidden = true; } });
  } catch (e) { say(words(e), true); }
}
$('edit').onclick = () => { edit = !edit; sure = ''; $('form').hidden = true; draw(); }; $('add').onclick = () => form(); $('fagain').onclick = () => run(start);
start(); $('win').addEventListener('click', () => { const t = setInterval(() => { if (!$('inside').hidden) { clearInterval(t); start(); } }, 300); setTimeout(() => clearInterval(t), 120000); });
