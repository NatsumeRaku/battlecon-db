/** All persisted values are JSON data. Ruleset code and presentation stay outside MatchState. */
export type PlayerId = 'p1' | 'p2';
export type Json = null | boolean | number | string | Json[] | { [key: string]: Json };
export type Timing = 'reveal' | 'start' | 'before' | 'hit' | 'receivedHit' | 'damage' | 'receivedDamage' | 'after' | 'end' | 'recycle' | 'beforeMove' | 'afterMove';
export type Stat = 'power' | 'priority' | 'guard' | 'armor';
export type BonusStat = Stat | 'rangeMin' | 'rangeMax';
export type Duration = 'beat' | 'nextBeat' | 'duel';
export type MovementKind = 'advance' | 'retreat' | 'push' | 'pull';
export interface EffectValues { damage?: number; armorPrevented?: number; regained?: number; movedPast?: boolean; movedDistance?: number }
export type Amount = number | { type: 'context'; field: 'damage' | 'armorPrevented' | 'regained'; multiplier?: number };
export type Scalar = { kind: 'add' | 'set'; value: number } | { kind: 'na' };
export type RangeValue = { kind: 'add' | 'set'; min: number; max: number } | { kind: 'na' };
export interface CardDefinition {
  defId: string;
  kind: 'style' | 'base' | 'finisher';
  isSwitch?: boolean;
  stats: { range: RangeValue; power: Scalar; priority: Scalar; guard: Scalar; armor?: number; tieBreaker?: boolean; stunImmune?: boolean };
  effectIds: string[];
  sources: string[];
}
export type Condition =
  | { type: 'resourceAtLeast'; amount: number }
  | { type: 'lifeAtMost'; amount: number }
  | { type: 'distance'; min: number; max: number }
  | { type: 'opponentMove'; direction?: 'advance' | 'retreat'; min?: number }
  | { type: 'componentAvailable'; group: string }
  | { type: 'canRegain'; group: string }
  | { type: 'movedPast' }
  | { type: 'canFinish' }
  | { type: 'all'; conditions: Condition[] };
export type Operation =
  | { type: 'move'; target: 'self' | 'opponent'; direction: 'advance' | 'retreat' | 'either'; min: number | 'moveDistance'; max: number | 'moveDistance'; asFarAsPossible?: boolean; movementKind?: MovementKind }
  | { type: 'modify'; stat: BonusStat; amount: Amount; target?: 'self' | 'opponent'; duration?: Duration; group?: string }
  | { type: 'keyword'; keyword: 'stunImmune' | 'avoid'; target?: 'self' | 'opponent'; duration?: Duration; group?: string }
  | { type: 'removeBonuses'; group: string }
  | { type: 'if'; condition: Condition; operations: Operation[] }
  | { type: 'components'; action: 'use' | 'spend' | 'regain' | 'returnAnted' | 'useAll' | 'regainAll'; group: string; componentIds?: string[]; lockRegainThisBeat?: boolean }
  | { type: 'finishAttack' }
  | { type: 'flipFinisher' }
  | { type: 'gainResource'; amount: number }
  | { type: 'loseLife'; target: 'self' | 'opponent'; amount: number }
  | { type: 'damage'; target: 'self' | 'opponent'; amount: number }
  | { type: 'replaceMove'; distance: number }
  | { type: 'choose'; options: { id: string; label: string; operations: Operation[] }[] };
export interface EffectDefinition {
  effectId: string;
  timing: Timing;
  optional?: boolean;
  condition?: Condition;
  operations: Operation[];
  sources: string[];
}
export interface Ruleset {
  id: string;
  version: string;
  contentHash: string;
  cards: Record<string, CardDefinition>;
  effects: Record<string, EffectDefinition>;
  fighters?: Record<string, FighterDefinition>;
}
export interface ComponentDefinition { componentId: string; group: string; count: number; onUse: Operation[]; sources: string[] }
export interface AnteDefinition { anteId: string; label: string; limited: boolean; condition?: Condition; operations: Operation[]; sources: string[] }
export interface FighterDefinition { fighterId: string; name: string; cardIds: string[]; finisherIds: string[]; effectIds: string[]; components: ComponentDefinition[]; antes: AnteDefinition[]; sources: string[] }
export interface ComponentState { instanceId: string; componentId: string; group: string; zone: 'supply' | 'depleted' | 'removed'; antedBeat: number | null; regainLockedBeat?: number }
export interface Bonus { bonusId: string; stat: BonusStat | 'stunImmune' | 'avoid'; amount: number; group: string | null; starts: number; ends: number | null }
export interface CardInstance { instanceId: string; defId: string; owner: PlayerId; faceIds?: string[] }
export interface Attack { style: string; base: string; finisher?: string; clashPool: string[]; hit: boolean; damage: number; started: boolean }
export interface PlayerState {
  life: number;
  position: number;
  resource: number;
  hand: string[];
  discard1: string[];
  discard2: string[];
  removed: string[];
  attack: Attack | null;
  locked: boolean;
  stunned: boolean;
  damageTaken: number;
  modifiers: Record<Stat, number>;
  armorSpent: number;
  anteUsed: Stat[];
  roleAntesUsed: string[];
  fighterId?: string;
  components: ComponentState[];
  bonuses: Bonus[];
  finisher: string | null;
  finisherUsed: boolean;
}
export interface MoveContext { actionId: string; player: PlayerId; direction: 'advance' | 'retreat'; distance: number; movementKind?: MovementKind }
export type FlowStep = 'setup' | 'ante' | 'reveal' | 'priority' | 'start' | 'attack' | 'checkHit' | 'attackDamage' | 'after' | 'secondAttack' | 'end' | 'recycle' | 'cleanup';
export type Frame =
  | { type: 'flow'; step: FlowStep; player?: PlayerId }
  | { type: 'timing'; player: PlayerId; timing: Timing; resolved: string[]; context?: MoveContext; values?: EffectValues }
  | { type: 'operations'; player: PlayerId; operations: Operation[]; index: number; context?: MoveContext; values?: EffectValues; frameId?: string; ante?: boolean; group?: string }
  | { type: 'move'; actionId: string; player: PlayerId; direction: 'advance' | 'retreat'; distance: number; stage: 'before' | 'execute' | 'after'; asFarAsPossible: boolean; resultFrameId?: string; crossed?: boolean; movementKind?: MovementKind }
  | { type: 'damage'; source: PlayerId; target: PlayerId; amount: number; attack: boolean };
export interface PromptOption { id: string; label: string; data: Json }
export interface Prompt { promptId: string; player: PlayerId; kind: 'attack' | 'clash' | 'ante' | 'effect' | 'move' | 'option'; options: PromptOption[]; canSkip: boolean }
export type Answer =
  | { type: 'attack'; style: string; base: string }
  | { type: 'clash'; base: string }
  | { type: 'ante'; stat: Stat | null }
  | { type: 'roleAnte'; anteId: string }
  | { type: 'effect'; effectKey: string; skip?: boolean }
  | { type: 'frames'; frames: Frame[] };
export interface Decision { prompt: Prompt; answers: Record<string, Answer> }
export interface Command { matchId: string; commandId: string; promptId: string; player: PlayerId; answer: string }
export interface GameEvent { seq: number; beat: number; type: string; visibility: 'public' | PlayerId; data: { [key: string]: Json } }
export interface MatchConfig {
  matchId: string;
  initiative: PlayerId;
  players: Record<PlayerId, { cards: string[]; discard1: string[]; discard2: string[]; position?: number; life?: number; resource?: number; fighterId?: string; finisher?: string }>;
  energyPool?: number;
}
export interface MatchState {
  schemaVersion: 1;
  matchId: string;
  ruleset: { id: string; version: string; contentHash: string };
  engineVersion: string;
  definitionSignature: string;
  beat: number;
  phase: 'setup' | 'ante' | 'reveal' | 'clash' | 'resolution' | 'finished';
  initiative: PlayerId;
  boardSize: number;
  energyPool: number;
  finalBeat: boolean;
  winner: PlayerId | null;
  players: Record<PlayerId, PlayerState>;
  instances: Record<string, CardInstance>;
  statuses: { instanceId: string; owner: PlayerId; effectId: string; expires: 'beat' | 'duel' }[];
  decisions: Partial<Record<PlayerId, Decision>>;
  stack: Frame[];
  events: GameEvent[];
  commands: Command[];
  nextId: number;
  antePasses: number;
  clashChoices: Partial<Record<PlayerId, string>>;
  clashExhausted: boolean;
  revealResolved: Record<PlayerId, string[]>;
}
export interface AdvanceResult { accepted: boolean; state: MatchState; events: GameEvent[]; error?: string }
export interface CombatStats { range: { min: number; max: number } | null; power: number | null; priority: number; guard: number; armor: number; tieBreaker: boolean; stunImmune: boolean; avoid: boolean }
