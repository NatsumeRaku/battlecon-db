import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it } from 'vitest';
import { buildCatalog, readCatalogFiles } from '@battlecon/content';
import type { Catalog, SourceFile } from '@battlecon/content';
import { createWarRuleset, loadWarRuleset, WAR_DOCUMENT_HASHES, WAR_IDS, WAR_RECORD_HASHES, warMatchConfig } from '../src/index.js';
import type { WarMatchSelection } from '../src/index.js';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const C = WAR_IDS.cards;
function selection(): WarMatchSelection {
  return { initiative: 'p1',
    p1: { fighterId: WAR_IDS.fighters.cadenza, finisher: C.rocketPress,
      discard1: [C.battery, C.dodge], discard2: [C.mechanical, C.burst] },
    p2: { fighterId: WAR_IDS.fighters.hikaru, finisher: C.wrath,
      discard1: [C.geomantic, C.dodge], discard2: [C.trance, C.burst] },
  };
}
let catalog: Catalog;
let files: SourceFile[];
let documents: SourceFile[];
beforeAll(async () => {
  files = await readCatalogFiles(root);
  catalog = buildCatalog(files).catalog;
  documents = await Promise.all(Object.keys(WAR_DOCUMENT_HASHES).map(async path => ({ path, text: await readFile(new URL(path, new URL('../../../', import.meta.url)), 'utf8') })));
});

describe('首批完整角色装配', () => {
  it('锁定两套全部 28 个英文资料记录与三个独立 Markdown 来源', async () => {
    const result = await loadWarRuleset(root);
    expect(result.errors).toEqual([]);
    expect(result.ruleset).not.toBeNull();
    expect(result.bindings).toHaveLength(28);
    expect(Object.keys(WAR_RECORD_HASHES)).toHaveLength(28);
    expect(result.manifest.printingVersion).toBeNull();
    expect(result.manifest.commonBaseSourceNature).toBe('repository-Markdown-compilation');
    for (const fighterId of ['0101', '0105']) {
      const source = catalog.get(`official:en:${fighterId}`)!;
      for (const componentId of source.raw.component_list as string[]) {
        expect(result.bindings.some(binding => binding.recordRef === `official:en:${componentId}`)).toBe(true);
      }
    }
  });

  it('每名斗士各有五风格、变招、七招式和两个终结技面，全部效果引用均可解析', () => {
    const { ruleset, errors } = createWarRuleset(catalog, documents);
    expect(errors).toEqual([]);
    expect(Object.keys(ruleset!.cards)).toHaveLength(23);
    for (const fighter of Object.values(ruleset!.fighters!)) {
      const deck = fighter.cardIds.map(id => ruleset!.cards[id]!);
      expect(deck).toHaveLength(13);
      expect(deck.filter(card => card.kind === 'style' && !card.isSwitch)).toHaveLength(5);
      expect(deck.filter(card => card.isSwitch)).toHaveLength(1);
      expect(deck.filter(card => card.kind === 'base')).toHaveLength(7);
      expect(fighter.finisherIds).toHaveLength(2);
      for (const id of fighter.finisherIds) expect(ruleset!.cards[id]!.kind).toBe('finisher');
      for (const id of fighter.effectIds) expect(ruleset!.effects[id]).toBeDefined();
    }
    for (const card of Object.values(ruleset!.cards)) {
      expect(card.sources.length).toBeGreaterThan(0);
      for (const id of card.effectIds) expect(ruleset!.effects[id]).toBeDefined();
    }
  });

  it('公共闪避保留 N/A；盾标与终结技破局分别登记', () => {
    const { ruleset } = createWarRuleset(catalog, documents);
    expect(ruleset!.cards[C.dodge]!.stats.range).toEqual({ kind: 'na' });
    expect(ruleset!.cards[C.dodge]!.stats.power).toEqual({ kind: 'na' });
    expect(ruleset!.cards[C.rocketPress]!.stats.stunImmune).toBe(true);
    expect(ruleset!.cards[C.feedbackField]!.stats.stunImmune).toBeUndefined();
    for (const id of [C.rocketPress, C.feedbackField, C.wrath, C.fourWinds]) {
      expect(ruleset!.cards[id]!.stats.tieBreaker).toBe(true);
    }
  });

  it('英文原件改变一个换行也拒绝装配，不刷新摘要', () => {
    const changed = files.map(file => file.path.endsWith('010105_cadenza_style1_hydraulic.json') ? { ...file, text: `${file.text}\n` } : file);
    const result = createWarRuleset(buildCatalog(changed).catalog, documents);
    expect(result.ruleset).toBeNull();
    expect(result.errors).toEqual([expect.objectContaining({ code: 'source_hash_mismatch' })]);
  });

  it('缺少角色组件资料时拒绝装配', () => {
    const filtered = files.filter(file => !file.path.endsWith('010595_hikaru_sorayama_noncard_component_elemental_wind.json'));
    const result = createWarRuleset(buildCatalog(filtered).catalog, documents);
    expect(result.ruleset).toBeNull();
    expect(result.errors).toEqual([expect.objectContaining({ code: 'missing_record_ref', value: 'official:en:010595' })]);
  });

  it('Markdown 改变、缺省或重复提供均明确拒绝', () => {
    const changed = documents.map((document, index) => index === 0 ? { ...document, text: `${document.text}\n` } : document);
    expect(createWarRuleset(catalog, changed).errors.map(error => error.code)).toEqual(['document_hash_mismatch']);
    expect(createWarRuleset(catalog, documents.slice(1)).errors.map(error => error.code)).toEqual(['missing_document_source']);
    expect(createWarRuleset(catalog, [...documents, documents[0]!]).errors.map(error => error.code)).toEqual(['duplicate_document_source']);
  });

  it('翻译替换与输入顺序不改变规则内容摘要', () => {
    const changed = files.map(file => file.path.includes('/zh/') ? { ...file, text: `${file.text}\n` } : file);
    const first = createWarRuleset(catalog, documents).ruleset!;
    const second = createWarRuleset(buildCatalog(changed.reverse()).catalog, [...documents].reverse()).ruleset!;
    expect(second.contentHash).toBe(first.contentHash);
    expect(second).toEqual(first);
  });

  it('标准开局保留玩家指定的终结面与弃牌，供应区能量为 41', () => {
    const input = selection();
    const config = warMatchConfig('standard-pair', input);
    expect(config.energyPool).toBe(41);
    expect(config.players.p1).toMatchObject({ fighterId: WAR_IDS.fighters.cadenza, finisher: C.rocketPress,
      position: 3, life: 20, resource: 2, discard1: input.p1.discard1, discard2: input.p1.discard2 });
    expect(config.players.p2).toMatchObject({ fighterId: WAR_IDS.fighters.hikaru, position: 5, life: 20, resource: 2 });
    expect(config.players.p1.cards).toHaveLength(13);
    expect(config.players.p1.cards).not.toContain(C.rocketPress);
  });

  it('拒绝不属于该斗士的终结面、卡牌、重复卡或错误的弃牌组合', () => {
    const foreignFinisher = selection(); foreignFinisher.p1.finisher = C.wrath;
    expect(() => warMatchConfig('invalid', foreignFinisher)).toThrow('Unavailable finisher');
    const foreignCard = selection(); foreignCard.p1.discard1 = [C.geomantic, C.dodge];
    expect(() => warMatchConfig('invalid', foreignCard)).toThrow('owned');
    const duplicate = selection(); duplicate.p1.discard2 = duplicate.p1.discard1;
    expect(() => warMatchConfig('invalid', duplicate)).toThrow('distinct');
    const wrongKinds = selection(); wrongKinds.p1.discard1 = [C.battery, C.mechanical]; wrongKinds.p1.discard2 = [C.dodge, C.burst];
    expect(() => warMatchConfig('invalid', wrongKinds)).toThrow('one style and one base');
  });
});
