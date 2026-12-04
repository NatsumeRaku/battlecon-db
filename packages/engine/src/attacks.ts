import type { MatchState, PlayerId, Ruleset } from './types.js';
import { emit } from './state.js';

/** Rulebook B p21: the Switch leaves play, the base returns, and one physical finisher replaces the pair. */
export function finishAttack(state: MatchState, player: PlayerId, ruleset: Ruleset): void {
  const p = state.players[player];
  const attack = p.attack;
  const style = attack ? ruleset.cards[state.instances[attack.style]!.defId] : undefined;
  if (!attack || attack.finisher || !style?.isSwitch || !p.finisher || p.finisherUsed || p.resource < p.life) throw new Error('Finisher replacement is unavailable');
  const cost = p.life;
  p.resource -= cost;
  p.removed.push(attack.style);
  p.hand.push(attack.base, ...attack.clashPool);
  attack.clashPool = [];
  attack.finisher = p.finisher;
  p.finisherUsed = true;
  emit(state, 'attack.replaced', { player, finisher: p.finisher, face: state.instances[p.finisher]!.defId, removed: attack.style, returned: attack.base, cost });
}

export function flipFinisher(state: MatchState, player: PlayerId, _ruleset: Ruleset): void {
  const p = state.players[player];
  if (!p.finisher || p.finisherUsed) return;
  const instance = state.instances[p.finisher]!;
  const next = instance.faceIds?.find(face => face !== instance.defId);
  if (!next) throw new Error('The finisher has no alternate face');
  const previous = instance.defId;
  instance.defId = next;
  emit(state, 'finisher.flipped', { player, instanceId: instance.instanceId, previous, face: next });
}
