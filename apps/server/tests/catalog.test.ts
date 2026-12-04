import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it } from 'vitest';
import type { Ruleset } from '@battlecon/engine';
import type { PublicCatalog } from '@battlecon/protocol';
import { loadWarRuleset, WAR_IDS } from '@battlecon/rulesets';
import { buildPublicCatalog } from '../src/catalog.js';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const C = WAR_IDS.cards;
let ruleset: Ruleset;
let display: PublicCatalog;

beforeAll(async () => {
  const loaded = await loadWarRuleset(root);
  expect(loaded.errors).toEqual([]);
  ruleset = loaded.ruleset!;
  display = await buildPublicCatalog(root, ruleset);
});

describe('public Chinese display catalog', () => {
  it('shows all executable cards with both fighters and all five component types', () => {
    expect(Object.keys(display.cards).sort()).toEqual(Object.keys(ruleset.cards).sort());
    expect(Object.keys(display.cards)).toHaveLength(23);
    expect(Object.keys(display.fighters)).toHaveLength(2);
    expect(Object.keys(display.components)).toHaveLength(5);
    expect(display.fighters[WAR_IDS.fighters.cadenza]!.name).toBe('华彩乐段');
    expect(display.fighters[WAR_IDS.fighters.hikaru]!.name).toBe('光');
    for (const fighter of Object.values(display.fighters)) {
      for (const id of [...fighter.cardIds, ...fighter.finisherIds]) expect(display.cards[id]).toBeDefined();
    }
  });

  it('uses local Chinese names as display data while retaining independent executable IDs', () => {
    expect(display.cards[C.hydraulic]).toMatchObject({ defId: C.hydraulic, name: '液压', englishName: 'Hydraulic' });
    expect(display.cards[C.grapnel]!.name).toBe('砾击');
    expect(display.cards[C.fourWinds]!.name).toBe('四风[待核]');
    expect(display.cards[C.trance]!.effects.join(' ')).toContain('返还');
    expect(display.cards[C.switch]).toMatchObject({ name: '变招', isSwitch: true });
    expect(display.cards[C.grasp]!.effects.join(' ')).toContain('推动或拉动');
  });

  it('preserves numeric meanings, intervals, N/A, initiative and stun immunity symbols', () => {
    expect(display.cards[C.hydraulic]!.stats).toEqual({ range: '+0', power: '+2', priority: '-1', guard: '+0' });
    expect(display.cards[C.grapnel]!.stats.range).toBe('+2~4');
    expect(display.cards[C.trance]!.stats.range).toBe('+0~1');
    expect(display.cards[C.shot]!.stats.range).toBe('1~4');
    expect(display.cards[C.dodge]!.stats).toMatchObject({ range: 'N/A', power: 'N/A' });
    expect(display.cards[C.rocketPress]!.stats).toMatchObject({ priority: '0▲', guard: '🛡' });
    expect(display.cards[C.rocketPress]!.keywords).toEqual(['护甲 3', '眩晕免疫', '破局']);
  });

  it('emits plain card text, deduplicates shared lines and supplies missing timing and optional labels', () => {
    for (const card of Object.values(display.cards)) {
      expect(`${card.name} ${card.englishName} ${card.effects.join(' ')}`).not.toMatch(/<\/?[a-z][^>]*>/i);
    }
    expect(display.cards[C.rocketPress]!.effects.filter(text => text.includes('护甲'))).toHaveLength(1);
    expect(display.cards[C.rocketPress]!.effects.some(text => text.startsWith('前置：'))).toBe(true);
    expect(display.cards[C.fourWinds]!.effects.some(text => text.startsWith('前置，可选：'))).toBe(true);
  });

  it('provides Chinese labels for every executable effect and every fighter ante', () => {
    const ids = [...Object.keys(ruleset.effects), ...Object.values(ruleset.fighters!).flatMap(fighter => fighter.antes.map(ante => ante.anteId))];
    for (const id of ids) {
      expect(display.effectLabels[id], id).toMatch(/[\u3400-\u9fff]/u);
      expect(display.effectLabels[id]).not.toBe(id);
    }
    expect(display.effectLabels['keep-finisher']).toBe('保留当前终结技卡面');
    expect(display.effectLabels['flip-finisher']).toBe('翻转终结技');
  });

  it('returns only display fields without executable operations, source paths or full ruleset', () => {
    expect(Object.keys(display).sort()).toEqual(['cards', 'components', 'effectLabels', 'fighters']);
    for (const card of Object.values(display.cards)) expect(Object.keys(card).sort()).toEqual([
      'defId', 'effects', 'englishName', 'isSwitch', 'keywords', 'kind', 'name', 'stats',
    ]);
    const serialized = JSON.stringify(display);
    expect(serialized).not.toMatch(/"(?:operations|sources|sourceHash|recordRef|ruleset|definitionSignature|onUse)"/);
    expect(serialized).not.toContain('data/cards/');
    expect(serialized).not.toContain('docs/rules/');
  });

  it('fails explicitly for an executable effect with no Chinese presentation label', async () => {
    const changed = structuredClone(ruleset);
    changed.effects['missing.display'] = { effectId: 'missing.display', timing: 'start', operations: [], sources: ['fixture'] };
    await expect(buildPublicCatalog(root, changed)).rejects.toThrow('中文展示标签');
  });
});
