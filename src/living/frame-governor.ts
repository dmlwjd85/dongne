// 약한 칩에 화소가 많은 화면(4K)에서, 게임이 스스로 그릴 양을 줄이는 조절기.
//
// 움직임(말 걷기, 화면 이동, 주사위)이 있는 동안 장면 간격을 재고, 건너뛴 장면이 계속 많으면 한 단계 덜 그린다.
// 단계는 기기에 저장해 다음에도 쓴다.
//   0단계: 그대로.
//   1단계: 칸으로 다가갔을 때 가운데 지도를 그 배율로 자세히 덧그리지 않는다. 구워 둔 지도를 늘여 보인다.
//
// 연출은 어느 단계에서도 빼지 않는다 (2026-12-30 "저사양 태블릿에서도 돌아가면서도 연출은 유지해야 해").
// 예전에는 배, 불꽃, 먼지, 화살표의 까딱임을 단계마다 뺐다. 판을 한 장으로 굽고(tablet.js) 움직이는 것을
// 작은 조각으로 나눈 뒤로는 그것들을 빼도 빨라지지 않는다.
import { refreshHz, targetFps } from './frame-rate';

export type Tier = 0 | 1;
export const TIER_MAX: Tier = 1;
/** 이만큼(약 600만 화소, 4K급)부터는 화면 한 장을 채우는 일부터 벅차다고 보고 1단계에서 시작한다. */
export const HEAVY_PIXELS = 6_000_000;

/** 기기 화면의 실제 화소 수. */
export const devicePixels = (width: number, height: number, ratio: number) =>
  Math.round(width * (ratio || 1)) * Math.round(height * (ratio || 1));

/** 저장된 단계 글자를 읽는다. 0·1이 아니면 null. */
export function tierOf(saved: string | null | undefined): Tier | null {
  return saved === '0' || saved === '1' ? (Number(saved) as Tier) : null;
}

/** 시작 단계: 저장된 값이 먼저, 없으면 태블릿 그리기에서 4K급 화면만 1단계. */
export function startTier(tablet: boolean, pixels: number, saved: string | null | undefined): Tier {
  if (!tablet) return 0;
  return tierOf(saved) ?? (pixels >= HEAVY_PIXELS ? 1 : 0);
}

const WINDOW_MS = 1000;
/** 한 구간(움직임 1초)에서 건너뛴 장면이 이 비율을 넘으면 '끊긴 구간'. */
export const BAD_SHARE = 0.15;
/** 한 번의 긴 멈춤(그림 불러오기 등)은 세 장면까지만 센다. 덜 그려서 고칠 수 있는 것은 계속되는 끊김이다. */
const HITCH_CAP = 3;

export class FrameGovernor {
  private time = 0;
  private frames = 0;
  private missed = 0;
  private skip = 0;
  private recent: boolean[] = [];
  private gaps: number[] = [];
  private hz = 0;
  tier: Tier;

  constructor(tier: Tier = 0) {
    this.tier = tier;
  }

  /** 움직이는 동안의 장면 간격(ms)을 하나씩 넣는다. 단계를 내려야 하면 새 단계를, 아니면 null. */
  sample(dt: number): Tier | null {
    if (!(dt > 0) || dt >= 1000 || !Number.isFinite(dt)) return null; // 멈춤, 숨긴 탭
    if (this.gaps.length < 240) {
      this.gaps.push(dt);
      if (this.gaps.length % 30 === 0) this.hz = refreshHz(this.gaps) ?? this.hz;
    }
    const interval = 1000 / targetFps(this.hz);
    this.time += dt;
    this.frames += 1;
    this.missed += Math.min(HITCH_CAP, Math.max(0, Math.round(dt / interval) - 1));
    if (this.time < WINDOW_MS) return null;
    const bad = this.missed / (this.frames + this.missed) >= BAD_SHARE;
    this.time = this.frames = this.missed = 0;
    if (this.skip) {
      this.skip -= 1; // 단계를 바꾼 바로 다음 구간은 바뀌는 중이라 세지 않는다
      return null;
    }
    this.recent.push(bad);
    if (this.recent.length > 3) this.recent.shift();
    if (this.tier >= TIER_MAX || this.recent.filter(Boolean).length < 2) return null;
    this.tier = (this.tier + 1) as Tier;
    this.recent = [];
    this.skip = 1;
    return this.tier;
  }

  /** 사용자가 단추로 되돌렸을 때. */
  reset(tier: Tier) {
    this.tier = tier;
    this.time = this.frames = this.missed = this.skip = 0;
    this.recent = [];
  }
}
