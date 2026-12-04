import type { EffectValues, Frame, MatchState, Operation, PlayerId, Ruleset } from './types.js';
import { decision, emit, schedule } from './state.js';

type OperationsFrame = Extract<Frame, { type: 'operations' }>;
type ComponentOperation = Extract<Operation, { type: 'components' }>;
type ComponentInstance = MatchState['players'][PlayerId]['components'][number];

export function componentCandidates(state: MatchState, player: PlayerId, group: string, action: ComponentOperation['action'], componentIds?: string[]): ComponentInstance[] {
  return state.players[player].components.filter(component => component.group === group
    && (!componentIds || componentIds.includes(component.componentId) || componentIds.includes(component.instanceId))
    && (action === 'regain' || action === 'regainAll'
      ? component.zone === 'depleted' && component.regainLockedBeat !== state.beat
      : action === 'returnAnted'
        ? component.zone === 'depleted' && component.antedBeat === state.beat
        : component.zone === 'supply'));
}

/** A result is copied to the waiting continuation, including after a JSON round trip. */
export function updateValues(state: MatchState, frame: OperationsFrame, values: EffectValues): void {
  frame.values = { ...frame.values, ...values };
  if (!frame.frameId) return;
  const continuation = state.stack.findLast((item): item is OperationsFrame => item.type === 'operations' && item.frameId === frame.frameId);
  if (continuation) continuation.values = { ...continuation.values, ...values };
}

export function resolveComponents(state: MatchState, frame: OperationsFrame, operation: ComponentOperation, ruleset: Ruleset): void {
  const candidates = componentCandidates(state, frame.player, operation.group, operation.action, operation.componentIds);
  const multiple = operation.action === 'useAll' || operation.action === 'regainAll' || operation.action === 'returnAnted';
  // Identical shield copies are interchangeable; elements have different component IDs.
  const choices = candidates.filter((component, index) => candidates.findIndex(other => other.componentId === component.componentId) === index);
  if (!multiple && choices.length > 1) {
    decision(state, frame.player, 'option', choices.map(component => ({
      id: component.instanceId, label: component.componentId, data: { componentId: component.componentId, instanceId: component.instanceId },
      answer: {
        type: 'frames', frames: [{
          type: 'operations', player: frame.player,
          operations: [{ ...operation, componentIds: [component.instanceId] }], index: 0,
          ...(frame.frameId ? { frameId: frame.frameId } : {}),
          ...(frame.context ? { context: frame.context } : {}),
          ...(frame.values ? { values: { ...frame.values } } : {}),
          ...(frame.ante ? { ante: true } : {}),
          ...(frame.group ? { group: frame.group } : {}),
        }],
      },
    })));
    return;
  }
  const selected = multiple ? candidates : candidates.slice(0, 1);
  const isRegain = operation.action === 'regain' || operation.action === 'regainAll';
  if (isRegain) updateValues(state, frame, { regained: selected.length });
  const useFrames: Frame[] = [];
  for (const component of selected) {
    const recovering = isRegain || operation.action === 'returnAnted';
    component.zone = recovering ? 'supply' : 'depleted';
    if (recovering) {
      component.antedBeat = null;
      delete component.regainLockedBeat;
    } else {
      if (frame.ante) component.antedBeat = state.beat;
      if (operation.lockRegainThisBeat) component.regainLockedBeat = state.beat;
    }
    emit(state, recovering ? 'component.regained' : 'component.spent', {
      player: frame.player, instanceId: component.instanceId, componentId: component.componentId,
      action: operation.action, zone: component.zone,
    });
    if (operation.action === 'use' || operation.action === 'useAll') {
      const fighterId = state.players[frame.player].fighterId;
      const definition = fighterId ? ruleset.fighters?.[fighterId]?.components.find(item => item.componentId === component.componentId) : undefined;
      if (!definition) throw new Error(`Missing component definition ${component.componentId}`);
      useFrames.push({
        type: 'operations', player: frame.player, operations: definition.onUse, index: 0,
        group: component.group,
        ...(frame.context ? { context: frame.context } : {}),
        ...(frame.values ? { values: { ...frame.values } } : {}),
        ...(frame.ante ? { ante: true } : {}),
      });
    }
  }
  schedule(state, useFrames);
}
