import Fastify, { LogController } from 'fastify';
import websocket from '@fastify/websocket';
import fastifyStatic from '@fastify/static';
import { stat } from 'node:fs/promises';
import { join, resolve } from 'node:path';
import { loadWarRuleset } from '@battlecon/rulesets';
import { parseClientMessage } from '@battlecon/protocol';
import type { ServerMessage } from '@battlecon/protocol';
import { buildPublicCatalog } from './catalog.js';
import { RoomError, RoomStore } from './rooms.js';
import type { BoundSeat } from './rooms.js';

export interface ServerOptions { repositoryRoot: string; webRoot?: string; logger?: boolean }
const permittedDevelopmentOrigins = new Set(['http://localhost:5173', 'http://127.0.0.1:5173']);

export async function createServer(options: ServerOptions) {
  const loaded = await loadWarRuleset(options.repositoryRoot);
  if (!loaded.ruleset) throw new Error('规则包来源验证失败，服务器未启动。');
  const rooms = new RoomStore(loaded.ruleset, await buildPublicCatalog(options.repositoryRoot, loaded.ruleset));
  const app = Fastify({ logger: options.logger ?? false, logController: new LogController({ disableRequestLogging: true }), bodyLimit: 16 * 1024 });
  await app.register(websocket, { options: { maxPayload: 16 * 1024, perMessageDeflate: false } });

  app.setErrorHandler((error, _request, reply) => {
    if (error instanceof RoomError) return reply.code(error.statusCode).send({ error: { code: error.code, message: error.message } });
    const detail = error !== null && typeof error === 'object' ? error : {};
    const tooLarge = 'code' in detail && detail.code === 'FST_ERR_CTP_BODY_TOO_LARGE';
    const statusCode = 'statusCode' in detail && typeof detail.statusCode === 'number' && Number.isInteger(detail.statusCode)
      && detail.statusCode >= 400 && detail.statusCode < 500 ? detail.statusCode : null;
    const badRequest = statusCode !== null;
    return reply.code(tooLarge ? 413 : statusCode ?? 500).send({ error: {
      code: tooLarge ? 'message_too_large' : badRequest ? 'invalid_request' : 'internal_error',
      message: tooLarge ? '请求内容过长。' : badRequest ? '请求格式不正确。' : '服务器无法处理该请求。',
    } });
  });
  app.get('/api/health', () => ({ ok: true }));
  const nameBody = (body: unknown): string => {
    if (!body || typeof body !== 'object' || Array.isArray(body) || Object.keys(body).length !== 1 || !Object.hasOwn(body, 'name') || typeof (body as { name?: unknown }).name !== 'string') {
      throw new RoomError('invalid_name', '请提供玩家名称。');
    }
    return (body as { name: string }).name;
  };
  app.post('/api/rooms', (request, reply) => {
    const session = rooms.create(nameBody(request.body));
    return reply.header('cache-control', 'no-store').code(201).send(session);
  });
  app.post<{ Params: { roomId: string } }>('/api/rooms/:roomId/join', (request, reply) => {
    const session = rooms.join(request.params.roomId, nameBody(request.body));
    return reply.header('cache-control', 'no-store').code(201).send(session);
  });
  app.get('/ws', {
    websocket: true,
    preValidation(request, reply, done) {
      const origin = request.headers.origin;
      const ownOrigin = `${request.protocol}://${request.headers.host}`;
      if (origin && origin !== ownOrigin && !permittedDevelopmentOrigins.has(origin)) {
        reply.code(403).send({ error: { code: 'invalid_origin', message: '该页面来源不允许连接房间。' } });
        return;
      }
      done();
    },
  }, (socket) => {
    let bound: BoundSeat | null = null;
    const authenticationTimeout = setTimeout(() => {
      rooms.send(socket, { type: 'error', code: 'authentication_timeout', message: '连接认证超时，请重新连接。' });
      socket.close(4003, '连接认证超时');
    }, 5000);
    authenticationTimeout.unref();
    const reject = (code: string, message: string, close?: number) => {
      rooms.send(socket, { type: 'error', code, message });
      if (close) socket.close(close, message);
    };
    socket.on('error', () => { /* No frame, token, or raw transport error is logged. */ });
    socket.on('close', () => {
      clearTimeout(authenticationTimeout);
      if (bound) rooms.detach(bound, socket);
    });
    socket.on('message', (raw, binary) => {
      if (socket.readyState !== 1) return;
      if (binary) { reject('invalid_message', '连接仅接受JSON文本消息。', 1003); return; }
      let message;
      try {
        const bytes = Buffer.isBuffer(raw) ? raw : Array.isArray(raw) ? Buffer.concat(raw) : Buffer.from(raw);
        message = parseClientMessage(JSON.parse(bytes.toString('utf8')));
      } catch { reject('invalid_message', '消息须为有效JSON。', 1008); return; }
      if (!message) { reject('invalid_message', '消息格式不正确。', 1008); return; }
      try {
        if (!bound) {
          if (message.type !== 'session.attach') { reject('authentication_required', '请先恢复房间座位。', 4003); return; }
          bound = rooms.authenticate(message.roomId, message.token);
          clearTimeout(authenticationTimeout);
          rooms.attach(bound, socket);
          return;
        }
        if (!rooms.isCurrent(bound, socket)) { socket.close(4001, '该座位已在另一连接中恢复'); return; }
        if (message.type === 'session.attach') { reject('already_attached', '该连接已经绑定座位。', 1008); return; }
        const reply = rooms.command(bound, message);
        rooms.broadcast(bound.roomId);
        rooms.send(socket, reply);
      } catch (error) {
        const problem = error instanceof RoomError ? error : new RoomError('internal_error', '服务器无法处理该消息。', 500);
        const response: ServerMessage = { type: 'error', code: problem.code, message: problem.message };
        rooms.send(socket, response);
        if (!bound) socket.close(4003, '座位认证失败');
      }
    });
  });

  const webRoot = resolve(options.webRoot ?? join(options.repositoryRoot, 'apps/web/dist'));
  let built = false;
  try { built = (await stat(join(webRoot, 'index.html'))).isFile(); } catch { /* API remains available before the frontend is built. */ }
  if (built) await app.register(fastifyStatic, { root: webRoot });
  app.setNotFoundHandler((_request, reply) => reply.code(404).send({ error: { code: 'not_found', message: built ? '请求的资源不存在。' : '网页尚未构建；API服务已启动。' } }));
  await app.ready();
  return app;
}
