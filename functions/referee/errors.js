// Friendly errors that are safe to show to players.
export class RefError extends Error {
  constructor(code, message, details = null) { super(message); this.name = 'RefError'; this.code = code; this.details = details; }
}
export const fail = (code, message, details) => { throw new RefError(code, message, details); };
/** Our error code → HttpsError code (Cloud Functions) and HTTP status (standalone server). */
export const HTTP = {
  'bad-request': ['invalid-argument', 400], 'signed-out': ['unauthenticated', 401], 'not-in-match': ['permission-denied', 403], 'not-host': ['permission-denied', 403],
  'room-not-found': ['not-found', 404], 'match-not-found': ['not-found', 404], 'slow-down': ['resource-exhausted', 429], 'out-of-questions': ['failed-precondition', 409], internal: ['internal', 500],
};
export const httpOf = code => HTTP[code] || ['failed-precondition', 409];
