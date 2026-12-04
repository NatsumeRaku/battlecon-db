import type { PlayerId, PlayerView } from '@battlecon/engine';
export type { PlayerId, PlayerView } from '@battlecon/engine';

export interface SetupSelection { fighterId: string; finisher: string; discard1: [string, string]; discard2: [string, string] }
export interface Session { roomId: string; playerId: PlayerId; token: string }
export interface PublicCard {
  defId: string; name: string; englishName: string; kind: 'style' | 'base' | 'finisher';
  stats: { range: string; power: string; priority: string; guard: string };
  keywords: string[]; effects: string[]; isSwitch: boolean;
}
export interface PublicFighter { fighterId: string; name: string; englishName: string; description: string; cardIds: string[]; finisherIds: string[] }
export interface PublicComponent { componentId: string; name: string; description: string }
export interface PublicCatalog {
  cards: Record<string, PublicCard>;
  fighters: Record<string, PublicFighter>;
  components: Record<string, PublicComponent>;
  effectLabels: Record<string, string>;
}
export interface RoomSeat { playerId: PlayerId; name: string; connected: boolean; ready: boolean; fighterId: string | null }
export interface RoomView {
  roomId: string;
  phase: 'lobby' | 'playing' | 'finished';
  revision: number;
  you: PlayerId;
  seats: Record<PlayerId, RoomSeat | null>;
  selection: SetupSelection | null;
  catalog: PublicCatalog;
  match: PlayerView | null;
}
export type ClientMessage =
  | { type: 'session.attach'; roomId: string; token: string }
  | { type: 'room.ready'; requestId: string; selection: SetupSelection }
  | { type: 'room.unready'; requestId: string }
  | { type: 'choice.submit'; requestId: string; commandId: string; promptId: string; answer: string }
  | { type: 'match.resign'; requestId: string };
export type ServerMessage =
  | { type: 'room.state'; view: RoomView }
  | { type: 'ack'; requestId: string; ok: boolean; error?: { code: string; message: string } }
  | { type: 'error'; code: string; message: string; requestId?: string };

function record(value: unknown): value is Record<string, unknown> { return value !== null && typeof value === 'object' && !Array.isArray(value); }
function text(value: unknown, maximum = 200): value is string { return typeof value === 'string' && value.length > 0 && value.length <= maximum; }
function keys(value: Record<string, unknown>, expected: string[]): boolean { return Object.keys(value).length === expected.length && expected.every(key => Object.hasOwn(value, key)); }
function pair(value: unknown): value is [string, string] { return Array.isArray(value) && value.length === 2 && value.every(item => text(item)); }
export function isSetupSelection(value: unknown): value is SetupSelection {
  return record(value) && keys(value, ['fighterId', 'finisher', 'discard1', 'discard2']) && text(value.fighterId) && text(value.finisher) && pair(value.discard1) && pair(value.discard2);
}
/** Network messages contain no claimed player or match state. The server binds the seat. */
export function parseClientMessage(value: unknown): ClientMessage | null {
  if (!record(value) || typeof value.type !== 'string') return null;
  switch (value.type) {
    case 'session.attach': return keys(value, ['type', 'roomId', 'token']) && text(value.roomId, 12) && text(value.token, 200) ? value as unknown as ClientMessage : null;
    case 'room.ready': return keys(value, ['type', 'requestId', 'selection']) && text(value.requestId) && isSetupSelection(value.selection) ? value as unknown as ClientMessage : null;
    case 'room.unready':
    case 'match.resign': return keys(value, ['type', 'requestId']) && text(value.requestId) ? value as unknown as ClientMessage : null;
    case 'choice.submit': return keys(value, ['type', 'requestId', 'commandId', 'promptId', 'answer']) && text(value.requestId) && text(value.commandId) && text(value.promptId) && text(value.answer, 2000) ? value as unknown as ClientMessage : null;
    default: return null;
  }
}
