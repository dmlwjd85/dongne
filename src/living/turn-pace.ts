/** Only live play uses the short transitions. Tour narration, practice and room catch-up
 * keep their existing clocks. These values never feed the referee or the dice gauge. */
export function livePace(mode: string, speed: number) {
  return mode === 'direct' && speed === 1;
}

/** Average time per square. The walk planner still assigns time by screen distance. */
export function stepMs(count: number, jump: boolean) {
  if (jump) return Math.max(64, Math.min(148, 1950 / Math.max(1, count)));
  return Math.max(170, 246 - count * 7);
}

/** Give a slower compositor a few more frames to move the full board. */
export function cameraMs(stage: 'region' | 'lot' | 'out', tablet: boolean) {
  return ({region: 320, lot: 420, out: 315})[stage] + (tablet ? 65 : 0);
}

/** The card and construction run together. Only dwell for the unread part, but
 * keep the newly revealed building visible before the camera pulls back. */
export function purchaseRest(total: number, shown: number, salary: boolean) {
  const budget = Math.max(salary ? 2200 : 0, total * .64);
  return Math.round(Math.max(330, budget - shown));
}

export const DICE_MS = 1000;
export const ROLL_RATE = 1350 / (DICE_MS - 55);
