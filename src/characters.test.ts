import { describe, expect, it } from 'vitest';
import { CHARACTERS, assignChars, canPick, pickChar } from './characters';

const human = (char?: string) => ({ bot: false, char });
const bot = (char?: string) => ({ bot: true, char });

describe('말 캐릭터 고르기', () => {
  it('9명: 세종대왕·이순신·장영실·허준·김정호·김구·유관순·신사임당·선덕여왕, 대표색이 모두 다르다', () => {
    expect(CHARACTERS.map((c) => c.name)).toEqual(['세종대왕', '이순신', '장영실', '허준', '김정호', '김구', '유관순', '신사임당', '선덕여왕']);
    expect(new Set(CHARACTERS.map((c) => c.color)).size).toBe(9);
  });

  it('AI는 사람이 고르고 남은 캐릭터를 받는다', () => {
    const r = assignChars([human('heojun'), bot(), bot(), bot()]);
    expect(r[0].char).toBe('heojun');
    const chars = r.map((s) => s.char);
    expect(new Set(chars).size).toBe(4);
    expect(chars.slice(1)).not.toContain('heojun');
  });

  it('이미 다른 사람이 고른 캐릭터는 고를 수 없다', () => {
    const seats = [human('sejong'), human('sunsin'), bot('heojun')];
    expect(canPick(seats, 1, 'sejong')).toBe(false);
    expect(pickChar(seats, 1, 'sejong')).toBeNull();
  });

  it('AI가 가진 캐릭터는 사람이 고르면 AI가 다른 것으로 바꾼다', () => {
    const r = pickChar([human('sejong'), bot('heojun')], 0, 'heojun')!;
    expect(r[0].char).toBe('heojun');
    expect(r[1].char).not.toBe('heojun');
    expect(r[1].char).toBeTruthy();
  });

  it('겹치는 기록이 와도 먼저 고른 사람이 갖고, 잘못된 이름은 버린다', () => {
    const r = assignChars([human('kimgu'), human('kimgu'), human('없는캐릭터')]);
    expect(r[0].char).toBe('kimgu');
    expect(r[1].char).not.toBe('kimgu');
    expect(new Set(r.map((s) => s.char)).size).toBe(3);
  });

  it('원래 배열은 바꾸지 않는다', () => {
    const seats = [human(), bot()];
    assignChars(seats);
    expect(seats[0].char).toBeUndefined();
  });
});
