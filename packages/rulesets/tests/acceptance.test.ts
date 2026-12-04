import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it } from 'vitest';
import { advance, createMatch, project, replay, restoreMatch, serializeMatch } from '@battlecon/engine';
import type { Command, MatchState, PlayerId, Prompt, PromptOption, Ruleset } from '@battlecon/engine';
import { loadWarRuleset, WAR_IDS, warMatchConfig } from '../src/index.js';

const repositoryRoot = fileURLToPath(new URL('../../../', import.meta.url));
const seats: PlayerId[] = ['p1', 'p2'];
const C = WAR_IDS.cards;
let ruleset: Ruleset;

beforeAll(async () => {
  const loaded = await loadWarRuleset(repositoryRoot);
  expect(loaded.errors).toEqual([]);
  expect(loaded.ruleset).not.toBeNull();
  ruleset = loaded.ruleset!;
});

function selection(fighterId: string, finisher: string) {
  return fighterId === WAR_IDS.fighters.cadenza
    ? { fighterId, finisher, discard1: [C.mechanical, C.burst] as const, discard2: [C.clockwork, C.dodge] as const }
    : { fighterId, finisher, discard1: [C.trance, C.burst] as const, discard2: [C.focused, C.dodge] as const };
}

function checkInventory(state: MatchState): void {
  for (const player of seats) {
    const p = state.players[player];
    const expectedCount = p.fighterId === WAR_IDS.fighters.cadenza ? 3 : 4;
    expect(p.components).toHaveLength(expectedCount);
    expect(new Set(p.components.map(component => component.instanceId)).size).toBe(expectedCount);
    for (const component of p.components) expect(['supply', 'depleted', 'removed']).toContain(component.zone);
    const owned = Object.values(state.instances).filter(instance => instance.owner === player).map(instance => instance.instanceId);
    const locations = [...p.hand, ...p.discard1, ...p.discard2, ...p.removed];
    if (p.attack) {
      if (p.attack.finisher) locations.push(p.attack.finisher);
      else locations.push(p.attack.style, p.attack.base, ...p.attack.clashPool);
    }
    if (state.clashChoices[player]) locations.push(state.clashChoices[player]!);
    if (p.finisher && !locations.includes(p.finisher)) locations.push(p.finisher);
    // A finisher can be displayed outside the ordinary zones; no normal card may disappear or duplicate.
    expect([...locations].sort()).toEqual([...owned].sort());
    expect(new Set(locations).size).toBe(owned.length);
    if (state.phase === 'setup') {
      expect(p.bonuses.every(bonus => bonus.ends === null || bonus.ends >= state.beat)).toBe(true);
      expect(p.bonuses.filter(bonus => bonus.group === 'elements' && bonus.starts <= state.beat)).toEqual([]);
    }
  }
}

/** Fixed test policy, outside the judge: it submits only options in the seat's public prompt. */
function choose(state: MatchState, prompt: Prompt): PromptOption {
  const p = state.players[prompt.player];
  const cadenza = p.fighterId === WAR_IDS.fighters.cadenza;
  if (prompt.kind === 'attack') {
    const styles: string[] = cadenza
      ? [C.battery, C.hydraulic, C.clockwork, C.grapnel, C.mechanical, C.switch]
      : [C.geomantic, C.crossUp, C.focused, C.trance, C.sweeping, C.switch];
    if (p.resource >= p.life && !p.finisherUsed) styles.unshift(C.switch);
    const bases: string[] = cadenza
      ? [C.press, C.strike, C.shot, C.drive, C.grasp, C.burst, C.dodge]
      : [C.palmstrike, C.drive, C.grasp, C.strike, C.shot, C.burst, C.dodge];
    const rank = (option: PromptOption): number => {
      const data = option.data as { style: string; base: string };
      return styles.indexOf(state.instances[data.style]!.defId) * 100 + bases.indexOf(state.instances[data.base]!.defId);
    };
    return [...prompt.options].sort((a, b) => rank(a) - rank(b))[0]!;
  }
  if (prompt.kind === 'ante') return prompt.options.find(option => option.id.startsWith('role:'))
    ?? prompt.options.find(option => option.id === 'pass')!;
  if (prompt.kind === 'effect') return prompt.options.find(option => option.id.startsWith('execute:')) ?? prompt.options[0]!;
  if (prompt.kind === 'move') return prompt.options.find(option => option.id.startsWith('advance:')) ?? prompt.options[0]!;
  return prompt.options[0]!;
}

function submit(state: MatchState, player: PlayerId, option: PromptOption): MatchState {
  const prompt = project(state, player).prompts[0]!;
  expect(prompt.options.some(candidate => candidate.id === option.id)).toBe(true);
  const command: Command = { matchId: state.matchId, commandId: `acceptance:${state.commands.length + 1}`,
    player, promptId: prompt.promptId, answer: option.id };
  const beforeOther = state.decisions[player === 'p1' ? 'p2' : 'p1']?.prompt;
  const result = advance(state, command, ruleset);
  expect(result.accepted, result.error).toBe(true);
  if ((state.phase === 'setup' || state.phase === 'clash') && beforeOther) {
    expect(result.state.decisions[beforeOther.player]?.prompt).toEqual(beforeOther);
  }
  if (state.commands.length % 7 === 0 || ['option', 'move', 'effect'].includes(prompt.kind)) {
    const restored = restoreMatch(serializeMatch(state), ruleset);
    expect(advance(restored, command, ruleset)).toEqual(result);
  }
  checkInventory(result.state);
  return result.state;
}

function playPair(state: MatchState, player: PlayerId, style: string, base: string): MatchState {
  const prompt = project(state, player).prompts[0]!;
  expect(prompt.kind).toBe('attack');
  const option = prompt.options.find(candidate => {
    const data = candidate.data as { style: string; base: string };
    return state.instances[data.style]!.defId === style && state.instances[data.base]!.defId === base;
  });
  expect(option, `${player}: ${style} + ${base}`).toBeDefined();
  return submit(state, player, option!);
}

function finishBeat(state: MatchState, flip = false): MatchState {
  const beat = state.beat;
  for (let count = 0; count < 100 && state.beat === beat && state.phase !== 'finished'; count += 1) {
    const player = seats.find(seat => state.decisions[seat])!;
    const prompt = project(state, player).prompts[0]!;
    const wanted = prompt.kind === 'ante' ? 'pass'
      : prompt.kind === 'option' && prompt.options.some(option => option.id === 'flip-finisher') ? (flip ? 'flip-finisher' : 'keep-finisher')
        : prompt.kind === 'effect' ? prompt.options.find(option => option.id.startsWith('skip:'))?.id
          : prompt.kind === 'move' && beat === 1 && player === 'p2' ? 'advance:2' : undefined;
    state = submit(state, player, prompt.options.find(option => option.id === wanted) ?? prompt.options[0]!);
  }
  expect(state.beat).toBeGreaterThan(beat);
  return state;
}

describe('source-bound Cadenza and Hikaru acceptance', () => {
  it.each([
    [WAR_IDS.fighters.cadenza, C.rocketPress, WAR_IDS.fighters.hikaru, C.wrath],
    [WAR_IDS.fighters.hikaru, C.fourWinds, WAR_IDS.fighters.cadenza, C.feedbackField],
  ])('completes a normal match with legal choices, conserved objects and exact replay (%s)', (fighter1, face1, fighter2, face2) => {
    const config = warMatchConfig(`full-match:${fighter1}`, { initiative: 'p1',
      p1: selection(fighter1, face1), p2: selection(fighter2, face2) });
    let state = createMatch(config, ruleset);
    expect([state.players.p1.life, state.players.p2.life, state.energyPool]).toEqual([20, 20, 41]);
    checkInventory(state);
    for (let count = 0; count < 1200 && state.phase !== 'finished'; count += 1) {
      const player = seats.find(seat => state.decisions[seat]);
      expect(player).toBeDefined();
      const prompt = project(state, player!).prompts[0]!;
      expect(prompt.options.length).toBeGreaterThan(0);
      if (state.phase === 'setup') {
        const spectator = project(state, 'spectator');
        expect(spectator.players.p1!.attack).toBeNull();
        expect(spectator.players.p2!.attack).toBeNull();
        expect(spectator.prompts).toEqual([]);
      }
      state = submit(state, player!, choose(state, prompt));
    }
    expect(state.phase).toBe('finished');
    expect(state.winner).not.toBeNull();
    expect(state.beat).toBeGreaterThan(1);
    expect(state.commands.length).toBeGreaterThan(10);
    expect(state.events.some(event => event.type === 'damage.dealt' && Number(event.data.amount) > 0)).toBe(true);
    expect(state.events.some(event => event.type === 'ante.role')).toBe(true);
    expect(state.events.some(event => event.type === 'component.spent')).toBe(true);
    expect(state.events.filter(event => event.type === 'match.ended')).toHaveLength(1);
    expect(replay(config, state.commands, ruleset)).toEqual(state);
    expect(restoreMatch(serializeMatch(state), ruleset)).toEqual(state);
  }, 20_000);

  it('keeps one finisher instance through a declined Switch, a flip, two waiting beats and final consumption', () => {
    const config = warMatchConfig('finisher-lifecycle', { initiative: 'p1',
      p1: { fighterId: WAR_IDS.fighters.cadenza, finisher: C.rocketPress,
        discard1: [C.mechanical, C.burst], discard2: [C.clockwork, C.drive] },
      p2: { fighterId: WAR_IDS.fighters.hikaru, finisher: C.wrath,
        discard1: [C.sweeping, C.burst], discard2: [C.focused, C.drive] } });
    // A controlled starting budget makes the optional cost affordable without choosing a strategy for the host.
    config.players.p1.life = 6;
    config.players.p1.resource = 6;
    config.energyPool = 37;
    let state = createMatch(config, ruleset);
    const physicalFinisher = state.players.p1.finisher!;
    state = playPair(state, 'p1', C.switch, C.shot);
    state = playPair(state, 'p2', C.trance, C.dodge);
    state = finishBeat(state, true);
    expect(state.players.p1.finisher).toBe(physicalFinisher);
    expect(state.instances[physicalFinisher]!.defId).toBe(C.feedbackField);
    expect(state.players.p1.finisherUsed).toBe(false);
    expect(state.players.p1.resource).toBe(9); // Switch +1, then low-life recycle +2.
    expect(state.players.p1.discard1.map(id => state.instances[id]!.defId)).toEqual([C.switch, C.shot]);
    state = finishBeat(playPair(playPair(state, 'p1', C.clockwork, C.dodge), 'p2', C.focused, C.shot));
    state = finishBeat(playPair(playPair(state, 'p1', C.mechanical, C.burst), 'p2', C.sweeping, C.burst));
    expect(state.beat).toBe(4);
    expect(state.players.p1.hand.some(id => state.instances[id]!.defId === C.switch)).toBe(true);
    const originalDiscards = [structuredClone(state.players.p1.discard1), structuredClone(state.players.p1.discard2)];
    const cost = state.players.p1.life;
    const energy = state.players.p1.resource;
    state = playPair(state, 'p1', C.switch, C.strike);
    state = playPair(state, 'p2', C.trance, C.dodge);
    while (state.phase === 'ante') {
      const player = seats.find(seat => state.decisions[seat])!;
      const pass = project(state, player).prompts[0]!.options.find(option => option.id === 'pass')!;
      state = submit(state, player, pass);
    }
    const trigger = project(state, 'p1').prompts[0]!;
    expect(trigger.kind).toBe('effect');
    const activate = trigger.options.find(option => option.id.startsWith('execute:'))!;
    state = submit(state, 'p1', activate);
    expect(state.players.p1.resource).toBe(energy - cost);
    expect(state.players.p1.attack?.finisher).toBe(physicalFinisher);
    expect(state.players.p1.finisherUsed).toBe(true);
    expect(state.events.findLast(event => event.type === 'attack.replaced')?.data.cost).toBe(cost);
    state = finishBeat(state);
    expect([state.players.p1.discard1, state.players.p1.discard2]).toEqual(originalDiscards);
    expect(state.players.p1.removed).toContain(physicalFinisher);
    expect(state.players.p1.removed.map(id => state.instances[id]!.defId)).toContain(C.switch);
    expect(state.players.p1.hand.some(id => state.instances[id]!.defId === C.strike)).toBe(true);
    expect(state.events.filter(event => event.type === 'finisher.flipped')).toHaveLength(1);
    expect(state.events.filter(event => event.type === 'attack.replaced')).toHaveLength(1);
    expect(replay(config, state.commands, ruleset)).toEqual(state);
  });

  it('applies a real Battery charge to exactly the following beat and preserves that window through recovery', () => {
    const config = warMatchConfig('battery-lifecycle', { initiative: 'p1',
      p1: { fighterId: WAR_IDS.fighters.cadenza, finisher: C.rocketPress,
        discard1: [C.mechanical, C.burst], discard2: [C.clockwork, C.drive] },
      p2: { fighterId: WAR_IDS.fighters.hikaru, finisher: C.wrath,
        discard1: [C.sweeping, C.burst], discard2: [C.focused, C.drive] } });
    let state = createMatch(config, ruleset);
    state = finishBeat(playPair(playPair(state, 'p1', C.battery, C.dodge), 'p2', C.trance, C.dodge));
    expect(state.beat).toBe(2);
    expect(state.players.p1.bonuses.filter(bonus => bonus.group === 'battery')).toEqual([
      expect.objectContaining({ stat: 'priority', amount: 4, starts: 2, ends: 2 }),
    ]);
    expect(state.events.find(event => event.type === 'initiative.changed' && event.beat === 1)?.data.player).toBe('p2');
    state = restoreMatch(serializeMatch(state), ruleset);
    state = finishBeat(playPair(playPair(state, 'p1', C.hydraulic, C.shot), 'p2', C.focused, C.shot));
    expect(state.events.find(event => event.type === 'initiative.changed' && event.beat === 2)?.data.player).toBe('p1');
    expect(state.players.p1.bonuses.filter(bonus => bonus.group === 'battery')).toEqual([]);
    state = finishBeat(playPair(playPair(state, 'p1', C.mechanical, C.strike), 'p2', C.geomantic, C.strike));
    expect(state.events.find(event => event.type === 'initiative.changed' && event.beat === 3)?.data.player).toBe('p2');
    expect(replay(config, state.commands, ruleset)).toEqual(state);
  });
});
