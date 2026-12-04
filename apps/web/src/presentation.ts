import type { GameEvent, Prompt, PromptOption } from '@battlecon/engine';
import type { PlayerId, PublicCatalog, RoomView, SetupSelection } from '@battlecon/protocol';

export const phaseNames: Record<string, string> = { setup: '密选组合', ante: '轮流投注', reveal: '同时展示', clash: '激斗换招', resolution: '效果结算', finished: '对局结束' };
export const statNames: Record<string, string> = { power: '威力', priority: '速度', guard: '韧性', armor: '护甲', rangeMin: '最小距离', rangeMax: '最大距离', stunImmune: '眩晕免疫', avoid: '回避' };
export const playerName = (view: RoomView, player: unknown): string => player === 'p1' || player === 'p2' ? view.seats[player]?.name ?? (player === 'p1' ? '一号玩家' : '二号玩家') : '斗士';
export function recommendSelection(catalog: PublicCatalog, fighterId: string): SetupSelection {
  const fighter = catalog.fighters[fighterId];
  if (!fighter) throw new Error('未找到该斗士的套件。');
  const styles = fighter.cardIds.filter(id => catalog.cards[id]?.kind === 'style' && !catalog.cards[id]?.isSwitch);
  const bases = fighter.cardIds.filter(id => catalog.cards[id]?.kind === 'base');
  return { fighterId, finisher: fighter.finisherIds[0]!, discard1: [styles[0]!, bases[1] ?? bases[0]!], discard2: [styles[1]!, bases[2]!] };
}
export function validSelection(catalog: PublicCatalog, selection: SetupSelection): boolean {
  const fighter = catalog.fighters[selection.fighterId];
  if (!fighter || !fighter.finisherIds.includes(selection.finisher)) return false;
  const all = [...selection.discard1, ...selection.discard2];
  return new Set(all).size === 4 && all.every(id => fighter.cardIds.includes(id))
    && [selection.discard1, selection.discard2].every(pair => catalog.cards[pair[0]]?.kind === 'style' && catalog.cards[pair[1]]?.kind === 'base');
}
const objectData = (option: PromptOption): Record<string, unknown> => option.data !== null && typeof option.data === 'object' && !Array.isArray(option.data) ? option.data : {};

/** Every label is presentation only; the submitted answer remains the host's opaque option ID. */
export function optionLabel(prompt: Prompt, option: PromptOption, view: RoomView, knownCards: ReadonlyMap<string, string>): string {
  const data = objectData(option);
  const catalog = view.catalog;
  if (prompt.kind === 'ante') {
    if (option.id === 'pass') return '跳过投注';
    if (option.id === 'power') return '威力强化 · 支付 2 能量，威力 +1';
    if (option.id === 'priority') return '速度强化 · 支付 2 能量，速度 +2';
    if (option.id === 'guard') return '韧性强化 · 支付 2 能量，韧性 +2';
    return catalog.effectLabels[option.id.replace(/^role:/, '')] ?? '使用角色投注';
  }
  if (prompt.kind === 'effect') {
    const id = option.label.replace(/^Skip /, '');
    return `${option.id.startsWith('skip:') ? '跳过' : '执行'}：${catalog.effectLabels[id] ?? '当前效果'}`;
  }
  if (prompt.kind === 'move') {
    const direction = data.direction === 'advance' ? (data.player === view.you ? '前进' : '拉动对手') : (data.player === view.you ? '后退' : '推动对手');
    return `${direction} ${String(data.distance ?? '')} 格${data.asFarAsPossible ? '（尽可能）' : ''}`;
  }
  if (prompt.kind === 'clash') {
    const id = typeof data.base === 'string' ? knownCards.get(data.base) : undefined;
    return catalog.cards[id ?? '']?.name ?? '选择这张招式';
  }
  if (typeof data.componentId === 'string') return catalog.components[data.componentId]?.name ?? '选择配件';
  if (option.id === 'keep-finisher') return '保留当前终结面';
  if (option.id === 'flip-finisher') return '翻转终结面';
  return catalog.effectLabels[option.label] ?? (/^[\u4e00-\u9fff]/.test(option.label) ? option.label : '选择此项');
}
export function decisionTitle(prompt: Prompt): string {
  return { attack: '选择你的攻击组合', ante: '选择投注或跳过', effect: '选择要结算的效果', move: '选择移动方式', clash: '激斗：重新选择招式', option: '完成当前选择' }[prompt.kind];
}
export function collectVisibleCards(view: RoomView, previous = new Map<string, string>()): Map<string, string> {
  const known = new Map(previous);
  for (const p of Object.values(view.match?.players ?? {})) {
    const cards = [...p.discard1, ...p.discard2, ...p.removed, ...(p.hand ?? []), ...(p.finisher ? [p.finisher] : [])];
    if (p.attack) cards.push(p.attack.style, p.attack.base, ...p.attack.clashPool, ...(p.attack.finisher ? [p.attack.finisher] : []));
    for (const card of cards) known.set(card.instanceId, card.defId);
  }
  return known;
}
export function eventLabel(event: GameEvent, view: RoomView, known: ReadonlyMap<string, string>): string | null {
  const d = event.data;
  const who = (id: unknown): string => playerName(view, id);
  const card = (id: unknown): string => typeof id === 'string' ? view.catalog.cards[known.get(id) ?? id]?.name ?? '卡牌' : '卡牌';
  const signed = (amount: unknown): string => typeof amount === 'number' && amount >= 0 ? `+${amount}` : String(amount ?? '');
  switch (event.type) {
    case 'match.created': return '双方已就位，对决开始。';
    case 'attack.committed': return '你已锁定攻击组合。';
    case 'attack.revealed': return `${who(d.player)}展示「${card(d.style)} · ${card(d.base)}」。`;
    case 'attack.replaced': return `${who(d.player)}支付 ${String(d.cost)} 能量，发动「${card(d.face)}」。`;
    case 'clash.committed': return '你已锁定激斗招式。';
    case 'clash.started': return '速度相同：双方进入激斗，秘密更换招式。';
    case 'clash.exhausted': return '激斗招式耗尽，直接进入循环。';
    case 'initiative.changed': return `${who(d.player)}取得先手。`;
    case 'ante.paid': return `${who(d.player)}支付 ${String(d.amount)} 能量，强化${statNames[String(d.stat)] ?? '数值'}。`;
    case 'ante.role': return `${who(d.player)}${view.catalog.effectLabels[String(d.anteId)] ?? '使用角色投注'}。`;
    case 'fighter.moved': return `${who(d.player)}${({ advance: '前进', retreat: '后退', push: '被推动', pull: '被拉动' } as Record<string, string>)[String(d.movementKind ?? d.direction)] ?? '移动'} ${String(d.distance)} 格，至第 ${String(d.to)} 格。`;
    case 'damage.dealt': return `${who(d.source)}对${who(d.target)}造成 ${String(d.amount)} 点伤害${Number(d.absorbed) > 0 ? `，护甲抵消 ${String(d.absorbed)} 点` : ''}。`;
    case 'fighter.stunned': return `${who(d.player)}陷入眩晕。`;
    case 'attack.skipped': return `${who(d.player)}因眩晕跳过攻击。`;
    case 'attack.checked': return d.hit ? `${who(d.player)}的攻击命中。` : `${who(d.player)}的攻击未命中。`;
    case 'cards.recycled': return `${who(d.player)}完成循环，现有 ${String(d.resource)} 能量。`;
    case 'component.spent': return `${who(d.player)}${d.action === 'spend' ? '支付' : '使用'}「${view.catalog.components[String(d.componentId)]?.name ?? '配件'}」。`;
    case 'component.regained': return `${who(d.player)}${d.action === 'returnAnted' ? '返还' : '回收'}「${view.catalog.components[String(d.componentId)]?.name ?? '配件'}」。`;
    case 'resource.gained': return `${who(d.player)}获得 ${String(d.amount)} 能量。`;
    case 'life.lost': return `${who(d.target)}失去 ${String(d.amount)} 生命。`;
    case 'stat.modified': return `${who(d.player)}${statNames[String(d.stat)] ?? '数值'} ${signed(d.amount)}。`;
    case 'bonus.added': return Number(d.starts) > event.beat ? `${who(d.player)}下回合${statNames[String(d.stat)] ?? '状态'} ${signed(d.amount)}。` : null;
    case 'bonuses.removed': return `${who(d.player)}取消元素提供的加成。`;
    case 'finisher.flipped': return `${who(d.player)}将终结面翻转为「${card(d.face)}」。`;
    case 'effect.resolved': return view.catalog.effectLabels[String(d.effectId)] ? `${who(d.player)}结算：${view.catalog.effectLabels[String(d.effectId)]}。` : null;
    case 'effect.skipped': return null;
    case 'match.finalBeat': return '公共能量耗尽：下一回合为最终回合。';
    case 'match.ended': return `${who(d.winner)}获胜${d.reason === 'resignation' || d.reason === 'resigned' ? '（对手认输）' : d.reason === 'timeout' ? '（最终回合裁定）' : ''}。`;
    default: return null;
  }
}
export const otherPlayer = (player: PlayerId): PlayerId => player === 'p1' ? 'p2' : 'p1';
