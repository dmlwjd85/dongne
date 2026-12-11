import { describe, expect, it } from 'vitest';
import { choiceOf } from './gfx';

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
