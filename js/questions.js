/*
 * questions.js: the search box on /guides/questions/. It only hides and shows what is already on the page: nothing that is typed leaves the device.
 * Without this file every question can still be opened. The words are in tools/questions.txt.
 */
const box = document.getElementById('q'), told = document.getElementById('found'), none = document.getElementById('none');
const plain = (t) => t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f’'“”"]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
const SMALL = new Set('a an the i im am is are be do does did can could will would to of in on at for my me you your we it its and or if so what when where who why how there this that with'.split(' '));
const all = [...document.querySelectorAll('details.ask')].map((e) => ({ e, q: ' ' + plain(e.querySelector('summary').textContent), t: ' ' + plain(e.textContent + ' ' + (e.dataset.also || '')) }));
const groups = [...document.querySelectorAll('section.asks')];
function look() {
  const typed = plain(box.value).split(' ').filter(Boolean), words = typed.filter((w) => !SMALL.has(w)), w = words.length ? words : typed; let n = 0;
  // A word counts from its start: "time" finds "timed", but "in" does not find "Basilica".
  const hits = all.filter((x) => w.every((y) => x.t.includes(' ' + y)));
  all.forEach((x) => { const yes = hits.includes(x); x.e.hidden = !yes; x.e.open = yes && !!w.length && hits.length <= 3; if (yes) n++; });
  groups.forEach((g) => { g.hidden = !g.querySelector('details:not([hidden])'); });
  told.textContent = !w.length ? all.length + ' questions' : n === 1 ? '1 question found' : n + ' questions found'; none.hidden = n > 0;
}
box.oninput = look; document.getElementById('find').hidden = false; look();
