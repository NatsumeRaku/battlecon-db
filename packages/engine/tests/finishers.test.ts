import { describe, expect, it } from 'vitest';
import { createMatch, project, restoreMatch, serializeMatch } from '../src/index.js';
import { getStats } from '../src/state.js';
import { addEffect, card, fixture, pair, reveal, select } from './fixtures.js';

function finisherFixture() {
  const f = fixture();
  const cardIds = Object.keys(f.ruleset.cards);
  f.ruleset.cards['style:a']!.isSwitch = true;
  f.ruleset.cards['final:a'] = card('final:a', 'finisher', {
    range: { kind: 'add', min: 1, max: 6 }, power: { kind: 'add', value: 6 }, priority: { kind: 'add', value: 7 }, tieBreaker: true,
  });
  f.ruleset.cards['final:b'] = card('final:b', 'finisher', {
    range: { kind: 'add', min: 1, max: 6 }, power: { kind: 'add', value: 2 }, priority: { kind: 'add', value: 1 }, tieBreaker: true,
  });
  f.ruleset.fighters = { fixture: { fighterId: 'fixture', name: 'Synthetic fighter', cardIds, finisherIds: ['final:a', 'final:b'],
    components: [], effectIds: [], antes: [], sources: ['synthetic test for rulebook B p21,p24'] } };
  f.config.players.p1.fighterId = 'fixture';
  f.config.players.p1.finisher = 'final:a';
  addEffect(f.ruleset, 'style:a', { effectId: 'switch-reveal', timing: 'reveal', optional: true,
    condition: { type: 'canFinish' }, operations: [{ type: 'finishAttack' }] });
  addEffect(f.ruleset, 'style:a', { effectId: 'switch-energy', timing: 'end', operations: [{ type: 'gainResource', amount: 1 }] });
  addEffect(f.ruleset, 'style:a', { effectId: 'switch-flip', timing: 'end', optional: true, operations: [{ type: 'flipFinisher' }] });
  return f;
}

describe('finisher replaces the complete attack and has a distinct recycle', () => {
  it('requires a complete kit and explicit initial face', () => {
    const f = finisherFixture();
    delete f.config.players.p1.finisher;
    expect(f.start).toThrow('finisher face');
    f.config.players.p1.finisher = 'final:a';
    f.config.players.p1.cards.pop();
    expect(f.start).toThrow('complete fighter kit');
  });

  it('uses one physical finisher with two faces and exposes the selected face publicly', () => {
    const f = finisherFixture();
    const state = f.start();
    expect(state.players.p1.finisher).toBe('p1:finisher');
    expect(state.instances['p1:finisher']!.faceIds).toEqual(['final:a', 'final:b']);
    expect(state.players.p1.hand).not.toContain('p1:finisher');
    expect(project(state, 'p2').players.p1!.finisher).toMatchObject({ instanceId: 'p1:finisher', defId: 'final:a', used: false });
  });

  it('charges current life, drops pair effects, preserves bonuses and skips card recycle', () => {
    const f = finisherFixture();
    f.config.players.p1.life = 3;
    f.config.players.p1.resource = 3;
    addEffect(f.ruleset, 'base:fast', { effectId: 'discarded-base-reveal', timing: 'reveal', operations: [{ type: 'modify', stat: 'power', amount: 50 }] });
    addEffect(f.ruleset, 'final:a', { effectId: 'pause-finisher', timing: 'before', operations: [{ type: 'choose', options: [{ id: 'continue', label: 'Continue', operations: [] }] }] });
    const initial = f.start();
    const old1 = [...initial.players.p1.discard1];
    const old2 = [...initial.players.p1.discard2];
    let state = reveal(initial, f.ruleset);
    state = select(state, f.ruleset, 'p1', option => option.id.startsWith('execute:') && option.id.endsWith('/switch-reveal'));
    expect(state.players.p1.attack!.finisher).toBe('p1:finisher');
    expect(state.players.p1.resource).toBe(0);
    expect(getStats(state, 'p1', f.ruleset).power).toBe(6);
    expect(state.events.some(event => event.type === 'effect.resolved' && event.data.effectId === 'discarded-base-reveal')).toBe(false);
    state.players.p1.modifiers.power = 1; // A separately sourced, already paid Overload remains applicable.
    expect(getStats(state, 'p1', f.ruleset).power).toBe(7);
    const restored = restoreMatch(serializeMatch(state), f.ruleset);
    state = select(restored, f.ruleset, 'p1', 'continue');
    expect(state.beat).toBe(2);
    expect(state.players.p1.discard1).toEqual(old1);
    expect(state.players.p1.discard2).toEqual(old2);
    expect(state.players.p1.removed).toEqual(expect.arrayContaining(['p1:card:1', 'p1:finisher']));
    expect(state.players.p1.hand.map(id => state.instances[id]!.defId)).toContain('base:fast');
    expect(state.players.p1.resource).toBe(2); // Low-life recycle only; the removed Switch grants no End energy.
    expect(state.players.p1.finisherUsed).toBe(true);
    expect(state.events.filter(event => event.type === 'attack.replaced')).toHaveLength(1);
  });

  it('keeps an unaffordable Switch as a normal pair and optionally flips the same finisher', () => {
    const f = finisherFixture();
    let state = reveal(f.start(), f.ruleset);
    expect(state.decisions.p1!.prompt.kind).toBe('effect');
    expect(state.decisions.p1!.prompt.options.some(option => option.id.includes('switch-reveal'))).toBe(false);
    state = select(state, f.ruleset, 'p1', option => option.id.startsWith('execute:') && option.id.endsWith('/switch-energy'));
    state = select(state, f.ruleset, 'p1', option => option.id.startsWith('execute:') && option.id.endsWith('/switch-flip'));
    expect(state.beat).toBe(2);
    expect(state.instances['p1:finisher']!.defId).toBe('final:b');
    expect(state.players.p1.finisher).toBe('p1:finisher');
    expect(state.players.p1.finisherUsed).toBe(false);
    expect(state.players.p1.resource).toBe(4);
    expect(state.players.p1.discard1.map(id => state.instances[id]!.defId)).toContain('style:a');
  });

  it('makes a next-beat bonus survive one recycle and expire after the next beat', () => {
    const f = fixture();
    addEffect(f.ruleset, 'style:a', { effectId: 'battery-test', timing: 'end', operations: [{ type: 'modify', stat: 'priority', amount: 4, duration: 'nextBeat' }] });
    let state = reveal(f.start(), f.ruleset);
    expect(state.players.p1.bonuses).toMatchObject([{ starts: 2, ends: 2, amount: 4 }]);
    state = pair(state, f.ruleset, 'p1', 'style:c', 'base:grasp');
    expect(getStats(state, 'p1', f.ruleset).priority).toBe(9);
    state = pair(state, f.ruleset, 'p2', 'style:c', 'base:dodge');
    state = select(state, f.ruleset, 'p1', 'pass'); state = select(state, f.ruleset, 'p2', 'pass');
    expect(state.beat).toBe(3);
    expect(state.players.p1.bonuses).toEqual([]);
  });
});
