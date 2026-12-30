import { describe, expect, it } from 'vitest';
import { recent } from './touch-meter';

describe('터치 지연 표시', () => {
  it('재기 전에는 줄표만 보인다', () => expect(String(recent('터치→화면'))).toBe('터치→화면 -'));
  it('직전 값과 최근 가운데 가장 긴 값을 보인다', () => {
    const r = recent('터치→소리', 3);
    for (const ms of [900, 60.4, 88.6, 72]) r.add(ms);
    expect(String(r)).toBe('터치→소리 72 ms (최근 최장 89)'); // 오래된 900은 밀려났다
  });
});
