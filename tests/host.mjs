// One copy of the referee, exactly as it is deployed: HOST_KIND=function runs functions/index.js (the Cloud Function), =standalone runs functions/standalone.js.
import { createRequire } from 'node:module';
const kind = process.env.HOST_KIND; let port;
if (kind === 'function') {
  const { api } = await import('../functions/index.js'), express = createRequire(new URL('../functions/index.js', import.meta.url))('express'), app = express(); app.use(express.json()); app.all('/api', api);
  port = await new Promise(ok => { const s = app.listen(0, '127.0.0.1', () => ok(s.address().port)); });
} else { const { startServer } = await import('../functions/standalone.js'); port = (await startServer({ port: 0, host: '127.0.0.1' })).address().port; }
process.send({ port }); process.on('disconnect', () => process.exit(0));
