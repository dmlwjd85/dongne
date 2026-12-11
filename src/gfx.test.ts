import { describe, expect, it } from 'vitest';
import { isJanky, looksWeak } from './gfx';

describe('화면 가볍게: 판정', () => {
  it('매끄러운 화면(60장)은 버벅임이 아니다', () => {
    expect(isJanky(Array(120).fill(16.7))).toBe(false);
  });
  it('1초 15장쯤으로 계속 끊기면 버벅임이다', () => {
    expect(isJanky(Array(30).fill(66))).toBe(true);
  });
  it('가끔 한 번 튀는 것은 버벅임이 아니다', () => {
    expect(isJanky([...Array(110).fill(16.7), 120, 90])).toBe(false);
  });
  it('탭을 가렸다 돌아온 긴 공백은 세지 않는다', () => {
    expect(isJanky([...Array(120).fill(16.7), 5000])).toBe(false);
  });
  it('잰 시간이 너무 짧으면 판정하지 않는다', () => {
    expect(isJanky(Array(10).fill(80))).toBe(false);
  });
  it('사양으로 짐작: 코어 4개 이하 안드로이드, 메모리 2GB 이하는 약한 기기', () => {
    expect(looksWeak({ hardwareConcurrency: 4, deviceMemory: 4, userAgent: 'Linux; Android 12' })).toBe(true);
    expect(looksWeak({ hardwareConcurrency: 8, deviceMemory: 2, userAgent: 'iPhone' })).toBe(true);
    expect(looksWeak({ hardwareConcurrency: 8, deviceMemory: 8, userAgent: 'Linux; Android 14' })).toBe(false);
    expect(looksWeak({ hardwareConcurrency: 4, deviceMemory: 8, userAgent: 'Macintosh' })).toBe(false);
  });
});
