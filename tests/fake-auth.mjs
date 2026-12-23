// Starts Google's own Firebase Auth emulator (it ships with firebase-tools and needs no Java).
import { createRequire } from 'node:module';
export async function startAuth({ port = 0, project = 'demo-motherlode' } = {}) {
  const { createApp } = createRequire(import.meta.url)('firebase-tools/lib/emulator/auth/server'); const app = await createApp(project);
  const server = await new Promise((ok, no) => { const s = app.listen(port, '127.0.0.1', () => ok(s)); s.once('error', no); }), p = server.address().port;
  return { port: p, url: `http://127.0.0.1:${p}`, oob: async () => (await (await fetch(`http://127.0.0.1:${p}/emulator/v1/projects/${project}/oobCodes`)).json()).oobCodes || [], close: () => new Promise(r => { server.closeAllConnections?.(); server.close(r); }) };
}
