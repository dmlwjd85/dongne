// 말 걸음 계획: 여러 칸을 가는 길 전체를 한 번에 짠다.
// 예전에는 칸마다 연출을 새로 시작해서, 칸마다 속도가 0이 되었다가 다시 출발했다(멈칫멈칫).
// 이제 바닥을 따라가는 속도는 처음부터 끝까지 같고, 칸마다 콩 뛰는 높이만 오르내린다.
// 계산만 하는 파일이라 화면 없이 시험할 수 있다(pawn-walk.test.ts).

export type Point = readonly [number, number];

export interface WalkStep {
  from: Point;
  to: Point;
  /** 이 칸으로 뛰기 시작하는 때(ms) */
  start: number;
  /** 이 칸에 내려앉는 때(ms) */
  end: number;
  height: number;
}

export interface WalkPlan {
  duration: number;
  steps: WalkStep[];
  /** 말 전체: 바닥을 따라 일정한 속도로 */
  travel: Keyframe[];
  /** 말 그림: 칸마다 포물선으로 뛰어올랐다 내려앉기 */
  jump: Keyframe[];
  /** 그림자: 뛰어오르면 작고 옅게 */
  shadow: Keyframe[];
}

// 포물선 반쪽 두 개(올라갈 때 점점 느리게, 내려올 때 점점 빠르게)
export const EASE_UP = 'cubic-bezier(.333333,.666667,.666667,1)';
export const EASE_DOWN = 'cubic-bezier(.333333,0,.666667,.333333)';

/** 아주 짧은 걸음도 평균 걸음 시간의 이만큼은 쓴다(제자리에서 파르르 뛰지 않게) */
const MIN_SHARE = 0.6;

const px = (n: number) => `${Math.round(n * 10) / 10}px`;
const at = ([x, y]: Point) => `translate3d(${px(x)},${px(y)},0)`;

/**
 * 걸음마다 끝나는 때(ms). 걸음 시간은 거리에 비례하므로 바닥 속도가 일정하다.
 * 전체 시간은 per × 걸음 수.
 */
export function stepEnds(points: readonly Point[], per: number): number[] {
  const n = points.length - 1;
  if (n < 1) return [];
  const lengths = Array.from({ length: n }, (_, i) => Math.hypot(points[i + 1][0] - points[i][0], points[i + 1][1] - points[i][1]));
  const mean = lengths.reduce((a, b) => a + b, 0) / n;
  const shares = lengths.map((l) => (mean > 0 ? Math.max(l, mean * MIN_SHARE) : 1));
  const total = shares.reduce((a, b) => a + b, 0);
  const duration = per * n;
  let run = 0;
  return shares.map((s, i) => {
    run += s;
    return i === n - 1 ? duration : duration * run / total;
  });
}

/**
 * 길(points: 출발 자리와 지나갈 칸 자리들)을 걷는 계획.
 * @param per 한 칸에 쓰는 평균 시간(ms)
 * @param heights 칸마다 뛰는 높이(px)
 * @param squash 뛰고 내려앉을 때 말이 살짝 눌렸다 늘어나는 정도(0이면 없음)
 */
export function walkPlan(points: readonly Point[], per: number, heights: readonly number[], squash = 0.05): WalkPlan | null {
  const ends = stepEnds(points, per);
  const n = ends.length;
  if (!n || !(per > 0)) return null;
  const duration = ends[n - 1];
  const off = (ms: number) => Math.min(1, Math.max(0, ms / duration));
  const steps: WalkStep[] = ends.map((end, i) => ({
    from: points[i], to: points[i + 1], start: i ? ends[i - 1] : 0, end, height: heights[i] ?? heights[heights.length - 1] ?? 0,
  }));
  const travel: Keyframe[] = [{ transform: at(points[0]), offset: 0 }];
  const ground = (edge: boolean) => `translate(-50%,0px) scale(${edge ? '1,1' : `${1 + squash},${1 - squash}`})`;
  const jump: Keyframe[] = [{ transform: ground(true), offset: 0, easing: EASE_UP }];
  const shadow: Keyframe[] = [{ transform: 'scale(1)', opacity: 1, offset: 0, easing: EASE_UP }];
  steps.forEach((s, i) => {
    const last = i === n - 1;
    const mid = off((s.start + s.end) / 2), end = last ? 1 : off(s.end);
    travel.push({ transform: at(s.to), offset: end });
    // 높이 뛸수록 그림자는 더 작고 옅다
    const air = Math.min(1, s.height / 45);
    jump.push({ transform: `translate(-50%,${px(-s.height)}) scale(${1 - squash * .6},${1 + squash * .8})`, offset: mid, easing: EASE_DOWN });
    jump.push(last ? { transform: ground(true), offset: 1 } : { transform: ground(false), offset: end, easing: EASE_UP });
    shadow.push({ transform: `scale(${Math.round((1 - .34 * air) * 1000) / 1000})`, opacity: Math.round((1 - .45 * air) * 1000) / 1000, offset: mid, easing: EASE_DOWN });
    shadow.push(last ? { transform: 'scale(1)', opacity: 1, offset: 1 } : { transform: 'scale(1)', opacity: 1, offset: end, easing: EASE_UP });
  });
  return { duration, steps, travel, jump, shadow };
}
