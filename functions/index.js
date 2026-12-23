// Cloud Functions entry point: one function called "api" that answers {action, data}.
import fs from 'node:fs';
import { initializeApp } from 'firebase-admin/app'; import { onCall, HttpsError } from 'firebase-functions/https'; import * as logger from 'firebase-functions/logger';
import { getReferee } from './boot.js'; import { RefError, httpOf } from './referee/errors.js';

const S = JSON.parse(fs.readFileSync(new URL('./settings.json', import.meta.url), 'utf8'));
initializeApp();

export const api = onCall({ region: S.region, minInstances: S.minInstances, maxInstances: S.maxInstances, concurrency: S.concurrency, memory: S.memory, timeoutSeconds: S.timeoutSeconds, cors: true, invoker: 'public' }, async req => {
  const { action, data } = req.data && typeof req.data === 'object' ? req.data : {};
  try { return await getReferee().handle(req.auth?.uid, action, data); } catch (e) {
    if (e instanceof RefError) throw new HttpsError(httpOf(e.code)[0], e.message, { code: e.code, ...(e.details || {}) });
    logger.error('referee error', { action, error: String(e && e.stack || e) }); throw new HttpsError('internal', 'Something went wrong in the mine. Please try again.', { code: 'internal' });
  }
});
