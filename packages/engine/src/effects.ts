import type { Amount, Answer, Bonus, Condition, Duration, EffectValues, Frame, MatchState, MoveContext, MovementKind, Operation, PlayerId, Ruleset } from './types.js';
import { activeEffects, checkDefeat, decision, emit, getStats, other, schedule, uid } from './state.js';
import { componentCandidates, resolveComponents, updateValues } from './components.js';
import { finishAttack, flipFinisher } from './attacks.js';

type TimingFrame = Extract<Frame, { type: 'timing' }>;
type MoveFrame = Extract<Frame, { type: 'move' }>;
type OperationsFrame = Extract<Frame, { type: 'operations' }>;

function integer(value: number, name: string): number {
  if (!Number.isSafeInteger(value) || value < 0) throw new Error(`${name} must be a nonnegative safe integer`);
  return value;
}
function unreachable(value: never): never { throw new Error(`Unknown effect instruction: ${JSON.stringify(value)}`); }

/** Resolve the action by ID, rather than object identity: JSON serialization breaks shared references. */
function currentContext(state: MatchState, context: MoveContext | undefined): MoveContext | undefined {
  if (!context) return undefined;
  const pending = state.stack.findLast((frame): frame is MoveFrame => frame.type === 'move' && frame.actionId === context.actionId);
  return pending ? {
    actionId: pending.actionId, player: pending.player, direction: pending.direction, distance: pending.distance,
    ...(pending.movementKind ? { movementKind: pending.movementKind } : {}),
  } : context;
}

export function conditionMatches(state: MatchState, player: PlayerId, condition: Condition | undefined, context?: MoveContext, values?: EffectValues): boolean {
  if (!condition) return true;
  const move = currentContext(state, context);
  const movementKind = move?.movementKind ?? move?.direction;
  switch (condition.type) {
    case 'resourceAtLeast': return state.players[player].resource >= condition.amount;
    case 'lifeAtMost': return state.players[player].life <= condition.amount;
    case 'distance': {
      const distance = Math.abs(state.players[player].position - state.players[other(player)].position);
      return distance >= condition.min && distance <= condition.max;
    }
    case 'opponentMove': return move !== undefined && move.player === other(player)
      && (movementKind === 'advance' || movementKind === 'retreat')
      && (condition.direction === undefined || condition.direction === movementKind)
      && (condition.min === undefined || move.distance >= condition.min);
    case 'componentAvailable': return componentCandidates(state, player, condition.group, 'use').length > 0;
    case 'canRegain': return componentCandidates(state, player, condition.group, 'regain').length > 0;
    case 'movedPast': return values?.movedPast === true;
    case 'canFinish': {
      const p = state.players[player];
      return p.attack !== null && !p.attack.finisher && p.finisher !== null && !p.finisherUsed && p.resource >= p.life;
    }
    case 'all': return condition.conditions.every(part => conditionMatches(state, player, part, context, values));
    default: return unreachable(condition);
  }
}

function availableEffects(state: MatchState, frame: TimingFrame, ruleset: Ruleset) {
  const seen = new Set(frame.resolved);
  return activeEffects(state, frame.player, ruleset, frame.timing).filter(({ key, effect }) => {
    if (seen.has(key)) return false;
    seen.add(key);
    return conditionMatches(state, frame.player, effect.condition, frame.context, frame.values);
  });
}

function effectOperations(frame: TimingFrame, operations: Operation[]): Frame {
  return { type: 'operations', player: frame.player, operations, index: 0, ...(frame.context ? { context: frame.context } : {}), ...(frame.values ? { values: { ...frame.values } } : {}) };
}

function childOperations(frame: OperationsFrame, operations: Operation[]): OperationsFrame {
  return {
    type: 'operations', player: frame.player, operations, index: 0,
    ...(frame.context ? { context: frame.context } : {}),
    ...(frame.values ? { values: { ...frame.values } } : {}),
    ...(frame.ante ? { ante: true } : {}), ...(frame.group ? { group: frame.group } : {}),
  };
}

function readAmount(state: MatchState, frame: OperationsFrame, amount: Amount): number {
  const result = typeof amount === 'number' ? amount : (
    amount.field === 'armorPrevented' ? state.players[frame.player].armorSpent : frame.values?.[amount.field] ?? 0
  ) * (amount.multiplier ?? 1);
  if (!Number.isSafeInteger(result)) throw new Error('Effect amount must resolve to a safe integer');
  return result;
}

function addBonus(state: MatchState, player: PlayerId, stat: Bonus['stat'], amount: number, duration: Duration = 'beat', group: string | null = null): void {
  const starts = state.beat + (duration === 'nextBeat' ? 1 : 0);
  state.players[player].bonuses.push({ bonusId: uid(state, 'bonus'), stat, amount, group, starts, ends: duration === 'duel' ? null : starts });
  emit(state, 'bonus.added', { player, stat, amount, group, starts, ends: duration === 'duel' ? null : starts });
}

function markResolved(state: MatchState, frame: TimingFrame, key: string): void {
  frame.resolved.push(key);
  if (frame.timing === 'reveal' && !state.revealResolved[frame.player].includes(key)) state.revealResolved[frame.player].push(key);
}

function resolveTiming(state: MatchState, frame: TimingFrame, ruleset: Ruleset): void {
  const candidates = availableEffects(state, frame, ruleset);
  if (!candidates.length) return;
  // The timing frame is revisited after each effect. Conditions are evaluated against the new state.
  schedule(state, [frame]);
  if (candidates.length === 1 && !candidates[0]!.effect.optional) {
    const { key, effect } = candidates[0]!;
    markResolved(state, frame, key);
    emit(state, 'effect.resolved', { player: frame.player, effectKey: key, effectId: effect.effectId, timing: frame.timing });
    schedule(state, [effectOperations(frame, effect.operations)]);
    return;
  }
  const options = candidates.flatMap(({ key, effect }) => {
    const execute = {
      id: `execute:${key}`, label: effect.effectId, data: { effectKey: key, action: 'execute' },
      answer: { type: 'effect' as const, effectKey: key },
    };
    return effect.optional ? [execute, {
      id: `skip:${key}`, label: `Skip ${effect.effectId}`, data: { effectKey: key, action: 'skip' },
      answer: { type: 'effect' as const, effectKey: key, skip: true },
    }] : [execute];
  });
  decision(state, frame.player, 'effect', options, candidates.some(({ effect }) => effect.optional));
}

/** One step counts a crossed occupied square as zero distance; direction is fixed for the action. */
function movementResult(state: MatchState, player: PlayerId, direction: MoveFrame['direction'], distance: number, asFarAsPossible: boolean): { position: number; distance: number } {
  const start = state.players[player].position;
  const opponent = state.players[other(player)].position;
  const toward = Math.sign(opponent - start);
  if (toward === 0) throw new Error('Fighters cannot occupy the same space');
  const step = direction === 'advance' ? toward : -toward;
  let position = start;
  let moved = 0;
  while (moved < distance) {
    let next = position + step;
    if (next === opponent) next += step;
    if (next < 1 || next > state.boardSize) break;
    position = next;
    moved += 1;
  }
  return moved === distance || asFarAsPossible ? { position, distance: moved } : { position: start, distance: 0 };
}

function moveFrame(state: MatchState, player: PlayerId, direction: MoveFrame['direction'], distance: number, asFarAsPossible: boolean, movementKind: MovementKind, resultFrameId?: string): MoveFrame {
  return { type: 'move', actionId: uid(state, 'move'), player, direction, distance, stage: 'before', asFarAsPossible, movementKind, ...(resultFrameId ? { resultFrameId } : {}) };
}

function moveOperation(state: MatchState, frame: OperationsFrame, operation: Extract<Operation, { type: 'move' }>): void {
  const player = frame.player;
  const context = frame.context;
  updateValues(state, frame, { movedPast: false, movedDistance: 0 });
  const moving = operation.target === 'self' ? player : other(player);
  const kindFor = (direction: MoveFrame['direction']): MovementKind => operation.movementKind
    ?? (operation.target === 'self' ? direction : direction === 'advance' ? 'pull' : 'push');
  const move = currentContext(state, context);
  const bound = (value: number | 'moveDistance'): number => {
    if (value === 'moveDistance' && !move) throw new Error('moveDistance requires a movement context');
    return integer(value === 'moveDistance' ? move!.distance : value, 'Movement distance');
  };
  const min = bound(operation.min);
  const max = bound(operation.max);
  if (max < min) throw new Error('Movement maximum is less than minimum');
  const directions: MoveFrame['direction'][] = operation.direction === 'either' ? ['advance', 'retreat'] : [operation.direction];
  const choices: { direction: MoveFrame['direction']; distance: number }[] = [];
  for (const direction of directions) {
    if (operation.asFarAsPossible) {
      const result = movementResult(state, moving, direction, max, true);
      if (result.distance > 0 || min === 0) choices.push({ direction, distance: max });
      continue;
    }
    for (let distance = min; distance <= max; distance += 1) {
      const result = movementResult(state, moving, direction, distance, false);
      if (result.distance === distance) choices.push({ direction, distance });
    }
  }
  if (!choices.length) return; // A fixed mandatory movement that cannot be completed has no effect.
  if (choices.length === 1) {
    const choice = choices[0]!;
    schedule(state, [moveFrame(state, moving, choice.direction, choice.distance, operation.asFarAsPossible ?? false, kindFor(choice.direction), frame.frameId)]);
    return;
  }
  decision(state, player, 'move', choices.map(choice => ({
    id: `${choice.direction}:${choice.distance}`, label: `${choice.direction} ${choice.distance}`,
    data: { player: moving, direction: choice.direction, distance: choice.distance, asFarAsPossible: operation.asFarAsPossible ?? false },
    answer: { type: 'frames', frames: [moveFrame(state, moving, choice.direction, choice.distance, operation.asFarAsPossible ?? false, kindFor(choice.direction), frame.frameId)] },
  })));
}

function resolveOperations(state: MatchState, frame: OperationsFrame, ruleset: Ruleset): void {
  const operation = frame.operations[frame.index];
  if (!operation) return;
  frame.frameId ??= uid(state, 'operations');
  frame.index += 1;
  if (frame.index < frame.operations.length) schedule(state, [frame]);
  const player = frame.player;
  switch (operation.type) {
    case 'move': moveOperation(state, frame, operation); return;
    case 'modify': {
      const target = operation.target === 'opponent' ? other(player) : player;
      const amount = readAmount(state, frame, operation.amount);
      if (operation.duration || operation.group || frame.group || operation.stat === 'rangeMin' || operation.stat === 'rangeMax') {
        addBonus(state, target, operation.stat, amount, operation.duration, operation.group ?? frame.group ?? null);
      } else state.players[target].modifiers[operation.stat] += amount;
      emit(state, 'stat.modified', { source: player, player: target, stat: operation.stat, amount });
      return;
    }
    case 'keyword': {
      const target = operation.target === 'opponent' ? other(player) : player;
      addBonus(state, target, operation.keyword, 1, operation.duration, operation.group ?? frame.group ?? null);
      return;
    }
    case 'removeBonuses': {
      const p = state.players[player];
      const count = p.bonuses.filter(bonus => bonus.group === operation.group).length;
      p.bonuses = p.bonuses.filter(bonus => bonus.group !== operation.group);
      emit(state, 'bonuses.removed', { player, group: operation.group, count });
      return;
    }
    case 'if':
      if (conditionMatches(state, player, operation.condition, frame.context, frame.values)) schedule(state, [childOperations(frame, operation.operations)]);
      return;
    case 'components': resolveComponents(state, frame, operation, ruleset); return;
    case 'finishAttack': finishAttack(state, player, ruleset); return;
    case 'flipFinisher': flipFinisher(state, player, ruleset); return;
    case 'gainResource': {
      const amount = integer(operation.amount, 'Resource gain');
      state.players[player].resource += amount;
      state.energyPool = Math.max(0, state.energyPool - amount);
      emit(state, 'resource.gained', { player, amount });
      return;
    }
    case 'loseLife': {
      const target = operation.target === 'self' ? player : other(player);
      const amount = Math.min(integer(operation.amount, 'Life loss'), Math.max(0, state.players[target].life - 1));
      state.players[target].life -= amount;
      emit(state, 'life.lost', { source: player, target, amount });
      return;
    }
    case 'damage': {
      const target = operation.target === 'self' ? player : other(player);
      schedule(state, [{ type: 'damage', source: player, target, amount: integer(operation.amount, 'Damage'), attack: false }]);
      return;
    }
    case 'replaceMove': {
      const context = frame.context;
      const pending = context ? state.stack.findLast((item): item is MoveFrame => item.type === 'move' && item.actionId === context.actionId && item.stage === 'execute') : undefined;
      if (!pending) throw new Error('Movement replacement requires a pending movement');
      const previousDistance = pending.distance;
      pending.distance = integer(operation.distance, 'Replacement distance');
      emit(state, 'move.replaced', { source: player, player: pending.player, actionId: pending.actionId, previousDistance, distance: pending.distance });
      return;
    }
    case 'choose': {
      if (!operation.options.length) throw new Error('An operation choice must have options');
      decision(state, player, 'option', operation.options.map(option => ({
        id: option.id, label: option.label, data: { optionId: option.id },
        answer: { type: 'frames', frames: [childOperations(frame, option.operations)] },
      })));
      return;
    }
    default: return unreachable(operation);
  }
}

function resolveMove(state: MatchState, frame: MoveFrame): void {
  integer(frame.distance, 'Movement distance');
  if (frame.distance === 0) return;
  if (frame.stage === 'before') {
    frame.stage = 'execute';
    const context: MoveContext = {
      actionId: frame.actionId, player: frame.player, direction: frame.direction, distance: frame.distance,
      ...(frame.movementKind ? { movementKind: frame.movementKind } : {}),
    };
    // Keep the actual action underneath both timing frames, so replacements can find it.
    schedule(state, [
      { type: 'timing', player: state.initiative, timing: 'beforeMove', resolved: [], context },
      { type: 'timing', player: other(state.initiative), timing: 'beforeMove', resolved: [], context },
      frame,
    ]);
    return;
  }
  if (frame.stage === 'execute') {
    const from = state.players[frame.player].position;
    const opponent = state.players[other(frame.player)].position;
    const result = movementResult(state, frame.player, frame.direction, frame.distance, frame.asFarAsPossible);
    if (result.distance === 0) return;
    state.players[frame.player].position = result.position;
    frame.crossed = Math.sign(from - opponent) !== Math.sign(result.position - opponent);
    if (frame.resultFrameId) {
      const continuation = state.stack.findLast((item): item is OperationsFrame => item.type === 'operations' && item.frameId === frame.resultFrameId);
      if (continuation) updateValues(state, continuation, { movedPast: frame.crossed, movedDistance: result.distance });
    }
    emit(state, 'fighter.moved', { player: frame.player, actionId: frame.actionId, direction: frame.direction, movementKind: frame.movementKind ?? frame.direction, from, to: result.position, distance: result.distance });
    schedule(state, [{ ...frame, distance: result.distance, stage: 'after' }]);
    return;
  }
  const context: MoveContext = {
    actionId: frame.actionId, player: frame.player, direction: frame.direction, distance: frame.distance,
    ...(frame.movementKind ? { movementKind: frame.movementKind } : {}),
  };
  schedule(state, [
    { type: 'timing', player: state.initiative, timing: 'afterMove', resolved: [], context },
    { type: 'timing', player: other(state.initiative), timing: 'afterMove', resolved: [], context },
  ]);
}

function resolveDamage(state: MatchState, frame: Extract<Frame, { type: 'damage' }>, ruleset: Ruleset): void {
  const amount = integer(frame.amount, 'Damage');
  const target = state.players[frame.target];
  const stats = getStats(state, frame.target, ruleset);
  const absorbed = frame.attack ? Math.min(amount, stats.armor) : 0;
  const dealt = amount - absorbed;
  target.armorSpent += absorbed;
  target.life -= dealt;
  target.damageTaken += dealt;
  const attack = state.players[frame.source].attack;
  if (frame.attack && attack) attack.damage += dealt;
  emit(state, 'damage.dealt', { source: frame.source, target: frame.target, amount: dealt, absorbed, attack: frame.attack });
  if (checkDefeat(state)) return;
  if (dealt > 0 && target.damageTaken > stats.guard && !stats.stunImmune && !target.stunned) {
    target.stunned = true;
    emit(state, 'fighter.stunned', { source: frame.source, player: frame.target });
  }
  if (dealt > 0) {
    const values: EffectValues = { damage: dealt, armorPrevented: absorbed };
    const frames: Frame[] = frame.attack ? [{ type: 'timing', player: frame.source, timing: 'damage', resolved: [], values }] : [];
    schedule(state, [...frames, { type: 'timing', player: frame.target, timing: 'receivedDamage', resolved: [], values }]);
  }
}

/** The caller has already popped frame. A suspended timing/operation persists its own continuation. */
export function resolveEffectFrame(state: MatchState, frame: Frame, ruleset: Ruleset): boolean {
  switch (frame.type) {
    case 'flow': return false;
    case 'timing': resolveTiming(state, frame, ruleset); return true;
    case 'operations': resolveOperations(state, frame, ruleset); return true;
    case 'move': resolveMove(state, frame); return true;
    case 'damage': resolveDamage(state, frame, ruleset); return true;
    default: return unreachable(frame);
  }
}

/** The command layer selects a stored, validated answer and removes its decision before calling. */
export function resumeEffectAnswer(state: MatchState, answer: Answer, ruleset: Ruleset): void {
  if (answer.type === 'frames') { schedule(state, answer.frames); return; }
  if (answer.type !== 'effect') throw new Error('Expected an effect answer');
  const frame = state.stack.findLast((item): item is TimingFrame => item.type === 'timing');
  if (!frame) throw new Error('No suspended timing for effect answer');
  const selected = availableEffects(state, frame, ruleset).find(({ key }) => key === answer.effectKey);
  if (!selected || (answer.skip && !selected.effect.optional)) throw new Error('Effect answer is no longer legal');
  markResolved(state, frame, selected.key);
  emit(state, answer.skip ? 'effect.skipped' : 'effect.resolved', {
    player: frame.player, effectKey: selected.key, effectId: selected.effect.effectId, timing: frame.timing,
  });
  if (!answer.skip) schedule(state, [effectOperations(frame, selected.effect.operations)]);
}
