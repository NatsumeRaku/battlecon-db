import { describe, expect, it } from 'vitest';
import { isSetupSelection, parseClientMessage } from '../src/index.js';

describe('untrusted browser messages', () => {
  const choice = { type: 'choice.submit', requestId: 'r', commandId: 'c', promptId: 'p', answer: 'option' };
  it('accepts a seatless choice command without accepting a claimed player', () => {
    expect(parseClientMessage(choice)).toEqual(choice);
    expect(parseClientMessage({ ...choice, player: 'p2' })).toBeNull();
    expect(parseClientMessage({ ...choice, matchId: 'some-other-match' })).toBeNull();
  });
  it('rejects missing, extra, malformed and oversized fields', () => {
    for (const value of [null, [], 'choice', { ...choice, answer: '' }, { ...choice, answer: 'a'.repeat(2001) },
      { ...choice, commandId: 2 }, { type: 'unknown' }, { type: 'session.attach', roomId: 'a', token: '' }]) {
      expect(parseClientMessage(value)).toBeNull();
    }
  });
  it('requires exactly two cards in each setup discard', () => {
    const selection = { fighterId: 'f', finisher: 'finish', discard1: ['s1', 'b1'], discard2: ['s2', 'b2'] };
    expect(isSetupSelection(selection)).toBe(true);
    expect(parseClientMessage({ type: 'room.ready', requestId: 'r', selection })).not.toBeNull();
    expect(isSetupSelection({ ...selection, discard1: ['s1'] })).toBe(false);
    expect(isSetupSelection({ ...selection, resource: 100 })).toBe(false);
  });
});
