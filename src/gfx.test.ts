import { describe, expect, it } from 'vitest';
import { choiceOf, resOf, tabletScreen } from './gfx';

describe('화면 연출: 기본은 가볍게', () => {
  it('아무것도 고르지 않았으면 가볍게', () => {
    expect(choiceOf(null)).toBe('lite');
  });
  it('예전에 저장된 값(auto·lite)이나 알 수 없는 값도 가볍게', () => {
    expect(choiceOf('auto')).toBe('lite');
    expect(choiceOf('lite')).toBe('lite');
    expect(choiceOf('???')).toBe('lite');
  });
  it('직접 화려하게를 골랐을 때만 무거운 연출을 켠다', () => {
    expect(choiceOf('full')).toBe('full');
  });
});

describe('대형 Android 기기', () => {
  it('4K 화면과 배율이 적용된 태블릿을 구분한다', () => {
    expect(tabletScreen(true,2160,3840,1)).toBe(true);
    expect(tabletScreen(true,1080,1920,2)).toBe(true);
    expect(tabletScreen(true,540,960,4)).toBe(true);
    expect(tabletScreen(true,393,852,3)).toBe(false);
    expect(tabletScreen(false,1080,1920,2,true)).toBe(true);
    expect(tabletScreen(false,2160,3840,1)).toBe(false);
  });
});

describe('화질: 고화질 / 빠른 반응', () => {
  it('저장된 값이 없거나 모르는 값이면 고화질', () => {
    expect(resOf(null, null)).toBe('sharp');
    expect(resOf(null, '???')).toBe('sharp');
  });
  it('빠른 반응을 저장했으면 빠른 반응', () => {
    expect(resOf(null, 'fast')).toBe('fast');
  });
  it('주소의 ?res= 가 저장된 값보다 먼저', () => {
    expect(resOf('sharp', 'fast')).toBe('sharp');
    expect(resOf('fast', null)).toBe('fast');
    expect(resOf('weird', 'fast')).toBe('fast');
  });
});
