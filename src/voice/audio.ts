import { oldSeat } from '../packs/seats';
import { nationSay } from '../packs/nation';
import { NATION } from '../packs/nationList';
import LINES from './lines.json';
import { MusicStream, readScore } from './music-stream';

/**
 * 더빙 음성 + 배경음악. Web Audio 하나로 튼다(아이폰도 첫 터치 뒤에는 막히지 않게).
 * - 안내원: public/voice/g/<글의 지문>.mp3 (Qwen3-TTS, scripts/guide-lines.mjs 로 녹음할 글을 뽑는다)
 * - 캐릭터: public/voice/<이름>.mp3 (일레븐랩스, scripts/make-voices.mjs 로 만든다)
 * - 음악: public/bgm/main.mp3 (제미나이로 작곡, 이음매 없이 반복)
 * 파일이 아직 없으면 조용히 넘어간다. 어떤 파일이 있는지는 빌드할 때 __AUDIO__ 로 받는다(없는 파일을 요청해 404가 나지 않게).
 */

/** 대사 등급: 땅·명소·한옥(조선)·아파트(근대)·신도시(현대)·흥정 */
export type Grade = 'land' | 'spot' | 'hanok' | 'apt' | 'newtown' | 'trade';
const GRADE_BY_LEVEL: Grade[] = ['land', 'hanok', 'apt', 'newtown'];

interface Line {
  tag?: string;
  text: string;
}
const GUIDE = LINES.guide as Record<string, Line>;
const CHARS = LINES.chars as Record<string, Record<Grade, Line>>;

/** 구매 연출 → 대사 등급. 흥정으로 샀으면 trade, 명소는 spot, 나머지는 건물 단계 */
export function gradeOf(how: string, kind: string, level: number): Grade {
  if (how === 'trade') return 'trade';
  if (kind === 'spot') return 'spot';
  return GRADE_BY_LEVEL[Math.max(0, Math.min(3, level))];
}

/** 칸 도착 안내 (안내원) */
export function arriveLine(tile: number): { key: string; text: string } | null {
  if(tile===13)return guideLine('dj-steel');
  tile=oldSeat('dangjin',tile);
  if(tile>13)tile-=1;
  const l = GUIDE[`arrive-${tile}`];
  return l ? { key: `arrive-${tile}`, text: l.text } : null;
}

// 충남 기존 녹음의 번호는 변경하지 않는다.
export function chungnamArrival(tile:number) {
  if(tile===13)return guideLine('cn-seohae');
  tile=oldSeat('chungnam',tile);
  return guideLine(`cn-arrive-${tile>13?tile-1:tile}`);
}

/** 판마다 다른 도착 안내. voice는 PACK_UI의 음성 머리말이다. 찬스 칸은 모두 2번 말을 쓴다 */
export function arrivalOf(voice: string | null, kind: string | undefined, tile: number) {
  if (voice === null) return null;
  return voice === '' ? arriveLine(tile) : voice === 'cn-' ? chungnamArrival(tile) : guideLine(`${voice}arrive-${kind === 'chance' ? 2 : tile}`);
}

/**
 * 글의 지문(7자). 안내원 녹음의 파일 이름이다.
 * 같은 말을 하는 판끼리 파일 하나를 나눠 쓰고, 글을 고치면 지문이 달라져 옛말을 하는 녹음이 저절로 빠진다.
 */
export function voiceMark(text: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193) >>> 0;
  return h.toString(36).padStart(7, '0');
}

/** 안내원의 그 밖의 멘트 (막판 대축제·승리 경고) */
export function guideLine(key: string): { key: string; text: string } | null {
  const l = GUIDE[key];
  if (l) return { key, text: l.text };
  const city = NATION[key.slice(0, key.indexOf('-'))]?.city;
  const text = city ? nationSay(city, key) : undefined;
  return text ? { key, text } : null;
}

/** 내 캐릭터의 구매 대사 */
export function buyLine(char: string | undefined, grade: Grade): { key: string; text: string } | null {
  const l = char ? CHARS[char]?.[grade] : undefined;
  return l ? { key: `${char}-${grade}`, text: l.text } : null;
}

const VOICE_KEY = 'dongne-voice';
const BGM_KEY = 'dongne-bgm';
const read = (k: string) => {
  try {
    return localStorage.getItem(k);
  } catch {
    return null;
  }
};
const write = (k: string, v: string) => {
  try {
    localStorage.setItem(k, v);
  } catch {
    /* */
  }
};

const BGM_VOL = 0.32;
const BGM_DUCK = 0.1;
// Quiet lead-ins measured on the shipped MP3s, in seconds. Start just before
// the attack so the first audible impact follows the painted frame closely.
const START_OFFSET: Record<string, number> = { roll: .054, stamp: .048, step: .043, coin: .11, bankrupt: .021, drum: .02, sweep: .012 };
/** 풀어서 들고 있을 음성 수. 한 마디가 0.4MB쯤이라 판이 길어질수록 쌓이면 램 4GB 기기가 버거워한다 */
const KEEP_VOICES = 14;

export class AudioMix {
  voiceOn = read(VOICE_KEY) !== 'off';
  bgmOn = read(BGM_KEY) !== 'off';
  private ctx: AudioContext | null = null;
  private bgmGain: GainNode | null = null;
  private voiceGain: GainNode | null = null;
  private fxGain: GainNode | null = null;
  private bufs = new Map<string, Promise<AudioBuffer | null>>();
  private cur: AudioBufferSourceNode | null = null;
  private endCur: (() => void) | null = null;
  private bgmSrc: { stop(): void } | null = null;
  private bgmName = '';
  /** 지금 틀어야 할 곡 (홈 화면은 home, 게임 중은 main. home이 없으면 main) */
  private want = 'main';
  private have: Set<string>;

  constructor(
    private base: string,
    files: readonly string[],
  ) {
    this.have = new Set(files);
    // 손가락으로 누르면 브라우저는 '뗄 때'부터 소리를 허락한다. 누를 때 한 번만 열어 보면 열리지 않은 채로 남는다.
    // 전화가 오거나 화면을 껐다 켜서 소리가 멈춘 뒤에도 다음 터치에 다시 열린다
    const unlock = () => {
      const ctx = this.ensure();
      if (!ctx || ctx.state === 'running' || this.held) return;
      void ctx.resume().then(() => { if (this.bgmOn) void this.startBgm(); }, () => {});
    };
    for (const type of ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown']) {
      addEventListener(type, unlock, { capture: true, passive: true });
    }
  }
  private held = false;

  /** 소리를 내라고 한 뒤 귀에 닿기까지 걸리는 시간(ms). 기기와 스피커마다 다르다 */
  get lag(): number {
    const { baseLatency = 0, outputLatency = 0 } = this.ctx ?? {};
    return Math.min(180, 1000 * (baseLatency + outputLatency)) || 0;
  }

  /** 이 음성 파일이 있나 */
  has(path: string): boolean {
    return this.have.has(path);
  }

  private ensure(): AudioContext | null {
    if (this.ctx) return this.ctx;
    const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext?: typeof AudioContext }).webkitAudioContext;
    if (!AC) return null;
    const ctx = new AC();
    this.ctx = ctx;
    this.bgmGain = ctx.createGain();
    this.bgmGain.gain.value = BGM_VOL;
    this.bgmGain.connect(ctx.destination);
    this.voiceGain = ctx.createGain();
    this.voiceGain.gain.value = 1;
    this.voiceGain.connect(ctx.destination);
    this.fxGain = ctx.createGain();
    this.fxGain.gain.value = 0.7;
    this.fxGain.connect(ctx.destination);
    return ctx;
  }

  private load(path: string): Promise<AudioBuffer | null> {
    if (!this.has(path)) return Promise.resolve(null);
    let p = this.bufs.get(path);
    if (p && path.startsWith('voice/')) { // 최근에 쓴 음성을 뒤로
      this.bufs.delete(path);
      this.bufs.set(path, p);
    }
    if (!p) {
      const ctx = this.ensure();
      if (!ctx) return Promise.resolve(null);
      const controller = new AbortController();
      let timer: ReturnType<typeof setTimeout>;
      // Aborting fetch alone cannot release a stuck decodeAudioData call.
      // 기다리는 쪽은 저마다 짧은 기한을 둔다(fx 0.14초, 음성 0.45~3초). 여기서 3초 만에 포기하면 판을 펼치느라 바쁜
      // 약한 기기에서 다 받은 소리까지 버리고 1분 동안 소리가 빠진다
      const timeout = new Promise<null>((resolve) => {
        timer = setTimeout(() => {
          resolve(null);
          controller.abort();
        }, 20000);
      });
      const load = fetch(this.base + path, { signal: controller.signal })
        .then(async (r) => r.ok ? ctx.decodeAudioData(await r.arrayBuffer()) : null)
        .catch(() => null);
      p = Promise.race([load, timeout]).finally(() => clearTimeout(timer));
      this.bufs.set(path, p);
      const voices = [...this.bufs.keys()].filter((key) => key.startsWith('voice/'));
      for (const old of voices.slice(0, -KEEP_VOICES)) this.bufs.delete(old);
      // Avoid a retry storm on repeated sound effects, but recover after a transient failure.
      void p.then((buf) => {
        if (!buf) setTimeout(() => this.bufs.delete(path), 8000);
      });
    }
    return p;
  }

  /**
   * 효과음 (public/sfx). 음성과 따로 겹쳐 나도 되는 짧은 소리. '음성' 단추를 끄면 같이 꺼진다.
   * rate: 빠르기(음 높이도 같이), vol: 0~1
   */
  fx(name: string, rate = 1, vol = 1, valid?: () => boolean): void {
    if (!this.voiceOn) return;
    const ctx = this.ensure();
    if (!ctx || ctx.state !== 'running') return;
    const request = performance.now(), epoch = this.vgen;
    void this.load(`sfx/${name}.mp3`).then((buf) => {
      // A late download must not play an old footstep or a closed popup.
      if (!buf || !this.fxGain || ctx.state !== 'running' || !this.voiceOn || epoch !== this.vgen ||
          performance.now() - request > 140 || (valid && !valid())) return;
      const src = ctx.createBufferSource();
      src.buffer = buf;
      src.playbackRate.value = rate;
      const g = ctx.createGain();
      g.gain.value = vol;
      src.connect(g).connect(this.fxGain);
      src.start(0, START_OFFSET[name] ?? 0);
    });
  }

  /** 효과음을 미리 받아 둔다 (첫 소리가 늦지 않게) */
  preloadFx(names: string[]): void {
    for (const n of names) void this.load(`sfx/${n}.mp3`);
  }

  /** 대사 이름 → 녹음 파일. 안내원은 글의 지문으로, 캐릭터는 이름 그대로 찾는다 */
  clip(key: string): string {
    const line = guideLine(key);
    return line ? `voice/g/${voiceMark(line.text)}.mp3` : `voice/${key}.mp3`;
  }

  /** 다음에 쓸 음성을 미리 받아 둔다 */
  preload(key: string): void {
    void this.load(this.clip(key));
  }

  /**
   * 음성 한 마디. 말하는 동안 음악을 줄이고, 끝나면(또는 파일이 없으면) 풀린다.
   * 음성끼리 겹치거나 앞 음성을 끊고 들어가지 않는다: 누가 말하는 중이면 기다렸다가 이어서 말한다.
   * 기다리는 줄은 하나만 둔다. 그 사이 새 줄이 오면 기다리던 줄은 건너뛴다(화면보다 말이 한참 뒤처지지 않게).
   */
  say(key: string, valid?: () => boolean): Promise<void> {
    if (!this.voiceOn) return Promise.resolve();
    return new Promise<void>((resolve) => {
      if (this.speaking) {
        this.waiting?.done();
        this.waiting = { key, valid, done: resolve };
        return;
      }
      void this.speak(key, valid).then(resolve);
    });
  }

  private speaking = false;
  private waiting: { key: string; valid?: () => boolean; done: () => void } | null = null;

  private async speak(key: string, valid?: () => boolean): Promise<void> {
    this.speaking = true;
    try {
      await this.playOne(key, valid);
    } catch (error) {
      console.warn('음성을 건너뜁니다', error);
    } finally {
      this.speaking = false;
      const w = this.waiting;
      this.waiting = null;
      if (w) void this.speak(w.key, w.valid).then(w.done);
    }
  }

  get revision(): number { return this.vgen; }
  private vgen = 0; // stopVoice 때마다 늘어난다: 불러오는 사이에 멈췄으면 틀지 않는다

  // New-city narration can use the installed Korean voice until a recorded clip ships.
  // A stopped or backgrounded Android speech service must never hold a turn.
  private stopNarration?: () => void;

  private async narrate(text: string): Promise<void> {
    const synth = window.speechSynthesis;
    const voice = synth?.getVoices().find(v => v.localService && /^ko([-_]|$)/i.test(v.lang));
    if (!voice || synth.speaking) return;
    const line = new SpeechSynthesisUtterance(text);
    line.voice = voice;
    line.lang = voice.lang;
    line.rate = 1.08;
    let timer: ReturnType<typeof setTimeout> | undefined;
    this.duck(true);
    try {
      await new Promise<void>(done => {
        line.onend = line.onerror = () => done();
        this.stopNarration = () => { done(); synth.cancel(); };
        timer = setTimeout(this.stopNarration, 5500);
        synth.speak(line);
      });
    } finally {
      clearTimeout(timer);
      line.onend = line.onerror = null;
      this.stopNarration = undefined;
      this.duck(false);
    }
  }

  private async playOne(key: string, valid?: () => boolean): Promise<void> {
    if (!this.voiceOn || (valid && !valid())) return;
    const ctx = this.ensure();
    const path = this.clip(key);
    // Match regional guide lines by purpose so a new pack cannot silently lose narration.
    if (/^[a-z]+-(arrive-[0-9]+|season-[a-z]+)$/.test(key) && GUIDE[key] && !this.has(path)) {
      return this.narrate(GUIDE[key].text);
    }
    const my = this.vgen;
    const loading = this.load(path);
    // The scene preloads its line. A cache miss may finish in the background,
    // but it must not leave a silent screen waiting on a slow connection.
    let deadline: ReturnType<typeof setTimeout> | undefined;
    const buf = await Promise.race([loading, new Promise<null>(resolve => {
      deadline = setTimeout(() => resolve(null), valid ? 450 : 3000);
    })]).finally(() => clearTimeout(deadline));
    if (!ctx || !buf || !this.voiceGain || ctx.state !== 'running' || !this.voiceOn ||
        my !== this.vgen || (valid && !valid())) return;
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.connect(this.voiceGain);
    this.cur = src;
    this.duck(true);
    let timer: ReturnType<typeof setTimeout> | undefined;
    try {
      await new Promise<void>((done) => {
        this.endCur = done;
        src.onended = () => done();
        src.start();
        // Some WebViews suspend the audio context without firing ended.
        timer = setTimeout(() => {
          done();
          try { src.stop(); } catch { /* already stopped */ }
        }, Math.ceil(buf.duration * 1000) + 1200);
      });
    } finally {
      clearTimeout(timer);
      src.onended = null;
      if (this.cur === src) {
        this.cur = null;
        this.endCur = null;
        this.duck(false);
      }
    }
  }

  stopVoice(): void {
    this.vgen += 1;
    this.stopNarration?.();
    const w = this.waiting;
    this.waiting = null;
    w?.done();
    if (this.cur) {
      this.endCur?.();
      this.endCur = null;
      try {
        this.cur.onended = null;
        this.cur.stop();
      } catch {
        /* */
      }
      this.cur = null;
      this.duck(false);
    }
  }

  private duck(on: boolean) {
    if (!this.ctx || !this.bgmGain) return;
    const g = this.bgmGain.gain;
    const t = this.ctx.currentTime;
    g.cancelScheduledValues(t);
    g.setValueAtTime(g.value, t);
    g.linearRampToValueAtTime(this.bgmOn ? (on ? BGM_DUCK : BGM_VOL) : 0, t + (on ? 0.15 : 0.6));
  }

  /** 틀 곡을 바꾼다 (홈 ↔ 게임). 소리가 아직 막혀 있으면 첫 터치 때 이 곡으로 시작한다 */
  setTrack(name: string): void {
    this.want = this.has(`bgm/${name}.mp3`) ? name : 'main';
    if (this.bgmSrc && this.bgmName !== this.want) {
      this.stopBgm();
      void this.startBgm();
    }
  }

  /** 배경음악을 이음매 없이 반복 */
  async startBgm(): Promise<void> {
    const name = this.want;
    if (!this.bgmOn || this.bgmSrc) return;
    const ctx = this.ensure();
    if (!ctx || ctx.state !== 'running') return;
    if (await this.streamBgm(name)) return;
    const buf = await this.load(`bgm/${name}.mp3`);
    // 불러오는 사이 곡이 바뀌었으면 바뀐 곡으로 다시 시작
    if (this.want !== name) return void this.startBgm();
    if (!buf || !this.bgmGain || this.bgmSrc || !this.bgmOn) return;
    const src = ctx.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    src.connect(this.bgmGain);
    src.start();
    this.bgmSrc = src;
    this.bgmName = name;
  }

  private opening = '';
  /** 열 초씩 풀어 가며 튼다(music-stream.ts). 이 방식으로 틀 수 없는 브라우저나 파일이면 false */
  private async streamBgm(name: string): Promise<boolean> {
    // 토막을 잘라 풀었을 때 표본까지 같은 소리가 나는 것은 크롬 계열에서만 확인했다
    if (this.whole || !/Chrome\//.test(navigator.userAgent)) return false;
    if (this.opening === name) return true;
    this.opening = name;
    try {
      const res = await fetch(`${this.base}bgm/${name}.mp3`).catch(() => null);
      const score = res?.ok ? readScore(new Uint8Array(await res.arrayBuffer())) : null;
      if (!score) return !res?.ok; // 못 받았으면 조용히 넘어가고, 짜임새가 다르면 통째로 푼다
      if (this.want !== name || !this.bgmOn || this.bgmSrc || !this.ctx || !this.bgmGain) {
        this.opening = '';
        if (this.want !== name && !this.bgmSrc) void this.startBgm();
        return true;
      }
      const music = new MusicStream(this.ctx, this.bgmGain, score);
      this.bgmSrc = music;
      this.bgmName = name;
      if (await music.play()) return true;
      if (this.bgmSrc === music) this.stopBgm();
      this.whole = true;
      return false;
    } finally {
      if (this.opening === name) this.opening = '';
    }
  }
  private whole = false;

  stopBgm(): void {
    try {
      this.bgmSrc?.stop();
    } catch {
      /* */
    }
    this.bgmSrc = null;
  }

  /** 잠시 멈춤: 음성·음악을 그 자리에서 멈췄다가 이어서 */
  hold(on: boolean): void {
    this.held = on;
    if (!this.ctx) return;
    void (on ? this.ctx.suspend() : this.ctx.resume()).catch(() => {});
  }

  toggleVoice(): boolean {
    this.voiceOn = !this.voiceOn;
    write(VOICE_KEY, this.voiceOn ? 'on' : 'off');
    if (!this.voiceOn) this.stopVoice();
    return this.voiceOn;
  }

  toggleBgm(): boolean {
    this.bgmOn = !this.bgmOn;
    write(BGM_KEY, this.bgmOn ? 'on' : 'off');
    if (this.bgmOn) {
      void this.ctx?.resume();
      void this.startBgm();
    } else this.stopBgm();
    return this.bgmOn;
  }
}
