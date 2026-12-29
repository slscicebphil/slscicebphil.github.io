/*
 * site.js: on every page. It signs nobody in and reads no data.
 *  - TOUR: the only place with the dates of the Tour of Duty. Change it once a year (tools/build.py has the year in the words).
 *  - Keeps the site's own pages on the device, so it opens with no signal (sw.js).
 */
const TOUR = { year: 2027, first: '2027-01-07', last: '2027-01-22' };
const today = new Date(Date.now() + 28800000).toISOString().slice(0, 10);          // the date in the Philippines
const words = new Intl.DateTimeFormat('en-GB', { timeZone: 'UTC', weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }).format(new Date(TOUR.first + 'T00:00:00Z')).replace(/^(\w+) /, '$1, ');
document.querySelectorAll('[data-tour]').forEach((e) => {
  e.textContent = today < TOUR.first ? 'First duty day: ' + words : today <= TOUR.last ? 'The Tour of Duty is on' : 'The Tour of Duty ' + TOUR.year + ' is finished';
});
if ('serviceWorker' in navigator && window.isSecureContext) {
  navigator.serviceWorker.register('/sw.js', { scope: '/', updateViaCache: 'none' }).catch(() => { /* the site still works with internet */ });
}
