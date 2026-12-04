import { describe, expect, it } from 'vitest';
import { resolveEffectFrame, resumeEffectAnswer } from '../src/effects.js';
import { getStats } from '../src/state.js';
import type { ComponentDefinition, EffectDefinition, Frame, MatchState, Operation, PlayerId, PlayerState, Ruleset, Timing } from '../src/types.js';

function player(position: number): PlayerState {
  return {
    life: 20, position, resource: 2, hand: [], discard1: [], discard2: [], removed: [],
    attack: null, locked: false, stunned: false, damageTaken: 0,
    modifiers: { power: 0, priority: 0, guard: 0, armor: 0 }, armorSpent: 0, anteUsed: [],
    roleAntesUsed: [], components: [], bonuses: [], finisher: null, finisherUsed: false,
  };
}
function fixture(): { state: MatchState; ruleset: Ruleset } {
  return {
    state: {
      schemaVersion: 1, matchId: 'effects-test', ruleset: { id: 'test', version: '1', contentHash: 'test' },
      engineVersion: '0.1.0', definitionSignature: 'effect-runner-fixture',
      beat: 1, phase: 'resolution', initiative: 'p1', boardSize: 7, energyPool: 40, finalBeat: false, winner: null,
      players: { p1: player(3), p2: player(5) }, instances: {}, statuses: [], decisions: {}, stack: [], events: [],
      commands: [], nextId: 1, antePasses: 0, clashChoices: {}, clashExhausted: false, revealResolved: { p1: [], p2: [] },
    },
    ruleset: { id: 'test', version: '1', contentHash: 'test', cards: {}, effects: {} },
  };
}
function addEffect(state: MatchState, ruleset: Ruleset, owner: PlayerId, effect: EffectDefinition): void {
  ruleset.effects[effect.effectId] = effect;
  state.statuses.push({ instanceId: effect.effectId, effectId: effect.effectId, owner, expires: 'beat' });
}
function effect(effectId: string, timing: Timing, operations: Operation[], extra: Partial<EffectDefinition> = {}): EffectDefinition {
  return { effectId, timing, operations, sources: ['synthetic engine test'], ...extra };
}
function operations(steps: Operation[], owner: PlayerId = 'p1'): Frame {
  return { type: 'operations', player: owner, operations: steps, index: 0 };
}
function run(state: MatchState, ruleset: Ruleset): void {
  let remaining = 1000;
  while (state.stack.length && !Object.keys(state.decisions).length && state.phase !== 'finished') {
    if (--remaining === 0) throw new Error('Unbounded fixture resolution');
    const frame = state.stack.pop()!;
    if (!resolveEffectFrame(state, frame, ruleset)) throw new Error('Fixture runner accepts effect frames only');
  }
}
function answer(state: MatchState, ruleset: Ruleset, optionId: string, player: PlayerId = 'p1'): void {
  const pending = state.decisions[player];
  if (!pending) throw new Error('No fixture decision');
  const selected = pending.answers[optionId];
  if (!selected) throw new Error(`Unknown fixture option ${optionId}`);
  delete state.decisions[player];
  resumeEffectAnswer(state, selected, ruleset);
  run(state, ruleset);
}

describe('effect timing and serialized continuations', () => {
  it('rescans conditions after each effect in the same timing', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('gain', 'start', [{ type: 'gainResource', amount: 1 }]));
    addEffect(state, ruleset, 'p1', effect('conditional', 'start', [{ type: 'modify', stat: 'power', amount: 2 }], { condition: { type: 'resourceAtLeast', amount: 3 } }));
    state.stack.push({ type: 'timing', player: 'p1', timing: 'start', resolved: [] });
    run(state, ruleset);
    expect(state.players.p1.modifiers.power).toBe(2);
    expect(state.events.filter(event => event.type === 'effect.resolved').map(event => event.data.effectId)).toEqual(['gain', 'conditional']);
    expect(state.stack).toEqual([]);
  });

  it('lets the owner order eligible mandatory effects', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('first', 'start', [{ type: 'gainResource', amount: 1 }]));
    addEffect(state, ruleset, 'p1', effect('second', 'start', [{ type: 'modify', stat: 'power', amount: 1 }]));
    state.stack.push({ type: 'timing', player: 'p1', timing: 'start', resolved: [] });
    run(state, ruleset);
    expect(state.decisions.p1?.prompt.options.map(option => option.id)).toEqual(['execute:first/first', 'execute:second/second']);
    answer(state, ruleset, 'execute:second/second');
    expect(state.events.filter(event => event.type === 'effect.resolved').map(event => event.data.effectId)).toEqual(['second', 'first']);
  });

  it('skips each optional effect independently and remembers reveal skips', () => {
    const { state, ruleset } = fixture();
    for (const id of ['one', 'two']) addEffect(state, ruleset, 'p1', effect(id, 'reveal', [{ type: 'gainResource', amount: 1 }], { optional: true }));
    state.stack.push({ type: 'timing', player: 'p1', timing: 'reveal', resolved: [] });
    run(state, ruleset);
    answer(state, ruleset, 'skip:one/one');
    expect(state.decisions.p1?.prompt.options.map(option => option.id)).toEqual(['execute:two/two', 'skip:two/two']);
    answer(state, ruleset, 'execute:two/two');
    expect(state.players.p1.resource).toBe(3);
    expect(state.revealResolved.p1).toEqual(['one/one', 'two/two']);
    expect(state.events.filter(event => event.type === 'effect.skipped')).toHaveLength(1);
  });

  it('resumes a nested operation choice after JSON serialization exactly once', () => {
    const { state, ruleset } = fixture();
    state.stack.push(operations([
      { type: 'gainResource', amount: 1 },
      { type: 'choose', options: [{ id: 'gain', label: 'Gain', operations: [{ type: 'gainResource', amount: 2 }] }] },
      { type: 'modify', stat: 'guard', amount: 3 },
    ]));
    run(state, ruleset);
    const restored: MatchState = JSON.parse(JSON.stringify(state));
    answer(restored, ruleset, 'gain');
    expect(restored.players.p1.resource).toBe(5);
    expect(restored.players.p1.modifiers.guard).toBe(3);
    expect(restored.events.filter(event => event.type === 'resource.gained')).toHaveLength(2);
    expect(restored.stack).toEqual([]);
  });
});

describe('movement insertion, replacement, and legal choices', () => {
  it('inserts Mimic-style retreat before the original advance and resumes it once', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('mimic-before', 'beforeMove', [{ type: 'move', target: 'self', direction: 'retreat', min: 'moveDistance', max: 'moveDistance', asFarAsPossible: true }], { condition: { type: 'opponentMove', direction: 'advance' } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'advance', min: 2, max: 2 }], 'p2'));
    run(state, ruleset);
    expect(state.players.p1.position).toBe(1);
    expect(state.players.p2.position).toBe(3);
    expect(state.events.filter(event => event.type === 'fighter.moved').map(event => event.data.player)).toEqual(['p1', 'p2']);
  });

  it('responds to completed retreat with an afterMove advance', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('mimic-after', 'afterMove', [{ type: 'move', target: 'self', direction: 'advance', min: 'moveDistance', max: 'moveDistance' }], { condition: { type: 'opponentMove', direction: 'retreat' } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'retreat', min: 1, max: 1 }], 'p2'));
    run(state, ruleset);
    expect(state.players.p1.position).toBe(4);
    expect(state.players.p2.position).toBe(6);
    expect(state.events.filter(event => event.type === 'fighter.moved').map(event => event.data.player)).toEqual(['p2', 'p1']);
  });

  it('preserves the original action when an inserted action pauses for a choice', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('interrupt-choice', 'beforeMove', [{
      type: 'choose', options: [{ id: 'retreat', label: 'Retreat first', operations: [{ type: 'move', target: 'self', direction: 'retreat', min: 1, max: 1 }] }],
    }], { condition: { type: 'opponentMove', direction: 'advance' } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'advance', min: 1, max: 1 }, { type: 'gainResource', amount: 1 }], 'p2'));
    run(state, ruleset);
    expect(state.players.p2.position).toBe(5);
    expect(state.players.p2.resource).toBe(2);
    const restored: MatchState = JSON.parse(JSON.stringify(state));
    answer(restored, ruleset, 'retreat');
    expect(restored.players.p1.position).toBe(2);
    expect(restored.players.p2.position).toBe(4);
    expect(restored.players.p2.resource).toBe(3);
    expect(restored.events.filter(event => event.type === 'fighter.moved').map(event => event.data.player)).toEqual(['p1', 'p2']);
    expect(restored.events.filter(event => event.type === 'effect.resolved')).toHaveLength(1);
  });

  it.each(['advance', 'retreat'] as const)('replaces a long %s and publishes only the final movement', direction => {
    const { state, ruleset } = fixture();
    state.players.p1.position = 2;
    state.players.p2.position = 4;
    addEffect(state, ruleset, 'p1', effect('containment', 'beforeMove', [{ type: 'replaceMove', distance: 1 }], { condition: { type: 'opponentMove', min: 2 } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction, min: 2, max: 2 }], 'p2'));
    run(state, ruleset);
    expect(state.players.p2.position).toBe(direction === 'advance' ? 3 : 5);
    expect(state.events.filter(event => event.type === 'move.replaced')).toHaveLength(1);
    const movements = state.events.filter(event => event.type === 'fighter.moved');
    expect(movements).toHaveLength(1);
    expect(movements[0]?.data.distance).toBe(1);
  });

  it('does not replace an advance of one space', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('containment', 'beforeMove', [{ type: 'replaceMove', distance: 1 }], { condition: { type: 'opponentMove', min: 2 } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'advance', min: 1, max: 1 }], 'p2'));
    run(state, ruleset);
    expect(state.players.p2.position).toBe(4);
    expect(state.events.filter(event => event.type === 'move.replaced')).toEqual([]);
  });

  it('replaces the pending action by ID after a serialized timing decision', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('replace', 'beforeMove', [{ type: 'replaceMove', distance: 1 }], { optional: true, condition: { type: 'opponentMove', min: 2 } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'advance', min: 2, max: 2 }], 'p2'));
    run(state, ruleset);
    const restored: MatchState = JSON.parse(JSON.stringify(state));
    answer(restored, ruleset, 'execute:replace/replace');
    expect(restored.players.p2.position).toBe(4);
    expect(restored.events.filter(event => event.type === 'fighter.moved')).toHaveLength(1);
    expect(restored.events.filter(event => event.type === 'effect.resolved')).toHaveLength(1);
  });

  it('offers only feasible distances and skips the opponent space when counting', () => {
    const { state, ruleset } = fixture();
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'advance', min: 1, max: 4 }]));
    run(state, ruleset);
    expect(state.decisions.p1?.prompt.options.map(option => option.id)).toEqual(['advance:1', 'advance:2', 'advance:3']);
    answer(state, ruleset, 'advance:2');
    expect(state.players.p1.position).toBe(6);
  });

  it('does not partially perform a fixed move; asFarAsPossible permits partial movement', () => {
    const { state, ruleset } = fixture();
    state.players.p1.position = 6;
    state.players.p2.position = 4;
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'retreat', min: 2, max: 2 }]));
    run(state, ruleset);
    expect(state.players.p1.position).toBe(6);
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'retreat', min: 2, max: 2, asFarAsPossible: true }]));
    run(state, ruleset);
    expect(state.players.p1.position).toBe(7);
  });

  it('treats a zero-distance option as no movement and does not trigger responses', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('response', 'beforeMove', [{ type: 'gainResource', amount: 1 }], { condition: { type: 'opponentMove' } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'advance', min: 0, max: 1 }], 'p2'));
    run(state, ruleset);
    answer(state, ruleset, 'advance:0', 'p2');
    expect(state.players.p1.resource).toBe(2);
    expect(state.events.filter(event => event.type === 'fighter.moved')).toEqual([]);
  });

  it('keeps Pull geometry while excluding it from opponent Advance responses', () => {
    const { state, ruleset } = fixture();
    addEffect(state, ruleset, 'p1', effect('advance-response', 'beforeMove', [{ type: 'gainResource', amount: 1 }], { condition: { type: 'opponentMove', direction: 'advance' } }));
    state.stack.push(operations([{ type: 'move', target: 'opponent', direction: 'advance', min: 1, max: 1 }]));
    run(state, ruleset);
    expect(state.players.p2.position).toBe(4);
    expect(state.players.p1.resource).toBe(2);
    expect(state.events.find(event => event.type === 'fighter.moved')?.data.movementKind).toBe('pull');
  });
});

function giveAttack(state: MatchState, ruleset: Ruleset, owner: PlayerId, armor: number, guard: number, stunImmune = false): void {
  for (const kind of ['style', 'base'] as const) {
    const id = `${owner}-${kind}`;
    state.instances[id] = { instanceId: id, defId: id, owner };
    ruleset.cards[id] = {
      defId: id, kind, effectIds: [], sources: ['synthetic engine test'],
      stats: { range: { kind: 'add', min: kind === 'base' ? 1 : 0, max: kind === 'base' ? 4 : 0 }, power: { kind: 'add', value: 0 }, priority: { kind: 'add', value: 0 }, guard: { kind: 'add', value: kind === 'base' ? guard : 0 }, armor: kind === 'base' ? armor : 0, stunImmune },
    };
  }
  state.players[owner].attack = { style: `${owner}-style`, base: `${owner}-base`, clashPool: [], hit: false, damage: 0, started: false };
}

describe('damage and life changes', () => {
  it('consumes armor and compares cumulative damage strictly against guard', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    giveAttack(state, ruleset, 'p2', 2, 2);
    resolveEffectFrame(state, { type: 'damage', source: 'p1', target: 'p2', amount: 4, attack: true }, ruleset);
    expect(state.players.p2.life).toBe(18);
    expect(state.players.p2.stunned).toBe(false);
    expect(state.players.p2.armorSpent).toBe(2);
    resolveEffectFrame(state, { type: 'damage', source: 'p1', target: 'p2', amount: 1, attack: true }, ruleset);
    expect(state.players.p2.damageTaken).toBe(3);
    expect(state.players.p2.stunned).toBe(true);
    expect(state.players.p1.attack?.damage).toBe(3);
  });

  it('respects stun immunity and distinguishes direct damage from attack armor', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p2', 10, 0, true);
    state.stack.push(operations([{ type: 'damage', target: 'opponent', amount: 3 }]));
    run(state, ruleset);
    expect(state.players.p2.life).toBe(17);
    expect(state.players.p2.armorSpent).toBe(0);
    expect(state.players.p2.stunned).toBe(false);
  });

  it('keeps life loss nonlethal and ends lethal damage before continuation', () => {
    const { state, ruleset } = fixture();
    state.stack.push(operations([{ type: 'loseLife', target: 'opponent', amount: 100 }]));
    run(state, ruleset);
    expect(state.players.p2.life).toBe(1);
    expect(state.players.p2.damageTaken).toBe(0);
    state.stack.push(operations([{ type: 'damage', target: 'opponent', amount: 1 }, { type: 'gainResource', amount: 3 }]));
    run(state, ruleset);
    expect(state.phase).toBe('finished');
    expect(state.winner).toBe('p1');
    expect(state.players.p1.resource).toBe(2);
    expect(state.stack).toEqual([]);
  });
});

function componentRole(state: MatchState, ruleset: Ruleset, components: ComponentDefinition[]): void {
  const fighterId = 'synthetic-role';
  state.players.p1.fighterId = fighterId;
  ruleset.fighters = { [fighterId]: { fighterId, name: 'Test role', cardIds: [], finisherIds: [], effectIds: [], components, antes: [], sources: ['synthetic test'] } };
  state.players.p1.components = components.flatMap(definition => Array.from({ length: definition.count }, (_, index) => ({
    instanceId: `${definition.componentId}:${index}`, componentId: definition.componentId, group: definition.group, zone: 'supply' as const, antedBeat: null,
  })));
}

describe('character component and bonus semantics', () => {
  it('distinguishes spending a shield from using its innate immunity', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    componentRole(state, ruleset, [{ componentId: 'shield', group: 'shields', count: 3, onUse: [{ type: 'keyword', keyword: 'stunImmune' }], sources: ['synthetic test'] }]);
    state.stack.push(operations([{ type: 'components', action: 'spend', group: 'shields' }, { type: 'modify', stat: 'guard', amount: 99 }]));
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).stunImmune).toBe(false);
    expect(getStats(state, 'p1', ruleset).guard).toBe(99);
    state.stack.push(operations([{ type: 'components', action: 'use', group: 'shields' }]));
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).stunImmune).toBe(true);
    expect(state.players.p1.components.filter(component => component.zone === 'depleted')).toHaveLength(2);
    expect(state.decisions).toEqual({});
  });

  it('preserves actual component regain counts through a serialized choice', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    componentRole(state, ruleset, ['fire', 'water'].map(componentId => ({ componentId, group: 'elements', count: 1, onUse: [], sources: ['synthetic test'] })));
    state.players.p1.components.forEach(component => { component.zone = 'depleted'; });
    state.stack.push(operations([{ type: 'components', action: 'regain', group: 'elements' }, { type: 'modify', stat: 'power', amount: { type: 'context', field: 'regained', multiplier: 2 } }]));
    run(state, ruleset);
    const restored: MatchState = JSON.parse(JSON.stringify(state));
    answer(restored, ruleset, 'water:0');
    expect(getStats(restored, 'p1', ruleset).power).toBe(2);
    expect(restored.players.p1.components.find(component => component.componentId === 'water')?.zone).toBe('supply');
    expect(restored.players.p1.components.find(component => component.componentId === 'fire')?.zone).toBe('depleted');
  });

  it('excludes supply, removed, and explicitly locked components from regainAll', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    componentRole(state, ruleset, ['fire', 'water', 'wind', 'earth'].map(componentId => ({ componentId, group: 'elements', count: 1, onUse: [], sources: ['synthetic test'] })));
    const [fire, water, , earth] = state.players.p1.components;
    fire!.zone = 'depleted'; fire!.antedBeat = state.beat; fire!.regainLockedBeat = state.beat;
    water!.zone = 'depleted';
    earth!.zone = 'removed';
    state.stack.push(operations([{ type: 'components', action: 'regainAll', group: 'elements' }, { type: 'modify', stat: 'power', amount: { type: 'context', field: 'regained', multiplier: 2 } }]));
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).power).toBe(2);
    expect(fire!.zone).toBe('depleted');
    expect(water!.zone).toBe('supply');
    expect(earth!.zone).toBe('removed');
  });

  it('returns anted elements independently of regain and removes only element bonuses', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    componentRole(state, ruleset, [{ componentId: 'fire', group: 'elements', count: 1, onUse: [{ type: 'modify', stat: 'power', amount: 3 }], sources: ['synthetic test'] }]);
    state.stack.push({ type: 'operations', player: 'p1', operations: [{ type: 'components', action: 'use', group: 'elements', lockRegainThisBeat: true }], index: 0, ante: true });
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).power).toBe(3);
    expect(state.players.p1.components[0]?.antedBeat).toBe(state.beat);
    state.stack.push(operations([{ type: 'modify', stat: 'priority', amount: 2, group: 'overload' }, { type: 'removeBonuses', group: 'elements' }, { type: 'components', action: 'returnAnted', group: 'elements' }]));
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).power).toBe(0);
    expect(getStats(state, 'p1', ruleset).priority).toBe(2);
    expect(state.players.p1.components[0]?.zone).toBe('supply');
    expect(state.players.p1.components[0]?.antedBeat).toBeNull();
    expect(state.players.p1.components[0]?.regainLockedBeat).toBeUndefined();
  });

  it('does not impose Hikaru recovery restrictions on ordinary component antes', () => {
    const { state, ruleset } = fixture();
    componentRole(state, ruleset, [{ componentId: 'token', group: 'generic', count: 1, onUse: [], sources: ['synthetic test'] }]);
    state.stack.push({ type: 'operations', player: 'p1', operations: [{ type: 'components', action: 'use', group: 'generic' }], index: 0, ante: true });
    run(state, ruleset);
    expect(state.players.p1.components[0]?.antedBeat).toBe(state.beat);
    state.stack.push(operations([{ type: 'components', action: 'regain', group: 'generic' }]));
    run(state, ruleset);
    expect(state.players.p1.components[0]?.zone).toBe('supply');
  });

  it('applies a next-beat bonus during exactly that beat', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    state.stack.push(operations([{ type: 'modify', stat: 'priority', amount: 4, duration: 'nextBeat' }]));
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).priority).toBe(0);
    state.beat = 2;
    expect(getStats(state, 'p1', ruleset).priority).toBe(4);
    state.beat = 3;
    expect(getStats(state, 'p1', ruleset).priority).toBe(0);
  });

  it('keeps the original crossing result across an opponent movement response', () => {
    const { state, ruleset } = fixture();
    state.players.p2.position = 4;
    giveAttack(state, ruleset, 'p1', 0, 0);
    addEffect(state, ruleset, 'p2', effect('response-move', 'afterMove', [{ type: 'move', target: 'self', direction: 'advance', min: 1, max: 1 }], { condition: { type: 'opponentMove', direction: 'advance' } }));
    state.stack.push(operations([{ type: 'move', target: 'self', direction: 'advance', min: 1, max: 1 }, { type: 'if', condition: { type: 'movedPast' }, operations: [{ type: 'modify', stat: 'power', amount: 1 }] }]));
    run(state, ruleset);
    expect(state.players.p1.position).toBe(5);
    expect(state.players.p2.position).toBe(6);
    expect(getStats(state, 'p1', ruleset).power).toBe(1);
  });

  it('provides the actual self-damage amount to receivedDamage without source Damage', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    addEffect(state, ruleset, 'p1', effect('press', 'receivedDamage', [{ type: 'modify', stat: 'power', amount: { type: 'context', field: 'damage' } }]));
    addEffect(state, ruleset, 'p1', effect('attack-only', 'damage', [{ type: 'gainResource', amount: 5 }]));
    state.stack.push(operations([{ type: 'damage', target: 'self', amount: 2 }, { type: 'damage', target: 'self', amount: 1 }]));
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).power).toBe(3);
    expect(state.players.p1.resource).toBe(2);
  });

  it('reads armor prevention from the owner and modifies the opponent separately', () => {
    const { state, ruleset } = fixture();
    giveAttack(state, ruleset, 'p1', 0, 0);
    giveAttack(state, ruleset, 'p2', 0, 0);
    state.players.p1.armorSpent = 3;
    state.stack.push(operations([{ type: 'modify', stat: 'power', amount: { type: 'context', field: 'armorPrevented', multiplier: 2 } }, { type: 'modify', stat: 'power', amount: 2, target: 'opponent' }, { type: 'modify', stat: 'rangeMin', amount: -1, group: 'elements' }, { type: 'modify', stat: 'rangeMax', amount: 1, group: 'elements' }]));
    run(state, ruleset);
    expect(getStats(state, 'p1', ruleset).power).toBe(6);
    expect(getStats(state, 'p2', ruleset).power).toBe(2);
    expect(getStats(state, 'p1', ruleset).range).toEqual({ min: 0, max: 5 });
  });
});
