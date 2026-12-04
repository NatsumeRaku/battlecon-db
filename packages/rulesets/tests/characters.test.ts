import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it } from 'vitest';
import { advance, createMatch } from '@battlecon/engine';
import type { MatchState, PlayerId, PromptOption, Ruleset } from '@battlecon/engine';
import { loadWarRuleset, WAR_IDS, warMatchConfig } from '../src/index.js';

const C = WAR_IDS.cards;
const root = fileURLToPath(new URL('../../../', import.meta.url));
let ruleset: Ruleset;
beforeAll(async () => {
  const loaded = await loadWarRuleset(root);
  expect(loaded.errors).toEqual([]);
  ruleset = loaded.ruleset!;
});
function config(matchId: string) {
  return warMatchConfig(matchId, { initiative: 'p1',
    p1: { fighterId: WAR_IDS.fighters.cadenza, finisher: C.rocketPress,
      discard1: [C.battery, C.dodge], discard2: [C.mechanical, C.burst] },
    p2: { fighterId: WAR_IDS.fighters.hikaru, finisher: C.wrath,
      discard1: [C.geomantic, C.dodge], discard2: [C.trance, C.burst] },
  });
}
function choose(state: MatchState, player: PlayerId, selector: string | ((option: PromptOption) => boolean)): MatchState {
  const prompt = state.decisions[player]?.prompt;
  expect(prompt).toBeDefined();
  const selected = prompt!.options.find(typeof selector === 'string' ? option => option.id === selector : selector);
  expect(selected, JSON.stringify(prompt)).toBeDefined();
  const result = advance(state, { matchId: state.matchId, commandId: `unit:${state.commands.length + 1}`,
    promptId: prompt!.promptId, player, answer: selected!.id }, ruleset);
  expect(result.accepted, result.error).toBe(true);
  return result.state;
}
function pair(state: MatchState, player: PlayerId, style: string, base: string): MatchState {
  return choose(state, player, option => {
    const answer = state.decisions[player]!.answers[option.id]!;
    return answer.type === 'attack' && state.instances[answer.style]!.defId === style && state.instances[answer.base]!.defId === base;
  });
}
function finishBeat(state: MatchState, prefer: (option: PromptOption) => boolean = () => false): MatchState {
  const beat = state.beat;
  for (let i = 0; i < 80 && state.beat === beat && state.phase !== 'finished'; i++) {
    const player = (['p1', 'p2'] as const).find(id => state.decisions[id]);
    expect(player).toBeDefined();
    const prompt = state.decisions[player!]!.prompt;
    const option = prompt.options.find(prefer) ?? prompt.options.find(item => item.id === 'pass' || item.id.startsWith('skip:')) ?? prompt.options[0]!;
    state = choose(state, player!, option.id);
  }
  expect(state.beat > beat || state.phase === 'finished').toBe(true);
  return state;
}
function fireAnte(state: MatchState): MatchState {
  state = choose(state, 'p1', 'pass');
  state = choose(state, 'p2', 'role:war.hikaru.element');
  state = choose(state, 'p2', option => (option.data as { componentId?: string }).componentId === WAR_IDS.components.fire);
  expect(state.decisions.p1!.prompt.kind).toBe('ante');
  expect(state.decisions.p1!.prompt.options.some(option => option.id === 'role:war.hikaru.element')).toBe(false);
  return state;
}

describe('真实角色卡效的固定局面', () => {
  it('Iron Body 支付一枚盾；Press 按护甲减免后的实际伤害增强', () => {
    let state = createMatch(config('press-actual-damage'), ruleset);
    state = pair(state, 'p1', C.hydraulic, C.press);
    state = pair(state, 'p2', C.sweeping, C.shot);
    state = finishBeat(state, option => option.id.startsWith('execute:') && option.id.includes('ironBody'));
    expect(state.players.p1.life).toBe(19); // Sweeping Shot: 2 power, Hydraulic prevents 1.
    expect(state.players.p2.life).toBe(14); // Press 1 + Hydraulic 2 + Sweeping 2 + received damage 1.
    expect(state.players.p1.components.filter(component => component.zone === 'supply')).toHaveLength(2);
    expect(state.events.some(event => event.type === 'stat.modified' && event.data.player === 'p1' && event.data.stat === 'guard' && event.data.amount === 99)).toBe(true);
    expect(state.events.some(event => event.type === 'effect.resolved' && event.data.effectId === 'war.cadenza.press.receivedDamage')).toBe(true);
  });

  it('Focused 不能回收本回合投注的 Fire；限定投注只能使用一次', () => {
    let state = createMatch(config('focused-anted-fire'), ruleset);
    state = pair(state, 'p1', C.clockwork, C.strike);
    state = pair(state, 'p2', C.focused, C.shot);
    state = fireAnte(state);
    state = choose(state, 'p1', 'pass');
    expect(state.decisions.p2!.prompt.options.some(option => option.id === 'role:war.hikaru.element')).toBe(false);
    state = finishBeat(state);
    expect(state.players.p1.life).toBe(17);
    expect(state.players.p2.life).toBe(20);
    expect(state.players.p2.components.find(component => component.componentId === WAR_IDS.components.fire)?.zone).toBe('depleted');
    expect(state.events.some(event => event.type === 'component.regained')).toBe(false);
  });

  it('Trance 在展示时取消元素加成并返还当回合投注的 Fire', () => {
    const initial = config('trance-return-fire');
    initial.players.p2.discard2 = [C.crossUp, C.burst];
    let state = createMatch(initial, ruleset);
    state = pair(state, 'p1', C.clockwork, C.strike);
    state = pair(state, 'p2', C.trance, C.shot);
    state = fireAnte(state);
    state = finishBeat(state);
    expect(state.players.p1.life).toBe(20); // Trance Shot has 3 power; Clockwork prevents it all.
    expect(state.players.p2.components.every(component => component.zone === 'supply')).toBe(true);
    expect(state.events.some(event => event.type === 'component.regained' && event.data.action === 'returnAnted')).toBe(true);
    expect(state.events.some(event => event.type === 'bonuses.removed' && event.data.group === 'elements' && event.data.count === 1)).toBe(true);
  });

  it.each([[4, 2, 18], [5, 4, 19]])('Cross Up 仅在实际越过对手时获得额外威力（起始格 %s）', (position, destination, cadenzaLife) => {
    const initial = config(`cross-up-${position}`);
    initial.players.p2.position = position;
    let state = createMatch(initial, ruleset);
    state = pair(state, 'p1', C.clockwork, C.strike);
    state = pair(state, 'p2', C.crossUp, C.shot);
    state = finishBeat(state);
    expect(state.players.p2.position).toBe(destination);
    expect(state.players.p1.life).toBe(cadenzaLife);
    expect(state.players.p2.life).toBe(13);
  });

  it('公共 Dodge 在越过对手后回避攻击，并保留 N/A 距离与威力', () => {
    const initial = config('dodge-cross-avoid');
    initial.players.p1.discard1 = [C.battery, C.burst];
    initial.players.p1.discard2 = [C.mechanical, C.grasp];
    let state = createMatch(initial, ruleset);
    state = pair(state, 'p1', C.hydraulic, C.dodge);
    state = pair(state, 'p2', C.focused, C.shot);
    state = finishBeat(state, option => option.id === 'advance:2');
    expect(state.players.p1.life).toBe(20);
    expect(state.players.p2.life).toBe(20);
    const checks = state.events.filter(event => event.type === 'attack.checked');
    expect(checks).toHaveLength(2);
    expect(checks.every(event => event.data.hit === false)).toBe(true);
  });

  it('Switch 进入 Rocket Press，前置位移后以终结技数值攻击并跳过普通弃牌轮转', () => {
    const initial = config('rocket-press-switch');
    initial.players.p1.life = 2;
    let state = createMatch(initial, ruleset);
    const discards = { one: [...state.players.p1.discard1], two: [...state.players.p1.discard2] };
    const finisher = state.players.p1.finisher!;
    state = pair(state, 'p1', C.switch, C.shot);
    const normalBase = state.players.p1.attack!.base;
    const switchInstance = state.players.p1.attack!.style;
    state = pair(state, 'p2', C.focused, C.shot);
    state = finishBeat(state, option => option.id.includes('execute:') && option.id.includes('switch.reveal') || option.id === 'advance:2');
    expect(state.players.p1.life).toBe(2);
    expect(state.players.p2.life).toBe(12);
    expect(state.players.p1.position).toBe(6);
    expect(state.players.p1.discard1).toEqual(discards.one);
    expect(state.players.p1.discard2).toEqual(discards.two);
    expect(state.players.p1.removed).toEqual(expect.arrayContaining([finisher, switchInstance]));
    expect(state.players.p1.hand).toContain(normalBase);
    expect(state.events.find(event => event.type === 'attack.replaced')?.data).toMatchObject({ cost: 2, face: C.rocketPress });
    expect(state.events.some(event => event.type === 'effect.resolved' && event.data.effectId === 'war.cadenza.rocketPress.before')).toBe(true);
  });

  it('Feedback Field 按实际防止的 5 伤害增加 10 威力，花盾抵抗剩余伤害的眩晕', () => {
    const initial = config('feedback-prevented-damage');
    initial.players.p1.life = 2;
    initial.players.p1.finisher = C.feedbackField;
    let state = createMatch(initial, ruleset);
    state = pair(state, 'p1', C.switch, C.shot);
    state = pair(state, 'p2', C.focused, C.shot);
    state = fireAnte(state);
    state = finishBeat(state, option => option.id.startsWith('execute:') && (option.id.includes('switch.reveal') || option.id.includes('ironBody')));
    expect(state.players.p1.life).toBe(1);
    expect(state.players.p2.life).toBe(9);
    expect(state.players.p1.components.filter(component => component.zone === 'depleted')).toHaveLength(1);
    expect(state.events.find(event => event.type === 'attack.replaced')?.data.face).toBe(C.feedbackField);
    expect(state.events.filter(event => event.type === 'damage.dealt').map(event => ({ amount: event.data.amount, absorbed: event.data.absorbed })))
      .toEqual([{ amount: 1, absorbed: 5 }, { amount: 11, absorbed: 0 }]);
    expect(state.events.some(event => event.type === 'stat.modified' && event.data.player === 'p1' && event.data.stat === 'power' && event.data.amount === 10)).toBe(true);
  });

  it('Switch 进入 Wrath 后用尽四元素，水元素扩大终结距离、火元素增加威力', () => {
    const initial = config('wrath-all-elements');
    initial.players.p2.life = 2;
    let state = createMatch(initial, ruleset);
    state = pair(state, 'p1', C.clockwork, C.shot);
    state = pair(state, 'p2', C.switch, C.palmstrike);
    state = finishBeat(state, option => option.id.startsWith('execute:') && option.id.includes('switch.reveal'));
    expect(state.players.p1.life).toBe(13);
    expect(state.players.p2.life).toBe(2);
    expect(state.players.p2.components.filter(component => component.zone === 'depleted')).toHaveLength(4);
    expect(state.events.find(event => event.type === 'attack.replaced')?.data.face).toBe(C.wrath);
    expect(state.events.filter(event => event.type === 'component.spent' && event.data.action === 'useAll')).toHaveLength(4);
    expect(state.events.find(event => event.type === 'damage.dealt')?.data).toMatchObject({ source: 'p2', amount: 7, absorbed: 3 });
  });

  it('Four Winds 仅按实际回收的两枚旧元素加威力，不回收当前投注的 Earth', () => {
    const initial = config('four-winds-actual-regain');
    initial.players.p2.life = 2;
    initial.players.p2.finisher = C.fourWinds;
    initial.players.p2.discard1 = [C.focused, C.dodge];
    let state = createMatch(initial, ruleset);
    state = pair(state, 'p1', C.clockwork, C.strike);
    state = pair(state, 'p2', C.geomantic, C.shot);
    state = choose(state, 'p1', 'pass');
    state = choose(state, 'p2', 'role:war.hikaru.element');
    state = choose(state, 'p2', option => (option.data as { componentId?: string }).componentId === WAR_IDS.components.wind);
    state = finishBeat(state, option => option.id.startsWith('execute:') && option.id.includes('geomantic.start')
      || (option.data as { componentId?: string } | null)?.componentId === WAR_IDS.components.fire);
    expect(state.players.p1.life).toBe(16);
    expect(state.players.p2.components.filter(component => component.zone === 'depleted')).toHaveLength(2);
    state = pair(state, 'p1', C.mechanical, C.shot);
    state = pair(state, 'p2', C.switch, C.palmstrike);
    state = choose(state, 'p2', 'role:war.hikaru.element');
    state = choose(state, 'p2', option => (option.data as { componentId?: string }).componentId === WAR_IDS.components.earth);
    state = finishBeat(state, option => option.id.startsWith('execute:') && (option.id.includes('switch.reveal') || option.id.includes('fourWinds.before')));
    expect(state.players.p1.life).toBe(10);
    expect(state.players.p2.life).toBe(2);
    expect(state.events.filter(event => event.beat === 2 && event.type === 'component.regained').map(event => event.data.componentId).sort())
      .toEqual([WAR_IDS.components.fire, WAR_IDS.components.wind].sort());
    expect(state.players.p2.components.find(component => component.componentId === WAR_IDS.components.earth)?.zone).toBe('depleted');
    expect(state.events.some(event => event.beat === 2 && event.type === 'stat.modified' && event.data.player === 'p2' && event.data.stat === 'power' && event.data.amount === 4)).toBe(true);
    expect(state.events.find(event => event.beat === 2 && event.type === 'attack.replaced')?.data.face).toBe(C.fourWinds);
  });
});
