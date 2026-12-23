// Shared start-up for both ways of running the referee (Cloud Functions and standalone.js).
import { getDatabase } from 'firebase-admin/database';
import { createReferee } from './referee/referee.js'; import { adminStore } from './referee/store.js'; import { openLibrary } from './referee/library.js'; import { TIMING, FAST } from './referee/match.js';
let referee = null;
/** The short timers are for the automated tests only: they need an environment variable on the server, which players cannot set. */
export function getReferee() { return referee ||= createReferee({ store: adminStore(getDatabase()), library: openLibrary(), timing: process.env.MOTHERLODE_FAST === '1' ? FAST : TIMING }); }
