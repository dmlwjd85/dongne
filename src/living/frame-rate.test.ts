import { expect, it } from 'vitest';
import { frameStats, missedFrames, refreshHz, SceneryPacer } from './frame-rate';

it.each([60, 90, 120])('reports %i fps with tenth-ms timestamps', rate => {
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

it('draws scenery on every frame at 60 and 120 Hz for an even speed', () => {
  const pacer = new SceneryPacer();
  let t = 0;
  const run = (hz: number) => Array.from({length: hz}, () => pacer.due(t += 1000 / hz)).filter(Boolean).length;
  expect(run(60)).toBe(60);
  expect(run(120)).toBe(120);
});

it('drops to every other frame only after sustained late frames, then recovers', () => {
  const pacer = new SceneryPacer();
  let t = 0;
  const run = (gap: number, n: number) => Array.from({length: n}, () => pacer.due(t += gap)).filter(Boolean).length;
  run(1000 / 60, 10);
  // A single hitch does not change the rate.
  expect(run(50, 1)).toBe(1);
  expect(pacer.half).toBe(false);
  run(33.4, 25);
  expect(pacer.half).toBe(true);
  expect(run(33.4, 30)).toBe(15);
  // Two smooth seconds bring every frame back.
  run(1000 / 60, 120);
  expect(pacer.half).toBe(false);
  expect(run(1000 / 60, 60)).toBe(60);
});
