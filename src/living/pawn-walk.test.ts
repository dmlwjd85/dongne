import { expect, it } from 'vitest';
import { stepEnds, walkPlan, type Point } from './pawn-walk';

const speeds = (points: Point[], ends: number[]) => ends.map((end, i) => {
  const d = Math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]);
  return d / (end - (i ? ends[i - 1] : 0));
});

it('walks at one ground speed even when the tiles are unevenly spaced', () => {
  const points: Point[] = [[0, 0], [100, 0], [250, 0], [250, 130], [130, 130]];
  const ends = stepEnds(points, 300);
  expect(ends).toHaveLength(4);
  expect(ends[3]).toBe(1200);
  const v = speeds(points, ends);
  for (const s of v) expect(s).toBeCloseTo(v[0], 9);
});

it('gives equal tiles equal time and never stops between them', () => {
  const points: Point[] = [[0, 0], [140, 0], [280, 0], [420, 0]];
  const plan = walkPlan(points, 360, [30, 30, 45])!;
  expect(plan.duration).toBe(1080);
  expect(plan.steps.map((s) => [s.start, s.end])).toEqual([[0, 360], [360, 720], [720, 1080]]);
  // One uninterrupted, linear travel: a keyframe per tile, no easing that slows to zero.
  expect(plan.travel.map((k) => k.offset)).toEqual([0, 1 / 3, 2 / 3, 1]);
  expect(plan.travel.every((k) => k.easing === undefined)).toBe(true);
  expect(plan.travel[3].transform).toBe('translate3d(420px,0px,0)');
});

it('hops once per tile, on the ground exactly when a tile is reached', () => {
  const plan = walkPlan([[0, 0], [100, 0], [200, 0]], 300, [30, 45])!;
  expect(plan.jump.map((k) => k.offset)).toEqual([0, .25, .5, .75, 1]);
  expect(plan.jump[1].transform).toContain('translate(-50%,-30px)');
  expect(plan.jump[3].transform).toContain('translate(-50%,-45px)');
  // Starts and ends at rest size, so it joins the standing pawn without a jump.
  expect(plan.jump[0].transform).toBe('translate(-50%,0px) scale(1,1)');
  expect(plan.jump[4].transform).toBe('translate(-50%,0px) scale(1,1)');
  expect(plan.shadow).toHaveLength(5);
  expect(plan.shadow[4]).toMatchObject({ transform: 'scale(1)', opacity: 1, offset: 1 });
});

it('keeps offsets rising and inside 0..1 for the browser', () => {
  const points: Point[] = [[0, 0], [3, 0], [3, 0], [500, 40], [505, 41]];
  const plan = walkPlan(points, 240, [30])!;
  for (const frames of [plan.travel, plan.jump, plan.shadow]) {
    const offsets = frames.map((k) => k.offset as number);
    expect(offsets[0]).toBe(0);
    expect(offsets[offsets.length - 1]).toBe(1);
    for (let i = 1; i < offsets.length; i += 1) expect(offsets[i]).toBeGreaterThanOrEqual(offsets[i - 1]);
  }
  // A very short step still gets time to hop.
  expect(plan.steps[0].end - plan.steps[0].start).toBeGreaterThan(240 * 4 * .1);
});

it('has no plan for an empty path, and survives a path that goes nowhere', () => {
  expect(walkPlan([[5, 5]], 300, [30])).toBeNull();
  expect(walkPlan([], 300, [30])).toBeNull();
  const still = walkPlan([[5, 5], [5, 5], [5, 5]], 300, [30])!;
  expect(still.steps.map((s) => s.end)).toEqual([300, 600]);
});
