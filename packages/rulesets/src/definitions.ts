import type { CardDefinition, EffectDefinition, FighterDefinition, Operation, Ruleset, Timing } from '@battlecon/engine';

export const WAR_IDS = {
  fighters: { cadenza: 'war.cadenza', hikaru: 'war.hikaru' },
  cards: {
    hydraulic: 'war.cadenza.hydraulic', mechanical: 'war.cadenza.mechanical', battery: 'war.cadenza.battery',
    clockwork: 'war.cadenza.clockwork', grapnel: 'war.cadenza.grapnel', press: 'war.cadenza.press',
    rocketPress: 'war.cadenza.rocketPress', feedbackField: 'war.cadenza.feedbackField',
    geomantic: 'war.hikaru.geomantic', sweeping: 'war.hikaru.sweeping', trance: 'war.hikaru.trance',
    focused: 'war.hikaru.focused', crossUp: 'war.hikaru.crossUp', palmstrike: 'war.hikaru.palmstrike',
    wrath: 'war.hikaru.wrath', fourWinds: 'war.hikaru.fourWinds',
    strike: 'war.common.strike', drive: 'war.common.drive', dodge: 'war.common.dodge', grasp: 'war.common.grasp',
    burst: 'war.common.burst', shot: 'war.common.shot', switch: 'war.common.switch',
  },
  components: {
    shield: 'war.cadenza.shield', wind: 'war.hikaru.wind', water: 'war.hikaru.water', earth: 'war.hikaru.earth', fire: 'war.hikaru.fire',
  },
} as const;

const C = WAR_IDS.cards;
const F = WAR_IDS.fighters;
const A = 'docs/rules/rulebook/rulebook-cn-a.md';
const B = 'docs/rules/rulebook/rulebook-cn-b.md';
const BASES = 'docs/rules/bases/通用招式库.md';
export const officialRef = (id: string): string => `official:en:${id}`;

export const WAR_SOURCE_ENTITIES: Readonly<Record<string, string>> = Object.freeze({
  '0101': F.cadenza, '010101b': 'war.cadenza.ironBody', '010104': C.rocketPress, '010104b': C.feedbackField,
  '010105': C.hydraulic, '010106': C.mechanical, '010107': C.battery, '010108': C.clockwork, '010109': C.grapnel,
  '010110': C.press, '010180': 'war.cadenza.batteryCharged', '010198': WAR_IDS.components.shield, '010199': 'war.cadenza.standup',
  '0105': F.hikaru, '010501b': 'war.hikaru.geomanticAssault', '010504': C.wrath, '010504b': C.fourWinds,
  '010505': C.geomantic, '010506': C.sweeping, '010507': C.trance, '010508': C.focused, '010509': C.crossUp,
  '010510': C.palmstrike, '010595': WAR_IDS.components.wind, '010596': WAR_IDS.components.water,
  '010597': WAR_IDS.components.earth, '010598': WAR_IDS.components.fire, '010599': 'war.hikaru.standup',
});

function card(
  defId: string, kind: CardDefinition['kind'], range: [number, number] | null,
  power: number | null, priority: number, guard: number, effectIds: string[], sources: string[],
  extras: { armor?: number; tieBreaker?: boolean; stunImmune?: boolean; isSwitch?: boolean } = {},
): CardDefinition {
  const { isSwitch, ...flags } = extras;
  return { defId, kind, ...(isSwitch ? { isSwitch } : {}), stats: {
    range: range ? { kind: 'add', min: range[0], max: range[1] } : { kind: 'na' },
    power: power === null ? { kind: 'na' } : { kind: 'add', value: power },
    priority: { kind: 'add', value: priority }, guard: { kind: 'add', value: guard }, ...flags,
  }, effectIds, sources };
}
const move = (target: 'self' | 'opponent', direction: 'advance' | 'retreat' | 'either', min: number, max = min): Operation =>
  ({ type: 'move', target, direction, min, max });

/** Card effects are explicitly implemented; source prose is never evaluated as instructions. */
export function warDefinitions(): Pick<Ruleset, 'cards' | 'effects' | 'fighters'> {
  const effects: Record<string, EffectDefinition> = {};
  const cards: Record<string, CardDefinition> = {};
  function effect(effectId: string, timing: Timing, operations: Operation[], sources: string[],
    options: Pick<EffectDefinition, 'optional' | 'condition'> = {}): string {
    effects[effectId] = { effectId, timing, operations, sources, ...options };
    return effectId;
  }
  function add(definition: CardDefinition): void { cards[definition.defId] = definition; }
  const commonSources = [BASES, A];

  add(card(C.strike, 'base', [1, 1], 4, 3, 5, [], commonSources));
  add(card(C.shot, 'base', [1, 4], 3, 2, 2, [], commonSources));
  add(card(C.drive, 'base', [1, 1], 3, 4, 0,
    [effect('war.common.drive.before', 'before', [move('self', 'advance', 1, 2)], commonSources)], commonSources));
  add(card(C.burst, 'base', [2, 3], 3, 1, 0,
    [effect('war.common.burst.start', 'start', [move('self', 'retreat', 1, 2)], commonSources)], commonSources));
  add(card(C.grasp, 'base', [1, 1], 2, 5, 0,
    [effect('war.common.grasp.hit', 'hit', [move('opponent', 'either', 1)], commonSources)], commonSources));
  add(card(C.dodge, 'base', null, null, 3, 0, [effect('war.common.dodge.start', 'start', [
    move('self', 'either', 1, 3),
    { type: 'if', condition: { type: 'movedPast' }, operations: [{ type: 'keyword', keyword: 'avoid' }] },
  ], commonSources)], commonSources));
  add(card(C.switch, 'style', [0, 0], 0, 0, 0, [
    effect('war.common.switch.reveal', 'reveal', [{ type: 'finishAttack' }], [B],
      { optional: true, condition: { type: 'canFinish' } }),
    effect('war.common.switch.end', 'end', [
      { type: 'gainResource', amount: 1 },
      { type: 'choose', options: [
        { id: 'keep-finisher', label: 'Keep the current finisher face', operations: [] },
        { id: 'flip-finisher', label: 'Flip the finisher', operations: [{ type: 'flipFinisher' }] },
      ] },
    ], [B]),
  ], [A, B], { isSwitch: true }));

  add(card(C.hydraulic, 'style', [0, 0], 2, -1, 0,
    [effect('war.cadenza.hydraulic.before', 'before', [move('self', 'advance', 1)], [officialRef('010105')])],
    [officialRef('010105')], { armor: 1 }));
  add(card(C.mechanical, 'style', [0, 0], 2, -2, 0,
    [effect('war.cadenza.mechanical.end', 'end', [move('self', 'advance', 1, 3)], [officialRef('010106')], { optional: true })],
    [officialRef('010106')]));
  add(card(C.battery, 'style', [0, 0], 1, -1, 0, [effect('war.cadenza.battery.end', 'end',
    [{ type: 'modify', stat: 'priority', amount: 4, duration: 'nextBeat', group: 'battery' }], [officialRef('010107'), officialRef('010180')])],
    [officialRef('010107')]));
  add(card(C.clockwork, 'style', [0, 0], 3, -3, 0, [], [officialRef('010108')], { armor: 3 }));
  add(card(C.grapnel, 'style', [2, 4], 0, 0, 0, [effect('war.cadenza.grapnel.hit', 'hit',
    [move('opponent', 'advance', 1, 3)], [officialRef('010109')], { optional: true })], [officialRef('010109')]));
  add(card(C.press, 'base', [1, 2], 1, 0, 6, [effect('war.cadenza.press.receivedDamage', 'receivedDamage',
    [{ type: 'modify', stat: 'power', amount: { type: 'context', field: 'damage' } }], [officialRef('010110')])], [officialRef('010110')]));
  add(card(C.rocketPress, 'finisher', [1, 1], 8, 0, 0, [effect('war.cadenza.rocketPress.before', 'before',
    [move('self', 'advance', 2, 6)], [officialRef('010104')])], [officialRef('010104')], { armor: 3, stunImmune: true, tieBreaker: true }));
  add(card(C.feedbackField, 'finisher', [1, 2], 1, 0, 0, [effect('war.cadenza.feedbackField.hit', 'hit',
    [{ type: 'modify', stat: 'power', amount: { type: 'context', field: 'armorPrevented', multiplier: 2 } }], [officialRef('010104b')])],
    [officialRef('010104b')], { armor: 5, tieBreaker: true }));
  const ironBody = effect('war.cadenza.ironBody.receivedHit', 'receivedHit', [
    { type: 'components', action: 'spend', group: 'shields' }, { type: 'modify', stat: 'guard', amount: 99 },
  ], [officialRef('010101b'), officialRef('010198')], { optional: true, condition: { type: 'componentAvailable', group: 'shields' } });

  add(card(C.geomantic, 'style', [0, 0], 1, 0, 0, [effect('war.hikaru.geomantic.start', 'start',
    [{ type: 'components', action: 'use', group: 'elements' }], [officialRef('010505')],
    { optional: true, condition: { type: 'componentAvailable', group: 'elements' } })], [officialRef('010505')]));
  add(card(C.sweeping, 'style', [0, 0], -1, 3, 0, [
    effect('war.hikaru.sweeping.start', 'start', [{ type: 'modify', target: 'opponent', stat: 'power', amount: 2 }], [officialRef('010506')]),
    effect('war.hikaru.sweeping.damage', 'damage', [move('self', 'advance', 1, 2)], [officialRef('010506')], { optional: true }),
  ], [officialRef('010506')]));
  add(card(C.trance, 'style', [0, 1], 0, 0, 0, [
    effect('war.hikaru.trance.reveal', 'reveal', [
      { type: 'removeBonuses', group: 'elements' }, { type: 'components', action: 'returnAnted', group: 'elements' },
    ], [officialRef('010507')]),
    effect('war.hikaru.trance.end', 'end', [{ type: 'components', action: 'regain', group: 'elements' }], [officialRef('010507')],
      { condition: { type: 'canRegain', group: 'elements' } }),
  ], [officialRef('010507')]));
  add(card(C.focused, 'style', [0, 0], 0, 1, 2, [effect('war.hikaru.focused.hit', 'hit',
    [{ type: 'components', action: 'regain', group: 'elements' }], [officialRef('010508')],
    { condition: { type: 'canRegain', group: 'elements' } })], [officialRef('010508')]));
  add(card(C.crossUp, 'style', [0, 0], 1, 1, 0, [effect('war.hikaru.crossUp.start', 'start', [
    move('self', 'advance', 1), { type: 'if', condition: { type: 'movedPast' }, operations: [{ type: 'modify', stat: 'power', amount: 1 }] },
  ], [officialRef('010509')])], [officialRef('010509')]));
  add(card(C.palmstrike, 'base', [1, 1], 2, 5, 0, [
    effect('war.hikaru.palmstrike.start', 'start', [move('self', 'advance', 1)], [officialRef('010510')]),
    effect('war.hikaru.palmstrike.damage', 'damage', [{ type: 'components', action: 'regain', group: 'elements' }], [officialRef('010510')],
      { condition: { type: 'canRegain', group: 'elements' } }),
  ], [officialRef('010510')]));
  add(card(C.wrath, 'finisher', [1, 1], 7, 8, 0, [effect('war.hikaru.wrath.reveal', 'reveal',
    [{ type: 'components', action: 'useAll', group: 'elements' }], [officialRef('010504')])], [officialRef('010504')], { tieBreaker: true }));
  add(card(C.fourWinds, 'finisher', [1, 1], 2, 5, 0, [
    effect('war.hikaru.fourWinds.reveal', 'reveal', [{ type: 'removeBonuses', group: 'elements' }], [officialRef('010504b')]),
    effect('war.hikaru.fourWinds.before', 'before', [move('self', 'advance', 1)], [officialRef('010504b')], { optional: true }),
    effect('war.hikaru.fourWinds.hit', 'hit', [
      { type: 'components', action: 'regainAll', group: 'elements' },
      { type: 'modify', stat: 'power', amount: { type: 'context', field: 'regained', multiplier: 2 } },
    ], [officialRef('010504b')]),
  ], [officialRef('010504b')], { tieBreaker: true }));

  const commonDeck = [C.switch, C.strike, C.drive, C.dodge, C.grasp, C.burst, C.shot];
  const fighters: Record<string, FighterDefinition> = {
    [F.cadenza]: {
      fighterId: F.cadenza, name: 'Cadenza',
      cardIds: [C.hydraulic, C.mechanical, C.battery, C.clockwork, C.grapnel, C.press, ...commonDeck],
      finisherIds: [C.rocketPress, C.feedbackField], effectIds: [ironBody],
      components: [{ componentId: WAR_IDS.components.shield, group: 'shields', count: 3,
        onUse: [{ type: 'keyword', keyword: 'stunImmune', group: 'shields' }], sources: [officialRef('010198'), officialRef('010101b')] }],
      antes: [{ anteId: 'war.cadenza.shield', label: 'Use a Shield', limited: true,
        condition: { type: 'componentAvailable', group: 'shields' }, operations: [{ type: 'components', action: 'use', group: 'shields' }],
        sources: [officialRef('010101b')] }], sources: [officialRef('0101'), officialRef('010101b')],
    },
    [F.hikaru]: {
      fighterId: F.hikaru, name: 'Hikaru',
      cardIds: [C.geomantic, C.sweeping, C.trance, C.focused, C.crossUp, C.palmstrike, ...commonDeck],
      finisherIds: [C.wrath, C.fourWinds], effectIds: [],
      components: [
        { componentId: WAR_IDS.components.wind, group: 'elements', count: 1,
          onUse: [{ type: 'modify', stat: 'priority', amount: 2, group: 'elements' }], sources: [officialRef('010595')] },
        { componentId: WAR_IDS.components.water, group: 'elements', count: 1,
          onUse: [{ type: 'modify', stat: 'rangeMin', amount: -1, group: 'elements' },
            { type: 'modify', stat: 'rangeMax', amount: 1, group: 'elements' }], sources: [officialRef('010596')] },
        { componentId: WAR_IDS.components.earth, group: 'elements', count: 1,
          onUse: [{ type: 'modify', stat: 'armor', amount: 3, group: 'elements' }], sources: [officialRef('010597')] },
        { componentId: WAR_IDS.components.fire, group: 'elements', count: 1,
          onUse: [{ type: 'modify', stat: 'power', amount: 3, group: 'elements' }], sources: [officialRef('010598')] },
      ],
      antes: [{ anteId: 'war.hikaru.element', label: 'Use an Element', limited: true,
        condition: { type: 'componentAvailable', group: 'elements' }, operations: [{ type: 'components', action: 'use', group: 'elements', lockRegainThisBeat: true }],
        sources: [officialRef('010501b')] }], sources: [officialRef('0105'), officialRef('010501b')],
    },
  };
  return { cards, effects, fighters };
}
