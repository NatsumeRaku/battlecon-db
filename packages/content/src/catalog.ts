import { createHash } from 'node:crypto';

export type JsonValue = null | boolean | number | string | JsonValue[] | JsonObject;
export interface JsonObject { [key: string]: JsonValue }
export type ContentTree = 'en' | 'zh' | 'zh-diy';

/** Repository-relative path and unmodified UTF-8 source text. */
export interface SourceFile { path: string; text: string }
export interface ContentIssue {
  code: string;
  path: string;
  /** JSON Pointer; the empty string denotes the document root. */
  fieldPath: string;
  value: JsonValue;
  /** Distinguishes an absent field from a field explicitly containing null. */
  missing?: true;
  message: string;
}
export interface CatalogRecord {
  readonly recordRef: string;
  readonly originalId: string | null;
  readonly tree: ContentTree;
  readonly language: 'en' | 'zh';
  readonly path: string;
  readonly sourceHash: string;
  readonly originalText: string;
  readonly raw: Readonly<JsonObject>;
}
export interface CandidatePair {
  readonly originalId: string;
  readonly en: string;
  readonly zh: string;
  readonly status: 'same_id_candidate';
}

function compareText(a: string, b: string): number { return a < b ? -1 : a > b ? 1 : 0; }
function freezeJson<T extends JsonValue>(value: T): T {
  if (value !== null && typeof value === 'object') {
    for (const item of Object.values(value)) freezeJson(item);
    Object.freeze(value);
  }
  return value;
}
function isObject(value: JsonValue): value is JsonObject {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

export class Catalog {
  readonly records: readonly CatalogRecord[];
  readonly counts: Readonly<Record<ContentTree, number>>;
  /** Matching source IDs are discovery candidates, not merged entities. */
  readonly candidatePairs: readonly CandidatePair[];
  readonly #byRef: Map<string, CatalogRecord>;

  constructor(records: readonly CatalogRecord[]) {
    this.records = Object.freeze([...records].sort((a, b) => compareText(a.recordRef, b.recordRef)));
    this.#byRef = new Map(this.records.map(record => [record.recordRef, record]));
    const counts: Record<ContentTree, number> = { en: 0, zh: 0, 'zh-diy': 0 };
    const pairs = new Map<string, { en?: string; zh?: string }>();
    for (const record of this.records) {
      counts[record.tree]++;
      if (record.tree === 'zh-diy' || record.originalId === null) continue;
      const pair = pairs.get(record.originalId) ?? {};
      pair[record.tree] = record.recordRef;
      pairs.set(record.originalId, pair);
    }
    this.counts = Object.freeze(counts);
    this.candidatePairs = Object.freeze([...pairs.entries()]
      .sort(([a], [b]) => compareText(a, b))
      .flatMap(([originalId, pair]): CandidatePair[] => pair.en && pair.zh
        ? [Object.freeze({ originalId, en: pair.en, zh: pair.zh, status: 'same_id_candidate' })]
        : []));
  }

  get(recordRef: string): CatalogRecord | undefined { return this.#byRef.get(recordRef); }
}

export interface CatalogBuildResult { catalog: Catalog; errors: ContentIssue[] }

/** Imports source definitions only. Statistics and card prose keep their original types. */
export function buildCatalog(files: readonly SourceFile[]): CatalogBuildResult {
  const records: CatalogRecord[] = [];
  const errors: ContentIssue[] = [];
  const seenPaths = new Set<string>();
  const seenRefs = new Set<string>();
  const ambiguousRefs = new Set<string>();
  for (const source of [...files].sort((a, b) => compareText(a.path, b.path))) {
    const path = source.path.replaceAll('\\', '/').replace(/^\.\//, '');
    const match = /^data\/cards\/(en|zh|zh-diy)\/(.+\.json)$/.exec(path);
    if (!match || path.split('/').some(part => part === '..' || part === '.' || part === '')) {
      errors.push({ code: 'invalid_source_path', path, fieldPath: '', value: source.path,
        message: '资料路径须位于 data/cards/en、zh 或 zh-diy 内，并使用仓库相对路径。' });
      continue;
    }
    if (seenPaths.has(path)) {
      errors.push({ code: 'duplicate_source_path', path, fieldPath: '', value: source.path,
        message: '同一资料路径重复输入。' });
      continue;
    }
    seenPaths.add(path);
    const tree = match[1] as ContentTree;
    let raw: JsonValue;
    try { raw = JSON.parse(source.text) as JsonValue; }
    catch (error) {
      errors.push({ code: 'invalid_json', path, fieldPath: '', value: source.text,
        message: error instanceof Error ? error.message : 'JSON 无法解析。' });
      continue;
    }
    if (!isObject(raw)) {
      errors.push({ code: 'invalid_document', path, fieldPath: '', value: raw,
        message: '资料根节点须为对象。' });
      continue;
    }
    const originalId = raw.id;
    if ((tree !== 'zh-diy' && (typeof originalId !== 'string' || originalId.length === 0))
        || (tree === 'zh-diy' && originalId !== undefined && (typeof originalId !== 'string' || originalId.length === 0))) {
      errors.push({ code: 'invalid_original_id', path, fieldPath: '/id', value: originalId ?? null,
        ...(originalId === undefined ? { missing: true as const } : {}),
        message: '官方资料 ID 须为非空字符串；DIY 可缺省 ID。' });
      continue;
    }
    const recordRef = tree === 'zh-diy' ? `diy-path:${path}` : `official:${tree}:${originalId as string}`;
    if (seenRefs.has(recordRef)) {
      ambiguousRefs.add(recordRef);
      errors.push({ code: 'duplicate_record_ref', path, fieldPath: '/id', value: originalId ?? null,
        message: `资料引用重复：${recordRef}` });
      continue;
    }
    seenRefs.add(recordRef);
    records.push(Object.freeze({ recordRef, originalId: typeof originalId === 'string' ? originalId : null,
      tree, language: tree === 'en' ? 'en' : 'zh', path,
      sourceHash: createHash('sha256').update(source.text, 'utf8').digest('hex'),
      originalText: source.text, raw: freezeJson(raw) }));
  }
  return { catalog: new Catalog(records.filter(record => !ambiguousRefs.has(record.recordRef))), errors };
}
