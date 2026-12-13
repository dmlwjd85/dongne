import { describe, expect, it } from 'vitest';
import { FrameGovernor, devicePixels, startTier, tierOf } from './frame-governor';

const feed = (g: FrameGovernor, gaps: number[]) => gaps.map(dt => g.sample(dt)).filter(t => t !== null);
const steady = (ms: number, seconds: number) => Array.from({ length: Math.round(seconds * 1000 / ms) }, () => ms);
/** 60Hz 화면에서 두 장면에 한 번꼴로 건너뛴다 (1초에 40장). */
const uneven = (seconds: number) =>
  Array.from({ length: Math.round(seconds * 40) }, (_, i) => (i % 2 ? 1000 / 30 : 1000 / 60));

describe('시작 단계', () => {
  it('화소 수는 배율까지 곱한 실제 화면 크기', () => {
    expect(devicePixels(1920, 1080, 2)).toBe(3840 * 2160);
    expect(devicePixels(3840, 2160, 1)).toBe(3840 * 2160);
  });
  it('태블릿 그리기가 아니면 늘 0단계', () => {
    expect(startTier(false, 3840 * 2160, null)).toBe(0);
    expect(startTier(false, 3840 * 2160, '2')).toBe(0);
  });
  it('4K급 화면은 1단계에서, 그보다 작은 태블릿은 0단계에서 시작', () => {
    expect(startTier(true, 3840 * 2160, null)).toBe(1);
    expect(startTier(true, 2560 * 1600, null)).toBe(0);
    expect(startTier(true, 1920 * 1200, null)).toBe(0);
  });
  it('기기에 저장된 단계가 먼저, 모르는 값은 무시', () => {
    expect(startTier(true, 2560 * 1600, '2')).toBe(2);
    expect(startTier(true, 3840 * 2160, '0')).toBe(0);
    expect(startTier(true, 3840 * 2160, 'auto')).toBe(1);
    expect(tierOf('3')).toBeNull();
    expect(tierOf(undefined)).toBeNull();
  });
});

describe('장면 간격으로 단계 내리기', () => {
  it('고르게 나오면 그대로 둔다 (60Hz, 144Hz)', () => {
    expect(feed(new FrameGovernor(0), steady(1000 / 60, 12))).toEqual([]);
    expect(feed(new FrameGovernor(0), steady(1000 / 144, 12))).toEqual([]);
  });
  it('계속 건너뛰면 2초쯤 뒤에 한 단계 내린다', () => {
    const g = new FrameGovernor(0);
    expect(feed(g, uneven(1.5))).toEqual([]);
    expect(feed(g, uneven(1.5))).toEqual([1]);
    expect(g.tier).toBe(1);
  });
  it('내린 뒤에도 끊기면 한 단계 더, 2단계 아래로는 내리지 않는다', () => {
    const g = new FrameGovernor(0);
    expect(feed(g, uneven(30))).toEqual([1, 2]);
    expect(g.tier).toBe(2);
  });
  it('내리고 나서 고르게 나오면 거기서 멈춘다', () => {
    const g = new FrameGovernor(0);
    feed(g, uneven(3));
    expect(feed(g, steady(1000 / 60, 20))).toEqual([]);
    expect(g.tier).toBe(1);
  });
  it('1초에 30장으로 고르게 나와도 목표(60)에 못 미치니 내린다', () => {
    expect(feed(new FrameGovernor(1), steady(1000 / 30, 4))).toEqual([2]);
  });
  it('가끔 한 번 길게 멈추는 것(그림 불러오기)으로는 내리지 않는다', () => {
    const second = [...steady(1000 / 60, .7), 300];
    const g = new FrameGovernor(0);
    expect(feed(g, Array.from({ length: 10 }, () => second).flat())).toEqual([]);
  });
  it('잠시 멈춤이나 숨긴 탭의 긴 간격은 세지 않는다', () => {
    const g = new FrameGovernor(0);
    expect(feed(g, [5000, 0, -3, NaN, ...steady(1000 / 60, 3), 2500, ...steady(1000 / 60, 3)])).toEqual([]);
  });
  it('단추로 되돌리면 처음부터 다시 잰다', () => {
    const g = new FrameGovernor(0);
    feed(g, uneven(30));
    g.reset(1);
    expect(g.tier).toBe(1);
    expect(feed(g, uneven(1.5))).toEqual([]);
    expect(feed(g, uneven(1.5))).toEqual([2]);
  });
});
