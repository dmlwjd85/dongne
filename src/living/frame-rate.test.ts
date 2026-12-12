import { expect, it } from 'vitest';
import { frameStats, SceneryPacer } from './frame-rate';

it.each([60, 90, 120])('reports %i fps with tenth-ms timestamps', rate => {
  const times = Array.from({length: rate + 1}, (_, i) => Math.round(10000 * i / rate) / 10);
  const gaps = times.slice(1).map((t, i) => t - times[i]);
  expect(frameStats(gaps)?.fps).toBe(rate);
});

it('counts a stalled frame in the average and worst time', () => {
  const stats = frameStats([...Array(99).fill(8), 208, 0, NaN]);
  expect(stats).toEqual({fps: 100, p95: 8, worst: 208});
  expect(frameStats([])).toBeNull();
});

it('keeps scenery light at 60 Hz and backs off after missing a 120 Hz frame', () => {
  const pacer = new SceneryPacer();
  let t = 0;
  const run = (hz: number) => Array.from({length: hz}, () => pacer.due(t += 1000 / hz)).filter(Boolean).length;
  expect(run(60)).toBe(20);
  run(120);
  expect(run(120)).toBe(120);
  expect(pacer.due(t += 1000 / 60)).toBe(false);
  expect(run(60)).toBe(20);
});
