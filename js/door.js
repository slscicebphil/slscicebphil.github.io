/*
 * door.js: the sign-in for the pages of this site that show private things (Logistics) or say who you are (Your account).
 * IT IS NOT THE LOCK. The lock is in Firebase: its access rules ask for an approved officer on every reading and saving. This file only asks
 * for the sign-in, and shows nothing until Firebase has said yes. It uses Sinulog Duty's own connection (/sinulog-duty/lib/bridge.js).
 * No password, key, email or name may ever be written in these files.
 */
const DUTY = '/sinulog-duty/lib/bridge.js';
let B = null;
export async function bridge() { return B || (B = await import(DUTY)); }
/** For the checks on a developer's own computer only: ?as=name. Everywhere else it is ignored by the bridge. */
const testAs = () => new URLSearchParams(location.search).get('as') || undefined;
export async function signIn() { const b = await bridge(); await b.signIn(testAs()); }
export async function signOut() { const b = await bridge(); await b.signOut(); }
/** { state: 'out' | 'no' | 'yes' | 'unknown', email, name, manage, text }. 'yes' only when Firebase answered so. */
export async function who() {
  let b; try { b = await bridge(); } catch (e) { B = null; return { state: 'unknown', text: 'This page needs internet for the sign-in. Connect, then press Try again.' }; }
  const u = await b.signedIn(); if (!u) return { state: 'out' };
  try { const a = await b.access(); return { state: 'yes', email: a.email, name: a.name, manage: a.manage }; }
  catch (e) { return e.code === 'NOT_OFFICER' ? { state: 'no', email: u.email, text: 'This account is not approved. Ask a maintainer to add ' + u.email + '.' } : { state: 'unknown', email: u.email, text: 'Your access could not be checked. ' + b.why(e) }; }
}
/** Calls fn once if someone signs out, or another account signs in, on any page of this browser. */
export async function onLeave(email, fn) {
  const b = await bridge(); let done = false;
  const off = b.auth.onAuthStateChanged((u) => { if (!done && String((u && u.email) || '').toLowerCase() !== email) { done = true; setTimeout(() => off(), 0); fn(); } });
  return () => { done = true; off(); };
}
