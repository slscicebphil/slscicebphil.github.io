/*
 * questions.js: /guides/questions/. The search, the answers that Admins permitted, and Ask a question.
 * The search only hides and shows what is on the page: what is typed there leaves the device only when someone presses Send.
 * Without this file every question of tools/questions.txt can still be opened.
 */
import { finder } from './search.js';
import * as Q from './faq.js';
const $ = (id) => document.getElementById(id), el = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
const S = finder($('find')), box = $('q'), about = (e) => S.entry(e.querySelector('summary').textContent, [...e.querySelectorAll('p')].map((p) => p.textContent).join(' '), e.dataset.also, { e });
const fixed = [...document.querySelectorAll('details.ask')].map(about); let all = fixed;

function look() {
  const typed = S.wordsOf(box.value); let hits = typed.length ? S.exact(all, box.value) : all, close = false;
  if (!hits.length && typed.length > 1) { hits = S.near(all, box.value); close = hits.length > 0; }
  all.forEach((x) => { const yes = hits.includes(x); x.e.hidden = !yes; x.e.open = yes && !!typed.length && !close && hits.length <= 3; });
  document.querySelectorAll('section.asks').forEach((g) => { g.hidden = !g.querySelector('details:not([hidden])'); });
  const n = hits.length; $('found').textContent = !typed.length ? all.length + ' questions' : close ? 'No answer has all your words. The closest:' : n === 1 ? '1 question found' : n + ' questions found'; $('none').hidden = n > 0;
}
function drawPub() {
  const sec = $('pub'), open = new Set([...sec.querySelectorAll('details[open]')].map((e) => e.id));
  const l = Q.published().map((x) => { const d = el('details', '', 'ask'); d.id = 'a-' + x.id; d.dataset.also = x.w || ''; d.append(el('summary', x.q), el('p', x.a, 'said'), el('p', 'Answered by a Sinulog Admin', 'by')); return d; });
  sec.replaceChildren(el('h2', 'Asked by volunteers'), ...l); all = l.map(about).concat(fixed); look(); if (!S.wordsOf(box.value).length) l.forEach((d) => { d.open = open.has(d.id); });
}
box.oninput = look; $('find').hidden = false; drawPub();

// ---------- Ask a question ----------
const text = $('aq'), WHY = {
  net: 'Kept on this device, not sent yet. It is sent by itself when you open this page with internet.',
  off: 'Kept on this device, not sent. Sending is turned off at the moment. Ask your Station Team Leader.',
  device: 'Kept on this device. You asked ' + Q.LIMIT + ' questions today, that is the most for one day. Open this page tomorrow and it is sent.',
  all: 'Kept on this device. We got very many questions today. Open this page tomorrow and it is sent.',
  no: 'Kept on this device, not sent. Check that the date and time of this device are right, then press Send now.',
};
function matches() {
  const l = text.value.trim().length > 2 ? S.near(all, text.value, 4) : [], ul = $('maybe');
  ul.replaceChildren(...l.map((x) => { const d = el('details', '', 'ask'); d.append(el('summary', x.e.querySelector('summary').textContent)); [...x.e.querySelectorAll('p')].forEach((p) => d.append(p.cloneNode(true))); return d; })); $('maybesay').hidden = ul.hidden = !l.length;
}
$('askopen').onclick = () => { $('askbox').hidden = false; $('find').classList.add('still'); $('asksaid').textContent = ''; if (!text.value && box.value.trim()) text.value = box.value.trim(); matches(); $('askbox').scrollIntoView({ block: 'start' }); text.focus({ preventScroll: true }); };
const shut = () => { $('askbox').hidden = true; $('find').classList.remove('still'); };          // still: while the form is open, the search does not cover it
$('askno').onclick = () => { text.value = ''; shut(); $('askopen').focus(); };
text.oninput = () => { $('askbad').textContent = ''; matches(); };
$('asksend').onclick = async () => {
  const q = text.value.replace(/\s+/g, ' ').trim(); if (q.length < 5) { $('askbad').textContent = 'Write your question first.'; text.focus(); return; }
  const k = Q.keep(q, $('an').value.replace(/\s+/g, ' ').trim()); text.value = ''; $('an').value = ''; matches(); shut(); box.value = ''; look();
  $('asksaid').textContent = k.kept ? '' : 'This browser keeps nothing. Leave this page open until your question says Sent.'; drawMine(); $('mine').scrollIntoView({ block: 'start' }); await Q.flush(drawMine);
};
function status(x) {
  if (!x.sent) return x.why ? WHY[x.why] : 'Sending…';
  if (x.state === 'official') return 'Answered by a Sinulog Admin'; if (x.state === 'closed') return x.a ? 'Answered by a Sinulog Admin' : 'Closed without an answer here. Ask your Station Team Leader.';
  return x.state === 'check' ? 'Sent. An Admin is working on the answer.' : 'Sent. An Admin will read it. Come back to this page on this device to see the answer.';
}
let sure = '';
function drawMine() {
  const l = Q.mine(), pub = {}; Q.published().forEach((x) => { pub[x.id] = x; }); $('mine').hidden = !l.length;
  $('mylist').replaceChildren(...l.map((x) => {
    const li = el('li'), row = el('div', '', 'row'), to = x.link && x.a && document.getElementById(x.link), a = x.state === 'official' && pub[x.id] ? pub[x.id].a : to ? to.querySelector('p').textContent : x.a; li.append(el('h3', x.q)); if (to) li.append(el('p', to.querySelector('summary').textContent, 'to')); if (a) li.append(el('p', a, 'said')); li.append(el('p', status(x), 'by'));
    if (!x.sent && x.why && x.why !== 'device' && x.why !== 'all') { const s = el('button', 'Send now', 'small'); s.onclick = async () => { s.disabled = true; s.textContent = 'Sending…'; await Q.flush(drawMine); drawMine(); }; row.append(s); }
    const f = el('button', sure === x.id ? 'Really remove?' : 'Remove from this device', 'small'); f.onclick = () => { if (sure === x.id) { sure = ''; Q.forget(x.id); } else sure = x.id; drawMine(); }; row.append(f); li.append(row); return li;
  }));
}
$('myagain').onclick = async () => { $('myagain').disabled = true; $('mysay').textContent = 'Looking…'; await Q.flush(drawMine); if (await Q.refresh(true)) drawPub(); $('mysay').textContent = await Q.answers(drawMine, true) && navigator.onLine !== false ? 'This is the newest.' : 'No internet. Try again later.'; drawMine(); $('myagain').disabled = false; };
async function round() { if (document.hidden) return; if (await Q.refresh()) drawPub(); if (Q.waits()) await Q.flush(drawMine); await Q.answers(drawMine); }
drawMine(); round(); addEventListener('online', round); document.addEventListener('visibilitychange', round); setInterval(round, 60000);
const at = location.hash.length > 1 && document.getElementById(decodeURIComponent(location.hash.slice(1))); if (at && at.tagName === 'DETAILS') { at.open = true; at.scrollIntoView({ block: 'center' }); }
