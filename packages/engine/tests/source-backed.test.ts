import { readFile } from 'node:fs/promises';
import { describe, expect, it } from 'vitest';
import { buildCatalog, resolveBindings, validateBindings } from '../../content/src/index.js';
import type { EffectDefinition } from '../src/index.js';
import { addEffect, fixture, reveal } from './fixtures.js';

const root = new URL('../../../', import.meta.url);
const sources = {
  mimic: "data/cards/en/01WAR/0115 Seth Cremmul/011508_seth_cremmul_style4_mimic's.json",
  containment: 'data/cards/en/04TRI/0401 Amon Elcela/040108_amon_elcela_style4_containment.json',
};
// A changed source requires review of its explicit implementation, even if prose still parses.
const sourceHashes = {
  mimic: 'f4aad6a5dd7395c8019641022d10bd894e9c5b409d2d85f281f2a6b4d960e318',
  containment: '9f5c4461ce1a9414a90003485aaa6f14bf57eddee68728aeccde21eefd1f3a4d',
};

describe('explicit source bindings reach the independent referee', () => {
  it.each(['mimic', 'containment'] as const)('runs %s in its own source-linked movement scenario', async name => {
    const path = sources[name];
    const text = await readFile(new URL(path, root), 'utf8');
    const imported = buildCatalog([{ path, text }]);
    expect(imported.errors).toEqual([]);
    const record = imported.catalog.records[0]!;
    const f = fixture();
    const effects: EffectDefinition[] = name === 'mimic' ? [
      { effectId: 'source:mimic-before', timing: 'beforeMove', condition: { type: 'opponentMove', direction: 'advance' },
        operations: [{ type: 'move', target: 'self', direction: 'retreat', min: 'moveDistance', max: 'moveDistance', asFarAsPossible: true }], sources: [`${record.recordRef}#/effects/0`] },
      { effectId: 'source:mimic-after', timing: 'afterMove', condition: { type: 'opponentMove', direction: 'retreat' },
        operations: [{ type: 'move', target: 'self', direction: 'advance', min: 'moveDistance', max: 'moveDistance' }], sources: [`${record.recordRef}#/effects/1`] },
    ] : [
      { effectId: 'source:containment', timing: 'beforeMove', condition: { type: 'opponentMove', min: 2 },
        operations: [{ type: 'replaceMove', distance: 1 }], sources: [`${record.recordRef}#/effects/0`] },
    ];
    const binding = { defId: 'style:a', recordRef: record.recordRef, sourceHash: sourceHashes[name],
      implementationVersion: '0.1.0-scenario', effectIds: effects.map(effect => effect.effectId) };
    const registered = validateBindings(imported.catalog, [binding], new Set(effects.map(effect => effect.effectId)));
    expect(registered.errors).toEqual([]);
    expect(resolveBindings(registered.registry, ['style:a']).bindings).toEqual([binding]);
    // Explicit implementation of these two faces; no prose or numeric-string compiler.
    const style = f.ruleset.cards['style:a']!;
    style.sources = [record.recordRef, `sha256:${record.sourceHash}`];
    style.stats.power = { kind: 'add', value: name === 'mimic' ? 1 : 0 };
    style.stats.priority = { kind: 'add', value: name === 'mimic' ? 0 : -1 };
    style.effectIds = [...binding.effectIds];
    for (const effect of effects) f.ruleset.effects[effect.effectId] = effect;
    addEffect(f.ruleset, 'style:b', { effectId: 'scenario:advance', timing: 'before',
      operations: [{ type: 'move', target: 'self', direction: 'advance', min: 2, max: 2 }] });
    f.ruleset.cards['base:slow']!.stats.guard = { kind: 'add', value: 10 };
    const state = reveal(f.start(), f.ruleset);
    const movements = state.events.filter(event => event.type === 'fighter.moved');
    if (name === 'mimic') expect(movements.map(event => [event.data.player, event.data.to])).toEqual([['p1', 1], ['p2', 3]]);
    else {
      expect(movements.map(event => [event.data.player, event.data.distance])).toEqual([['p2', 1]]);
      expect(state.players.p2.position).toBe(4);
    }
  });
});
