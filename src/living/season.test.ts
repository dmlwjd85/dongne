import { describe, expect, it } from 'vitest';
import { seasonOf, seasonSpan, SEASONS } from './season';

describe('사계절 (5턴마다)', () => {
  it('1~5턴 봄, 6~10 여름, 11~15 가을, 16~20 겨울, 21턴부터 다시 봄', () => {
    const name = (r: number) => SEASONS[seasonOf(r)].name;
    expect([1, 5, 6, 10, 11, 15, 16, 20, 21, 26].map(name)).toEqual(['봄', '봄', '여름', '여름', '가을', '가을', '겨울', '겨울', '봄', '여름']);
    expect(seasonSpan(7)).toEqual([6, 10]);
    expect(seasonSpan(23)).toEqual([21, 25]);
  });
});
