// Every error that reaches the screen has a short code and a plain English message.
export class NetError extends Error { constructor(code, message, details) { super(message); this.name = 'NetError'; this.code = code; if (details) this.details = details; } }
const AUTH = {
  'email-already-in-use': ['email-in-use', 'This email already has an account. Try signing in instead.'],
  'credential-already-in-use': ['email-in-use', 'This email already has an account. Try signing in instead.'],
  'invalid-email': ['bad-email', 'That email address does not look right.'], 'missing-email': ['bad-email', 'Please type your email address.'],
  'weak-password': ['weak-password', 'Please choose a longer password (at least 6 characters).'], 'password-does-not-meet-requirements': ['weak-password', 'That password is too easy to guess. Mix letters, numbers and symbols.'],
  'missing-password': ['wrong-password', 'Please type your password.'], 'wrong-password': ['wrong-password', 'Email or password is not right. Please try again.'], 'invalid-credential': ['wrong-password', 'Email or password is not right. Please try again.'], 'invalid-login-credentials': ['wrong-password', 'Email or password is not right. Please try again.'],
  'user-not-found': ['wrong-password', 'Email or password is not right. Please try again.'], 'user-disabled': ['disabled', 'This account has been switched off.'],
  'too-many-requests': ['too-many-tries', 'Too many tries. Wait a few minutes, or reset your password.'], 'network-request-failed': ['offline', 'No connection. Check your internet and try again.'], timeout: ['offline', 'That took too long. Check your internet and try again.'],
  'operation-not-allowed': ['setup', 'This way of signing in is switched off. (Site owner: Firebase console → Authentication → Sign-in method → enable Email/Password and Anonymous.)'], 'admin-restricted-operation': ['setup', 'Guest multiplayer is switched off. (Site owner: Firebase console → Authentication → Sign-in method → enable Anonymous.)'],
  'configuration-not-found': ['setup', 'Sign-in is not set up yet. (Site owner: Firebase console → Authentication → Get started.)'], 'api-key-not-valid': ['setup', 'The Firebase settings are not right. (Site owner: check apiKey in public/config.js.)'], 'invalid-api-key': ['setup', 'The Firebase settings are not right. (Site owner: check apiKey in public/config.js.)'],
  'unauthorized-domain': ['setup', 'This website address is not on the allowed list. (Site owner: Firebase console → Authentication → Settings → Authorized domains.)'],
  'user-token-expired': ['signed-out', 'Please sign in again.'], 'requires-recent-login': ['signed-out', 'Please sign in again first.'], 'provider-already-linked': ['email-in-use', 'You are already signed in with an account.'],
};
export function friendly(e) {
  if (e instanceof NetError) return e; const raw = String((e && e.code) || ''), key = raw.replace(/^auth\//, '').replace(/^api-key-not-valid.*/, 'api-key-not-valid');
  if (raw.startsWith('auth/') && AUTH[key]) return new NetError(...AUTH[key]);
  if (/permission.?denied/i.test(raw + ' ' + (e && e.message))) return new NetError('denied', 'That is not allowed right now. Please reload the page and try again.');
  if (/network|offline|disconnect|timeout/i.test(raw + ' ' + (e && e.message))) return offline();
  const out = new NetError('unknown', 'Something went wrong. Please try again.'); out.cause = e; return out;
}
export const offline = () => new NetError('offline', 'No connection. Check your internet and try again.');
export const isDenied = e => /permission.?denied/i.test(String((e && e.code) || '') + ' ' + String((e && e.message) || ''));
/** Database calls wait for the network for ever; people should not have to. */
export function within(promise, ms = 9000, make = offline) { let t; return Promise.race([promise, new Promise((_, no) => { t = setTimeout(() => no(make()), ms); })]).finally(() => clearTimeout(t)); }
export const sleep = ms => new Promise(r => setTimeout(r, ms));
