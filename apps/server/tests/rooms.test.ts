import { beforeAll, describe, expect, it } from 'vitest';
import { fileURLToPath } from 'node:url';
import { loadWarRuleset, WAR_IDS } from '@battlecon/rulesets';
import type { Ruleset } from '@battlecon/engine';
import type { PublicCatalog, Session, SetupSelection } from '@battlecon/protocol';
import type WebSocket from 'ws';
import { RoomError, RoomStore } from '../src/rooms.js';

let ruleset: Ruleset;
beforeAll(async () => {
  const loaded = await loadWarRuleset(fileURLToPath(new URL('../../../', import.meta.url)));
  if (!loaded.ruleset) throw new Error('Test ruleset unavailable');
  ruleset = loaded.ruleset;
});
const catalog: PublicCatalog = { cards: {}, fighters: {}, components: {}, effectLabels: {} };
const C = WAR_IDS.cards;
function selection(hikaru = false): SetupSelection {
  return { fighterId: hikaru ? WAR_IDS.fighters.hikaru : WAR_IDS.fighters.cadenza,
    finisher: hikaru ? C.wrath : C.rocketPress,
    discard1: [hikaru ? C.geomantic : C.hydraulic, C.strike],
    discard2: [hikaru ? C.sweeping : C.mechanical, C.drive] };
}
function room() {
  const store = new RoomStore(ruleset, catalog);
  const p1 = store.create('甲');
  const p2 = store.join(p1.roomId, '乙');
  return { store, p1, p2 };
}
function bound(store: RoomStore, session: Session) { return store.authenticate(session.roomId, session.token); }
function ready(store: RoomStore, session: Session, selected = selection(session.playerId === 'p2')) {
  return store.command(bound(store, session), { type: 'room.ready', requestId: `ready:${session.playerId}`, selection: selected });
}
function start() {
  const result = room();
  expect(ready(result.store, result.p1).ok).toBe(true);
  expect(ready(result.store, result.p2).ok).toBe(true);
  return result;
}

describe('in-memory room authority', () => {
  it('creates random seats and keeps tokens and setup details out of the opponent view', () => {
    const { store, p1, p2 } = room();
    expect(p1.roomId).toMatch(/^[0-9A-F]{8}$/u);
    expect(p1.token).toMatch(/^[0-9a-f]{64}$/u);
    expect(p1.token).not.toBe(p2.token);
    expect(ready(store, p1).ok).toBe(true);
    const own = store.view(bound(store, p1));
    const opponent = store.view(bound(store, p2));
    expect(own.selection).toEqual(selection());
    expect(opponent.selection).toBeNull();
    expect(opponent.seats.p1).toEqual({ playerId: 'p1', name: '甲', connected: false, ready: true, fighterId: WAR_IDS.fighters.cadenza });
    const serialized = JSON.stringify(opponent);
    expect(serialized).not.toContain(p1.token);
    expect(serialized).not.toContain(p2.token);
    expect(serialized).not.toContain('tokenHash');
    expect(serialized).not.toContain('discard1');
  });

  it('rejects invalid tokens, full rooms, and invalid ready choices without changing the lobby', () => {
    const { store, p1 } = room();
    expect(() => store.authenticate(p1.roomId, 'wrong')).toThrowError('座位凭证无效');
    expect(() => store.join(p1.roomId, '第三人')).toThrowError(RoomError);
    const bad = selection();
    bad.discard2 = [...bad.discard1];
    const result = ready(store, p1, bad);
    expect(result.ok).toBe(false);
    expect(result.error?.code).toBe('invalid_setup');
    const view = store.view(bound(store, p1));
    expect(view.phase).toBe('lobby');
    expect(view.selection).toBeNull();
    expect(view.seats.p1?.ready).toBe(false);
  });

  it('starts only after both legal submissions and records the randomly supplied initiative', () => {
    const { store, p1, p2 } = room();
    ready(store, p1);
    expect(store.view(bound(store, p1)).match).toBeNull();
    ready(store, p2);
    const view = store.view(bound(store, p1));
    expect(view.phase).toBe('playing');
    expect(view.match?.prompts).toHaveLength(1);
    expect(view.match?.events.find(event => event.type === 'match.initialized')?.data.initiative).toBe(view.match?.initiative);
    expect(store.command(bound(store, p1), { type: 'room.unready', requestId: 'too-late' }).ok).toBe(false);
  });

  it('projects simultaneous secret selections for each seat and rejects a foreign prompt', () => {
    const { store, p1, p2 } = start();
    const first = store.view(bound(store, p1));
    const second = store.view(bound(store, p2));
    const prompt = first.match!.prompts[0]!;
    const foreign = store.command(bound(store, p1), { type: 'choice.submit', requestId: 'foreign', commandId: 'foreign', promptId: second.match!.prompts[0]!.promptId, answer: prompt.options[0]!.id });
    expect(foreign.error?.code).toBe('stale_or_foreign_prompt');
    const submitted = store.command(bound(store, p1), { type: 'choice.submit', requestId: 'choose1', commandId: 'choose1', promptId: prompt.promptId, answer: prompt.options[0]!.id });
    expect(submitted.ok).toBe(true);
    const own = store.view(bound(store, p1)).match!;
    const other = store.view(bound(store, p2)).match!;
    expect(own.players.p1!.attack).not.toBeNull();
    expect(other.players.p1!.attack).toBeNull();
    expect(other.players.p1!.hand).toBeNull();
    expect(other.prompts).toHaveLength(1);
    expect(other.events.some(event => event.type === 'attack.committed' && event.data.player === 'p1')).toBe(false);
  });

  it('makes command retries idempotent and binds a command to the authenticated seat', () => {
    const { store, p1, p2 } = start();
    const prompt = store.view(bound(store, p1)).match!.prompts[0]!;
    const message = { type: 'choice.submit' as const, requestId: 'first', commandId: 'command', promptId: prompt.promptId, answer: prompt.options[0]!.id };
    expect(store.command(bound(store, p1), message).ok).toBe(true);
    const before = store.view(bound(store, p1));
    expect(store.command(bound(store, p1), { ...message, requestId: 'retry' }).ok).toBe(true);
    expect(store.view(bound(store, p1))).toEqual(before);
    expect(store.command(bound(store, p2), { ...message, requestId: 'stolen' }).error?.code).toBe('command_id_reused');
    expect(store.command(bound(store, p1), { ...message, answer: 'changed' }).error?.code).toBe('request_id_reused');
  });

  it('replaces a connection without allowing the old close to disconnect the replacement', () => {
    const { store, p1 } = start();
    const makeSocket = () => {
      const transport = { readyState: 1, closed: 0, close(code: number) { this.closed = code; this.readyState = 3; }, send(_data: string, callback?: () => void) { callback?.(); } };
      return { transport, socket: transport as unknown as WebSocket };
    };
    const old = makeSocket();
    const replacement = makeSocket();
    const seat = bound(store, p1);
    const promptId = store.view(seat).match!.prompts[0]!.promptId;
    store.attach(seat, old.socket);
    store.detach(seat, old.socket);
    expect(store.view(seat).phase).toBe('playing');
    store.attach(seat, old.socket);
    store.attach(seat, replacement.socket);
    expect(old.transport.closed).toBe(4001);
    store.detach(seat, old.socket);
    expect(store.isCurrent(seat, replacement.socket)).toBe(true);
    expect(store.view(seat).seats.p1?.connected).toBe(true);
    expect(store.view(seat).match!.prompts[0]!.promptId).toBe(promptId);
  });

  it('records resignation once and keeps repeated requests idempotent', () => {
    const { store, p1, p2 } = start();
    expect(store.command(bound(store, p1), { type: 'match.resign', requestId: 'resign' }).ok).toBe(true);
    const view = store.view(bound(store, p1));
    expect(view.phase).toBe('finished');
    expect(view.match?.winner).toBe('p2');
    expect(view.match?.prompts).toEqual([]);
    expect(store.command(bound(store, p2), { type: 'match.resign', requestId: 'late-resign' }).ok).toBe(true);
    const repeated = store.view(bound(store, p1));
    expect(repeated).toEqual(view);
    expect(repeated.match?.events.filter(event => event.type === 'match.ended' && event.data.reason === 'resignation')).toHaveLength(1);
  });

  it('does not reveal a committed secret attack when the opponent resigns', () => {
    const { store, p1, p2 } = start();
    const prompt = store.view(bound(store, p1)).match!.prompts[0]!;
    expect(store.command(bound(store, p1), { type: 'choice.submit', requestId: 'hidden-choice', commandId: 'hidden-choice', promptId: prompt.promptId, answer: prompt.options[0]!.id }).ok).toBe(true);
    expect(store.command(bound(store, p2), { type: 'match.resign', requestId: 'resign-without-reveal' }).ok).toBe(true);
    expect(store.view(bound(store, p2)).match!.players.p1!.attack).toBeNull();
    expect(store.view(bound(store, p1)).match!.players.p1!.attack).not.toBeNull();
    expect(store.view(bound(store, p2)).match!.winner).toBe('p1');
  });
});
