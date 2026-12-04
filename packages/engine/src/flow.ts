import type { Answer, Frame, MatchState, PlayerId, Ruleset, Stat, Timing } from './types.js';
import { decision, emit, finish, getStats, other, players, schedule } from './state.js';
import { conditionMatches } from './effects.js';

type FlowFrame = Extract<Frame, { type: 'flow' }>;
function timing(player: PlayerId, at: Timing, resolved: string[] = []): Frame {
  return { type: 'timing', player, timing: at, resolved };
}
function kind(state: MatchState, instanceId: string, ruleset: Ruleset): 'style' | 'base' | 'finisher' {
  return ruleset.cards[state.instances[instanceId]!.defId]!.kind;
}
function refreshHand(state: MatchState, player: PlayerId): void {
  const p = state.players[player];
  p.hand.push(...p.discard2);
  p.discard2 = p.discard1;
  p.discard1 = [];
}
function attackDecision(state: MatchState, player: PlayerId, ruleset: Ruleset): void {
  const p = state.players[player];
  const playable = (): boolean => p.hand.some(id => kind(state, id, ruleset) === 'style') && p.hand.some(id => kind(state, id, ruleset) === 'base');
  // Rulebook B, p30: an extra card-only recycle when a required card type is absent.
  for (let i = 0; i < 2 && !playable(); i++) refreshHand(state, player);
  if (!playable()) throw new Error(`No attack pair is available for ${player}`);
  const options = p.hand.filter(id => kind(state, id, ruleset) === 'style').flatMap(style =>
    p.hand.filter(id => kind(state, id, ruleset) === 'base').map(base => ({
      id: `${style}|${base}`, label: '选择攻击组合', data: { style, base }, answer: { type: 'attack', style, base } as Answer,
    })));
  decision(state, player, 'attack', options);
}
function anteDecision(state: MatchState, player: PlayerId, ruleset: Ruleset): void {
  const p = state.players[player];
  const options: { id: string; label: string; data: null; answer: Answer }[] = [
    { id: 'pass', label: '跳过投注', data: null, answer: { type: 'ante', stat: null } },
  ];
  for (const stat of ['power', 'priority', 'guard'] as const) if (p.resource >= 2 && !p.anteUsed.includes(stat)) {
    options.push({ id: stat, label: `超载：${stat}`, data: null, answer: { type: 'ante', stat } });
  }
  const fighter = p.fighterId ? ruleset.fighters?.[p.fighterId] : undefined;
  for (const ante of fighter?.antes ?? []) if ((!ante.limited || !p.roleAntesUsed.includes(ante.anteId)) && conditionMatches(state, player, ante.condition)) {
    options.push({ id: `role:${ante.anteId}`, label: ante.label, data: null, answer: { type: 'roleAnte', anteId: ante.anteId } });
  }
  decision(state, player, 'ante', options, true);
}
function returnClashPool(state: MatchState): void {
  for (const player of players) {
    const p = state.players[player];
    if (p.attack) { p.hand.push(...p.attack.clashPool); p.attack.clashPool = []; }
  }
}

export function resolveFlow(state: MatchState, frame: FlowFrame, ruleset: Ruleset): void {
  const first = state.initiative;
  const second = other(first);
  switch (frame.step) {
    case 'setup':
      state.phase = 'setup';
      for (const player of players) attackDecision(state, player, ruleset);
      return;
    case 'ante':
      state.phase = 'ante';
      anteDecision(state, frame.player ?? first, ruleset);
      return;
    case 'reveal':
      state.phase = 'reveal';
      for (const player of players) {
        const attack = state.players[player].attack!;
        emit(state, 'attack.revealed', { player, style: attack.style, base: attack.base });
      }
      schedule(state, [timing(first, 'reveal', [...state.revealResolved[first]]), timing(second, 'reveal', [...state.revealResolved[second]]), { type: 'flow', step: 'priority' }]);
      return;
    case 'priority': {
      const a = getStats(state, first, ruleset);
      const b = getStats(state, second, ruleset);
      if (a.priority === b.priority && !a.tieBreaker && !b.tieBreaker) {
        const available = Object.fromEntries(players.map(player => [player, state.players[player].hand.filter(id => kind(state, id, ruleset) === 'base')])) as Record<PlayerId, string[]>;
        if (players.some(player => !available[player].length)) {
          // The current pair remains active until Recycle triggers have completed.
          state.clashExhausted = true;
          emit(state, 'clash.exhausted', {});
          schedule(state, [{ type: 'flow', step: 'recycle' }]);
          return;
        }
        state.phase = 'clash';
        state.clashChoices = {};
        for (const player of players) {
          state.players[player].locked = false;
          decision(state, player, 'clash', available[player].map(base => ({ id: base, label: '选择新的招式', data: { base }, answer: { type: 'clash', base } })));
        }
        emit(state, 'clash.started', {});
        return;
      }
      state.initiative = a.priority === b.priority ? (a.tieBreaker ? first : second) : (a.priority > b.priority ? first : second);
      returnClashPool(state);
      emit(state, 'initiative.changed', { player: state.initiative });
      schedule(state, [{ type: 'flow', step: 'start' }]);
      return;
    }
    case 'start':
      state.phase = 'resolution';
      schedule(state, [timing(first, 'start'), timing(second, 'start'), { type: 'flow', step: 'attack', player: first }, { type: 'flow', step: 'secondAttack' }, { type: 'flow', step: 'end' }]);
      return;
    case 'secondAttack':
      schedule(state, [{ type: 'flow', step: 'attack', player: second }]);
      return;
    case 'attack': {
      const player = frame.player!;
      const p = state.players[player];
      if (p.stunned) { emit(state, 'attack.skipped', { player, reason: 'stunned' }); return; }
      p.attack!.started = true;
      emit(state, 'attack.started', { player });
      schedule(state, [timing(player, 'before'), { type: 'flow', step: 'checkHit', player }]);
      return;
    }
    case 'checkHit': {
      const player = frame.player!;
      const attack = state.players[player].attack!;
      const distance = Math.abs(state.players[player].position - state.players[other(player)].position);
      const range = getStats(state, player, ruleset).range;
      attack.hit = range !== null && distance >= range.min && distance <= range.max && !getStats(state, other(player), ruleset).avoid;
      emit(state, 'attack.checked', { player, distance, hit: attack.hit });
      schedule(state, attack.hit ? [timing(player, 'hit'), timing(other(player), 'receivedHit'), { type: 'flow', step: 'attackDamage', player }] : [{ type: 'flow', step: 'after', player }]);
      return;
    }
    case 'attackDamage': {
      const player = frame.player!;
      schedule(state, [{ type: 'damage', source: player, target: other(player), amount: getStats(state, player, ruleset).power ?? 0, attack: true }, { type: 'flow', step: 'after', player }]);
      return;
    }
    case 'after':
      schedule(state, [timing(frame.player!, 'after')]);
      return;
    case 'end':
      schedule(state, [timing(first, 'end'), timing(second, 'end'), { type: 'flow', step: 'recycle' }]);
      return;
    case 'recycle':
      schedule(state, [timing(first, 'recycle'), timing(second, 'recycle'), { type: 'flow', step: 'cleanup' }]);
      return;
    case 'cleanup': {
      for (const player of players) {
        const p = state.players[player];
        if (p.attack?.finisher) {
          p.removed.push(p.attack.finisher);
        } else {
          refreshHand(state, player);
          if (p.attack) {
            if (state.clashExhausted) p.hand.push(p.attack.style, p.attack.base, ...p.attack.clashPool);
            else p.discard1 = [p.attack.style, p.attack.base];
          }
        }
        const gain = p.life <= 7 ? 2 : 1;
        state.energyPool = Math.max(0, state.energyPool - gain);
        p.resource = Math.min(10, p.resource + gain);
        emit(state, 'cards.recycled', { player, discard1: [...p.discard1], discard2: [...p.discard2], resource: p.resource });
        p.attack = null;
        p.locked = false;
        p.stunned = false;
        p.damageTaken = 0;
        p.modifiers = { power: 0, priority: 0, guard: 0, armor: 0 };
        p.armorSpent = 0;
        p.anteUsed = [];
        p.roleAntesUsed = [];
        p.bonuses = p.bonuses.filter(bonus => bonus.ends === null || bonus.ends > state.beat);
      }
      state.statuses = state.statuses.filter(status => status.expires !== 'beat');
      state.revealResolved = { p1: [], p2: [] };
      state.clashExhausted = false;
      if (state.finalBeat) {
        const p1 = state.players.p1.life;
        const p2 = state.players.p2.life;
        finish(state, p1 === p2 ? second : p1 > p2 ? 'p1' : 'p2', 'timeout');
        return;
      }
      if (state.energyPool === 0) { state.finalBeat = true; emit(state, 'match.finalBeat', {}); }
      state.beat++;
      state.antePasses = 0;
      schedule(state, [{ type: 'flow', step: 'setup' }]);
      return;
    }
  }
}

export function resumeFlowAnswer(state: MatchState, player: PlayerId, answer: Answer, ruleset: Ruleset): void {
  const p = state.players[player];
  switch (answer.type) {
    case 'attack':
      p.hand = p.hand.filter(id => id !== answer.style && id !== answer.base);
      p.attack = { style: answer.style, base: answer.base, clashPool: [], hit: false, damage: 0, started: false };
      p.locked = true;
      emit(state, 'attack.committed', { player, style: answer.style, base: answer.base }, player);
      if (players.every(id => state.players[id].locked)) schedule(state, [{ type: 'flow', step: 'ante' }]);
      return;
    case 'clash':
      p.hand = p.hand.filter(id => id !== answer.base);
      state.clashChoices[player] = answer.base;
      p.locked = true;
      emit(state, 'clash.committed', { player, base: answer.base }, player);
      if (players.every(id => state.clashChoices[id])) {
        for (const id of players) {
          const attack = state.players[id].attack!;
          attack.clashPool.push(attack.base);
          attack.base = state.clashChoices[id]!;
        }
        state.clashChoices = {};
        schedule(state, [{ type: 'flow', step: 'reveal' }]);
      }
      return;
    case 'ante':
      if (answer.stat === null) state.antePasses++;
      else {
        p.resource -= 2;
        const amounts: Record<Stat, number> = { power: 1, guard: 2, priority: 2, armor: 0 };
        p.modifiers[answer.stat] += amounts[answer.stat];
        p.anteUsed.push(answer.stat);
        state.antePasses = 0;
        emit(state, 'ante.paid', { player, stat: answer.stat, amount: 2 });
      }
      if (state.antePasses >= 2) schedule(state, [{ type: 'flow', step: 'reveal' }]);
      else schedule(state, [{ type: 'flow', step: 'ante', player: other(player) }]);
      return;
    case 'roleAnte': {
      const fighter = p.fighterId ? ruleset.fighters?.[p.fighterId] : undefined;
      const ante = fighter?.antes.find(item => item.anteId === answer.anteId);
      if (!ante || (ante.limited && p.roleAntesUsed.includes(ante.anteId)) || !conditionMatches(state, player, ante.condition)) throw new Error('Role ante is no longer legal');
      if (ante.limited) p.roleAntesUsed.push(ante.anteId);
      state.antePasses = 0;
      emit(state, 'ante.role', { player, anteId: ante.anteId });
      schedule(state, [{ type: 'operations', player, operations: ante.operations, index: 0, ante: true }, { type: 'flow', step: 'ante', player: other(player) }]);
      return;
    }
    default: throw new Error('Not a flow answer');
  }
}
