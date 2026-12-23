import {describe, expect, it} from 'vitest';
import {adsOffered, adsSupported, bonusStory, cheerLine, watchRewardedAd} from './rewarded-ads';

describe('보상형 광고 웹 fallback', () => {
  it('광고 브리지가 없으면 지원하지 않고, 호출해도 실패로 끝난다', async () => {
    expect(adsSupported()).toBe(false);
    expect(adsOffered()).toBe(false);
    await expect(watchRewardedAd()).resolves.toBe(false);
  });

  it('보너스 이야기는 승부를 바꾸지 않는 고장 소개다', () => {
    expect(bonusStory().length).toBeGreaterThan(8);
    expect(cheerLine()).toContain('주사위와 판단');
  });
});
