import { describe, expect, it } from 'vitest';
import type { GameEvent, Prompt } from '@battlecon/engine';
import type { PublicCard, PublicCatalog, RoomView } from '@battlecon/protocol';
import { eventLabel, optionLabel, recommendSelection, validSelection } from './presentation.js';

const card = (defId: string, kind: PublicCard['kind']): PublicCard => ({ defId, name: `中文${defId}`, englishName: defId, kind,
  stats: { range: '1', power: '2', priority: '3', guard: '4' }, effects: [], keywords: [], isSwitch: false });
const catalog: PublicCatalog = { cards: { a: card('a', 'style'), b: card('b', 'style'), x: card('x', 'base'), y: card('y', 'base'), z: card('z', 'base'), f: card('f', 'finisher') },
  fighters: { one: { fighterId: 'one', name: '斗士', englishName: 'Fighter', description: '说明', cardIds: ['a', 'b', 'x', 'y', 'z'], finisherIds: ['f'] } },
  components: { fire: { componentId: 'fire', name: '火元素', description: '威力增加' } }, effectLabels: { 'opaque.effect': '钢铁之躯：支付护盾', 'opaque.ante': '使用元素' } };
const view: RoomView = { roomId: 'ROOM', phase: 'lobby', revision: 1, you: 'p1', seats: { p1: { playerId: 'p1', name: '甲', connected: true, ready: false, fighterId: 'one' }, p2: { playerId: 'p2', name: '乙', connected: true, ready: false, fighterId: 'one' } }, selection: null, catalog, match: null };
const prompt = (kind: Prompt['kind']): Prompt => ({ promptId: 'private-prompt', player: 'p1', kind, options: [], canSkip: false });

describe('中文展示与选择标签', () => {
  it('推荐初始弃牌是可校验的四个不同对象，修改仍须满足风格招式配对', () => {
    const selection = recommendSelection(catalog, 'one'); expect(validSelection(catalog, selection)).toBe(true);
    selection.discard2 = selection.discard1; expect(validSelection(catalog, selection)).toBe(false);
  });
  it('不把效果ID、组件ID和对手移动方向直接作为产品文字', () => {
    expect(optionLabel(prompt('effect'), { id: 'execute:internal/key', label: 'opaque.effect', data: null }, view, new Map())).toBe('执行：钢铁之躯：支付护盾');
    expect(optionLabel(prompt('effect'), { id: 'skip:internal/key', label: 'Skip opaque.effect', data: null }, view, new Map())).toBe('跳过：钢铁之躯：支付护盾');
    expect(optionLabel(prompt('option'), { id: 'instance-id', label: 'fire', data: { componentId: 'fire' } }, view, new Map())).toBe('火元素');
    expect(optionLabel(prompt('move'), { id: 'advance:2', label: 'advance 2', data: { player: 'p2', direction: 'advance', distance: 2 } }, view, new Map())).toBe('拉动对手 2 格');
    expect(optionLabel(prompt('move'), { id: 'retreat:1', label: 'retreat 1', data: { player: 'p2', direction: 'retreat', distance: 1 } }, view, new Map())).toBe('推动对手 1 格');
  });
  it('超载与激斗选项可读，答案仍保持原始选项标识', () => {
    expect(optionLabel(prompt('ante'), { id: 'priority', label: '超载：priority', data: null }, view, new Map())).toContain('速度强化');
    expect(optionLabel(prompt('clash'), { id: 'instance-x', label: '选择新的招式', data: { base: 'instance-x' } }, view, new Map([['instance-x', 'x']]))).toBe('中文x');
  });
  it('结算日志使用已公开卡名、中文术语，未知事件不渲染原始JSON', () => {
    const event = (type: string, data: GameEvent['data']): GameEvent => ({ seq: 1, beat: 1, type, visibility: 'public', data });
    expect(eventLabel(event('attack.revealed', { player: 'p2', style: 'revealed-a', base: 'revealed-x' }), view, new Map([['revealed-a', 'a'], ['revealed-x', 'x']]))).toBe('乙展示「中文a · 中文x」。');
    expect(eventLabel(event('component.spent', { player: 'p1', componentId: 'fire', action: 'spend' }), view, new Map())).toContain('支付「火元素」');
    expect(eventLabel(event('component.regained', { player: 'p1', componentId: 'fire', action: 'regain' }), view, new Map())).toContain('回收「火元素」');
    expect(eventLabel(event('new.internal.event', { secret: 'raw payload' }), view, new Map())).toBeNull();
  });
});
