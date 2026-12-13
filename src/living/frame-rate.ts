// rAF measures callback cadence. It can't identify the panel or count GPU presents.
// The goal is at least 60 even frames per second on the classroom panel.
export const TARGET_FPS = 60;
/** A frame that takes longer than this missed at least one 60 Hz refresh. */
export const LATE_MS = 1000 / TARGET_FPS * 1.5;

export function frameStats(gaps: number[]) {
  const sorted = gaps.filter(dt => dt > 0 && Number.isFinite(dt)).sort((a, b) => a - b);
  const n = sorted.length;
  if (!n) return null;
  return {
    fps: Math.round(1000 * n / sorted.reduce((total, dt) => total + dt, 0)),
    p95: sorted[Math.ceil(n * .95) - 1],
    worst: sorted[n - 1],
  };
}

/** The panel's refresh rate, from the shortest usual gaps (10th percentile). */
export function refreshHz(gaps: number[]) {
  const sorted = gaps.filter(dt => dt > 2 && Number.isFinite(dt)).sort((a, b) => a - b);
  if (sorted.length < 10) return null;
  return Math.round(1000 / sorted[Math.floor(sorted.length * .1)]);
}

/** Frames that showed the same picture for one or more extra refreshes. */
export function missedFrames(gaps: number[], hz: number) {
  const limit = 1000 / hz * 1.5;
  return gaps.filter(dt => dt > limit && dt < 1000).length;
}

// Map scenery (boats, cars, smoke) moves by time, so it is drawn on every
// display frame for an even speed. Only after many late frames in a row does
// it drop to every other frame, and it returns after two smooth seconds.
// (It used to redraw only 20 times a second on a 60 Hz panel.)
export class SceneryPacer {
  private last = -Infinity;
  private late = 0;
  private smooth = 0;
  private odd = false;
  half = false;

  due(now: number) {
    const dt = now - this.last;
    this.last = now;
    if (dt > LATE_MS && dt < 1000) {
      this.late += 1;
      this.smooth = 0;
    } else if (dt > 0) {
      this.late = Math.max(0, this.late - 1);
      this.smooth += 1;
    }
    if (!this.half && this.late >= 20) this.half = true;
    else if (this.half && this.smooth >= 2 * TARGET_FPS) {
      this.half = false;
      this.late = 0;
    }
    if (!this.half) return true;
    this.odd = !this.odd;
    return this.odd;
  }
}
