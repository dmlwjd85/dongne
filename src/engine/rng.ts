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

export function newSeed(): number {
  return Math.floor(Math.random() * 4294967296) >>> 0;
}
