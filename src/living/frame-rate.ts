// rAF measures callback cadence. It can't identify the panel or count GPU presents.
export const TARGET_FPS = 120;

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

// Only raise the cost of ambient animation after sustained fast callbacks.
// A slow frame immediately frees up time for the foreground. Time, not the
// number of renders, drives movement at every quality level.
export class SceneryPacer {
  private fast = 0;
  private lastDraw = -Infinity;
  private last = -Infinity;

  due(now: number) {
    const dt = now - this.last;
    this.last = now;
    if (dt > 0 && dt <= 1000 / TARGET_FPS + .5) this.fast = Math.min(60, this.fast + 1);
    else this.fast = 0;
    const interval = this.fast >= 60 ? 1000 / TARGET_FPS : 50;
    if (now - this.lastDraw < interval - .5) return false;
    this.lastDraw = now;
    return true;
  }
}
