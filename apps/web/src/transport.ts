import type { ClientMessage, RoomView, ServerMessage, Session } from '@battlecon/protocol';
import { parseClientMessage } from '@battlecon/protocol';

export interface StorageLike { getItem(key: string): string | null; setItem(key: string, value: string): void; removeItem(key: string): void }
export interface SocketLike {
  readyState: number;
  onopen: (() => void) | null;
  onmessage: ((event: { data: string }) => void) | null;
  onclose: ((event: { code: number }) => void) | null;
  onerror: (() => void) | null;
  send(message: string): void;
  close(): void;
}
export type ConnectionStatus = 'connecting' | 'online' | 'reconnecting' | 'offline' | 'superseded' | 'expired';
export type PendingChoice = Extract<ClientMessage, { type: 'choice.submit' }>;
type Outgoing = Exclude<ClientMessage, { type: 'session.attach' }>;
const SESSION_KEY = 'battlecon.session.v1';
export const pendingKey = (session: Session): string => `battlecon.pending.${session.roomId}.${session.playerId}`;
const read = (storage: StorageLike, key: string): string | null => { try { return storage.getItem(key); } catch { return null; } };
const remove = (storage: StorageLike, key: string): void => { try { storage.removeItem(key); } catch { /* In-memory operation remains available. */ } };
const write = (storage: StorageLike, key: string, value: unknown): void => { try { storage.setItem(key, JSON.stringify(value)); } catch { /* Browser storage can be disabled. */ } };

export function readSession(storage: StorageLike): Session | null {
  try {
    const value = JSON.parse(read(storage, SESSION_KEY) ?? 'null') as Partial<Session> | null;
    return value && typeof value.roomId === 'string' && value.roomId.length > 0 && value.roomId.length <= 12 && typeof value.token === 'string'
      && value.token.length > 0 && value.token.length <= 200 && (value.playerId === 'p1' || value.playerId === 'p2') ? value as Session : null;
  } catch { return null; }
}
export function saveSession(storage: StorageLike, session: Session): void { write(storage, SESSION_KEY, session); }
export function clearSession(storage: StorageLike, session: Session | null): void {
  remove(storage, SESSION_KEY);
  if (session) remove(storage, pendingKey(session));
}
export function messageId(prefix: string): string {
  const random = globalThis.crypto;
  if (typeof random.randomUUID === 'function') return `${prefix}:${random.randomUUID()}`;
  const bytes = random.getRandomValues(new Uint8Array(16));
  return `${prefix}:${Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('')}`;
}
function readPending(storage: StorageLike, session: Session): PendingChoice | null {
  const key = pendingKey(session);
  const saved = read(storage, key);
  if (saved === null) return null;
  try {
    const value = parseClientMessage(JSON.parse(saved));
    if (value?.type === 'choice.submit') return value;
  } catch { /* A damaged saved command is discarded instead of retried indefinitely. */ }
  remove(storage, key);
  return null;
}

interface Callbacks {
  view(view: RoomView): void;
  status(status: ConnectionStatus): void;
  pending(pending: PendingChoice | null): void;
  error(message: string, code?: string): void;
  ack?(message: Extract<ServerMessage, { type: 'ack' }>): void;
}
interface ConnectionOptions { url: string; storage: StorageLike; socketFactory?: (url: string) => SocketLike }

/** Only the host judges choices. The browser retries the same persisted command after authentication. */
export class RoomConnection {
  #socket: SocketLike | null = null;
  #timer: ReturnType<typeof setTimeout> | null = null;
  #stopped = true;
  #attached = false;
  #attempt = 0;
  #generation = 0;
  #pending: PendingChoice | null;
  constructor(readonly session: Session, readonly callbacks: Callbacks, readonly options: ConnectionOptions) {
    this.#pending = readPending(options.storage, session);
  }
  start(): void { this.#stopped = false; this.callbacks.pending(this.#pending); this.#connect(); }
  stop(): void {
    this.#stopped = true;
    this.#generation++;
    if (this.#timer) clearTimeout(this.#timer);
    this.#timer = null;
    this.#socket?.close();
    this.#socket = null;
    this.#attached = false;
  }
  reconnect(): void { this.stop(); this.#attempt = 0; this.start(); }
  send(message: Outgoing): boolean {
    if (!this.#attached || this.#socket?.readyState !== 1) {
      this.callbacks.error('连接尚未恢复，请稍候再提交。'); return false;
    }
    if (message.type === 'choice.submit') {
      if (this.#pending) { this.callbacks.error('上一项选择正在确认，请稍候。'); return false; }
      this.#pending = message;
      write(this.options.storage, pendingKey(this.session), message);
      this.callbacks.pending(message);
    }
    try { this.#socket.send(JSON.stringify(message)); return true; }
    catch {
      this.#attached = false;
      this.#socket.close();
      this.callbacks.error(message.type === 'choice.submit' ? '连接中断，你的选择已保留，将在重连后重新确认。' : '连接中断，请在重连后重新操作。');
      return message.type === 'choice.submit';
    }
  }
  #connect(): void {
    if (this.#stopped) return;
    const generation = ++this.#generation;
    this.#attached = false;
    this.callbacks.status(this.#attempt ? 'reconnecting' : 'connecting');
    const factory = this.options.socketFactory ?? (url => new WebSocket(url) as unknown as SocketLike);
    let socket: SocketLike;
    try { socket = factory(this.options.url); } catch { this.#retry(); return; }
    this.#socket = socket;
    const current = (): boolean => generation === this.#generation && !this.#stopped;
    socket.onopen = () => {
      if (current()) socket.send(JSON.stringify({ type: 'session.attach', roomId: this.session.roomId, token: this.session.token }));
    };
    socket.onmessage = event => {
      if (!current()) return;
      let message: ServerMessage;
      try { message = JSON.parse(event.data) as ServerMessage; } catch { this.callbacks.error('收到的对局更新无法读取，请重新连接。'); return; }
      if (message.type === 'room.state') {
        if (message.view.roomId !== this.session.roomId || message.view.you !== this.session.playerId) return;
        this.callbacks.view(message.view);
        this.callbacks.status('online');
        this.#attempt = 0;
        if (!this.#attached) {
          this.#attached = true;
          if (this.#pending) socket.send(JSON.stringify(this.#pending));
        }
      } else if (message.type === 'ack') {
        if (this.#pending?.requestId === message.requestId) {
          this.#pending = null;
          remove(this.options.storage, pendingKey(this.session));
          this.callbacks.pending(null);
        }
        this.callbacks.ack?.(message);
        if (!message.ok) this.callbacks.error(message.error?.message ?? '这项选择未被接受，请重新选择。', message.error?.code);
      } else if (message.type === 'error') {
        if (this.#pending?.requestId === message.requestId) {
          this.#pending = null;
          remove(this.options.storage, pendingKey(this.session));
          this.callbacks.pending(null);
        }
        this.callbacks.error(message.message, message.code);
        if (['unknown_room', 'invalid_session', 'session_expired'].includes(message.code)) {
          this.stop(); this.callbacks.status('expired');
        }
      }
    };
    socket.onclose = event => {
      if (!current()) return;
      this.#attached = false;
      if (event.code === 4001) { this.#stopped = true; this.callbacks.status('superseded'); return; }
      this.#retry();
    };
    socket.onerror = () => { if (current()) this.callbacks.status('offline'); };
  }
  #retry(): void {
    if (this.#stopped || this.#timer) return;
    this.#attached = false;
    this.#attempt++;
    this.callbacks.status('reconnecting');
    const delay = Math.min(8000, 500 * 2 ** Math.min(this.#attempt - 1, 4));
    this.#timer = setTimeout(() => { this.#timer = null; this.#connect(); }, delay);
  }
}
