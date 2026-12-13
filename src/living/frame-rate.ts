// rAF measures callback cadence. It can't identify the panel or count GPU presents.
// The goal is at least 60 even frames per second on the classroom panel,
// and every refresh of a faster panel (90, 120, 144 Hz) where the device has one.
export const TARGET_FPS = 60;
/** The rate to aim for on this panel: its own refresh rate, and never below 60. */
export const targetFps = (hz: number | null | undefined) => Math.max(TARGET_FPS, Math.round(hz || 0));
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

/**
 * The panel's refresh rate, from the usual short gaps: those within a quarter
 * of the 10th percentile, averaged. One gap alone is rounded to a tenth of a
 * millisecond, which reads a 144 Hz panel (6.94 ms) as 145.
 */
export function refreshHz(gaps: number[]) {
  const sorted = gaps.filter(dt => dt > 2 && Number.isFinite(dt)).sort((a, b) => a - b);
  if (sorted.length < 10) return null;
  const usual = sorted.filter(dt => dt <= sorted[Math.floor(sorted.length * .1)] * 1.25);
  return Math.round(1000 * usual.length / usual.reduce((total, dt) => total + dt, 0));
}

/** Frames that showed the same picture for one or more extra refreshes. */
export function missedFrames(gaps: number[], hz: number) {
  const limit = 1000 / hz * 1.5;
  return gaps.filter(dt => dt > limit && dt < 1000).length;
}

// Map scenery (boats, cars, smoke) moves by time, so it is drawn on every
// display frame for an even speed. Only after many late frames in a row does
// it drop to every other frame, and it returns after two smooth seconds.
// The two seconds are measured in time, not frames, so a 144 Hz panel waits
// as long as a 60 Hz one. (It used to redraw only 20 times a second at 60 Hz.)
const SMOOTH_MS = 2000;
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
      this.smooth += dt;
    }
    if (!this.half && this.late >= 20) this.half = true;
    else if (this.half && this.smooth >= SMOOTH_MS - 1) {
      this.half = false;
      this.late = 0;
    }
    if (!this.half) return true;
    this.odd = !this.odd;
    return this.odd;
  }
}
