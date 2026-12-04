import type { GameEvent, MatchState, PlayerId } from './types.js';
import { players } from './state.js';

export function projectEvents(events: readonly GameEvent[], viewer: PlayerId | 'spectator'): GameEvent[] {
  if (viewer !== 'spectator' && !players.includes(viewer)) throw new Error('Unknown viewer');
  return structuredClone(events.filter(event => event.visibility === 'public' || event.visibility === viewer));
}
/** Whitelist projection: do not serialize state and subsequently try to redact its secrets. */
export function project(state: MatchState, viewer: PlayerId | 'spectator') {
  if (viewer !== 'spectator' && !players.includes(viewer)) throw new Error('Unknown viewer');
  const card = (id: string) => ({ instanceId: id, defId: state.instances[id]!.defId });
  const revealed = !['setup', 'ante'].includes(state.phase);
  return structuredClone({
    matchId: state.matchId, ruleset: state.ruleset, beat: state.beat, phase: state.phase,
    initiative: state.initiative, energyPool: state.energyPool, boardSize: state.boardSize, finalBeat: state.finalBeat, winner: state.winner,
    players: Object.fromEntries(players.map(player => {
      const p = state.players[player];
      const own = viewer === player;
      const attack = p.attack && (own || revealed) ? { style: card(p.attack.style), base: card(p.attack.base), finisher: p.attack.finisher ? card(p.attack.finisher) : null, clashPool: p.attack.clashPool.map(card) } : null;
      const kit = Object.values(state.instances).filter(instance => instance.owner === player).map(instance => instance.defId);
      return [player, { life: p.life, position: p.position, resource: p.resource, locked: p.locked, stunned: p.stunned,
        kit, fighterId: p.fighterId ?? null, components: p.components, bonuses: p.bonuses,
        finisher: p.finisher ? { ...card(p.finisher), faces: state.instances[p.finisher]!.faceIds ?? [], used: p.finisherUsed } : null,
        handCount: p.hand.length, hand: own ? p.hand.map(card) : null,
        discard1: p.discard1.map(card), discard2: p.discard2.map(card), removed: p.removed.map(card), attack }];
    })),
    prompts: viewer === 'spectator' || !state.decisions[viewer] ? [] : [state.decisions[viewer]!.prompt],
    events: projectEvents(state.events, viewer),
  });
}
export type PlayerView = ReturnType<typeof project>;
