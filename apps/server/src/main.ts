import { fileURLToPath } from 'node:url';
import { createServer } from './server.js';

const repositoryRoot = process.env.BATTLECON_ROOT ?? fileURLToPath(new URL('../../../', import.meta.url));
const port = Number(process.env.PORT ?? '3000');
const host = process.env.HOST ?? '127.0.0.1';
if (!Number.isInteger(port) || port < 0 || port > 65535) throw new Error('PORT须为有效端口。');
const app = await createServer({ repositoryRoot, logger: true });
await app.listen({ port, host });
for (const signal of ['SIGINT', 'SIGTERM'] as const) process.once(signal, () => {
  void app.close().then(() => { process.exitCode = 0; });
});
