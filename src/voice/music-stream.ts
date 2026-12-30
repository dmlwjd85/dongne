/**
 * 배경음악을 열 초씩 풀어 가며 이음매 없이 반복해 튼다.
 *
 * 2분 20초짜리 곡을 통째로 풀면 메모리를 54MB 차지하고, 푸는 동안 효과음과 안내 음성이 그 뒤에서 기다린다.
 * 램 4GB 기기에서는 그 때문에 첫 소리들이 늦거나 아예 빠졌다. MP3는 26분의 1초쯤 되는 토막(프레임)의 묶음이라
 * 토막이 모두 같은 크기면 아무 데서나 잘라 풀 수 있다. 앞 토막 몇 개를 덧붙여 풀고 그만큼 건너뛰면 통째로 푼 것과 같은 소리가 된다.
 */
export interface Score {
  bytes: Uint8Array;
  /** 첫 소리 토막의 자리와 토막 하나의 바이트 수 */
  start: number;
  size: number;
  /** 토막 수, 앞에서 버릴 표본 수, 곡의 표본 수, 1초의 표본 수 */
  frames: number;
  skip: number;
  length: number;
  rate: number;
}
const SAMPLES = 1152;
const KBPS = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320];
const RATES = [44100, 48000, 32000];

/** MP3의 짜임새를 읽는다. 토막 크기가 일정하지 않거나 길이 정보가 없으면 null (통째로 푼다) */
export function readScore(bytes: Uint8Array): Score | null {
  let at = 0;
  if (bytes[0] === 0x49 && bytes[1] === 0x44 && bytes[2] === 0x33) {
    at = 10 + ((bytes[6] << 21) | (bytes[7] << 14) | (bytes[8] << 7) | bytes[9]);
  }
  const [a, b, c] = bytes.subarray(at, at + 3);
  if (a !== 0xff || (b & 0xfe) !== 0xfa) return null; // MPEG-1 Layer III
  const kbps = KBPS[c >> 4], rate = RATES[(c >> 2) & 3];
  const size = (144000 * kbps) / rate;
  if (!kbps || !rate || !Number.isInteger(size)) return null;
  const word = (i: number) => String.fromCharCode(...bytes.subarray(i, i + 4));
  const info = at + 36; // 스테레오의 곁 정보 32바이트 뒤
  if (word(info) !== 'Info' || (bytes[info + 7] & 15) !== 15) return null; // Info는 토막 크기가 일정하다는 뜻이다
  const tail = info + 8 + 4 + 4 + 100 + 4 + 21;
  const delay = (bytes[tail] << 4) | (bytes[tail + 1] >> 4), pad = ((bytes[tail + 1] & 15) << 8) | bytes[tail + 2];
  const start = at + size, frames = Math.floor((bytes.length - start) / size);
  return { bytes, start, size, frames, skip: delay + 529, length: frames * SAMPLES - delay - pad, rate };
}

/** 소리의 [from, to) 표본을 풀 수 있는 조각과, 푼 것에서 건너뛸 표본 수. 앞의 토막 열 개는 소리가 이어지도록 덧붙인다 */
export function cutScore(s: Score, from: number, to: number): { bytes: ArrayBuffer; skip: number } {
  const first = Math.max(0, Math.floor((from + s.skip) / SAMPLES) - 10);
  const last = Math.min(s.frames, Math.ceil((to + s.skip) / SAMPLES) + 2);
  return { bytes: s.bytes.slice(s.start + first * s.size, s.start + last * s.size).buffer as ArrayBuffer, skip: from + s.skip - first * SAMPLES };
}

const PIECE_SECONDS = 10;
export class MusicStream {
  private live = new Set<AudioBufferSourceNode>();
  private stopped = false;
  private at = 0; // 다음 조각의 첫 표본
  private when = 0; // 다음 조각을 틀 시각

  constructor(private ctx: AudioContext, private out: AudioNode, private score: Score) {}

  /** 두 조각을 걸어 두고, 하나가 끝날 때마다 다음 것을 푼다. 풀지 못하면 false */
  async play(): Promise<boolean> {
    return (await this.next()) && (await this.next());
  }
  stop(): void {
    this.stopped = true;
    for (const node of this.live) {
      node.onended = null;
      try { node.stop(); } catch { /* 이미 끝남 */ }
      node.disconnect();
    }
    this.live.clear();
  }

  private async next(): Promise<boolean> {
    const { score, ctx } = this, from = this.at, to = Math.min(score.length, from + PIECE_SECONDS * score.rate);
    this.at = to === score.length ? 0 : to;
    const { bytes, skip } = cutScore(score, from, to);
    const buffer = await ctx.decodeAudioData(bytes).catch(() => null);
    if (this.stopped) return true;
    if (!buffer) return false;
    const node = ctx.createBufferSource();
    node.buffer = buffer;
    node.connect(this.out);
    // 푸는 일이 밀려 제때를 놓쳤으면 바로 이어서 튼다
    this.when = Math.max(this.when, ctx.currentTime + 0.02);
    node.start(this.when, skip / score.rate, (to - from) / score.rate);
    this.when += (to - from) / score.rate;
    node.onended = () => {
      node.disconnect();
      this.live.delete(node);
      void this.next();
    };
    this.live.add(node);
    return true;
  }
}
