import { loadCatalog } from '@battlecon/content';
import type { JsonValue } from '@battlecon/content';
import type { CardDefinition, RangeValue, Ruleset, Scalar } from '@battlecon/engine';
import type { PublicCard, PublicCatalog, PublicComponent, PublicFighter } from '@battlecon/protocol';
import { WAR_IDS } from '@battlecon/rulesets';

const C = WAR_IDS.cards;
/** Display-only links to local Chinese records. They do not merge source or rule identities. */
const DISPLAY_RECORDS: Readonly<Record<string, string>> = {
  [C.hydraulic]: '010105', [C.mechanical]: '010106', [C.battery]: '010107', [C.clockwork]: '010108',
  [C.grapnel]: '010109', [C.press]: '010110', [C.rocketPress]: '010104', [C.feedbackField]: '010104b',
  [C.geomantic]: '010505', [C.sweeping]: '010506', [C.trance]: '010507', [C.focused]: '010508',
  [C.crossUp]: '010509', [C.palmstrike]: '010510', [C.wrath]: '010504', [C.fourWinds]: '010504b',
};

/** Rulebook A p8/p11 and B p21; the base compilation is retained as a separate source document. */
const COMMON_DISPLAY: Readonly<Record<string, { name: string; englishName: string; effects: string[] }>> = {
  [C.strike]: { name: '强袭', englishName: 'Strike', effects: [] },
  [C.drive]: { name: '猛冲', englishName: 'Drive', effects: ['前置：前进1–2。'] },
  [C.dodge]: { name: '闪避', englishName: 'Dodge', effects: ['开始：前进或后退1–3。若你移动越过对手，回避对手的攻击。', '本攻击无法命中对手。'] },
  [C.grasp]: { name: '抓投', englishName: 'Grasp', effects: ['命中：推动或拉动1。'] },
  [C.burst]: { name: '轰击', englishName: 'Burst', effects: ['开始：后退1–2。'] },
  [C.shot]: { name: '射击', englishName: 'Shot', effects: [] },
  [C.switch]: { name: '变招', englishName: 'Switch', effects: [
    '展示，可选：移除等于你当前生命的能量，将攻击组合替换为你的终结技。移除本牌，将招式拿回手中。',
    '结束：获得1能量。你可以翻转你的终结技。',
  ] },
};

const LABELS: Readonly<Record<string, string>> = {
  'war.common.drive.before': '猛冲：前进',
  'war.common.burst.start': '轰击：后退',
  'war.common.grasp.hit': '抓投：推动或拉动',
  'war.common.dodge.start': '闪避：移动与回避',
  'war.common.switch.reveal': '变招：发动终结技',
  'war.common.switch.end': '变招：获得能量并选择终结技卡面',
  'war.cadenza.hydraulic.before': '液压：前进',
  'war.cadenza.mechanical.end': '机簧：可选前进',
  'war.cadenza.battery.end': '蓄能：下回合增加4速度',
  'war.cadenza.grapnel.hit': '砾击：可选拉动',
  'war.cadenza.press.receivedDamage': '冲压：按本次承受的伤害增加威力',
  'war.cadenza.rocketPress.before': '火箭冲压：前进',
  'war.cadenza.feedbackField.hit': '反馈力场：按护甲防止的伤害增加威力',
  'war.cadenza.ironBody.receivedHit': '钢铁之躯：支付护盾获得99韧性',
  'war.hikaru.geomantic.start': '地占：可选使用元素',
  'war.hikaru.sweeping.start': '横扫：对手增加2威力',
  'war.hikaru.sweeping.damage': '横扫：可选前进',
  'war.hikaru.trance.reveal': '凝神：取消元素强化并返还已投注元素',
  'war.hikaru.trance.end': '凝神：回收元素',
  'war.hikaru.focused.hit': '聚气：回收元素',
  'war.hikaru.crossUp.start': '连携：前进，越过对手则增加威力',
  'war.hikaru.palmstrike.start': '掌击：前进',
  'war.hikaru.palmstrike.damage': '掌击：回收元素',
  'war.hikaru.wrath.reveal': '元素之怒：使用所有元素',
  'war.hikaru.fourWinds.reveal': '四风：取消元素强化',
  'war.hikaru.fourWinds.before': '四风：可选前进',
  'war.hikaru.fourWinds.hit': '四风：回收元素并按实际回收数增加威力',
  'war.cadenza.shield': '使用护盾，获得眩晕免疫',
  'war.hikaru.element': '使用元素，本回合不能回收该元素',
  'war.cadenza.ironBody': '钢铁之躯',
  'war.hikaru.geomanticAssault': '地占袭击',
  'keep-finisher': '保留当前终结技卡面',
  'flip-finisher': '翻转终结技',
  pass: '跳过投注', execute: '执行', skip: '跳过', advance: '前进', retreat: '后退',
  power: '威力', priority: '速度', guard: '韧性', armor: '护甲', rangeMin: '最小距离', rangeMax: '最大距离',
  stunImmune: '眩晕免疫', avoid: '回避', battery: '蓄能', elements: '元素强化', shields: '护盾',
};

function object(value: JsonValue | undefined): value is Record<string, JsonValue> {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function decodeEntities(text: string): string {
  const named: Record<string, string> = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ' };
  return text.replace(/&(#x[\da-f]+|#\d+|amp|lt|gt|quot|apos|nbsp);/gi, (original: string, entity: string) => {
    if (entity.startsWith('#')) {
      const hexadecimal = entity.slice(0, 2).toLowerCase() === '#x';
      const code = Number.parseInt(entity.slice(hexadecimal ? 2 : 1), hexadecimal ? 16 : 10);
      return Number.isSafeInteger(code) && code > 0 && code <= 0x10ffff && !(code >= 0xd800 && code <= 0xdfff)
        ? String.fromCodePoint(code) : original;
    }
    return named[entity.toLowerCase()] ?? original;
  });
}

/** This remains text: clients render strings with React's ordinary escaping, never as HTML. */
function plain(text: string): string {
  return decodeEntities(text)
    .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1\s*>/gi, '')
    .replace(/<br\s*\/?\s*>/gi, ' ')
    .replace(/<\/?[a-z][^>]*>/gi, '')
    .replace(/\s+/g, ' ').trim();
}

const TIMINGS: Readonly<Record<string, string>> = {
  Reveal: '展示', Start: '开始', Before: '前置', Hit: '命中', Damage: '伤害', After: '后置', End: '结束', Recycle: '循环',
};
function displayEffect(value: JsonValue): string {
  if (typeof value === 'string') return plain(value);
  if (!object(value) || typeof value.text !== 'string') throw new Error('卡牌展示文字缺失。');
  let text = plain(value.text);
  const timing = typeof value.timing === 'string' ? TIMINGS[value.timing] : undefined;
  if (!timing) return text;
  const prefix = new RegExp(`^${timing}([，,][^：:]{0,40})?[：:]`);
  const hasPrefix = prefix.test(text);
  if (!hasPrefix) return `${timing}${value.optional === true ? '，可选' : ''}：${text}`;
  if (value.optional === true && !text.split(/[：:]/, 1)[0]!.includes('可选')) text = text.replace(prefix, `${timing}，可选：`);
  return text;
}

const signed = (value: number): string => value >= 0 ? `+${value}` : String(value);
function scalar(value: Scalar, style: boolean): string {
  if (value.kind === 'na') return 'N/A';
  return `${style && value.kind === 'add' ? signed(value.value) : value.value}${value.kind === 'set' ? '*' : ''}`;
}
function range(value: RangeValue, style: boolean): string {
  if (value.kind === 'na') return 'N/A';
  const additive = style && value.kind === 'add';
  const minimum = additive ? signed(value.min) : String(value.min);
  const maximum = additive && value.min < 0 && value.max >= 0 ? signed(value.max) : String(value.max);
  return `${value.min === value.max ? minimum : `${minimum}~${maximum}`}${value.kind === 'set' ? '*' : ''}`;
}
function displayStats(definition: CardDefinition): PublicCard['stats'] {
  const style = definition.kind === 'style';
  return { range: range(definition.stats.range, style), power: scalar(definition.stats.power, style),
    priority: `${scalar(definition.stats.priority, style)}${definition.stats.tieBreaker ? '▲' : ''}`,
    guard: definition.stats.stunImmune ? '🛡' : scalar(definition.stats.guard, style) };
}

/** Emits display DTOs only. The given executable ruleset and source records are never returned. */
export async function buildPublicCatalog(repositoryRoot: string, ruleset: Ruleset): Promise<PublicCatalog> {
  const { catalog, errors } = await loadCatalog(repositoryRoot);
  if (errors.length) throw new Error('本地展示资料无法读取，请检查资料验证结果。');
  const cards: PublicCatalog['cards'] = {};
  for (const definition of Object.values(ruleset.cards)) {
    let display = COMMON_DISPLAY[definition.defId];
    if (!display) {
      const sourceId = DISPLAY_RECORDS[definition.defId];
      const raw = sourceId ? catalog.get(`official:zh:${sourceId}`)?.raw : undefined;
      if (!raw || typeof raw.name_zh !== 'string' || typeof raw.name !== 'string' || !Array.isArray(raw.effects)) {
        throw new Error('缺少对应卡牌的中文展示资料。');
      }
      display = { name: plain(raw.name_zh), englishName: plain(raw.name), effects: [...new Set(raw.effects.map(displayEffect))] };
    }
    const keywords: string[] = [];
    if (definition.stats.armor) keywords.push(`护甲 ${definition.stats.armor}`);
    if (definition.stats.stunImmune) keywords.push('眩晕免疫');
    if (definition.stats.tieBreaker) keywords.push('破局');
    cards[definition.defId] = { defId: definition.defId, name: display.name, englishName: display.englishName,
      kind: definition.kind, stats: displayStats(definition), keywords, effects: [...display.effects], isSwitch: definition.isSwitch === true };
  }
  const fighterText: Record<string, Pick<PublicFighter, 'name' | 'englishName' | 'description'>> = {
    [WAR_IDS.fighters.cadenza]: { name: '华彩乐段', englishName: 'Cadenza',
      description: '以护甲和护盾承受攻击，再以高威力反击。护盾可在投注时换取眩晕免疫，也可在被命中时支付以增加99韧性。' },
    [WAR_IDS.fighters.hikaru]: { name: '光', englishName: 'Hikaru Sorayama',
      description: '使用风、水、土、火元素强化攻击，再通过卡效回收。限定投注使用的元素在本回合不能回收。' },
  };
  const components: Record<string, PublicComponent> = {
    [WAR_IDS.components.shield]: { componentId: WAR_IDS.components.shield, name: '护盾', description: '使用：获得本回合眩晕免疫。被命中时可支付：本回合增加99韧性。' },
    [WAR_IDS.components.wind]: { componentId: WAR_IDS.components.wind, name: '风', description: '使用：本回合增加2速度。' },
    [WAR_IDS.components.water]: { componentId: WAR_IDS.components.water, name: '水', description: '使用：本回合最小距离减少1，最大距离增加1。' },
    [WAR_IDS.components.earth]: { componentId: WAR_IDS.components.earth, name: '土', description: '使用：获得本回合护甲3。' },
    [WAR_IDS.components.fire]: { componentId: WAR_IDS.components.fire, name: '火', description: '使用：本回合增加3威力。' },
  };
  const fighters: PublicCatalog['fighters'] = {};
  for (const fighter of Object.values(ruleset.fighters ?? {})) {
    const text = fighterText[fighter.fighterId];
    if (!text || fighter.components.some(component => !Object.hasOwn(components, component.componentId))) throw new Error('缺少对应斗士的中文展示资料。');
    fighters[fighter.fighterId] = { fighterId: fighter.fighterId, ...text,
      cardIds: [...fighter.cardIds], finisherIds: [...fighter.finisherIds] };
  }
  for (const id of [...Object.keys(ruleset.effects), ...Object.values(ruleset.fighters ?? {}).flatMap(fighter => fighter.antes.map(ante => ante.anteId))]) {
    if (!Object.hasOwn(LABELS, id)) throw new Error('缺少对应操作的中文展示标签。');
  }
  return { cards, fighters, components, effectLabels: { ...LABELS } };
}
