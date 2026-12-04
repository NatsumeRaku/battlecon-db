import type { AdvanceResult, Command, MatchConfig, MatchState, PlayerId, PlayerState, Ruleset } from './types.js';
import { emit, players, schedule } from './state.js';
import { resolveEffectFrame, resumeEffectAnswer } from './effects.js';
import { resolveFlow, resumeFlowAnswer } from './flow.js';

const ENGINE_VERSION = '0.2.0';
/** Exact canonical data, rather than a non-cryptographic hash. The first subset is small. */
function definitionSignature(ruleset: Ruleset): string {
  const canonical = (value: unknown): unknown => {
    if (Array.isArray(value)) return value.map(canonical);
    if (value !== null && typeof value === 'object') return Object.fromEntries(Object.entries(value).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0).map(([key, item]) => [key, canonical(item)]));
    if (typeof value === 'function' || typeof value === 'symbol' || typeof value === 'bigint' || (typeof value === 'number' && !Number.isFinite(value))) throw new Error('Ruleset must contain JSON data');
    return value;
  };
  return JSON.stringify(canonical(ruleset));
}
function assertVersion(state: MatchState, ruleset: Ruleset): void {
  if (state.engineVersion !== ENGINE_VERSION || state.ruleset.id !== ruleset.id || state.ruleset.version !== ruleset.version || state.ruleset.contentHash !== ruleset.contentHash || state.definitionSignature !== definitionSignature(ruleset)) {
    throw new Error('Ruleset version or content hash mismatch');
  }
}
function safeInteger(value: number, min: number, max = Number.MAX_SAFE_INTEGER): void {
  if (!Number.isSafeInteger(value) || value < min || value > max) throw new Error(`Invalid integer: ${value}`);
}
function validateRuleset(ruleset: Ruleset): void {
  if (!ruleset.id || !ruleset.version || !ruleset.contentHash) throw new Error('Ruleset identity is required');
  for (const [id, card] of Object.entries(ruleset.cards)) {
    if (!id || id !== card.defId || !['style', 'base', 'finisher'].includes(card.kind) || !card.sources.length) throw new Error(`Invalid card definition: ${id}`);
    if (card.isSwitch && card.kind !== 'style') throw new Error('Switch must be a style');
    if (new Set(card.effectIds).size !== card.effectIds.length) throw new Error(`Duplicate card effect: ${id}`);
    for (const effectId of card.effectIds) if (!Object.hasOwn(ruleset.effects, effectId)) throw new Error(`Unsupported effect: ${effectId}`);
    for (const name of ['power', 'priority', 'guard'] as const) {
      const value = card.stats[name];
      if (!['add', 'set', 'na'].includes(value.kind)) throw new Error(`Unknown stat semantics: ${id}/${name}`);
      if (value.kind !== 'na') safeInteger(value.value, -Number.MAX_SAFE_INTEGER);
    }
    const range = card.stats.range;
    if (!['add', 'set', 'na'].includes(range.kind)) throw new Error(`Unknown range semantics: ${id}`);
    if (range.kind !== 'na') { safeInteger(range.min, -Number.MAX_SAFE_INTEGER); safeInteger(range.max, range.min); }
    if (card.stats.armor !== undefined) safeInteger(card.stats.armor, 0);
  }
  for (const [id, effect] of Object.entries(ruleset.effects)) {
    if (id !== effect.effectId || !effect.sources.length) throw new Error(`Invalid effect definition: ${id}`);
  }
  for (const [id, fighter] of Object.entries(ruleset.fighters ?? {})) {
    if (id !== fighter.fighterId || !fighter.sources.length) throw new Error(`Invalid fighter: ${id}`);
    for (const defId of fighter.cardIds) if (!Object.hasOwn(ruleset.cards, defId) || ruleset.cards[defId]!.kind === 'finisher') throw new Error(`Invalid fighter card: ${defId}`);
    if (fighter.finisherIds.length !== 2 || new Set(fighter.finisherIds).size !== 2) throw new Error('A fighter needs two distinct finisher faces');
    for (const defId of fighter.finisherIds) if (!Object.hasOwn(ruleset.cards, defId) || ruleset.cards[defId]!.kind !== 'finisher') throw new Error(`Invalid finisher: ${defId}`);
    for (const effectId of fighter.effectIds) if (!Object.hasOwn(ruleset.effects, effectId)) throw new Error(`Unsupported fighter effect: ${effectId}`);
    if (new Set(fighter.components.map(component => component.componentId)).size !== fighter.components.length) throw new Error('Duplicate component definition');
    for (const component of fighter.components) {
      if (!component.componentId || !component.group || !component.sources.length) throw new Error('Invalid component definition');
      safeInteger(component.count, 0);
    }
    if (new Set(fighter.antes.map(ante => ante.anteId)).size !== fighter.antes.length) throw new Error('Duplicate role ante');
  }
}

/** Deterministic: the host supplies the initial initiative; no clock, random source, network or file I/O. */
export function createMatch(config: MatchConfig, ruleset: Ruleset): MatchState {
  validateRuleset(ruleset);
  if (!config.matchId || !players.includes(config.initiative)) throw new Error('Invalid match identity or initiative');
  const state: MatchState = {
    schemaVersion: 1, matchId: config.matchId, ruleset: { id: ruleset.id, version: ruleset.version, contentHash: ruleset.contentHash },
    engineVersion: ENGINE_VERSION, definitionSignature: definitionSignature(ruleset),
    beat: 1, phase: 'setup', initiative: config.initiative, boardSize: 7, energyPool: 45, finalBeat: false, winner: null,
    players: {} as Record<PlayerId, PlayerState>, instances: {}, statuses: [], decisions: {}, stack: [], events: [], commands: [],
    nextId: 1, antePasses: 0, clashChoices: {}, clashExhausted: false, revealResolved: { p1: [], p2: [] },
  };
  for (const player of players) {
    const source = config.players[player];
    const p: PlayerState = {
      life: source.life ?? 20, position: source.position ?? (player === 'p1' ? 3 : 5), resource: source.resource ?? 2,
      hand: [], discard1: [], discard2: [], removed: [], attack: null, locked: false, stunned: false, damageTaken: 0,
      modifiers: { power: 0, priority: 0, guard: 0, armor: 0 }, armorSpent: 0, anteUsed: [],
      roleAntesUsed: [], components: [], bonuses: [], finisher: null, finisherUsed: false,
    };
    if (source.fighterId !== undefined) {
      const fighter = Object.hasOwn(ruleset.fighters ?? {}, source.fighterId) ? ruleset.fighters![source.fighterId] : undefined;
      if (!fighter) throw new Error(`Unsupported fighter: ${source.fighterId}`);
      if (JSON.stringify([...source.cards].sort()) !== JSON.stringify([...fighter.cardIds].sort())) throw new Error('Selected cards do not match the complete fighter kit');
      if (!source.finisher || !fighter.finisherIds.includes(source.finisher)) throw new Error('An available finisher face must be selected');
      p.fighterId = source.fighterId;
      for (const component of fighter.components) for (let index = 0; index < component.count; index++) p.components.push({
        instanceId: `${player}:component:${component.componentId}:${index + 1}`, componentId: component.componentId, group: component.group, zone: 'supply', antedBeat: null,
      });
      p.finisher = `${player}:finisher`;
      state.instances[p.finisher] = { instanceId: p.finisher, defId: source.finisher, owner: player, faceIds: [...fighter.finisherIds] };
    } else if (source.finisher !== undefined) throw new Error('Finisher selection requires a fighter');
    safeInteger(p.life, 1); safeInteger(p.position, 1, 7); safeInteger(p.resource, 0, 10);
    source.cards.forEach((defId, index) => {
      if (!Object.hasOwn(ruleset.cards, defId)) throw new Error(`Unsupported definition: ${defId}`);
      if (ruleset.cards[defId]!.kind === 'finisher') throw new Error('Finisher faces cannot be put into the hand');
      const instanceId = `${player}:card:${index + 1}`;
      state.instances[instanceId] = { instanceId, defId, owner: player };
      p.hand.push(instanceId);
    });
    for (const zone of ['discard1', 'discard2'] as const) {
      for (const defId of source[zone]) {
        const instanceId = p.hand.find(id => state.instances[id]!.defId === defId);
        if (!instanceId) throw new Error(`Initial discard is unavailable: ${player}/${defId}`);
        p.hand.splice(p.hand.indexOf(instanceId), 1);
        p[zone].push(instanceId);
      }
      const kinds = p[zone].map(id => ruleset.cards[state.instances[id]!.defId]!.kind);
      if (kinds.length && (kinds.length !== 2 || !kinds.includes('style') || !kinds.includes('base'))) throw new Error('Initial discard must contain one style and one base');
    }
    state.players[player] = p;
  }
  if (state.players.p1.position === state.players.p2.position) throw new Error('Fighters cannot share a space');
  state.energyPool = config.energyPool ?? (45 - state.players.p1.resource - state.players.p2.resource);
  safeInteger(state.energyPool, 0);
  emit(state, 'match.created', { matchId: config.matchId, rulesetId: ruleset.id, version: ruleset.version, contentHash: ruleset.contentHash });
  schedule(state, [{ type: 'flow', step: 'setup' }]);
  run(state, ruleset);
  return state;
}

function run(state: MatchState, ruleset: Ruleset): void {
  let steps = 0;
  while (state.stack.length && !Object.keys(state.decisions).length && state.phase !== 'finished') {
    if (++steps > 10000) throw new Error('Resolution exceeded the step limit; inspect effect recursion');
    const frame = state.stack.pop()!;
    if (frame.type === 'flow') resolveFlow(state, frame, ruleset);
    else resolveEffectFrame(state, frame, ruleset);
  }
  if (!state.stack.length && !Object.keys(state.decisions).length && state.phase !== 'finished') throw new Error('Resolution stopped without a decision or result');
}

function validCommand(command: Command): boolean {
  return command !== null && typeof command === 'object' && ['matchId', 'commandId', 'promptId', 'answer'].every(key => typeof command[key as keyof Command] === 'string' && command[key as keyof Command].length > 0)
    && players.includes(command.player);
}
/** The authenticated host supplies player. Matching retries are idempotent; IDs cannot be reused for a different answer. */
export function advance(state: MatchState, command: Command, ruleset: Ruleset): AdvanceResult {
  const reject = (error: string): AdvanceResult => ({ accepted: false, state, events: [], error });
  try { assertVersion(state, ruleset); } catch { return reject('ruleset_mismatch'); }
  if (!validCommand(command)) return reject('invalid_command');
  if (command.matchId !== state.matchId) return reject('wrong_match');
  const previous = state.commands.find(accepted => accepted.commandId === command.commandId);
  if (previous) {
    const equal = previous.player === command.player && previous.promptId === command.promptId && previous.answer === command.answer && previous.matchId === command.matchId;
    return equal ? { accepted: true, state, events: [] } : reject('command_id_reused');
  }
  if (state.phase === 'finished') return reject('match_finished');
  const pending = state.decisions[command.player];
  if (!pending || pending.prompt.promptId !== command.promptId) return reject('stale_or_foreign_prompt');
  if (!Object.hasOwn(pending.answers, command.answer)) return reject('illegal_answer');
  const next = structuredClone(state);
  const answer = next.decisions[command.player]!.answers[command.answer]!;
  delete next.decisions[command.player];
  next.commands.push({ matchId: command.matchId, commandId: command.commandId, promptId: command.promptId, player: command.player, answer: command.answer });
  if (answer.type === 'effect' || answer.type === 'frames') resumeEffectAnswer(next, answer, ruleset);
  else resumeFlowAnswer(next, command.player, answer, ruleset);
  run(next, ruleset);
  return { accepted: true, state: next, events: next.events.slice(state.events.length) };
}

export function replay(config: MatchConfig, commands: readonly Command[], ruleset: Ruleset): MatchState {
  let state = createMatch(config, ruleset);
  for (const command of commands) {
    const result = advance(state, command, ruleset);
    if (!result.accepted) throw new Error(`Replay rejected ${command.commandId}: ${result.error}`);
    state = result.state;
  }
  return state;
}

export function serializeMatch(state: MatchState): string { return JSON.stringify(state); }
/** For trusted server storage. Network input enters through advance, never through snapshot replacement. */
export function restoreMatch(snapshot: string, ruleset: Ruleset): MatchState {
  const state = JSON.parse(snapshot) as MatchState;
  if (!state || state.schemaVersion !== 1 || typeof state.matchId !== 'string' || !Array.isArray(state.stack) || !Array.isArray(state.commands)) throw new Error('Invalid match snapshot');
  assertVersion(state, ruleset);
  for (const instance of Object.values(state.instances)) if (!Object.hasOwn(ruleset.cards, instance.defId)) throw new Error(`Snapshot references unsupported definition: ${instance.defId}`);
  return state;
}
