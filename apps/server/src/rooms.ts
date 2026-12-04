import { createHash, randomBytes, randomInt, timingSafeEqual } from 'node:crypto';
import { advance, createMatch, project } from '@battlecon/engine';
import type { MatchState, PlayerId, Ruleset } from '@battlecon/engine';
import { warMatchConfig } from '@battlecon/rulesets';
import type { ClientMessage, PublicCatalog, RoomView, ServerMessage, Session, SetupSelection } from '@battlecon/protocol';
import type WebSocket from 'ws';

type RoomCommand = Exclude<ClientMessage, { type: 'session.attach' }>;
type Acknowledgement = Extract<ServerMessage, { type: 'ack' }>;
interface Seat {
  name: string;
  tokenHash: Buffer;
  socket: WebSocket | null;
  ready: boolean;
  selection: SetupSelection | null;
  replies: Map<string, { signature: string; reply: Acknowledgement }>;
}
interface Room {
  roomId: string;
  revision: number;
  seats: Record<PlayerId, Seat | null>;
  match: MatchState | null;
  endedBeforeReveal: boolean;
}
export interface BoundSeat { roomId: string; playerId: PlayerId }

export class RoomError extends Error {
  constructor(readonly code: string, message: string, readonly statusCode = 400) { super(message); }
}
const opposite = (player: PlayerId): PlayerId => player === 'p1' ? 'p2' : 'p1';
const hashToken = (token: string): Buffer => createHash('sha256').update(token).digest();
const coreMessages: Record<string, string> = {
  ruleset_mismatch: '对局规则版本不一致。', invalid_command: '选择指令格式不正确。', wrong_match: '选择不属于本对局。',
  command_id_reused: '该指令编号已经用于另一项选择。', match_finished: '对局已经结束。',
  stale_or_foreign_prompt: '该选择提示已过期或不属于你。', illegal_answer: '该选项不在当前合法选项中。',
};

/** Single-process authority. Every mutation below is synchronous, including calls into the engine. */
export class RoomStore {
  private readonly rooms = new Map<string, Room>();
  constructor(private readonly ruleset: Ruleset, private readonly catalog: PublicCatalog) {}

  private room(roomId: string): Room {
    const room = this.rooms.get(roomId);
    if (!room) throw new RoomError('unknown_room', '房间不存在，可能已随服务重启清除。', 404);
    return room;
  }
  private seat(bound: BoundSeat): Seat {
    const seat = this.room(bound.roomId).seats[bound.playerId];
    if (!seat) throw new RoomError('invalid_session', '座位凭证无效。', 403);
    return seat;
  }
  private newSeat(name: string): { seat: Seat; token: string } {
    if (typeof name !== 'string' || !name.trim() || name.trim().length > 40 || /[\u0000-\u001f\u007f]/u.test(name)) {
      throw new RoomError('invalid_name', '玩家名称须为1至40个可见字符。');
    }
    const token = randomBytes(32).toString('hex');
    return { token, seat: { name: name.trim(), tokenHash: hashToken(token), socket: null, ready: false, selection: null, replies: new Map() } };
  }

  create(name: string): Session {
    const { seat, token } = this.newSeat(name);
    let roomId: string;
    do { roomId = randomBytes(4).toString('hex').toUpperCase(); } while (this.rooms.has(roomId));
    this.rooms.set(roomId, { roomId, revision: 1, seats: { p1: seat, p2: null }, match: null, endedBeforeReveal: false });
    return { roomId, playerId: 'p1', token };
  }

  join(roomId: string, name: string): Session {
    const room = this.room(roomId);
    if (room.seats.p2) throw new RoomError('room_full', '房间已有两名玩家。', 409);
    const { seat, token } = this.newSeat(name);
    room.seats.p2 = seat;
    room.revision++;
    this.broadcast(roomId);
    return { roomId, playerId: 'p2', token };
  }

  authenticate(roomId: string, token: string): BoundSeat {
    const room = this.room(roomId);
    const supplied = hashToken(token);
    for (const playerId of ['p1', 'p2'] as const) {
      const seat = room.seats[playerId];
      if (seat && timingSafeEqual(supplied, seat.tokenHash)) return { roomId, playerId };
    }
    throw new RoomError('invalid_session', '座位凭证无效。', 403);
  }

  attach(bound: BoundSeat, socket: WebSocket): void {
    const seat = this.seat(bound);
    const previous = seat.socket;
    seat.socket = socket; // Install first: the old socket's close callback cannot disconnect this one.
    if (previous && previous !== socket) previous.close(4001, '该座位已在另一连接中恢复');
    this.room(bound.roomId).revision++;
    this.broadcast(bound.roomId);
  }

  isCurrent(bound: BoundSeat, socket: WebSocket): boolean { return this.seat(bound).socket === socket; }

  detach(bound: BoundSeat, socket: WebSocket): void {
    const seat = this.seat(bound);
    if (seat.socket !== socket) return;
    seat.socket = null;
    this.room(bound.roomId).revision++;
    this.broadcast(bound.roomId);
  }

  view(bound: BoundSeat): RoomView {
    const room = this.room(bound.roomId);
    const publicSeat = (playerId: PlayerId) => {
      const seat = room.seats[playerId];
      return seat ? { playerId, name: seat.name, connected: seat.socket?.readyState === 1,
        ready: seat.ready, fighterId: seat.selection?.fighterId ?? null } : null;
    };
    const match = room.match ? project(room.match, bound.playerId) : null;
    // Resignation can finish a match while cards are still secret. Finishing is not a reveal.
    if (match && room.endedBeforeReveal) match.players[opposite(bound.playerId)]!.attack = null;
    return {
      roomId: room.roomId, revision: room.revision, you: bound.playerId,
      phase: room.match ? room.match.phase === 'finished' ? 'finished' : 'playing' : 'lobby',
      seats: { p1: publicSeat('p1'), p2: publicSeat('p2') },
      selection: structuredClone(this.seat(bound).selection),
      catalog: this.catalog, match,
    };
  }

  broadcast(roomId: string): void {
    const room = this.room(roomId);
    for (const playerId of ['p1', 'p2'] as const) {
      const socket = room.seats[playerId]?.socket;
      if (socket?.readyState === 1) this.send(socket, { type: 'room.state', view: this.view({ roomId, playerId }) });
    }
  }

  send(socket: WebSocket, message: ServerMessage): void {
    if (socket.readyState === 1) socket.send(JSON.stringify(message), () => { /* Transport errors are handled by close/error listeners. */ });
  }

  private validateSelection(selection: SetupSelection): void {
    const fighter = this.ruleset.fighters && Object.hasOwn(this.ruleset.fighters, selection.fighterId)
      ? this.ruleset.fighters[selection.fighterId] : undefined;
    if (!fighter || !fighter.finisherIds.includes(selection.finisher)) throw new RoomError('invalid_setup', '请选择可用角色及其终结技牌面。');
    const cards = [...selection.discard1, ...selection.discard2];
    if (new Set(cards).size !== 4 || cards.some(card => !fighter.cardIds.includes(card))) throw new RoomError('invalid_setup', '初始弃牌须为该角色可用的四张不同卡牌。');
    for (const pair of [selection.discard1, selection.discard2]) {
      const kinds = pair.map(card => this.ruleset.cards[card]?.kind);
      if (!kinds.includes('style') || !kinds.includes('base')) throw new RoomError('invalid_setup', '每组初始弃牌须各含一张风格和一张招式。');
    }
  }

  command(bound: BoundSeat, message: RoomCommand): Acknowledgement {
    const room = this.room(bound.roomId);
    const seat = this.seat(bound);
    const signature = JSON.stringify(message);
    const prior = seat.replies.get(message.requestId);
    if (prior) return prior.signature === signature ? prior.reply : {
      type: 'ack', requestId: message.requestId, ok: false,
      error: { code: 'request_id_reused', message: '该请求编号已经用于另一项操作。' },
    };
    let reply: Acknowledgement;
    try {
      this.apply(room, seat, bound.playerId, message);
      reply = { type: 'ack', requestId: message.requestId, ok: true };
    } catch (error) {
      const problem = error instanceof RoomError ? error : new RoomError('internal_error', '服务器无法执行该操作。', 500);
      reply = { type: 'ack', requestId: message.requestId, ok: false, error: { code: problem.code, message: problem.message } };
    }
    seat.replies.set(message.requestId, { signature, reply });
    if (seat.replies.size > 512) seat.replies.delete(seat.replies.keys().next().value!);
    return reply;
  }

  private apply(room: Room, seat: Seat, player: PlayerId, message: RoomCommand): void {
    switch (message.type) {
      case 'room.ready': {
        if (room.match) throw new RoomError('match_started', '对局已经开始，不能修改初始设置。', 409);
        this.validateSelection(message.selection);
        const opponent = room.seats[opposite(player)];
        let match: MatchState | null = null;
        if (opponent?.ready && opponent.selection) {
          const initiative: PlayerId = randomInt(2) === 0 ? 'p1' : 'p2';
          const matchId = `${room.roomId}:${randomBytes(8).toString('hex')}`;
          const selection = structuredClone(message.selection);
          const config = warMatchConfig(matchId, {
            initiative, p1: player === 'p1' ? selection : opponent.selection,
            p2: player === 'p2' ? selection : opponent.selection,
          });
          match = createMatch(config, this.ruleset);
          match.events.push({ seq: match.events.length + 1, beat: match.beat, type: 'match.initialized', visibility: 'public', data: { initiative, method: 'server-random' } });
        }
        seat.selection = structuredClone(message.selection);
        seat.ready = true;
        if (match) room.match = match;
        room.revision++;
        return;
      }
      case 'room.unready':
        if (room.match) throw new RoomError('match_started', '对局已经开始。', 409);
        if (seat.ready) { seat.ready = false; room.revision++; }
        return;
      case 'choice.submit': {
        if (!room.match) throw new RoomError('no_match', '双方完成初始设置后才能选牌。', 409);
        const previous = room.match;
        const result = advance(previous, { matchId: previous.matchId, player, commandId: message.commandId,
          promptId: message.promptId, answer: message.answer }, this.ruleset);
        if (!result.accepted) {
          const code = result.error ?? 'illegal_answer';
          throw new RoomError(code, coreMessages[code] ?? '该选择当前不可执行。', 409);
        }
        room.match = result.state;
        if (result.state !== previous) room.revision++;
        return;
      }
      case 'match.resign': {
        if (!room.match) throw new RoomError('no_match', '对局尚未开始。', 409);
        if (room.match.phase === 'finished') return;
        room.endedBeforeReveal = room.match.phase === 'setup' || room.match.phase === 'ante';
        const next = structuredClone(room.match);
        next.phase = 'finished';
        next.winner = opposite(player);
        next.stack = [];
        next.decisions = {};
        next.events.push({ seq: next.events.length + 1, beat: next.beat, type: 'match.ended', visibility: 'public', data: { winner: next.winner, reason: 'resignation', player } });
        room.match = next;
        room.revision++;
        return;
      }
    }
  }
}
