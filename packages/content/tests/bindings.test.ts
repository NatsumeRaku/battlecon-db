import { describe, expect, it } from 'vitest';
import { buildCatalog, resolveBindings, validateBindings } from '../src/index.js';
import type { RuleBinding } from '../src/index.js';

const file = { path: 'data/cards/en/test/card.json', text: '{"id":"000001","name":"Example","category":"Style"}' };
const catalog = buildCatalog([file]).catalog;
const record = catalog.get('official:en:000001')!;
const binding: RuleBinding = { defId: 'test.example.v1', recordRef: record.recordRef,
  sourceHash: record.sourceHash, implementationVersion: 'test-1', effectIds: ['test.move'] };
const supported = new Set(['test.move']);

describe('显式规则绑定', () => {
  it('通过引用、源码摘要和效果实现检查后才能解析执行定义', () => {
    const { registry, errors } = validateBindings(catalog, [binding], supported);
    expect(errors).toEqual([]);
    expect(registry.get(binding.defId)).toEqual(binding);
    expect(resolveBindings(registry, [binding.defId])).toEqual({ bindings: [binding], errors: [] });
    expect(catalog.get(record.recordRef)?.raw).not.toHaveProperty('defId');
  });

  it('资料已导入但尚未绑定时显式报告不支持，且不返回部分规则集', () => {
    const { registry } = validateBindings(catalog, [binding], supported);
    const result = resolveBindings(registry, [binding.defId, 'official:en:000001']);
    expect(result.bindings).toEqual([]);
    expect(result.errors).toEqual([expect.objectContaining({ code: 'unsupported_definition',
      path: 'match.config', fieldPath: '/defIds/1', value: 'official:en:000001' })]);
  });

  it('源码摘要变化后拒绝旧绑定，即使仅增加换行', () => {
    const changed = buildCatalog([{ ...file, text: `${file.text}\n` }]).catalog;
    const { registry, errors } = validateBindings(changed, [binding], supported);
    expect(registry.get(binding.defId)).toBeUndefined();
    expect(errors).toEqual([expect.objectContaining({ code: 'source_hash_mismatch', path: file.path,
      fieldPath: '/bindings/0/sourceHash', value: binding.sourceHash })]);
  });

  it('同名执行定义拒绝歧义，不保留首次绑定', () => {
    const { registry, errors } = validateBindings(catalog, [binding, binding], supported);
    expect(registry.bindings).toHaveLength(0);
    expect(errors.map(error => error.code)).toEqual(['duplicate_def_id']);
  });

  it('不存在的资料引用与未实现效果分别报告', () => {
    const { registry, errors } = validateBindings(catalog,
      [{ ...binding, recordRef: 'official:en:999999', effectIds: ['not-implemented'] }], supported);
    expect(registry.bindings).toHaveLength(0);
    expect(errors).toEqual([
      expect.objectContaining({ code: 'missing_record_ref', fieldPath: '/bindings/0/recordRef', value: 'official:en:999999' }),
      expect.objectContaining({ code: 'unsupported_effect', fieldPath: '/bindings/0/effectIds/0', value: 'not-implemented' }),
    ]);
  });

  it('实现版本为空及重复效果引用均阻断绑定', () => {
    const { registry, errors } = validateBindings(catalog,
      [{ ...binding, implementationVersion: '', effectIds: ['test.move', 'test.move'] }], supported);
    expect(registry.bindings).toHaveLength(0);
    expect(errors.map(error => error.code)).toEqual(['missing_implementation_version', 'duplicate_effect_id']);
  });
});
