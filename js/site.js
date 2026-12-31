/*
 * site.js: on every page. It signs nobody in and reads no data.
 *  - The year and the dates, worked out from today, so nothing has to be changed each year. The baseline of every Tour of Duty: the third Sunday
 *    of January, the 10 days before it, and the Friday after (2027: 7 to 17 and 22 January). The same rule is in Sinulog Duty (lib/ready.js, lib/year.js).
 *    data-year = the year; data-tour = one line about the dates. The real duty days are in Sinulog Duty: if a year differs, change tour() here.
 *  - Keeps the site's own pages on the device, so it opens with no signal (sw.js).
 */
const today = new Date(Date.now() + 28800000).toISOString().slice(0, 10);          // the date in the Philippines
const YEAR = +today.slice(0, 4) + (+today.slice(5, 7) >= 7 ? 1 : 0);                 // from July on: the next one
function tour(year) { const d = (n) => new Date(Date.UTC(year, 0, n)).toISOString().slice(0, 10), sun = 15 + ((7 - new Date(Date.UTC(year, 0, 1)).getUTCDay()) % 7); return Array.from({ length: 11 }, (_, i) => d(sun - 10 + i)).concat(d(sun + 5)); }
const DAYS = tour(YEAR), next = DAYS.find((x) => x >= today);
const words = (day) => new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(day + 'T00:00:00Z')).replace(/^(\w+),? /, '$1, ');
document.querySelectorAll('[data-year]').forEach((e) => { e.textContent = YEAR; });
document.querySelectorAll('[data-tour]').forEach((e) => {
  e.textContent = !next ? 'The Tour of Duty ' + YEAR + ' is finished' : next === today ? 'The Tour of Duty is on' : (next === DAYS[0] ? 'First' : 'Next') + ' duty day: ' + words(next);
});
if ('serviceWorker' in navigator && window.isSecureContext) {
  navigator.serviceWorker.register('/sw.js', { scope: '/', updateViaCache: 'none' }).catch(() => { /* the site still works with internet */ });
}
