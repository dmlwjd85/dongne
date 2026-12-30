import { expect, it } from 'vitest';
import { frameStats, missedFrames, refreshHz, targetFps } from './frame-rate';

it.each([60, 90, 120, 144])('reports %i fps with tenth-ms timestamps', rate => {
  const times = Array.from({length: rate + 1}, (_, i) => Math.round(10000 * i / rate) / 10);
  const gaps = times.slice(1).map((t, i) => t - times[i]);
  expect(frameStats(gaps)?.fps).toBe(rate);
  expect(refreshHz(gaps)).toBe(rate);
  expect(missedFrames(gaps, rate)).toBe(0);
});

it('counts a stalled frame in the average and worst time', () => {
  const stats = frameStats([...Array(99).fill(8), 208, 0, NaN]);
  expect(stats).toEqual({fps: 100, p95: 8, worst: 208});
  expect(frameStats([])).toBeNull();
});

it('finds the panel rate under a few missed frames and counts them', () => {
  const gaps = [...Array(50).fill(1000 / 60), 33.4, 50, 33.3];
  expect(refreshHz(gaps)).toBe(60);
  expect(missedFrames(gaps, 60)).toBe(3);
  expect(refreshHz([16, 17])).toBeNull();
});

it('aims for the panel rate, and never below 60', () => {
  expect(targetFps(144)).toBe(144);
  expect(targetFps(120)).toBe(120);
  expect(targetFps(59.94)).toBe(60);
  expect(targetFps(30)).toBe(60);
  expect(targetFps(0)).toBe(60);
  expect(targetFps(null)).toBe(60);
});
