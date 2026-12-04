import type { Catalog, ContentIssue, JsonValue } from './catalog.js';

/** Executable identity is registered explicitly and pins the exact source bytes. */
export interface RuleBinding {
  readonly defId: string;
  readonly recordRef: string;
  readonly sourceHash: string;
  readonly implementationVersion: string;
  readonly effectIds: readonly string[];
}
export interface BindingRegistry {
  readonly bindings: readonly RuleBinding[];
  get(defId: string): RuleBinding | undefined;
}
export interface BindingBuildResult { registry: BindingRegistry; errors: ContentIssue[] }

export function validateBindings(
  catalog: Catalog,
  bindings: readonly RuleBinding[],
  supportedEffectIds: ReadonlySet<string>,
): BindingBuildResult {
  const accepted: RuleBinding[] = [];
  const errors: ContentIssue[] = [];
  const seenIds = new Set<string>();
  bindings.forEach((binding, index) => {
    const before = errors.length;
    const record = catalog.get(binding.recordRef);
    const path = record?.path ?? binding.recordRef;
    const issue = (code: string, field: string, value: JsonValue, message: string): void => {
      errors.push({ code, path, fieldPath: `/bindings/${index}/${field}`, value, message });
    };
    if (!binding.defId) issue('invalid_def_id', 'defId', binding.defId, '执行定义 ID 须非空。');
    else if (seenIds.has(binding.defId)) issue('duplicate_def_id', 'defId', binding.defId, '执行定义 ID 重复。');
    seenIds.add(binding.defId);
    if (!record) issue('missing_record_ref', 'recordRef', binding.recordRef, '绑定引用的资料不存在。');
    else if (binding.sourceHash !== record.sourceHash) {
      issue('source_hash_mismatch', 'sourceHash', binding.sourceHash, '资料字节已变化，需复核绑定。');
    }
    if (!binding.implementationVersion) {
      issue('missing_implementation_version', 'implementationVersion', binding.implementationVersion, '规则实现版本须非空。');
    }
    const seenEffects = new Set<string>();
    binding.effectIds.forEach((effectId, effectIndex) => {
      if (seenEffects.has(effectId)) issue('duplicate_effect_id', `effectIds/${effectIndex}`, effectId, '同一绑定重复登记效果。');
      seenEffects.add(effectId);
      if (!supportedEffectIds.has(effectId)) {
        issue('unsupported_effect', `effectIds/${effectIndex}`, effectId, '效果尚未提供执行实现。');
      }
    });
    if (errors.length === before) accepted.push(Object.freeze({ ...binding, effectIds: Object.freeze([...binding.effectIds]) }));
  });
  // An ambiguous defId cannot resolve to the first occurrence silently.
  const duplicates = new Set(errors.filter(error => error.code === 'duplicate_def_id').map(error => error.value));
  const valid = Object.freeze(accepted.filter(binding => !duplicates.has(binding.defId)));
  const byId = new Map(valid.map(binding => [binding.defId, binding]));
  return { registry: Object.freeze({ bindings: valid, get: (defId: string) => byId.get(defId) }), errors };
}

/** Used before constructing a match; failed resolution supplies no partial ruleset. */
export function resolveBindings(
  registry: BindingRegistry,
  defIds: readonly string[],
): { bindings: readonly RuleBinding[]; errors: ContentIssue[] } {
  const bindings: RuleBinding[] = [];
  const errors: ContentIssue[] = [];
  defIds.forEach((defId, index) => {
    const binding = registry.get(defId);
    if (binding) bindings.push(binding);
    else errors.push({ code: 'unsupported_definition', path: 'match.config', fieldPath: `/defIds/${index}`,
      value: defId, message: '所选定义尚未通过规则绑定验证。' });
  });
  return { bindings: errors.length === 0 ? Object.freeze(bindings) : [], errors };
}
