// 약한 칩에 화소가 많은 화면(4K)에서, 게임이 스스로 그릴 양을 줄이는 조절기.
//
// 4K 화면은 한 장면에 830만 화소를 채운다. 판 그림은 이미 정해진 크기(2048)로만 그리지만,
// 화면에 겹쳐 올리는 층 하나하나(판, 솟은 건물 띠, 배·자동차가 움직이는 배경, 불꽃)는
// 그 화소 수만큼 값을 치른다. 약한 그래픽 칩은 1초에 60장을 채울 때 한두 겹이 한계라서,
// 말이 걷는 동안 배경까지 매번 새로 그리면 장면을 건너뛰게 된다 (2026-12-13 "저사양 칩셋인데 4k").
//
// 그래서 움직임(말 걷기, 화면 이동, 주사위)이 있는 동안 장면 간격을 재고,
// 건너뛴 장면이 계속 많으면 한 단계씩 덜 그린다. 단계는 기기에 저장해 다음에도 쓴다.
//   0단계: 그대로.
//   1단계: 말·주사위·화면이 움직이는 동안 배경 움직임을 세워 두고, 배경은 1초에 30번쯤만 새로 그린다.
//   2단계: 배경 움직임 층을 치우고, 불꽃·먼지 조각도 뺀다. 판, 건물, 말, 화면 이동은 그대로다.
import { refreshHz, targetFps } from './frame-rate';

export type Tier = 0 | 1 | 2;
export const TIER_MAX: Tier = 2;
/** 이만큼(약 600만 화소, 4K급)부터는 화면 한 장을 채우는 일부터 벅차다고 보고 1단계에서 시작한다. */
export const HEAVY_PIXELS = 6_000_000;
/** 1단계에서 배경을 새로 그리는 최소 간격. 60Hz에서는 두 장면에 한 번(1초에 30번)이 된다. */
export const SCENERY_GAP_MS = 28;

/** 기기 화면의 실제 화소 수. */
export const devicePixels = (width: number, height: number, ratio: number) =>
  Math.round(width * (ratio || 1)) * Math.round(height * (ratio || 1));

/** 저장된 단계 글자를 읽는다. 0·1·2가 아니면 null. */
export function tierOf(saved: string | null | undefined): Tier | null {
  return saved === '0' || saved === '1' || saved === '2' ? (Number(saved) as Tier) : null;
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
