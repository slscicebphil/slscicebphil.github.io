/* account.js: Your account. Says who is signed in and what that account may open. */
import { who, signIn, signOut } from './door.js';
const $ = (id) => document.getElementById(id);
async function show() {
  $('say').textContent = 'Checking…'; $('bad').textContent = ''; ['in', 'out', 'other', 'again', 'may'].forEach((x) => { $(x).hidden = true; });
  const w = await who();
  $('say').textContent = w.state === 'out' ? 'Nobody is signed in on this device.' : w.email ? 'Signed in as ' + (w.name ? w.name + ' (' + w.email + ')' : w.email) : 'Not checked yet.';
  $('bad').textContent = w.text || ''; $('in').hidden = w.state !== 'out'; $('out').hidden = w.state === 'out' || !w.email; $('other').hidden = $('out').hidden; $('again').hidden = !w.text;
  $('may').hidden = w.state !== 'yes'; $('boss').hidden = !w.manage;
}
const run = (id, fn) => { $(id).onclick = async () => { $(id).disabled = true; $('bad').textContent = ''; try { await fn(); await show(); } catch (e) { $('bad').textContent = e.message || 'That did not work. Try again.'; } $(id).disabled = false; }; };
run('in', signIn); run('other', signIn); run('out', signOut); run('again', async () => {});
show();
