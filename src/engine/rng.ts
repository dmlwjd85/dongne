/** 씨앗으로 같은 순서가 나오는 난수 (방장 기기에서 판을 되살릴 수 있게 상태에 넣어 둔다) */
export function next(seed: number): [number, number] {
  let t = (seed + 0x6d2b79f5) >>> 0;
  const s = t;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return [((t ^ (t >>> 14)) >>> 0) / 4294967296, s];
}

export class Rng {
  constructor(public seed: number) {}
  float(): number {
    const [v, s] = next(this.seed);
    this.seed = s;
    return v;
  }
  int(n: number): number {
    return Math.floor(this.float() * n);
  }
  shuffle<T>(list: T[]): T[] {
    const a = [...list];
    for (let i = a.length - 1; i > 0; i -= 1) {
      const j = this.int(i + 1);
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }
}

const RANGE = 2 ** 32;

/** Live dice only. Reject the incomplete top bucket instead of biasing small faces. */
export function randomBelow(n: number): number {
  if (!Number.isInteger(n) || n < 1 || n > RANGE) throw new RangeError('invalid range');
  const word = new Uint32Array(1);
  const limit = RANGE - RANGE % n;
  do { crypto.getRandomValues(word); } while (word[0] >= limit);
  return word[0] % n;
}

export function newSeed(): number {
  return randomBelow(RANGE);
}

/** A tap is two independent draws. Only an explicit aim can restrict the 36 pairs to 18. */
export function throwDice(draw: (n: number) => number, gauge: number | undefined, control: number, one: boolean): number[] {
  if (one) return [draw(6) + 1];
  if (gauge !== undefined && Number.isFinite(gauge) && draw(100) < Math.round(control * 100)) {
    const pair = draw(18);
    const first = Math.floor(pair / 3) + 1;
    const evenSecond = (first % 2 === 1) === (gauge < 0.5);
    return [first, (pair % 3) * 2 + (evenSecond ? 2 : 1)];
  }
  return [draw(6) + 1, draw(6) + 1];
}
