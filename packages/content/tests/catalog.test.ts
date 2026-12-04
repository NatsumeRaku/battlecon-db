import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it } from 'vitest';
import { buildCatalog, loadCatalog } from '../src/index.js';
import type { CatalogBuildResult, JsonObject, SourceFile } from '../src/index.js';

function official(tree: 'en' | 'zh', raw: JsonObject = { id: '000001', name: 'Example', category: 'Style' }): SourceFile {
  return { path: `data/cards/${tree}/test/card.json`, text: JSON.stringify(raw) };
}

describe('资料读取边界', () => {
  it('保留前导零、原始文本及全部数值形态，不解析自然语言效果', () => {
    const raw = { id: '000001', name: 'Example', category: 'Style',
      stats: { range: '+0~2', power: '2X', priority: 'N/A', guard: 0, unknown: '', missing: null },
      effects: [{ timing: '', text: 'Move first; do not hit.', effect: 'Move first; do not hit.' }],
      linked: { side: 'back', id: '000001b' } };
    const input = official('en', raw);
    input.text = `  ${input.text}\n`;
    const { catalog, errors } = buildCatalog([input]);
    expect(errors).toEqual([]);
    const record = catalog.get('official:en:000001');
    expect(record?.originalId).toBe('000001');
    expect(record?.originalText).toBe(input.text);
    expect(record?.raw).toEqual(raw);
    expect(record?.sourceHash).toMatch(/^[a-f0-9]{64}$/);
    expect(Object.isFrozen(record?.raw.stats)).toBe(true);
    expect(record).not.toHaveProperty('compiledEffects');
  });

  it('中英同 ID 分别定位，仅登记候选关系', () => {
    const en = official('en');
    const zh = official('zh', { id: '000001', name: '中文名', category: 'Style' });
    const { catalog, errors } = buildCatalog([zh, en]);
    expect(errors).toEqual([]);
    expect(catalog.records).toHaveLength(2);
    expect(catalog.get('official:en:000001')?.raw.name).toBe('Example');
    expect(catalog.get('official:zh:000001')?.raw.name).toBe('中文名');
    expect(catalog.candidatePairs).toEqual([{ originalId: '000001', en: 'official:en:000001',
      zh: 'official:zh:000001', status: 'same_id_candidate' }]);
    expect(catalog.get('000001')).toBeUndefined();
  });

  it('DIY 缺省 ID 时按完整相对路径定位，保留多面结构', () => {
    const raw = { 角色: '测试', 名称: { α面: '正面', β面: '背面' }, 卡类: '终结技', 系列: '测试包',
      来源: 'DIY-工坊v1', 数值: 'N/A', 效果: '' };
    const path = 'data/cards/zh-diy/测试包/测试/双面.json';
    const { catalog, errors } = buildCatalog([{ path, text: JSON.stringify(raw) }]);
    expect(errors).toEqual([]);
    expect(catalog.get(`diy-path:${path}`)).toMatchObject({ originalId: null, tree: 'zh-diy', language: 'zh', raw });
    expect(catalog.counts).toEqual({ en: 0, zh: 0, 'zh-diy': 1 });
  });

  it('错误包含资料路径、字段路径与原值，数字 ID 不自动转为字符串', () => {
    const file = official('en', { id: 12 });
    const result = buildCatalog([file]);
    expect(result.catalog.records).toEqual([]);
    expect(result.errors).toEqual([expect.objectContaining({ code: 'invalid_original_id', path: file.path,
      fieldPath: '/id', value: 12 })]);
  });

  it('错误区分字段缺省与显式 null', () => {
    const absent = buildCatalog([official('en', {})]).errors[0];
    const explicit = buildCatalog([official('en', { id: null })]).errors[0];
    expect(absent).toMatchObject({ value: null, missing: true });
    expect(explicit).toMatchObject({ value: null });
    expect(explicit).not.toHaveProperty('missing');
  });

  it('非法 JSON 和非对象根节点分别报告', () => {
    const invalid = official('en');
    invalid.text = '{"id":';
    const array = { path: 'data/cards/zh/test/array.json', text: '[]' };
    const { errors } = buildCatalog([invalid, array]);
    expect(errors).toHaveLength(2);
    expect(errors[0]).toMatchObject({ code: 'invalid_json', fieldPath: '', value: invalid.text });
    expect(errors[1]).toMatchObject({ code: 'invalid_document', fieldPath: '', value: [] });
  });

  it('重复输入和同树重复资料 ID 均不会静默覆盖', () => {
    const input = official('en');
    const alias = { ...input, path: 'data/cards/en/test/other.json' };
    const { catalog, errors } = buildCatalog([input, input, alias]);
    expect(catalog.records).toHaveLength(0);
    expect(errors.map(error => error.code)).toEqual(['duplicate_source_path', 'duplicate_record_ref']);
  });

  it('拒绝库外及含父目录跳转的路径', () => {
    const raw = official('en').text;
    const { catalog, errors } = buildCatalog([
      { path: '/tmp/card.json', text: raw }, { path: 'data/cards/en/../zh/test.json', text: raw },
    ]);
    expect(catalog.records).toHaveLength(0);
    expect(errors.map(error => error.code)).toEqual(['invalid_source_path', 'invalid_source_path']);
  });

  it('源摘要依赖原始字节，目录顺序不影响登记结果', () => {
    const en = official('en');
    const zh = official('zh');
    const normal = buildCatalog([en, zh]).catalog;
    expect(buildCatalog([zh, en]).catalog.records).toEqual(normal.records);
    const changed = buildCatalog([{ ...en, text: `${en.text}\n` }]).catalog.get('official:en:000001');
    expect(changed?.raw).toEqual(normal.get('official:en:000001')?.raw);
    expect(changed?.sourceHash).not.toBe(normal.get('official:en:000001')?.sourceHash);
  });
});

describe('当前真实卡库', () => {
  let result: CatalogBuildResult;
  beforeAll(async () => { result = await loadCatalog(fileURLToPath(new URL('../../../', import.meta.url))); });

  it('完整读取 2927 个资料 JSON，按三树分别登记', () => {
    expect(result.errors).toEqual([]);
    expect(result.catalog.records).toHaveLength(2927);
    expect(result.catalog.counts).toEqual({ en: 1387, zh: 1387, 'zh-diy': 153 });
    expect(result.catalog.candidatePairs).toHaveLength(1387);
  });

  it('空时点和自然语言不妨碍资料导入，也不意味着效果已实现', () => {
    const card = result.catalog.get('official:en:040108');
    expect(card?.raw.stats).toEqual({ range: '+0', power: '+0', priority: '-1', guard: '+0' });
    expect(card?.raw.effects).toEqual([{
      timing: '', condition: '',
      effect: 'If the Opponent would Advance 2 or more spaces, instead they Advance 1. If the Opponent would Retreat 2 or more spaces, instead they Retreat 1',
      text: 'If the Opponent would Advance 2 or more spaces, instead they Advance 1. If the Opponent would Retreat 2 or more spaces, instead they Retreat 1.',
    }]);
    expect(card).not.toHaveProperty('effectIds');
  });
});
