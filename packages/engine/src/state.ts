import type { CombatStats, Decision, EffectDefinition, Frame, GameEvent, Json, MatchState, PlayerId, RangeValue, Ruleset, Scalar, Timing } from './types.js';

export const players: PlayerId[] = ['p1', 'p2'];
export const other = (player: PlayerId): PlayerId => player === 'p1' ? 'p2' : 'p1';
export function uid(state: MatchState, prefix: string): string { return `${prefix}:${state.nextId++}`; }
export function emit(state: MatchState, type: string, data: { [key: string]: Json }, visibility: GameEvent['visibility'] = 'public'): void {
  state.events.push({ seq: state.events.length + 1, beat: state.beat, type, visibility, data });
}
/** Frames are provided in execution order; the last array entry is the top of the stack. */
export function schedule(state: MatchState, frames: Frame[]): void { state.stack.push(...frames.toReversed()); }
export function decision(state: MatchState, player: PlayerId, kind: Decision['prompt']['kind'], options: { id: string; label: string; data: Json; answer: Decision['answers'][string] }[], canSkip = false): void {
  if (state.decisions[player]) throw new Error(`Decision already pending for ${player}`);
  state.decisions[player] = {
    prompt: { promptId: uid(state, 'prompt'), player, kind, canSkip, options: options.map(({ id, label, data }) => ({ id, label, data })) },
    answers: Object.fromEntries(options.map(({ id, answer }) => [id, answer])),
  };
}
function scalar(values: Scalar[]): number | null {
  const fixed = values.filter((value): value is Extract<Scalar, { kind: 'add' | 'set' }> => value.kind === 'set');
  if (fixed.length > 1) throw new Error('Conflicting fixed numeric values');
  if (fixed.length) return fixed[0]!.value;
  if (values.some(value => value.kind === 'na')) return null;
  return values.reduce((sum, value) => sum + (value.kind === 'na' ? 0 : value.value), 0);
}
/** Definitions explicitly state additive/fixed/N/A semantics, independently of card names. */
export function getStats(state: MatchState, player: PlayerId, ruleset: Ruleset): CombatStats {
  const p = state.players[player];
  const attack = p.attack;
  if (!attack) return { range: null, power: null, priority: 0, guard: 0, armor: 0, tieBreaker: false, stunImmune: false, avoid: false };
  const defs = (attack.finisher ? [attack.finisher] : [attack.style, attack.base]).map(id => ruleset.cards[state.instances[id]!.defId]!);
  const bonuses = p.bonuses.filter(bonus => bonus.starts <= state.beat && (bonus.ends === null || state.beat <= bonus.ends));
  const bonusFor = (stat: string): number => bonuses.filter(bonus => bonus.stat === stat).reduce((sum, bonus) => sum + bonus.amount, 0);
  const ranges = defs.map(def => def.stats.range);
  const fixedRange = ranges.filter((value): value is Exclude<RangeValue, { kind: 'na' }> => value.kind === 'set');
  if (fixedRange.length > 1) throw new Error('Conflicting fixed ranges');
  const rawRange = fixedRange.length ? { min: fixedRange[0]!.min, max: fixedRange[0]!.max } : ranges.some(value => value.kind === 'na') ? null : {
    min: ranges.reduce((sum, value) => sum + (value.kind === 'na' ? 0 : value.min), 0),
    max: ranges.reduce((sum, value) => sum + (value.kind === 'na' ? 0 : value.max), 0),
  };
  const range = rawRange === null ? null : {
    min: Math.max(0, rawRange.min + (fixedRange.length ? 0 : bonusFor('rangeMin'))),
    max: Math.max(0, rawRange.max + (fixedRange.length ? 0 : bonusFor('rangeMax'))),
  };
  if (range) range.max = Math.max(range.min, range.max);
  const numeric = (stat: 'power' | 'priority' | 'guard'): number | null => {
    const raw = scalar(defs.map(def => def.stats[stat]));
    return raw === null ? null : raw + (defs.some(def => def.stats[stat].kind === 'set') ? 0 : p.modifiers[stat] + bonusFor(stat));
  };
  const power = numeric('power');
  return {
    range, power: power === null ? null : Math.max(0, power), priority: numeric('priority') ?? 0,
    guard: Math.max(0, numeric('guard') ?? 0),
    armor: Math.max(0, defs.reduce((sum, def) => sum + (def.stats.armor ?? 0), 0) + p.modifiers.armor + bonusFor('armor') - p.armorSpent),
    tieBreaker: defs.some(def => def.stats.tieBreaker), stunImmune: defs.some(def => def.stats.stunImmune) || bonusFor('stunImmune') > 0,
    avoid: bonusFor('avoid') > 0,
  };
}
export function activeEffects(state: MatchState, player: PlayerId, ruleset: Ruleset, timing: Timing): { key: string; effect: EffectDefinition }[] {
  const attack = state.players[player].attack;
  const effects: { key: string; effect: EffectDefinition }[] = [];
  for (const id of attack ? (attack.finisher ? [attack.finisher] : [attack.style, attack.base]) : []) {
    for (const effectId of ruleset.cards[state.instances[id]!.defId]!.effectIds) {
      const effect = ruleset.effects[effectId]!;
      if (effect.timing === timing) effects.push({ key: `${id}/${effectId}`, effect });
    }
  }
  const fighterId = state.players[player].fighterId;
  const fighter = fighterId ? ruleset.fighters?.[fighterId] : undefined;
  for (const effectId of fighter?.effectIds ?? []) {
    const effect = ruleset.effects[effectId]!;
    if (effect.timing === timing) effects.push({ key: `fighter:${player}:${fighterId}/${effectId}`, effect });
  }
  for (const status of state.statuses.filter(status => status.owner === player)) {
    const effect = ruleset.effects[status.effectId]!;
    if (effect.timing === timing) effects.push({ key: `${status.instanceId}/${status.effectId}`, effect });
  }
  return effects;
}
export function finish(state: MatchState, winner: PlayerId, reason: string): void {
  state.winner = winner;
  state.phase = 'finished';
  state.stack = [];
  state.decisions = {};
  emit(state, 'match.ended', { winner, reason });
}
export function checkDefeat(state: MatchState): boolean {
  for (const player of players) if (state.players[player].life <= 0) { finish(state, other(player), 'defeat'); return true; }
  return false;
}
