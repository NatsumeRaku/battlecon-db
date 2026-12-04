import { describe, expect, it } from 'vitest';
import { advance, createMatch, project, projectEvents, replay, restoreMatch, serializeMatch } from '../src/index.js';
import type { Command } from '../src/index.js';
import { getStats } from '../src/state.js';
import { addEffect, fixture, pair, reveal, select } from './fixtures.js';

describe('match setup and command boundary', () => {
  it('separates definition and instance identity and initializes the finite energy supply', () => {
    const { start } = fixture();
    const state = start();
    expect(state.players.p1.life).toBe(20);
    expect([state.players.p1.position, state.players.p2.position, state.energyPool]).toEqual([3, 5, 41]);
    expect(state.instances['p1:card:1']?.defId).toBe(state.instances['p2:card:1']?.defId);
    expect(state.instances['p1:card:1']?.instanceId).not.toBe(state.instances['p2:card:1']?.instanceId);
    expect(state.decisions.p1?.prompt.kind).toBe('attack');
    expect(state.decisions.p2?.prompt.kind).toBe('attack');
  });
  it('rejects unsupported definitions and effects before a match starts', () => {
    const f = fixture();
    f.config.players.p1.cards.push('unknown');
    expect(f.start).toThrow('Unsupported definition');
    f.config.players.p1.cards.pop();
    f.ruleset.cards['style:a']!.effectIds.push('unknown-effect');
    expect(f.start).toThrow('Unsupported effect');
  });
  it('rejects illegal, malformed, wrong-seat and stale input without mutating state', () => {
    const { ruleset, start } = fixture();
    const state = start();
    const before = serializeMatch(state);
    const prompt = state.decisions.p1!.prompt;
    const command: Command = { matchId: state.matchId, commandId: 'bad', player: 'p1', promptId: prompt.promptId, answer: 'not-an-option' };
    for (const invalid of [command, { ...command, player: 'p2' as const }, { ...command, matchId: 'elsewhere' }, null as unknown as Command]) {
      const result = advance(state, invalid, ruleset);
      expect(result.accepted).toBe(false);
      expect(result.state).toBe(state);
    }
    expect(serializeMatch(state)).toBe(before);
  });
  it('retains the other seat prompt after a hidden selection and handles exact retries', () => {
    const { ruleset, start } = fixture();
    const original = start();
    const p2Prompt = structuredClone(original.decisions.p2!.prompt);
    const state = pair(original, ruleset, 'p1', 'style:a', 'base:fast');
    expect(state.decisions.p2!.prompt).toEqual(p2Prompt);
    expect(state.phase).toBe('setup');
    const command = state.commands[0]!;
    const retry = advance(state, command, ruleset);
    expect(retry).toMatchObject({ accepted: true, events: [] });
    expect(retry.state).toBe(state);
    expect(advance(state, { ...command, answer: 'different' }, ruleset).error).toBe('command_id_reused');
  });
  it('filters hidden selections, private events and continuations for opponents and spectators', () => {
    const { ruleset, start } = fixture();
    const state = pair(start(), ruleset, 'p1', 'style:a', 'base:fast');
    const own = project(state, 'p1');
    const foe = project(state, 'p2');
    const spectator = project(state, 'spectator');
    expect(own.players.p1!.attack).not.toBeNull();
    expect(foe.players.p1!.attack).toBeNull();
    expect(foe.players.p1!.hand).toBeNull();
    expect(foe.players.p1!.kit).toContain('style:a');
    expect(spectator.prompts).toEqual([]);
    expect(spectator.events.some(event => event.type === 'attack.committed')).toBe(false);
    expect(projectEvents(state.events, 'p2').some(event => event.type === 'attack.committed')).toBe(false);
    expect(Object.keys(foe)).not.toContain('commands');
    expect(Object.keys(foe)).not.toContain('stack');
    expect(Object.keys(foe)).not.toContain('instances');
    own.players.p1!.life = 0;
    expect(state.players.p1.life).toBe(20);
  });
  it('rejects a changed ruleset version on advance and restore', () => {
    const { ruleset, start } = fixture();
    const state = start();
    const changed = { ...ruleset, version: 'different' };
    const prompt = state.decisions.p1!.prompt;
    expect(advance(state, { matchId: state.matchId, commandId: 'x', player: 'p1', promptId: prompt.promptId, answer: prompt.options[0]!.id }, changed).error).toBe('ruleset_mismatch');
    expect(() => restoreMatch(serializeMatch(state), changed)).toThrow('mismatch');
  });
  it('rejects changed executable data even when its version and declared hash are unchanged', () => {
    const f = fixture();
    const state = f.start();
    f.ruleset.cards['base:fast']!.stats.power = { kind: 'add', value: 99 };
    const prompt = state.decisions.p1!.prompt;
    const command: Command = { matchId: state.matchId, commandId: 'changed', player: 'p1', promptId: prompt.promptId, answer: prompt.options[0]!.id };
    expect(advance(state, command, f.ruleset).error).toBe('ruleset_mismatch');
    expect(() => restoreMatch(serializeMatch(state), f.ruleset)).toThrow('mismatch');
  });
});

describe('v4.2 scenario flow', () => {
  it('resolves both attacks, tolerates damage equal to guard, and rotates both discards', () => {
    const { ruleset, start } = fixture();
    const original = start();
    const old1 = original.players.p1.discard1;
    const old2 = original.players.p1.discard2;
    const state = reveal(original, ruleset);
    expect(state.beat).toBe(2);
    expect([state.players.p1.life, state.players.p2.life]).toEqual([17, 17]);
    expect(state.players.p1.discard2).toEqual(old1);
    expect(state.players.p1.hand).toEqual(expect.arrayContaining(old2));
    expect(state.players.p1.discard1.map(id => state.instances[id]!.defId)).toEqual(['style:a', 'base:fast']);
    expect(state.energyPool).toBe(39);
    expect(state.players.p1.resource).toBe(3);
    expect(state.events.filter(event => event.type === 'attack.started')).toHaveLength(2);
    expect(state.players.p1.attack).toBeNull();
    expect(original.beat).toBe(1);
  });
  it('keeps played cards unavailable for two complete intervening beats', () => {
    const { ruleset, start } = fixture();
    let state = reveal(start(), ruleset);
    const played = [...state.players.p1.discard1];
    state = pair(state, ruleset, 'p1', 'style:c', 'base:grasp');
    state = pair(state, ruleset, 'p2', 'style:c', 'base:dodge');
    state = select(state, ruleset, 'p1', 'pass'); state = select(state, ruleset, 'p2', 'pass');
    expect(state.beat).toBe(3);
    expect(state.players.p1.hand).not.toEqual(expect.arrayContaining(played));
    expect(state.players.p1.discard2).toEqual(played);
    state = pair(state, ruleset, 'p1', 'style:d', 'base:shot');
    state = pair(state, ruleset, 'p2', 'style:e', 'base:grasp');
    const first = state.initiative;
    state = select(state, ruleset, first, 'pass'); state = select(state, ruleset, first === 'p1' ? 'p2' : 'p1', 'pass');
    expect(state.beat).toBe(4);
    expect(state.players.p1.hand).toEqual(expect.arrayContaining(played));
  });
  it('offers each affordable overload once and resets consecutive passes after payment', () => {
    const { ruleset, start } = fixture();
    let state = pair(start(), ruleset, 'p1', 'style:a', 'base:fast');
    state = pair(state, ruleset, 'p2', 'style:b', 'base:slow');
    state = select(state, ruleset, 'p1', 'pass');
    state = select(state, ruleset, 'p2', 'priority');
    expect(state.players.p2.modifiers.priority).toBe(2);
    expect(state.players.p2.resource).toBe(0);
    expect(state.antePasses).toBe(0);
    state = select(state, ruleset, 'p1', 'pass');
    expect(state.phase).toBe('ante');
    expect(state.decisions.p2!.prompt.options.map(option => option.id)).toEqual(['pass']);
    state = select(state, ruleset, 'p2', 'pass');
    expect(state.beat).toBe(2);
  });
  it('suppresses a stunned later attack but executes its End effects', () => {
    const f = fixture();
    f.ruleset.cards['base:slow']!.stats.guard = { kind: 'add', value: 2 };
    addEffect(f.ruleset, 'style:b', { effectId: 'end-gain', timing: 'end', operations: [{ type: 'gainResource', amount: 1 }] });
    const state = reveal(f.start(), f.ruleset);
    expect(state.players.p1.life).toBe(20);
    expect(state.events.filter(event => event.type === 'attack.started')).toHaveLength(1);
    expect(state.players.p2.resource).toBe(4);
  });
  it('continues an attack after its Before effect stuns the attacker', () => {
    const f = fixture();
    addEffect(f.ruleset, 'style:a', { effectId: 'self-damage', timing: 'before', operations: [{ type: 'damage', target: 'self', amount: 4 }] });
    const state = reveal(f.start(), f.ruleset);
    expect(state.events.some(event => event.type === 'fighter.stunned' && event.data.player === 'p1')).toBe(true);
    expect(state.events.some(event => event.type === 'damage.dealt' && event.data.source === 'p1' && event.data.target === 'p2')).toBe(true);
  });
  it('ends immediately at lethal damage, before After and later attacks', () => {
    const f = fixture();
    f.config.players.p2.life = 3;
    addEffect(f.ruleset, 'style:a', { effectId: 'after-gain', timing: 'after', operations: [{ type: 'gainResource', amount: 8 }] });
    const state = reveal(f.start(), f.ruleset);
    expect(state.phase).toBe('finished');
    expect(state.winner).toBe('p1');
    expect(state.players.p1.resource).toBe(2);
    expect(state.stack).toEqual([]);
    expect(state.decisions).toEqual({});
    expect(state.events.filter(event => event.type === 'attack.started')).toHaveLength(1);
  });
  it('does not damage on a miss and still executes After effects', () => {
    const f = fixture();
    f.ruleset.cards['base:fast']!.stats.range = { kind: 'add', min: 1, max: 1 };
    addEffect(f.ruleset, 'style:a', { effectId: 'after-miss', timing: 'after', operations: [{ type: 'gainResource', amount: 1 }] });
    const state = reveal(f.start(), f.ruleset);
    expect(state.players.p2.life).toBe(20);
    expect(state.players.p1.resource).toBe(4);
  });
  it('locks a hit before a Hit movement changes the distance', () => {
    const f = fixture();
    f.ruleset.cards['base:fast']!.stats.range = { kind: 'add', min: 2, max: 2 };
    addEffect(f.ruleset, 'style:a', { effectId: 'push-hit', timing: 'hit', operations: [{ type: 'move', target: 'opponent', direction: 'retreat', min: 2, max: 2 }] });
    const state = reveal(f.start(), f.ruleset);
    expect(state.players.p2.position).toBe(7);
    expect(state.players.p2.life).toBe(17);
  });
  it('waits for movement choice, persists it, and resumes to identical state', () => {
    const f = fixture();
    addEffect(f.ruleset, 'style:a', { effectId: 'choose-move', timing: 'before', operations: [{ type: 'move', target: 'self', direction: 'either', min: 1, max: 2 }] });
    const paused = reveal(f.start(), f.ruleset);
    expect(paused.decisions.p1!.prompt.kind).toBe('move');
    const restored = restoreMatch(serializeMatch(paused), f.ruleset);
    const option = paused.decisions.p1!.prompt.options[0]!.id;
    expect(select(restored, f.ruleset, 'p1', option)).toEqual(select(paused, f.ruleset, 'p1', option));
  });
  it('processes attacker Hit triggers before defender receivedHit responses', () => {
    const f = fixture();
    addEffect(f.ruleset, 'style:a', { effectId: 'attacker-hit', timing: 'hit', operations: [{ type: 'gainResource', amount: 1 }] });
    addEffect(f.ruleset, 'style:b', { effectId: 'defender-hit', timing: 'receivedHit', operations: [{ type: 'gainResource', amount: 1 }] });
    const state = reveal(f.start(), f.ruleset);
    expect(state.events.filter(event => event.type === 'effect.resolved').slice(0, 2).map(event => event.data.effectId)).toEqual(['attacker-hit', 'defender-hit']);
  });
});

describe('clash, timeout and reproducibility', () => {
  it('replaces bases in a hidden barrier and does not repeat resolved Reveal effects', () => {
    const f = fixture();
    addEffect(f.ruleset, 'style:a', { effectId: 'reveal-once', timing: 'reveal', operations: [{ type: 'gainResource', amount: 1 }] });
    let state = reveal(f.start(), f.ruleset, ['base:fast', 'base:fast']);
    expect(state.phase).toBe('clash');
    const p2 = structuredClone(state.decisions.p2!.prompt);
    const clash = (player: 'p1' | 'p2', defId: string) => select(state, f.ruleset, player, option => state.instances[option.id]!.defId === defId);
    state = clash('p1', 'base:slow');
    expect(state.decisions.p2!.prompt).toEqual(p2);
    expect(state.players.p1.attack!.base).not.toBe(state.clashChoices.p1);
    state = clash('p2', 'base:dodge');
    expect(state.beat).toBe(2);
    expect(state.events.filter(event => event.type === 'effect.resolved' && event.data.effectId === 'reveal-once')).toHaveLength(1);
    expect(state.players.p1.discard1.map(id => state.instances[id]!.defId)).toEqual(['style:a', 'base:slow']);
    expect(state.players.p1.hand.map(id => state.instances[id]!.defId)).toContain('base:fast');
  });
  it('returns all played cards on clash exhaustion and proceeds to recycling', () => {
    const f = fixture();
    addEffect(f.ruleset, 'style:a', { effectId: 'recycle-gain', timing: 'recycle', operations: [{ type: 'gainResource', amount: 1 }] });
    let state = reveal(f.start(), f.ruleset, ['base:fast', 'base:fast']);
    for (const base of ['base:slow', 'base:dodge']) {
      for (const player of ['p1', 'p2'] as const) state = select(state, f.ruleset, player, option => state.instances[option.id]!.defId === base);
    }
    expect(state.beat).toBe(2);
    expect(state.events.some(event => event.type === 'clash.exhausted')).toBe(true);
    expect(state.players.p1.discard1).toEqual([]);
    expect(state.players.p1.life).toBe(20);
    expect(state.players.p1.resource).toBe(4);
    expect(state.events.some(event => event.type === 'effect.resolved' && event.data.effectId === 'recycle-gain')).toBe(true);
  });
  it('uses tie breakers instead of clashing', () => {
    const f = fixture();
    f.ruleset.cards['style:b']!.stats.tieBreaker = true;
    const state = reveal(f.start(), f.ruleset, ['base:fast', 'base:fast']);
    expect(state.initiative).toBe('p2');
    expect(state.events.some(event => event.type === 'clash.started')).toBe(false);
  });
  it('runs one final beat after supply exhaustion, then awards a life tie to the later player', () => {
    const f = fixture();
    f.config.energyPool = 1;
    let state = reveal(f.start(), f.ruleset);
    expect(state.finalBeat).toBe(true);
    expect(state.beat).toBe(2);
    state = pair(state, f.ruleset, 'p1', 'style:c', 'base:dodge');
    state = pair(state, f.ruleset, 'p2', 'style:c', 'base:grasp');
    state = select(state, f.ruleset, 'p1', 'pass'); state = select(state, f.ruleset, 'p2', 'pass');
    expect(state.phase).toBe('finished');
    expect(state.initiative).toBe('p2');
    expect(state.winner).toBe('p1');
    expect(state.players.p1.attack).toBeNull();
    expect(state.events.filter(event => event.type === 'cards.recycled' && event.beat === 2)).toHaveLength(2);
  });
  it('gives low-life extra energy and removes excess only at recycle', () => {
    const f = fixture();
    f.config.players.p1.life = 7;
    f.config.players.p1.resource = 10;
    const state = reveal(f.start(), f.ruleset);
    expect(state.players.p1.resource).toBe(10);
    expect(state.energyPool).toBe(30); // 45 - 10 - 2, then gain 2 + 1.
  });
  it('replays every accepted command to the identical state and events', () => {
    const { config, ruleset, start } = fixture();
    const state = reveal(start(), ruleset);
    expect(replay(config, state.commands, ruleset)).toEqual(state);
    expect(createMatch(config, ruleset)).toEqual(start());
  });
  it('distinguishes fixed values, N/A and zero under numeric modifiers', () => {
    const f = fixture();
    f.ruleset.cards['base:fast']!.stats.power = { kind: 'na' };
    f.ruleset.cards['base:fast']!.stats.range = { kind: 'na' };
    let state = pair(f.start(), f.ruleset, 'p1', 'style:a', 'base:fast');
    expect(getStats(state, 'p1', f.ruleset).power).toBeNull();
    expect(getStats(state, 'p1', f.ruleset).range).toBeNull();
    f.ruleset.cards['style:a']!.stats.power = { kind: 'set', value: 0 };
    f.ruleset.cards['style:a']!.stats.range = { kind: 'set', min: 1, max: 1 };
    state.players.p1.modifiers.power = 5;
    expect(getStats(state, 'p1', f.ruleset).power).toBe(0);
    expect(getStats(state, 'p1', f.ruleset).range).toEqual({ min: 1, max: 1 });
  });
});
