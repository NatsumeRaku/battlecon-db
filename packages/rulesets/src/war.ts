import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { loadCatalog, validateBindings } from '@battlecon/content';
import type { Catalog, ContentIssue, RuleBinding, SourceFile } from '@battlecon/content';
import type { MatchConfig, PlayerId, Ruleset } from '@battlecon/engine';
import { officialRef, WAR_IDS, WAR_SOURCE_ENTITIES, warDefinitions } from './definitions.js';
import { WAR_DOCUMENT_HASHES, WAR_RECORD_HASHES, WAR_SOURCE_MANIFEST } from './sources.js';

export interface WarRulesetBuild {
  ruleset: Ruleset | null;
  errors: ContentIssue[];
  manifest: typeof WAR_SOURCE_MANIFEST;
  bindings: readonly RuleBinding[];
}
const hash = (text: string): string => createHash('sha256').update(text, 'utf8').digest('hex');

/** Markdown sources are supplied separately; they are not JSON catalog records. */
export function createWarRuleset(catalog: Catalog, documents: readonly SourceFile[]): WarRulesetBuild {
  const definitions = warDefinitions();
  const effects = Object.values(definitions.effects);
  const bindings: RuleBinding[] = Object.entries(WAR_RECORD_HASHES).map(([id, sourceHash]) => ({
    defId: WAR_SOURCE_ENTITIES[id]!, recordRef: officialRef(id), sourceHash,
    implementationVersion: WAR_SOURCE_MANIFEST.implementationVersion,
    effectIds: effects.filter(effect => effect.sources.includes(officialRef(id))).map(effect => effect.effectId),
  }));
  const checked = validateBindings(catalog, bindings, new Set(effects.map(effect => effect.effectId)));
  const errors = [...checked.errors];
  for (const [path, expected] of Object.entries(WAR_DOCUMENT_HASHES)) {
    const matches = documents.filter(document => document.path === path);
    if (matches.length !== 1) {
      errors.push({ code: matches.length ? 'duplicate_document_source' : 'missing_document_source', path,
        fieldPath: '', value: matches.length, message: '规则 Markdown 来源须恰好提供一次。' });
      continue;
    }
    const actual = hash(matches[0]!.text);
    if (actual !== expected) errors.push({ code: 'document_hash_mismatch', path, fieldPath: '', value: actual,
      message: '规则资料已变化，需复核对应实现；未自动更新源摘要。' });
  }
  if (errors.length) return { ruleset: null, errors, bindings, manifest: WAR_SOURCE_MANIFEST };
  const contentHash = hash(JSON.stringify({ definitions, manifest: WAR_SOURCE_MANIFEST }));
  return { ruleset: { id: 'battlecon-v4.2-war-pair', version: '0.1.0', contentHash, ...definitions },
    errors, bindings, manifest: WAR_SOURCE_MANIFEST };
}

/** Read-only Node assembly adapter, used by the future match host and current tests. */
export async function loadWarRuleset(repositoryRoot: string): Promise<WarRulesetBuild> {
  const { catalog, errors } = await loadCatalog(repositoryRoot);
  const documents: SourceFile[] = [];
  const readErrors: ContentIssue[] = [];
  for (const path of Object.keys(WAR_DOCUMENT_HASHES)) {
    try {
      const bytes = await readFile(join(repositoryRoot, path));
      documents.push({ path, text: new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes) });
    } catch (error) {
      readErrors.push({ code: 'document_read_error', path, fieldPath: '', value: null,
        message: error instanceof Error ? error.message : '规则资料无法读取。' });
    }
  }
  if (errors.length || readErrors.length) return { ruleset: null, errors: [...errors, ...readErrors], bindings: [], manifest: WAR_SOURCE_MANIFEST };
  return createWarRuleset(catalog, documents);
}

export interface WarSeatSelection {
  fighterId: string;
  finisher: string;
  discard1: readonly [string, string];
  discard2: readonly [string, string];
}
export interface WarMatchSelection {
  initiative: PlayerId;
  p1: WarSeatSelection;
  p2: WarSeatSelection;
}

/** The host supplies players' setup choices and random initiative; no strategy is chosen here. */
export function warMatchConfig(matchId: string, selection: WarMatchSelection): MatchConfig {
  const { cards, fighters } = warDefinitions();
  if (!matchId || !['p1', 'p2'].includes(selection.initiative)) throw new Error('Invalid match ID or initiative');
  function seat(selected: WarSeatSelection, position: number): MatchConfig['players']['p1'] {
    const fighter = fighters?.[selected.fighterId];
    if (!fighter) throw new Error(`Unsupported fighter: ${selected.fighterId}`);
    if (!fighter.finisherIds.includes(selected.finisher)) throw new Error(`Unavailable finisher: ${selected.finisher}`);
    const discards = [...selected.discard1, ...selected.discard2];
    if (new Set(discards).size !== 4 || discards.some(id => !fighter.cardIds.includes(id))) {
      throw new Error('Initial discards must be four distinct cards owned by the selected fighter');
    }
    for (const pair of [selected.discard1, selected.discard2]) {
      const kinds = pair.map(id => cards[id]?.kind);
      if (kinds.length !== 2 || !kinds.includes('style') || !kinds.includes('base')) {
        throw new Error('Each initial discard must contain one style and one base');
      }
    }
    return { fighterId: fighter.fighterId, finisher: selected.finisher, cards: [...fighter.cardIds],
      discard1: [...selected.discard1], discard2: [...selected.discard2], position, life: 20, resource: 2 };
  }
  return { matchId, initiative: selection.initiative, players: { p1: seat(selection.p1, 3), p2: seat(selection.p2, 5) }, energyPool: 41 };
}

export { WAR_IDS };
