import { advance, createMatch } from '../src/index.js';
import type { CardDefinition, EffectDefinition, MatchConfig, MatchState, PlayerId, PromptOption, Ruleset } from '../src/index.js';

export function card(defId: string, kind: CardDefinition['kind'], stats: Partial<CardDefinition['stats']> = {}, effectIds: string[] = []): CardDefinition {
  return { defId, kind, stats: {
    range: { kind: 'add', min: kind === 'base' ? 1 : 0, max: kind === 'base' ? 4 : 0 },
    power: { kind: 'add', value: kind === 'base' ? 3 : 0 },
    priority: { kind: 'add', value: 0 }, guard: { kind: 'add', value: kind === 'base' ? 3 : 0 }, ...stats,
  }, effectIds, sources: ['test fixture; rulebook-cn-a p4, rulebook-cn-b p19-25'] };
}
export function fixture() {
  const ruleset: Ruleset = { id: 'v4.2-scenarios', version: '0.1.0', contentHash: 'synthetic-fixtures-v1', cards: {}, effects: {} };
  for (const id of ['a', 'b', 'c', 'd', 'e']) ruleset.cards[`style:${id}`] = card(`style:${id}`, 'style');
  for (const [id, priority] of [['slow', 1], ['fast', 4], ['shot', 2], ['grasp', 5], ['dodge', 3]] as const) {
    ruleset.cards[`base:${id}`] = card(`base:${id}`, 'base', { priority: { kind: 'add', value: priority } });
  }
  const deck = Object.keys(ruleset.cards);
  const seat = () => ({ cards: [...deck], discard1: ['style:d', 'base:shot'], discard2: ['style:e', 'base:grasp'] });
  const config: MatchConfig = { matchId: 'test-match', initiative: 'p1', players: { p1: seat(), p2: seat() } };
  return { ruleset, config, start: () => createMatch(config, ruleset) };
}
export function select(state: MatchState, ruleset: Ruleset, player: PlayerId, option: string | ((option: PromptOption) => boolean)): MatchState {
  const prompt = state.decisions[player]?.prompt;
  if (!prompt) throw new Error(`No decision for ${player}`);
  const selected = typeof option === 'string' ? prompt.options.find(item => item.id === option) : prompt.options.find(option);
  if (!selected) throw new Error(`Missing option: ${String(option)}`);
  const result = advance(state, { matchId: state.matchId, commandId: `command:${state.commands.length + 1}`, player, promptId: prompt.promptId, answer: selected.id }, ruleset);
  if (!result.accepted) throw new Error(result.error);
  return result.state;
}
export function pair(state: MatchState, ruleset: Ruleset, player: PlayerId, style: string, base: string): MatchState {
  return select(state, ruleset, player, option => {
    const answer = state.decisions[player]!.answers[option.id]!;
    return answer.type === 'attack' && state.instances[answer.style]!.defId === style && state.instances[answer.base]!.defId === base;
  });
}
export function reveal(state: MatchState, ruleset: Ruleset, bases: [string, string] = ['base:fast', 'base:slow']): MatchState {
  state = pair(state, ruleset, 'p1', 'style:a', bases[0]);
  state = pair(state, ruleset, 'p2', 'style:b', bases[1]);
  state = select(state, ruleset, state.initiative, 'pass');
  return select(state, ruleset, state.initiative === 'p1' ? 'p2' : 'p1', 'pass');
}
export function addEffect(ruleset: Ruleset, cardId: string, effect: Omit<EffectDefinition, 'sources'>): void {
  ruleset.effects[effect.effectId] = { ...effect, sources: ['synthetic scenario; rulebook-cn-a p6-7'] };
  ruleset.cards[cardId]!.effectIds.push(effect.effectId);
}
