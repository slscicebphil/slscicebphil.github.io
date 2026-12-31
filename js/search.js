/*
 * search.js: finds questions by everyday words. Used by the questions page and by the page where Admins answer. It never sends anything anywhere.
 * The words that mean the same (~) and the small words (!) are in tools/questions.txt.
 */
export const plain = (t) => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f’'“”"]/g, '').replace(/[^a-z0-9]+/g, ' ').trim();
const SMALL = 'a an the i im am is are be do does did can could will would to of in on at for my me you your we our they it its and or if so what when where who why how there this that with have has'.split(' ');
const root = (w) => { const r = w.length > 4 ? w.replace(/(ing|ed|es|s)$/, '') : w; return r.length < 3 ? w : r.replace(/([bdgmnprt])\1$/, '$1'); };

/** from = the element with data-same and data-small. */
export function finder(from) {
  const small = new Set(SMALL.concat(((from && from.dataset.small) || '').split(' '))), same = {};
  ((from && from.dataset.same) || '').split('|').filter(Boolean).forEach((l) => { const [a, b] = l.split('=').map((x) => x.split(',').map(plain).filter(Boolean)); a.forEach((w) => { same[w] = b; }); });
  const entry = (q, a, more, extra) => Object.assign({ q: ' ' + plain(q), t: ' ' + plain(q + ' ' + a + ' ' + (more || '')) }, extra);
  const forms = (w) => [...new Set([w, root(w), ...(same[w] || []), ...(same[root(w)] || [])])];
  // A word counts from its start: "time" finds "timed", but "in" does not find "Basilica".
  const has = (text, w) => forms(w).some((f) => text.includes(' ' + f));
  const wordsOf = (typed) => { const all = plain(typed).split(' ').filter(Boolean), big = all.filter((w) => !small.has(w)); return [...new Set(big.length ? big : all)]; };
  /** Those with every word. */
  const exact = (list, typed) => { const w = wordsOf(typed); return list.filter((x) => w.every((y) => has(x.t, y))); };
  /** The closest ones, best first: a rare word counts more, and a word in the question counts more than one in the answer. */
  function near(list, typed, most) {
    const w = wordsOf(typed).filter((x) => x.length > 1).map((y) => { const n = list.filter((x) => has(x.t, y)).length; return { y, v: Math.log(1 + list.length / Math.max(1, n)) }; }), all = w.reduce((s, x) => s + x.v, 0);
    return list.map((x) => ({ x, v: w.reduce((s, y) => s + (has(x.q, y.y) ? 1.6 * y.v : has(x.t, y.y) ? y.v : 0), 0) })).filter((o) => o.v > 0 && o.v >= .3 * all).sort((a, b) => b.v - a.v).slice(0, most || 5).map((o) => o.x);
  }
  return { entry, exact, near, wordsOf };
}
