import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { RoomView, ServerMessage, Session } from '@battlecon/protocol';
import { clearSession, messageId, pendingKey, readSession, RoomConnection, saveSession } from './transport.js';
import type { PendingChoice, SocketLike, StorageLike } from './transport.js';

class MemoryStorage implements StorageLike {
  values = new Map<string, string>();
  getItem(key: string): string | null { return this.values.get(key) ?? null; }
  setItem(key: string, value: string): void { this.values.set(key, value); }
  removeItem(key: string): void { this.values.delete(key); }
}
class FakeSocket implements SocketLike {
  readyState = 0;
  onopen: SocketLike['onopen'] = null;
  onmessage: SocketLike['onmessage'] = null;
  onclose: SocketLike['onclose'] = null;
  onerror: SocketLike['onerror'] = null;
  sent: unknown[] = [];
  open(): void { this.readyState = 1; this.onopen?.(); }
  message(value: ServerMessage): void { this.onmessage?.({ data: JSON.stringify(value) }); }
  cut(code = 1006): void { this.readyState = 3; this.onclose?.({ code }); }
  send(value: string): void { if (this.readyState !== 1) throw new Error('socket closed'); this.sent.push(JSON.parse(value)); }
  close(): void { this.cut(1000); }
}
const session: Session = { roomId: 'ABCDEFGH', playerId: 'p1', token: 'secret-seat-token' };
const state = (): Extract<ServerMessage, { type: 'room.state' }> => ({ type: 'room.state', view: {
  roomId: session.roomId, you: session.playerId, phase: 'lobby', revision: 1, seats: { p1: null, p2: null }, selection: null,
  catalog: { fighters: {}, cards: {}, components: {}, effectLabels: {} }, match: null,
} satisfies RoomView });
const command: PendingChoice = { type: 'choice.submit', requestId: 'request-one', commandId: 'command-one', promptId: 'prompt-one', answer: 'opaque-choice' };

function fixture(storage = new MemoryStorage()) {
  const sockets: FakeSocket[] = [];
  const callbacks = { view: vi.fn(), status: vi.fn(), pending: vi.fn(), error: vi.fn(), ack: vi.fn() };
  const client = new RoomConnection(session, callbacks, { storage, url: 'ws://test/ws', socketFactory: () => {
    const socket = new FakeSocket(); sockets.push(socket); return socket;
  } });
  return { storage, sockets, callbacks, client };
}
beforeEach(() => vi.useFakeTimers());
afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

describe('浏览器座位连接与命令恢复', () => {
  it('每个标签页独立保存座位，清除一席不影响另一席', () => {
    const first = new MemoryStorage(); const second = new MemoryStorage();
    const other: Session = { ...session, playerId: 'p2', token: 'other-token' };
    saveSession(first, session); saveSession(second, other);
    expect(readSession(first)).toEqual(session); expect(readSession(second)).toEqual(other);
    clearSession(first, session);
    expect(readSession(first)).toBeNull(); expect(readSession(second)).toEqual(other);
    first.setItem('battlecon.session.v1', '{bad json'); expect(readSession(first)).toBeNull();
  });

  it('先认证再发送；收到state不清除未ack命令，重连后以原ID重发', () => {
    const { client, sockets, storage, callbacks } = fixture();
    client.start(); const first = sockets[0]!; first.open();
    expect(first.sent).toEqual([{ type: 'session.attach', roomId: session.roomId, token: session.token }]);
    first.message(state()); expect(client.send(command)).toBe(true);
    expect(storage.getItem(pendingKey(session))).toBe(JSON.stringify(command));
    first.message(state());
    expect(storage.getItem(pendingKey(session))).not.toBeNull();
    expect(first.sent).toHaveLength(2);
    first.cut(); vi.advanceTimersByTime(500);
    const second = sockets[1]!; second.open(); expect(second.sent).toHaveLength(1);
    second.message(state()); expect(second.sent[1]).toEqual(command);
    second.message(state()); expect(second.sent).toHaveLength(2);
    second.message({ type: 'ack', requestId: command.requestId, ok: true });
    expect(storage.getItem(pendingKey(session))).toBeNull();
    expect(callbacks.pending).toHaveBeenLastCalledWith(null);
    client.stop();
  });

  it('刷新页面后从存储恢复未ack命令；失败ack清除等待并回报中文错误', () => {
    const first = fixture(); first.client.start(); first.sockets[0]!.open(); first.sockets[0]!.message(state());
    first.client.send(command); first.client.stop();
    const resumed = fixture(first.storage); resumed.client.start();
    expect(resumed.callbacks.pending).toHaveBeenCalledWith(command);
    resumed.sockets[0]!.open(); expect(resumed.sockets[0]!.sent).toHaveLength(1);
    resumed.sockets[0]!.message(state()); expect(resumed.sockets[0]!.sent[1]).toEqual(command);
    resumed.sockets[0]!.message({ type: 'ack', requestId: command.requestId, ok: false, error: { code: 'stale_or_foreign_prompt', message: '这个选择已经结束，请重新选择。' } });
    expect(first.storage.getItem(pendingKey(session))).toBeNull();
    expect(resumed.callbacks.error).toHaveBeenCalledWith('这个选择已经结束，请重新选择。', 'stale_or_foreign_prompt');
    expect(resumed.client.send({ ...command, requestId: 'new-request', commandId: 'new-command' })).toBe(true);
    resumed.client.stop();
  });

  it('一个未确认选择期间禁止发送第二个选择；不误清除其他请求的ack', () => {
    const { client, sockets, storage } = fixture(); client.start(); sockets[0]!.open(); sockets[0]!.message(state());
    expect(client.send(command)).toBe(true);
    expect(client.send({ ...command, commandId: 'second' })).toBe(false);
    sockets[0]!.message({ type: 'ack', requestId: 'unrelated', ok: true });
    expect(storage.getItem(pendingKey(session))).not.toBeNull(); client.stop();
  });

  it.each([
    ['损坏JSON', '{bad json'],
    ['空标识', JSON.stringify({ ...command, commandId: '' })],
    ['超长标识', JSON.stringify({ ...command, commandId: 'x'.repeat(201) })],
    ['超长答案', JSON.stringify({ ...command, answer: 'x'.repeat(2001) })],
    ['额外字段', JSON.stringify({ ...command, player: 'p2' })],
    ['其他请求类型', JSON.stringify({ type: 'room.unready', requestId: 'unready' })],
  ])('丢弃无效待确认存储：%s，不重发也不阻塞新选择', (_label, saved) => {
    const storage = new MemoryStorage(); storage.setItem(pendingKey(session), saved);
    const { client, sockets, callbacks } = fixture(storage);
    expect(storage.getItem(pendingKey(session))).toBeNull();
    client.start(); expect(callbacks.pending).toHaveBeenLastCalledWith(null);
    sockets[0]!.open(); sockets[0]!.message(state()); sockets[0]!.message(state());
    expect(sockets[0]!.sent).toEqual([{ type: 'session.attach', roomId: session.roomId, token: session.token }]);
    expect(client.send(command)).toBe(true);
    client.stop();
  });

  it('没有randomUUID时使用浏览器加密随机字节生成命令标识', () => {
    const getRandomValues = vi.fn((bytes: Uint8Array) => { bytes.forEach((_byte, index) => { bytes[index] = index; }); return bytes; });
    vi.stubGlobal('crypto', { getRandomValues });
    expect(messageId('command')).toBe('command:000102030405060708090a0b0c0d0e0f');
    expect(getRandomValues).toHaveBeenCalledOnce();
  });

  it('4001停止自动重连，仅显式操作才能重新连接', () => {
    const { client, sockets, callbacks } = fixture(); client.start(); sockets[0]!.open(); sockets[0]!.message(state());
    sockets[0]!.cut(4001); vi.advanceTimersByTime(60_000);
    expect(sockets).toHaveLength(1); expect(callbacks.status).toHaveBeenLastCalledWith('superseded');
    client.reconnect(); expect(sockets).toHaveLength(2); client.stop();
  });

  it.each(['unknown_room', 'invalid_session'])('失效凭证或房间 %s 停止重连', code => {
    const { client, sockets, callbacks } = fixture(); client.start(); sockets[0]!.open();
    sockets[0]!.message({ type: 'error', code, message: '请重新创建房间。' });
    vi.advanceTimersByTime(60_000); expect(sockets).toHaveLength(1);
    expect(callbacks.status).toHaveBeenLastCalledWith('expired');
  });

  it('重连退避最多8秒，停止后取消重试', () => {
    const sockets: FakeSocket[] = []; const callbacks = { view: vi.fn(), status: vi.fn(), pending: vi.fn(), error: vi.fn() };
    const client = new RoomConnection(session, callbacks, { storage: new MemoryStorage(), url: 'ws://test', socketFactory: () => { const socket = new FakeSocket(); sockets.push(socket); return socket; } });
    client.start();
    for (const delay of [500, 1000, 2000, 4000, 8000, 8000]) {
      const count = sockets.length; sockets.at(-1)!.cut();
      vi.advanceTimersByTime(delay - 1); expect(sockets).toHaveLength(count);
      vi.advanceTimersByTime(1); expect(sockets).toHaveLength(count + 1);
    }
    sockets.at(-1)!.cut(); client.stop(); vi.advanceTimersByTime(8000); expect(sockets).toHaveLength(7);
  });
});
