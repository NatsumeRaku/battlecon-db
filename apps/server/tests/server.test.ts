import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';
import { randomUUID } from 'node:crypto';
import WebSocket from 'ws';
import { WAR_IDS } from '@battlecon/rulesets';
import type { PlayerId, PromptOption } from '@battlecon/engine';
import type { ClientMessage, RoomView, ServerMessage, Session, SetupSelection } from '@battlecon/protocol';
import { createServer } from '../src/server.js';

type App = Awaited<ReturnType<typeof createServer>>;
let app: App;
let socketUrl: string;
const clients: Client[] = [];

class Client {
  readonly socket: WebSocket;
  private readonly messages: ServerMessage[] = [];
  private readonly wake = new Set<() => void>();
  constructor(url: string, origin?: string) {
    this.socket = new WebSocket(url, origin ? { origin } : {});
    this.socket.on('message', raw => {
      this.messages.push(JSON.parse(raw.toString()) as ServerMessage);
      for (const notify of this.wake) notify();
    });
    this.socket.on('error', () => { /* The caller's open/close assertions capture transport failures. */ });
    clients.push(this);
  }
  send(message: ClientMessage | Record<string, unknown>): void { this.socket.send(JSON.stringify(message)); }
  async next(predicate: (message: ServerMessage) => boolean): Promise<ServerMessage> {
    const take = () => {
      const index = this.messages.findIndex(predicate);
      return index < 0 ? undefined : this.messages.splice(index, 1)[0];
    };
    const available = take();
    if (available) return available;
    return new Promise((resolve, reject) => {
      const timeout = setTimeout(() => { this.wake.delete(check); reject(new Error('Timed out waiting for a server message')); }, 3000);
      const check = () => {
        const message = take();
        if (message) { clearTimeout(timeout); this.wake.delete(check); resolve(message); }
      };
      this.wake.add(check);
    });
  }
  async state(predicate: (view: RoomView) => boolean = () => true): Promise<RoomView> {
    const message = await this.next(item => item.type === 'room.state' && predicate(item.view));
    if (message.type !== 'room.state') throw new Error('Expected room view');
    return message.view;
  }
  async ack(requestId: string) {
    const message = await this.next(item => item.type === 'ack' && item.requestId === requestId);
    if (message.type !== 'ack') throw new Error('Expected acknowledgement');
    return message;
  }
}

beforeAll(async () => {
  app = await createServer({ repositoryRoot: fileURLToPath(new URL('../../../', import.meta.url)), webRoot: `/tmp/battlecon-unbuilt-${randomUUID()}` });
  socketUrl = (await app.listen({ host: '127.0.0.1', port: 0 })).replace(/^http/u, 'ws') + '/ws';
});
afterAll(async () => {
  for (const client of clients) client.socket.terminate();
  await app?.close();
});
async function sessions() {
  const created = await app.inject({ method: 'POST', url: '/api/rooms', payload: { name: '甲' } });
  expect(created.statusCode).toBe(201);
  const p1 = created.json<Session>();
  const joined = await app.inject({ method: 'POST', url: `/api/rooms/${p1.roomId}/join`, payload: { name: '乙' } });
  expect(joined.statusCode).toBe(201);
  return { p1, p2: joined.json<Session>() };
}
async function connect(session: Session) {
  const client = new Client(socketUrl);
  await once(client.socket, 'open');
  client.send({ type: 'session.attach', roomId: session.roomId, token: session.token });
  return client;
}
function selection(hikaru: boolean): SetupSelection {
  const C = WAR_IDS.cards;
  return { fighterId: hikaru ? WAR_IDS.fighters.hikaru : WAR_IDS.fighters.cadenza,
    finisher: hikaru ? C.wrath : C.rocketPress,
    discard1: [hikaru ? C.geomantic : C.hydraulic, C.strike], discard2: [hikaru ? C.sweeping : C.mechanical, C.drive] };
}

/** A fixed test player sees only its RoomView and submits an option published in its own prompt. */
function networkChoice(view: RoomView): PromptOption {
  const match = view.match!;
  const prompt = match.prompts[0]!;
  const me = match.players[view.you]!;
  const opponent = match.players[view.you === 'p1' ? 'p2' : 'p1']!;
  if (prompt.kind === 'ante') return prompt.options.find(option => option.id.startsWith('role:'))
    ?? prompt.options.find(option => option.id === 'pass')!;
  if (prompt.kind === 'effect') return prompt.options.find(option => option.id.startsWith('execute:')) ?? prompt.options[0]!;
  if (prompt.kind === 'move') return prompt.options.find(option => option.id.startsWith('advance:')) ?? prompt.options[0]!;
  if (prompt.kind === 'option') return prompt.options.find(option => option.id.includes('.fire:')) ?? prompt.options[0]!;
  if (prompt.kind !== 'attack') return prompt.options[0]!;
  const hand = new Map(me.hand!.map(card => [card.instanceId, card.defId]));
  const numeric = (value: string): number => Number.parseInt(value, 10) || 0;
  const range = (value: string): [number, number] | null => {
    if (value === 'N/A') return null;
    const parts = value.split('~').map(numeric);
    return [parts[0]!, parts[1] ?? parts[0]!];
  };
  const rank = (option: PromptOption): number => {
    const data = option.data;
    if (!data || typeof data !== 'object' || Array.isArray(data) || typeof data.style !== 'string' || typeof data.base !== 'string') return -1_000_000;
    const style = view.catalog.cards[hand.get(data.style)!]!;
    const base = view.catalog.cards[hand.get(data.base)!]!;
    if (style.isSwitch) return me.resource >= me.life && !me.finisher?.used ? 100_000 : -10_000;
    const baseRange = range(base.stats.range);
    const styleRange = range(style.stats.range);
    if (!baseRange || !styleRange) return -1000;
    let distance = Math.abs(me.position - opponent.position);
    if ([WAR_IDS.cards.drive, WAR_IDS.cards.palmstrike].some(id => id === base.defId) || style.defId === WAR_IDS.cards.hydraulic || style.defId === WAR_IDS.cards.crossUp) distance = Math.max(1, distance - 1);
    if (base.defId === WAR_IDS.cards.burst) distance++;
    const canHit = distance >= baseRange[0] + styleRange[0] && distance <= baseRange[1] + styleRange[1];
    return (canHit ? 10_000 : 0) + (numeric(base.stats.power) + numeric(style.stats.power)) * 100
      + numeric(base.stats.priority) + numeric(style.stats.priority);
  };
  return [...prompt.options].sort((a, b) => rank(b) - rank(a) || a.id.localeCompare(b.id))[0]!;
}

describe('HTTP and WebSocket room host', () => {
  it('serves health and useful Chinese HTTP errors without pretending an unbuilt frontend exists', async () => {
    expect((await app.inject('/api/health')).json()).toEqual({ ok: true });
    expect((await app.inject('/')).statusCode).toBe(404);
    const badName = await app.inject({ method: 'POST', url: '/api/rooms', payload: { name: '' } });
    expect(badName.statusCode).toBe(400);
    expect(badName.json().error.message).toContain('玩家名称');
    const { p1 } = await sessions();
    const full = await app.inject({ method: 'POST', url: `/api/rooms/${p1.roomId}/join`, payload: { name: '第三人' } });
    expect(full.statusCode).toBe(409);
    expect(full.json().error.code).toBe('room_full');
  });

  it('rejects wrong tokens and extra claimed player fields at the protocol boundary', async () => {
    const { p1 } = await sessions();
    const invalid = await connect({ ...p1, token: 'wrong' });
    const failure = await invalid.next(message => message.type === 'error');
    expect(failure).toMatchObject({ type: 'error', code: 'invalid_session' });
    const client = await connect(p1);
    await client.state();
    const closed = once(client.socket, 'close');
    client.send({ type: 'room.ready', requestId: 'forged', selection: selection(false), player: 'p2' });
    expect(await client.next(message => message.type === 'error')).toMatchObject({ code: 'invalid_message' });
    expect((await closed)[0]).toBe(1008);
    const resumed = await connect(p1);
    const view = await resumed.state();
    expect(view.phase).toBe('lobby');
    expect(view.selection).toBeNull();
    expect(view.seats.p1?.ready).toBe(false);
  });

  it('isolates hidden choices, restores prompts, replaces a seat, retries choices, and records resignation', async () => {
    const { p1, p2 } = await sessions();
    const first = await connect(p1);
    await first.state();
    const second = await connect(p2);
    await second.state();
    first.send({ type: 'room.ready', requestId: 'ready1', selection: selection(false) });
    expect((await first.ack('ready1')).ok).toBe(true);
    second.send({ type: 'room.ready', requestId: 'ready2', selection: selection(true) });
    expect((await second.ack('ready2')).ok).toBe(true);
    const started = await first.state(view => view.phase === 'playing');
    const prompt = started.match!.prompts[0]!;
    const opponentPrompt = (await second.state(view => view.phase === 'playing')).match!.prompts[0]!.promptId;
    const displaced = once(first.socket, 'close');
    const replacement = await connect(p1);
    const restored = await replacement.state();
    expect(restored.match!.prompts[0]!.promptId).toBe(prompt.promptId);
    expect((await displaced)[0]).toBe(4001);
    const choose = { type: 'choice.submit' as const, requestId: 'choice1', commandId: 'choice-command', promptId: prompt.promptId, answer: prompt.options[0]!.id };
    replacement.send(choose);
    expect((await replacement.ack('choice1')).ok).toBe(true);
    const chosen = await replacement.state(view => view.match?.players.p1?.locked === true);
    const hidden = await second.state(view => view.match?.players.p1?.locked === true);
    expect(hidden.match!.players.p1!.attack).toBeNull();
    expect(hidden.match!.players.p1!.hand).toBeNull();
    expect(hidden.match!.prompts[0]!.promptId).toBe(opponentPrompt);
    expect(JSON.stringify(hidden)).not.toContain(p1.token);
    replacement.send({ ...choose, requestId: 'choice-retry' });
    expect((await replacement.ack('choice-retry')).ok).toBe(true);
    const retry = await replacement.state(view => view.revision === chosen.revision);
    expect(retry.match).toEqual(chosen.match);
    const disconnected = once(replacement.socket, 'close');
    replacement.socket.close();
    await disconnected;
    const offline = await second.state(view => view.seats.p1?.connected === false);
    expect(offline.phase).toBe('playing');
    expect(offline.match?.winner).toBeNull();
    const final = await connect(p1);
    await final.state();
    final.send({ type: 'match.resign', requestId: 'resign' });
    expect((await final.ack('resign')).ok).toBe(true);
    const finished = await final.state(view => view.phase === 'finished');
    expect(finished.match?.winner).toBe('p2');
    expect(finished.match?.prompts).toEqual([]);
    expect(finished.match?.events.filter(event => event.type === 'match.ended' && event.data.reason === 'resignation')).toHaveLength(1);
  });

  it('rejects a foreign browser origin and allows the explicit local development origin', async () => {
    const blocked = new Client(socketUrl, 'https://unrelated.example');
    await expect(once(blocked.socket, 'open')).rejects.toThrow('403');
    const allowed = new Client(socketUrl, 'http://localhost:5173');
    await once(allowed.socket, 'open');
    allowed.socket.close();
  });

  it('completes a real dual-WebSocket match using only seat views, including reconnect and retry', async () => {
    const httpRoot = socketUrl.replace(/^ws/u, 'http').replace(/\/ws$/u, '');
    const created = await fetch(`${httpRoot}/api/rooms`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ name: '网络甲' }) });
    expect(created.status).toBe(201);
    const p1 = await created.json() as Session;
    const joined = await fetch(`${httpRoot}/api/rooms/${p1.roomId}/join`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ name: '网络乙' }) });
    expect(joined.status).toBe(201);
    const p2 = await joined.json() as Session;
    const peers: Record<PlayerId, Client> = { p1: await connect(p1), p2: await connect(p2) };
    await peers.p1.state();
    await peers.p2.state();
    peers.p1.send({ type: 'room.ready', requestId: 'network-ready1', selection: selection(false) });
    expect((await peers.p1.ack('network-ready1')).ok).toBe(true);
    peers.p2.send({ type: 'room.ready', requestId: 'network-ready2', selection: selection(true) });
    expect((await peers.p2.ack('network-ready2')).ok).toBe(true);
    const views: Record<PlayerId, RoomView> = {
      p1: await peers.p1.state(view => view.phase === 'playing'),
      p2: await peers.p2.state(view => view.phase === 'playing'),
    };
    const disconnectedPrompt = views.p1.match!.prompts[0]!;
    const closed = once(peers.p1.socket, 'close');
    peers.p1.socket.close();
    await closed;
    const offline = await peers.p2.state(view => view.seats.p1?.connected === false);
    expect(offline.phase).toBe('playing');
    expect(offline.match?.winner).toBeNull();
    peers.p1 = await connect(p1);
    views.p1 = await peers.p1.state();
    views.p2 = await peers.p2.state(view => view.revision === views.p1.revision);
    expect(views.p1.match!.prompts[0]).toEqual(disconnectedPrompt);

    let sawHiddenCommit = false;
    const checkPrivacy = () => {
      for (const player of ['p1', 'p2'] as const) {
        const view = views[player];
        const opponent = player === 'p1' ? 'p2' : 'p1';
        const serialized = JSON.stringify(view);
        expect(serialized).not.toContain(p1.token);
        expect(serialized).not.toContain(p2.token);
        expect(view.you).toBe(player);
        expect(view.match!.players[opponent]!.hand).toBeNull();
        expect(view.match!.prompts.every(prompt => prompt.player === player)).toBe(true);
        expect(view.match!.events.every(event => event.visibility === 'public' || event.visibility === player)).toBe(true);
        if (view.match!.phase === 'setup' || view.match!.phase === 'ante') {
          expect(view.match!.players[opponent]!.attack).toBeNull();
          if (view.match!.players[player]!.attack) sawHiddenCommit = true;
        }
      }
    };
    for (let step = 0; step < 600 && views.p1.phase !== 'finished'; step++) {
      checkPrivacy();
      const player = (['p1', 'p2'] as const).find(seat => views[seat].match!.prompts.length > 0);
      expect(player, 'A live match must publish a seat decision').toBeDefined();
      const selected = player!;
      const other = selected === 'p1' ? 'p2' : 'p1';
      const prompt = views[selected].match!.prompts[0]!;
      const option = networkChoice(views[selected]);
      expect(prompt.options.some(legal => legal.id === option.id)).toBe(true);
      const message = { type: 'choice.submit' as const, requestId: `network:${step}`, commandId: `network-command:${step}`, promptId: prompt.promptId, answer: option.id };
      const previousRevision = views[selected].revision;
      peers[selected].send(message);
      expect(await peers[selected].ack(message.requestId)).toMatchObject({ ok: true });
      views[selected] = await peers[selected].state(view => view.revision > previousRevision);
      views[other] = await peers[other].state(view => view.revision === views[selected].revision);
      if (step === 0) {
        // The first choice after restoring the same seat is retried under both request and command identity.
        for (const retry of [message, { ...message, requestId: 'network-command-retry' }]) {
          const before = structuredClone(views);
          peers[selected].send(retry);
          expect(await peers[selected].ack(retry.requestId)).toMatchObject({ ok: true });
          views[selected] = await peers[selected].state(view => view.revision === before[selected].revision);
          views[other] = await peers[other].state(view => view.revision === before[other].revision);
          expect(views).toEqual(before);
        }
      }
    }
    checkPrivacy();
    expect(sawHiddenCommit).toBe(true);
    expect(views.p1.phase).toBe('finished');
    expect(views.p2.phase).toBe('finished');
    expect(views.p1.match!.winner).not.toBeNull();
    expect(views.p2.match!.winner).toBe(views.p1.match!.winner);
    for (const view of Object.values(views)) {
      expect(view.match!.events.filter(event => event.type === 'match.ended')).toHaveLength(1);
      expect(view.match!.events.find(event => event.type === 'match.ended')?.data.reason).not.toBe('resignation');
      expect(view.match!.events.some(event => event.type === 'damage.dealt' && typeof event.data.amount === 'number' && event.data.amount > 0)).toBe(true);
    }
  }, 30_000);
});
