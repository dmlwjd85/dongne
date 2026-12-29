import { beforeEach, describe, expect, it } from 'vitest';
import {
  BREAK_GAP_MS,
  FREQ_KEY,
  breakDue,
  emptyState,
  gateNeeded,
  grantExtra,
  loadFreq,
  normalize,
  noteBreakShown,
  noteFinished,
  saveFreq,
} from './ad-frequency';
import { CLASS_KEY, checkGate, classModeOn, dayKey, makeGate, optionalAdsOff, setClassMode } from './class-mode';

const T0 = new Date(2026, 11, 29, 10, 0, 0).getTime();

function memoryStorage(): Storage {
  const map = new Map<string, string>();
  return {
    get length() { return map.size; },
    clear: () => map.clear(),
    getItem: (k: string) => (map.has(k) ? map.get(k)! : null),
    key: (i: number) => [...map.keys()][i] ?? null,
    removeItem: (k: string) => { map.delete(k); },
    setItem: (k: string, v: string) => { map.set(k, String(v)); },
  };
}

beforeEach(() => {
  (globalThis as { localStorage?: Storage }).localStorage = memoryStorage();
});

describe('전면 광고 빈도', () => {
  const ready = () => ({ ...emptyState(T0), sinceBreak: 3 });

  it('실행 직후 첫 판(첫 실행 포함)은 띄우지 않는다', () => {
    expect(breakDue(ready(), 1, T0)).toBe(false);
    expect(breakDue(ready(), 0, T0)).toBe(false);
    expect(breakDue(ready(), 2, T0)).toBe(true);
  });

  it('최소 3판에 1회', () => {
    let s = emptyState(T0);
    s = noteFinished(s, T0);
    s = noteFinished(s, T0);
    expect(breakDue(s, 5, T0)).toBe(false);
    s = noteFinished(s, T0);
    expect(breakDue(s, 5, T0)).toBe(true);
    s = noteBreakShown(s, T0);
    expect(s.sinceBreak).toBe(0);
    expect(breakDue(s, 6, T0 + BREAK_GAP_MS)).toBe(false);
  });

  it('4분 간격을 지킨다', () => {
    const s = noteBreakShown({ ...ready(), sinceBreak: 3 }, T0);
    const later = { ...s, sinceBreak: 3 };
    expect(breakDue(later, 5, T0 + BREAK_GAP_MS - 1)).toBe(false);
    expect(breakDue(later, 5, T0 + BREAK_GAP_MS)).toBe(true);
  });

  it('하루 최대 6회', () => {
    const s = { ...ready(), breaks: 6, lastBreakAt: T0 - BREAK_GAP_MS };
    expect(breakDue(s, 5, T0)).toBe(false);
    expect(breakDue({ ...s, breaks: 5 }, 5, T0)).toBe(true);
  });

  it('날짜가 바뀌면 하루 단위 값만 0으로 돌린다', () => {
    const s = { ...ready(), finished: 5, extra: 2, breaks: 6, lastBreakAt: T0 };
    const next = normalize(s, T0 + 24 * 60 * 60 * 1000);
    expect(next.day).toBe(dayKey(T0 + 24 * 60 * 60 * 1000));
    expect(next.finished).toBe(0);
    expect(next.extra).toBe(0);
    expect(next.breaks).toBe(0);
    expect(next.sinceBreak).toBe(3);
    expect(next.lastBreakAt).toBe(T0);
  });

  it('망가진 저장값은 빈 값으로 본다', () => {
    expect(normalize('x', T0)).toEqual(emptyState(T0));
    expect(normalize({ finished: -3, extra: 'a' }, T0)).toEqual(emptyState(T0));
  });
});

describe('하루 무료 3판 게이트', () => {
  it('3판을 끝내기 전에는 안내하지 않는다', () => {
    let s = emptyState(T0);
    for (let i = 0; i < 2; i++) s = noteFinished(s, T0);
    expect(gateNeeded(s, T0)).toBe(false);
    s = noteFinished(s, T0);
    expect(gateNeeded(s, T0)).toBe(true);
  });

  it('광고를 보고 얻은 한 판은 한 번만 쓴다', () => {
    let s = emptyState(T0);
    for (let i = 0; i < 3; i++) s = noteFinished(s, T0);
    s = grantExtra(s, T0);
    expect(gateNeeded(s, T0)).toBe(false);
    s = noteFinished(s, T0);
    expect(gateNeeded(s, T0)).toBe(true);
  });

  it('다음 날에는 다시 무료 3판', () => {
    let s = emptyState(T0);
    for (let i = 0; i < 4; i++) s = noteFinished(s, T0);
    expect(gateNeeded(s, T0 + 24 * 60 * 60 * 1000)).toBe(false);
  });
});

describe('저장 키', () => {
  it('새 키 dongne.ads.freq.v1 에만 쓰고 기존 키는 건드리지 않는다', () => {
    localStorage.setItem('dongne-tour-v2-36', 'keep');
    saveFreq(noteFinished(emptyState(T0), T0));
    expect(loadFreq(T0).finished).toBe(1);
    expect(localStorage.getItem('dongne-tour-v2-36')).toBe('keep');
    expect(FREQ_KEY).toBe('dongne.ads.freq.v1');
    expect(localStorage.length).toBe(2);
  });

  it('저장값이 JSON이 아니면 빈 값', () => {
    localStorage.setItem(FREQ_KEY, '{bad');
    expect(loadFreq(T0)).toEqual(emptyState(T0));
  });
});

describe('수업 모드', () => {
  it('보호자 확인 뒤 켜면 그날 하루만 켜져 있다', () => {
    expect(CLASS_KEY).toBe('dongne.ads.class.v1');
    expect(classModeOn(T0)).toBe(false);
    expect(setClassMode(true, T0)).toBe(true);
    expect(classModeOn(T0 + 60 * 60 * 1000)).toBe(true);
    expect(classModeOn(T0 + 24 * 60 * 60 * 1000)).toBe(false);
    expect(optionalAdsOff()).toBe(classModeOn());
    setClassMode(false, T0);
    expect(classModeOn(T0)).toBe(false);
  });

  it('곱셈 보호자 확인', () => {
    const gate = makeGate(() => 0.5);
    expect(gate.question).toMatch(/^\d+ × \d+ = \?$/);
    expect(checkGate(gate, String(gate.answer))).toBe(true);
    expect(checkGate(gate, ' ' + gate.answer + ' ')).toBe(true);
    expect(checkGate(gate, String(gate.answer + 1))).toBe(false);
    expect(checkGate(gate, '')).toBe(false);
    expect(checkGate(gate, '1e1')).toBe(false);
  });
});
