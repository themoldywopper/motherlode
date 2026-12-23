// Used while no Firebase project is connected: guests can play, everything that needs a server says so.
import { NetError } from './errors.js';
const no = () => Promise.reject(new NetError('not-configured', 'Accounts and multiplayer are not connected yet. You can still play as a guest.')), noWatch = cb => { queueMicrotask(() => cb(null)); return () => {}; };
export const offlineBackend = () => ({
  mode: 'offline', auth: { onChange: noWatch, signUp: no, signIn: no, signOut: async () => {}, resetPassword: no, ensureGuest: no, get user() { return null; } },
  profile: { watch: noWatch, buy: no, equip: no, setName: no, recordDig: no, importGuest: no, history: async () => [], flush: async () => {} }, seen: { load: async () => new Set(), reserve: no }, report: no, board: { daily: no, submitDaily: no }, onConnection: cb => { queueMicrotask(() => cb(false)); return () => {}; },
  mp: { available: () => false, createRoom: no, joinRoom: no, leaveRoom: no, setTeam: no, addBot: no, removeBot: no, startRoom: no, queue: no, cancelQueue: async () => {}, onQueue: () => () => {}, watchRoom: noWatch, watchMatch: noWatch, submit: no, tick: no, rematch: no, leaveMatch: no, activeMatch: async () => null, serverNow: () => Date.now(), guestSeen: async () => 0 }, dispose: async () => {},
});
