/* team.js: on the Sinulog page, for Admins: how many new questions wait for an answer. One small question to Firebase each time the page is opened. */
import { bridge } from './door.js';
const say = document.getElementById('qn');
async function count() {
  if (!window.siteIn || !window.siteIn.manage) return;
  try {
    const B = await bridge(), F = await import('/sinulog-duty/lib/fb/firebase-firestore.js'), n = (await F.getCountFromServer(F.query(F.collection(B.db, 'faq'), F.where('state', '==', 'asked')))).data().count;
    say.textContent = n ? n + (n === 1 ? ' new question' : ' new questions') : 'No new questions'; say.className = n ? 'badge' : '';
  } catch (e) { /* no internet: the words stay as they are */ }
}
addEventListener('site-in', count); count();
