/**
 * countdown.js: the line at the very top of every page before the first duty day. Decided by Fritz, 2 Jan 2027.
 *   Officers' pages: until practice ends (6 PM on the day before duty), what is cleared then, and after that if everything is ready.
 *   Pages for everyone (body data-count="all"): only the days until the first duty day.
 * It only shows words. The clearing and the final check are in lib/auto-ready.js, and the practice lock is in firestore.rules.
 * The date: the duty days this device knows, else worked out (ten days before the third Sunday of January), so nothing is typed here each year.
 * The scanner and the dashboard put these words in their own orange bar (#practice-bar). Every other page gets a bar as its first line.
 * The website has a copy of this file (js/countdown.js). To take it out: the script tags, and the lines with dutyCountdown in tools/practice.js.
 */
(function () {
  const H = 3600000, D = 24 * H, AT = (day, h) => Date.parse(day + 'T' + String(h).padStart(2, '0') + ':00:00+08:00'), SHOW = 30;      // not earlier than 30 days before
  const calc = (now) => { const y = +new Date(now + 8 * H).toISOString().slice(0, 4), one = (n) => { const w = new Date(Date.UTC(n, 0, 1)).getUTCDay(), sun = 15 + ((7 - w) % 7); return new Date(Date.UTC(n, 0, sun - 10)).toISOString().slice(0, 10); }; return now < AT(one(y), 15) ? one(y) : one(y + 1); };
  let given = null;
  /** { first: '2027-01-07', ready: { at, n, bad } or null }, from the page or from what the scanner or the dashboard kept. */
  const info = (now) => { if (given && given.first) return given; for (const k of ['duty.dash.duty', 'duty.scan.duty']) { try { const d = JSON.parse(localStorage.getItem(k) || 'null'); if (d && d.first && now < AT(d.first, 15)) return { first: d.first, ready: d.ready || null }; } catch (e) { /* no storage */ } } return { first: calc(now), ready: null }; };
  const n = (x, w) => x + ' ' + w + (x === 1 ? '' : 's'), left = (ms) => { const m = Math.max(1, Math.ceil(ms / 60000)), d = Math.floor(m / 1440), h = Math.floor((m % 1440) / 60), r = m % 60; return d ? n(d, 'day') + (h ? ' ' + n(h, 'hour') : '') : h ? n(h, 'hour') + (r ? ' ' + n(r, 'minute') : '') : n(r, 'minute'); };
  const name = (day) => new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', weekday: 'long', day: 'numeric', month: 'long' }).format(new Date(day + 'T00:00:00Z')).replace(',', '');
  const before = (day) => new Date(Date.parse(day + 'T00:00:00Z') - D).toISOString().slice(0, 10), lockAt = (first) => AT(before(first), 18);
  /** { kind: 'count' | 'closed' | 'ready' | 'look' | 'today', text, short } or null. x = { first, ready }. */
  function words(now, all, x) {
    x = x || info(now); const start = AT(x.first, 0), lock = lockAt(x.first), r = x.ready; if (now < start - SHOW * D || now >= AT(x.first, 15)) return null;
    if (now >= start) return { kind: 'today', text: all ? 'The Tour of Duty starts today.' : 'Today is the first duty day. Every scan is real now.', short: '' };
    if (all) { const d = Math.round((AT(x.first, 0) - AT(new Date(now + 8 * H).toISOString().slice(0, 10), 0)) / D); return { kind: 'count', text: 'First duty day ' + (d === 1 ? 'tomorrow' : 'in ' + n(d, 'day')) + ': ' + name(x.first) + '.', short: '' }; }
    if (now < lock) { const t = 'Practice ends in ' + left(lock - now) + ' (' + name(before(x.first)) + ', 6 PM). '; return { kind: 'count', text: t + 'Then all practice scans and practice patients are cleared, and the app gets ready for duty.', short: t + 'Then everything practice is cleared.' }; }
    if (r && r.at >= lock) return r.bad ? { kind: 'look', text: 'Practice is closed' + (r.kept ? '. ' : ' and cleared. ') + 'The final check found ' + n(r.bad, 'thing') + ' to look at. Admins: open the Admin page, Get ready for duty.', short: '' } : { kind: 'ready', text: 'Ready for duty. Practice is cleared and the final check passed. Real scans start at midnight.', short: '' };
    return { kind: 'closed', text: 'Practice is closed. The app clears it and does the final check as soon as an Admin has the app open.', short: '' };
  }
  const LOOK = { count: ['#f78c1e', '#1b1b1b'], closed: ['#f78c1e', '#1b1b1b'], look: ['#8E0E17', '#fff'], ready: ['#1B7F4B', '#fff'], today: ['#1B7F4B', '#fff'] };
  let bar = null;
  function draw() {
    const b = document.body; if (!b || /\/(scanner|dashboard)\//.test(location.pathname) || window.self !== window.top) return; const w = words(Date.now(), b.dataset.count === 'all');
    if (!w) { if (bar) bar.remove(); bar = null; return; } if (!bar) { bar = document.createElement('div'); bar.id = 'countdown'; bar.setAttribute('role', 'note'); b.prepend(bar); }
    const [bg, fg] = LOOK[w.kind]; bar.style.cssText = 'position:relative;z-index:1;padding:9px 16px;text-align:center;font-weight:700;font-size:15px;line-height:1.35;background:' + bg + ';color:' + fg; if (bar.textContent !== w.text) bar.textContent = w.text;
  }
  window.dutyCountdown = { words: (x, now) => words(now || Date.now(), false, x && x.first ? { first: x.first, ready: x.ready || null } : null), locked: (x, now) => { now = now || Date.now(); const f = x && x.first ? x.first : info(now).first; return now >= lockAt(f) && now < AT(f, 0); }, set(x) { given = x; draw(); } };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', draw); draw(); setInterval(draw, 20000);
})();
