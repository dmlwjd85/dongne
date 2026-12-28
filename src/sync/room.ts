import { createGame } from '../engine/engine';
import { newBadge, ticketFor, badgeOwner, validClaim, moveSeat, type Claim, type Ticket } from './ticket';
import { newSeed } from '../engine/rng';
import { MAX_PLAYERS, PAUSE_MS, PLAY_RATE, TURN_LIMITS } from '../engine/rules';
import type { Action, GameState } from '../engine/types';
import { assignChars, isCharId, pickChar } from '../characters';
import type { Net } from './net';
import { Referee, type RefereeOptions } from './referee';

/**
 * 방 데이터: dongneRooms/{4자리 코드} (조선의 거상 rooms/ 와 따로)
 *  hostUid             방장 기기
 *  public              { status, mode, seats, turnLimit, view(JSON), deadline, at } 모두가 읽는다
 *  secret              판 전체(JSON) — 방장만, 새로고침 이어하기용
 *  joinRequests/{uid}  { name, at, char } — 참가 신청 겸 접속 신호(8초마다 at 갱신), 고른 캐릭터. 지우면 나감
 *  actions/{uid}       { n, seq, a(JSON), at } — 내 차례 행동
 */
export const ROOT = 'dongneRooms';
export type RoomMode = 'tv' | 'home';
export type RoomStatus = 'lobby' | 'play' | 'closed';

export interface RoomSeat {
  uid: string;
  name: string;
  bot: boolean;
  badge?: string;
  /** 말 캐릭터 id */
  char?: string;
}

interface Presence { name: string; at: number; char?: string; ready?: number; relay?: boolean; badge?: string; claim?: Claim }

type PauseRequest = { type: 'pause'; on: boolean; version: number };
interface PauseInfo { uid: string; until: number; left: number }

export interface RoomPublic {
  /** Server time for the whole room, even across a referee handoff. */
  pause?: PauseInfo;
  pauseVersion?: number;
  status: RoomStatus;
  mode: RoomMode;
  seats: RoomSeat[];
  turnLimit: number;
  /** AI 자리의 수준 1 부린이 · 2 발품꾼 · 3 집장이 · 4 큰 손 */
  aiLevel?: 1 | 2 | 3 | 4;
  view: string | null;
  deadline: number;
  at: number;
  /** 턴 맞추기: 모든 화면에서 연출이 끝난 판 번호(seq). 이 판부터 다음 행동을 받는다 */
  go?: number;
  /** 어느 판(지역팩)으로 하나: 방장이 방을 만들 때 고른 판. 참가자도 이 판으로 연다 (없으면 옛 방 = 당진편) */
  pack?: string;
  /** 현재 기본 이동만 대신 진행하는 사람 자리 */
  away?: number[];
  /** 교실 화면은 진행 기기가 바뀌어도 관전할 수 있다. */
  displayUid?: string;
  displayBadge?: string;
  returnUntil?: number;
  parked?: boolean;
  origin?: { id: string; uid: string; claim?: Claim };
}

export interface Room {
  readonly kind: 'solo' | 'host' | 'guest';
  readonly mode: RoomMode;
  readonly code: string | null;
  readonly myUid: string;
  status(): RoomStatus;
  seats(): RoomSeat[];
  turnLimit(): number;
  /** 이 방의 판(지역팩 id) */
  pack(): string;
  mySeat(): number | null;
  state(): GameState | null;
  deadline(): number;
  checkpoint?(): Promise<Ticket | null>;
  pauseInfo?(): PauseInfo | undefined;
  setPause?(on: boolean): void;
  /** 연결이 끊긴 자리 */
  away(): number[];
  send(a: Action): string | null;
  /** 이 화면에서 seq 판의 연출이 끝났다 (턴 맞추기) */
  ready(seq: number): void;
  /** seq 판의 연출이 모든 화면에서 끝났나 (끝나야 다음 행동 단추를 보여 준다) */
  isGo(seq: number): boolean;
  watch(cb: () => void): () => void;
  canEdit: boolean;
  addBot(): void;
  removeSeat(uid: string): void;
  setTurnLimit(n: number): void;
  /** 내 말 캐릭터 고르기. 못 고르면 까닭 */
  setChar(id: string): string | null;
  start(): string | null;
  leave(): void;
  /** 역할 전환 때 로컬 리스너만 끊는다. 방이나 참가 기록을 지우지 않는다. */
  detach?(): void;
}

export const BOT_NAMES = ['토리', '모모', '루루', '바바'];
export const NAME_MAX = 6;
const HEARTBEAT_MS = 8_000;
const AWAY_MS = 25_000;
/** 턴 맞추기: 가장 늦은 화면을 이만큼까지만 기다린다 (끊긴 사람 판단 25초와 같게) (끊기거나 아주 느린 기기 때문에 판이 서지 않게) */
export const SYNC_MAX_MS = 25_000;
/**
 * 턴 맞추기: 가장 빠른 화면의 연출이 끝난 뒤, 늦는 화면을 이만큼만 더 기다린다.
 * 느린 기기 하나 때문에 모두가 멈춰 있지 않게 한다. 늦은 화면은 다음 연출을 빠르게 넘겨 따라잡는다(app.js roomLoop).
 */
export const SYNC_GRACE_MS = 4_000;

export function cleanName(name: string): string {
  return name.trim().replace(/\s+/g, ' ').slice(0, NAME_MAX) || '손님';
}

// Public deadlines use server time. Both the referee and decision clock
// compare against their own Date.now(), including after a host handoff.
function localDeadline(net: Net, deadline = 0) {
  return deadline ? deadline - (net.serverOffset?.() ?? 0) : 0;
}

export function isRoomCode(code: string): boolean {
  return /^\d{4}$/.test(code);
}

function cleanLimit(n: number): number {
  return (TURN_LIMITS as readonly number[]).includes(n) ? n : 20;
}

function botSeat(seats: RoomSeat[]): RoomSeat {
  const used = new Set(seats.map((s) => s.name));
  const name = BOT_NAMES.find((n) => !used.has(n)) ?? 'AI';
  return { uid: `bot-${Math.random().toString(36).slice(2, 8)}`, name, bot: true };
}

const TAKEN = '다른 사람이 이미 고른 캐릭터예요.';

function toSeats(seats: RoomSeat[], aiLevel: 1 | 2 | 3 | 4 = 2) {
  return seats.map((s) => ({ id: s.uid, name: s.name, bot: s.bot, ...(s.char ? { char: s.char } : {}), ...(s.bot ? { botLevel: aiLevel } : {}) }));
}

/** 살아 있는 판처럼 연출이 긴 화면에서 AI를 느긋하게 (app.js가 켠다) */
let slow = false;
export function setSlowPace(on: boolean) {
  slow = on;
}

function parse<T>(raw: unknown): T | null {
  if (typeof raw !== 'string') return null;
  try {
    return JSON.parse(raw) as T;
  } catch {
    return null;
  }
}

export function refereeOptions(): RefereeOptions {
  const fast = typeof location !== 'undefined' && new URLSearchParams(location.search).get('fast') === '1';
  return { botDelay: fast ? 40 : slow ? 2400 : 1100, gatedBotDelay: fast ? 40 : slow ? Math.round(700 / PLAY_RATE) : 700, timers: !fast };
}

class Watchers {
  private set = new Set<() => void>();
  add(cb: () => void) {
    this.set.add(cb);
    return () => {
      this.set.delete(cb);
    };
  }
  fire() {
    for (const cb of this.set) cb();
  }
}

// ======================= 혼자 하기 (인터넷 없이) =======================
export class SoloRoom implements Room {
  readonly kind = 'solo';
  readonly mode: RoomMode = 'home';
  readonly code = null;
  readonly myUid = 'me';
  readonly canEdit = true;
  private _seats: RoomSeat[];
  private _limit = 20;
  private ref: Referee | null = null;
  private w = new Watchers();

  constructor(name: string, bots = 3) {
    this._seats = [{ uid: 'me', name: cleanName(name), bot: false }];
    for (let i = 0; i < bots; i += 1) this._seats.push(botSeat(this._seats));
    this._seats = assignChars(this._seats);
  }
  setChar(id: string) {
    if (this.ref) return '이미 시작했어요.';
    const next = pickChar(this._seats, 0, id);
    if (!next) return TAKEN;
    this._seats = next;
    this.w.fire();
    return null;
  }
  status(): RoomStatus {
    return this.ref ? 'play' : 'lobby';
  }
  seats() {
    return this._seats;
  }
  turnLimit() {
    return this._limit;
  }
  pack() {
    return 'dangjin';
  }
  mySeat() {
    return 0;
  }
  state() {
    return this.ref?.state ?? null;
  }
  deadline() {
    return this.ref?.deadline ?? 0;
  }
  away() {
    return [];
  }
  ready() {}
  isGo() {
    return true;
  }
  send(a: Action) {
    if (!this.ref) return '아직 시작하지 않았어요.';
    const r = this.ref.apply(0, a);
    return r.ok ? null : r.error;
  }
  watch(cb: () => void) {
    return this.w.add(cb);
  }
  addBot() {
    if (this.ref || this._seats.length >= MAX_PLAYERS) return;
    this._seats = assignChars([...this._seats, botSeat(this._seats)]);
    this.w.fire();
  }
  removeSeat(uid: string) {
    if (this.ref || uid === 'me') return;
    this._seats = this._seats.filter((s) => s.uid !== uid);
    this.w.fire();
  }
  setTurnLimit(n: number) {
    this._limit = cleanLimit(n);
    this.w.fire();
  }
  start() {
    this._seats = assignChars(this._seats);
    const state = createGame(
      toSeats(this._seats),
      { seed: newSeed(), turnLimit: this._limit },
    );
    this.ref = new Referee(state, () => this.w.fire(), refereeOptions());
    this.w.fire();
    return null;
  }
  leave() {
    this.ref?.stop();
  }
}

// ======================= 방장 =======================
const HOST_KEY = 'dongne-host';
const GUEST_KEY = 'dongne-guest';

export function savedHost(): string | null {
  try {
    return localStorage.getItem(HOST_KEY);
  } catch {
    return null;
  }
}
export function savedGuest(): { code: string; name: string; char?: string } | null {
  try {
    return parse<{ code: string; name: string; char?: string }>(localStorage.getItem(GUEST_KEY));
  } catch {
    return null;
  }
}
function save(key: string, value: string | null) {
  try {
    if (value === null) localStorage.removeItem(key);
    else localStorage.setItem(key, value);
  } catch {
    /* 사생활 보호 모드 */
  }
}

export class HostRoom implements Room {
  readonly kind = 'host';
  readonly canEdit = true;
  private pub: RoomPublic;
  private ref: Referee | null = null;
  private w = new Watchers();
  private stops: (() => void)[] = [];
  private requests: Record<string, Presence> = {};
  private heard = new Map<string, number>();
  private loaded = false;
  private delegate: string | null = null;
  private detached = false;
  private seen = new Map<string, number>();
  private beat: ReturnType<typeof setInterval>;
  /** 턴 맞추기: 이 기기(방장 화면)에서 연출이 끝난 판, 지금 판이 처음 나온 때, 최대 대기 타이머 */
  private pauseTimer?: ReturnType<typeof setTimeout>;
  private myReady = -1;
  private since = { seq: -1, t: 0 };
  private capTimer: ReturnType<typeof setTimeout> | null = null;
  /** 지금 판에서 첫 화면의 연출이 끝난 때 */
  private firstReady = { seq: -1, t: 0 };
  private graceTimer: ReturnType<typeof setTimeout> | null = null;

  private constructor(
    private net: Net,
    readonly code: string,
    pub: RoomPublic,
    state: GameState | null,
  ) {
    this.pub = pub;
    if (state) {
      this.ref = this.newReferee(state, localDeadline(net, pub.deadline));
      if (pub.pause) {
        this.ref.freeze();
        this.armPause();
      }
      this.startSync(state);
    }
    this.stops.push(net.on(`${this.path}/joinRequests`, (v) => this.onRequests(v)));
    this.stops.push(net.on(`${this.path}/actions`, (v) => this.onActions(v)));
    // 끊긴 화면을 제외하고 연출 완료 여부를 다시 확인한다
    this.beat = setInterval(() => {
      this.presenceChanged();
    }, HEARTBEAT_MS);
  }

  private newReferee(state: GameState, resumeDeadline = 0) {
    return new Referee(state, () => this.onGame(),
      { ...refereeOptions(), away: i => this.isAway(i), gate: (seq) => (this.pub.go ?? -1) >= seq }, resumeDeadline);
  }

  get mode() {
    return this.pub.mode;
  }
  get myUid() {
    return this.net.uid;
  }
  private get path() {
    return `${ROOT}/${this.code}`;
  }

  static async create(net: Net, mode: RoomMode, hostName: string, turnLimit: number, aiLevel: 1 | 2 | 3 | 4 = 2, pack = 'dangjin'): Promise<HostRoom> {
    let code = '';
    for (let i = 0; i < 10 && !code; i += 1) {
      const tryCode = String(Math.floor(1000 + Math.random() * 9000));
      const owner = await net.get(`${ROOT}/${tryCode}/hostUid`).catch(() => 'x');
      if (owner) continue;
      try {
        await net.set(`${ROOT}/${tryCode}/hostUid`, net.uid);
        code = tryCode;
      } catch {
        /* 남의 방이면 규칙이 막는다 → 다른 번호 */
      }
    }
    if (!code) throw new Error('방 번호를 못 정했어요. 다시 해 주세요.');
    const identity = await newBadge();
    const seats: RoomSeat[] = mode === 'home' ? assignChars([{ uid: net.uid, name: cleanName(hostName), bot: false, ...identity }]) : [];
    const pub: RoomPublic = { status: 'lobby', mode, seats, turnLimit: cleanLimit(turnLimit), aiLevel, view: null, deadline: 0, at: Date.now(), pack, ...(mode === 'tv' ? { displayUid: net.uid, ...(identity.badge ? {displayBadge:identity.badge} : {}) } : {}) };
    const room = new HostRoom(net, code, pub, null);
    await room.publish();
    save(HOST_KEY, code);
    return room;
  }

  /** 방장 기기가 새로고침했을 때 판을 되살린다 */
  static async resume(net: Net, code: string): Promise<HostRoom | null> {
    const owner = await net.get(`${ROOT}/${code}/hostUid`).catch(() => null);
    if (owner !== net.uid) return null;
    const pub = (await net.get(`${ROOT}/${code}/public`).catch(() => null)) as RoomPublic | null;
    if (!pub || pub.status === 'closed') return null;
    // The published state is the last committed decision seen by all peers.
    // Never restore a hidden write ahead of its public deadline or replay an old action.
    const state = parse<GameState>(pub.view) ?? parse<GameState>(await net.get(`${ROOT}/${code}/secret`).catch(() => null));
    if (pub.status === 'play' && !state) return null;
    const fixed: RoomPublic = { ...pub, seats: Array.isArray(pub.seats) ? pub.seats : [] };
    // A promoted guest no longer sends guest heartbeats. Do not leave a
    // stale one for the next referee if this device also loses its connection.
    if (pub.status === 'play') await net.remove(`${ROOT}/${code}/joinRequests/${net.uid}`);
    const room = new HostRoom(net, code, fixed, pub.status === 'play' ? state : null);
    if (fixed.pause) room.prepareReturn();
    save(HOST_KEY, code);
    return room;
  }

  status() {
    return this.pub.status;
  }
  seats() {
    return this.pub.seats;
  }
  turnLimit() {
    return this.pub.turnLimit;
  }
  pack() {
    return this.pub.pack ?? 'dangjin';
  }
  mySeat() {
    const i = this.pub.seats.findIndex((s) => s.uid === this.net.uid);
    return i >= 0 ? i : null;
  }
  state() {
    return this.ref?.state ?? null;
  }
  deadline() {
    return this.ref?.deadline ?? 0;
  }
  away() {
    return this.pub.seats.map((_, i) => i).filter((i) => this.isAway(i));
  }
  pauseInfo() {
    const pause = this.pub.pause;
    return pause && { ...pause, until: localDeadline(this.net, pause.until) };
  }

  private offlineReady?: Promise<void>;
  // Keep the original owner locked. A closed referee leaves a read-only
  // snapshot. Returning players elect one new referee from that exact board.
  private prepareReturn() {
    if (!this.pub.returnUntil || !this.net.whenOffline) return;
    this.delegate = null;
    this.offlineReady = Promise.all([
      this.net.cancelOffline?.(this.path + '/hostUid'),
      this.net.whenOffline(this.path + '/public/parked', true),
    ]).then(() => {});
    void this.offlineReady.catch(() => {});
  }
  async checkpoint() {
    await this.offlineReady;
    return ticketFor(this.pub, this.myUid, this.code);
  }
  private cancelReturn() {
    if (!this.offlineReady) return;
    this.offlineReady = undefined;
    void this.net.cancelOffline?.(this.path + '/public/parked').catch(() => {});
  }

  private armPause() {
    clearTimeout(this.pauseTimer);
    const pause = this.pauseInfo();
    if (pause) this.pauseTimer = setTimeout(() => this.setPause(false), Math.max(0, pause.until - Date.now()));
  }

  setPause(on: boolean) {
    this.changePause(on, this.net.uid);
  }

  private changePause(on: boolean, uid: string) {
    const current = this.pub.pause;
    if (this.detached || !this.ref || this.ref.state.winner || this.pub.status !== 'play' || on === !!current) return;
    if (current && uid !== current.uid && uid !== this.net.uid) return;
    this.pub.pauseVersion = (this.pub.pauseVersion ?? 0) + 1;
    if (current) {
      this.cancelReturn();
      delete this.pub.pause;
      this.ref.thaw(current.left);
      // When paused during animation, give clients time to finish on resume.
      if (!this.isGo(this.ref.state.seq)) {
        this.since.seq = this.firstReady.seq = -1;
        this.startSync(this.ref.state);
        this.checkGo();
      }
    } else {
      this.pub.pause = { uid, until: Date.now() + (this.net.serverOffset?.() ?? 0) + PAUSE_MS, left: this.ref.freeze() };
      if (this.pub.displayBadge || this.pub.seats.some(s => s.badge)) {
        this.pub.returnUntil = this.pub.pause.until;
        this.prepareReturn();
      }
    }
    this.armPause();
    void this.publish();
  }

  private isAway(seat: number): boolean {
    const s = this.pub.seats[seat];
    if (!this.loaded || !s || s.bot || s.uid === this.net.uid) return false;
    const seen = this.heard.get(s.uid);
    return seen === undefined || Date.now() - seen > AWAY_MS;
  }
  watch(cb: () => void) {
    return this.w.add(cb);
  }
  ready(seq: number) {
    if (seq <= this.myReady) return;
    this.myReady = seq;
    this.checkGo();
  }
  isGo(seq: number) {
    return (this.pub.go ?? -1) >= seq;
  }
  /** 모든 화면(방장 화면 + 끊기지 않은 사람 참가자)에서 지금 판의 연출이 끝났으면 다음 행동을 연다 */
  private checkGo() {
    const s = this.ref?.state;
    if (this.detached || this.pub.pause || !s || this.pub.status !== 'play' || (this.pub.go ?? -1) >= s.seq) return;
    const done = this.myReady >= s.seq && this.pub.seats.every((seat, i) => {
      if (seat.bot || seat.uid === this.net.uid || this.isAway(i)) return true;
      return Number(this.requests[seat.uid]?.ready ?? -1) >= s.seq;
    });
    const late = this.since.seq === s.seq && Date.now() - this.since.t >= SYNC_MAX_MS;
    // 한 화면이라도 끝났으면 그때부터 잠깐만 더 기다린다: 판의 빠르기는 보통 기기에 맞춘다
    const any = this.myReady >= s.seq || this.pub.seats.some((seat) => !seat.bot && Number(this.requests[seat.uid]?.ready ?? -1) >= s.seq);
    if (any && this.firstReady.seq !== s.seq) {
      this.firstReady = { seq: s.seq, t: Date.now() };
      if (this.graceTimer) clearTimeout(this.graceTimer);
      this.graceTimer = setTimeout(() => this.checkGo(), SYNC_GRACE_MS + 30);
    }
    const waited = this.firstReady.seq === s.seq && Date.now() - this.firstReady.t >= SYNC_GRACE_MS;
    if (!done && !late && !waited) return;
    this.pub.go = s.seq;
    this.ref?.refresh(); // 이제 AI가 두고, 사람 차례 시간이 흐른다
    void this.publish();
  }
  send(a: Action) {
    const me = this.mySeat();
    if (!this.ref || me === null) return '참가자가 아니에요.';
    const r = this.ref.apply(me, a);
    return r.ok ? null : r.error;
  }
  addBot() {
    if (this.pub.status !== 'lobby' || this.pub.seats.length >= MAX_PLAYERS) return;
    this.pub.seats = assignChars([...this.pub.seats, botSeat(this.pub.seats)]);
    void this.publish();
  }
  setChar(id: string) {
    const me = this.mySeat();
    if (me === null) return '참가자가 아니에요.';
    if (this.pub.status !== 'lobby') return '이미 시작했어요.';
    const next = pickChar(this.pub.seats, me, id);
    if (!next) return TAKEN;
    this.pub.seats = next;
    void this.publish();
    return null;
  }
  removeSeat(uid: string) {
    if (this.pub.status !== 'lobby' || uid === this.net.uid) return;
    this.pub.seats = this.pub.seats.filter((s) => s.uid !== uid);
    if (!uid.startsWith('bot-')) void this.net.remove(`${this.path}/joinRequests/${uid}`);
    void this.publish();
  }
  setTurnLimit(n: number) {
    if (this.pub.status !== 'lobby') return;
    this.pub.turnLimit = cleanLimit(n);
    void this.publish();
  }
  setAiLevel(n: 1 | 2 | 3 | 4) {
    if (this.pub.status !== 'lobby') return;
    this.pub.aiLevel = n;
    void this.publish();
  }
  start() {
    if (this.pub.seats.length < 1) return '한 명 이상 있어야 시작해요.';
    // 빈자리는 AI가 채운다 (교실 모드에서 학생이 1명뿐이어도 판이 돌게 최소 2자리)
    while (this.pub.seats.length < 2) this.pub.seats = [...this.pub.seats, botSeat(this.pub.seats)];
    this.pub.seats = assignChars(this.pub.seats);
    const state = createGame(
      toSeats(this.pub.seats, this.pub.aiLevel ?? 2),
      { seed: newSeed(), turnLimit: this.pub.turnLimit, pack: this.pub.pack ?? 'dangjin' },
    );
    this.pub.status = 'play';
    this.pub.go = -1; // 턴 맞추기를 쓰는 방장 화면이라는 표시 (참가자는 go를 보고 기다린다)
    if (this.ref) this.ref.reset(state);
    else this.ref = this.newReferee(state);
    this.onGame();
    return null;
  }
  detach() {
    this.detached = true;
    this.ref?.stop();
    clearTimeout(this.pauseTimer);
    clearInterval(this.beat);
    if (this.capTimer) clearTimeout(this.capTimer);
    if (this.graceTimer) clearTimeout(this.graceTimer);
    for (const s of this.stops) s();
  }
  leave() {
    if (this.detached) return;
    this.cancelReturn();
    if (this.delegate) void this.net.cancelOffline?.(`${this.path}/hostUid`).catch(() => {});
    this.detach();
    if (this.pub.pause && this.pub.returnUntil) {
      // Returning to the title screen while saved is equivalent to closing
      // the tab. Do not destroy the other players' checkpoints.
      void this.net.set(this.path + '/public/parked', true);
    } else {
      this.pub.status = 'closed';
      void this.publish();
    }
    save(HOST_KEY, null);
  }

  private onGame() {
    const s = this.ref?.state;
    if (s) void this.net.set(`${this.path}/secret`, JSON.stringify(s));
    if (s) this.startSync(s);
    void this.publish();
  }

  private startSync(s: GameState) {
    if (s.seq !== this.since.seq) {
      this.since = { seq: s.seq, t: Date.now() };
      if (this.capTimer) clearTimeout(this.capTimer);
      this.capTimer = setTimeout(() => this.checkGo(), SYNC_MAX_MS + 50);
    }
  }

  // Only a currently connected, seated human with the resume protocol can run
  // the referee. Firebase performs the handoff only if the host actually disconnects.
  private delegateIfNeeded() {
    if (!this.loaded || this.detached || !this.net.whenOffline || this.pub.status !== 'play') return;
    if (this.pub.pause && this.pub.returnUntil) return;
    const next = this.ref?.state.winner ? null : this.pub.seats.find((s, i) =>
      !s.bot && s.uid !== this.net.uid && this.requests[s.uid]?.relay === true && !this.isAway(i))?.uid ?? null;
    if (next === this.delegate) return;
    this.delegate = next;
    const key = `${this.path}/hostUid`;
    const operation = next ? this.net.whenOffline(key, next) : this.net.cancelOffline?.(key);
    void operation?.catch(() => {
      // While offline the original host can still resume from the last committed state.
      if (this.delegate === next) this.delegate = null;
    });
  }

  private presenceChanged() {
    if (this.detached || this.pub.status !== 'play') return;
    this.ref?.refresh();
    this.checkGo();
    if (String(this.pub.away ?? []) !== String(this.away())) void this.publish();
    else this.delegateIfNeeded();
  }

  private async publish() {
    this.pub.away = this.away();
    this.delegateIfNeeded();
    this.pub.at = Date.now();
    this.pub.view = this.ref ? JSON.stringify(this.ref.state) : null;
    this.pub.deadline = this.ref?.deadline ? this.ref.deadline + (this.net.serverOffset?.() ?? 0) : 0;
    await this.net.set(`${this.path}/public`, this.pub);
    this.w.fire();
  }

  private async acceptReturn(uid: string, claim: Claim) {
    if (!this.pub.returnUntil || this.pub.returnUntil <= Date.now() + (this.net.serverOffset?.() ?? 0)) return;
    if (!await validClaim(this.pub, claim, this.code, uid)) return;
    const old = badgeOwner(this.pub, claim.badge);
    if (!old || this.detached || this.pub.status !== 'play' || old === this.myUid || uid === this.myUid ||
        this.requests[uid]?.claim?.sig !== claim.sig || this.pub.returnUntil !== claim.stamp ||
        this.pub.seats.some(s => s.uid === uid) || this.pub.displayUid === uid) return;
    moveSeat(this.pub, old, uid);
    await this.publish();
  }

  private onRequests(v: unknown) {
    this.loaded = true;
    const nextRequests = (v && typeof v === 'object' ? v : {}) as Record<string, Presence>;
    // Measure silence on this device. A tablet with a slow wall clock is not offline.
    for (const uid of this.heard.keys()) if (!nextRequests[uid]?.at) this.heard.delete(uid);
    for (const [uid, r] of Object.entries(nextRequests)) {
      if (this.pub.status === 'play' && r?.claim && r.claim.sig !== this.requests[uid]?.claim?.sig)
        void this.acceptReturn(uid, r.claim).catch(() => {});
      if (r?.at && r.at !== this.requests[uid]?.at) this.heard.set(uid, Date.now());
    }
    this.requests = nextRequests;
    if (this.pub.status === 'lobby') {
      let changed = false;
      for (const [uid, r] of Object.entries(this.requests)) {
        if (uid === this.net.uid || this.pub.seats.some((s) => s.uid === uid)) continue;
        if (this.pub.seats.length >= MAX_PLAYERS) break;
        this.pub.seats = [...this.pub.seats, { uid, name: cleanName(String(r?.name ?? '')), bot: false }];
        changed = true;
      }
      // 참가자가 고른 캐릭터를 반영한다 (이미 다른 사람이 가진 것이면 무시)
      for (const [uid, r] of Object.entries(this.requests)) {
        const i = this.pub.seats.findIndex((s) => s.uid === uid);
        if (i >= 0 && typeof r?.badge === 'string' && r.badge.length === 88 &&
            !badgeOwner(this.pub,r.badge) && uid !== this.myUid) {
          this.pub.seats[i].badge = r.badge;
          changed = true;
        }
        if (i < 0 || !isCharId(r?.char) || this.pub.seats[i].char === r.char) continue;
        const next = pickChar(this.pub.seats, i, r.char);
        if (next) {
          this.pub.seats = next;
          changed = true;
        }
      }
      const left = this.pub.seats.filter((s) => !s.bot && s.uid !== this.net.uid && !this.requests[s.uid]);
      if (left.length) {
        this.pub.seats = this.pub.seats.filter((s) => !left.includes(s));
        changed = true;
      }
      const fixed = assignChars(this.pub.seats);
      if (fixed.some((s, i) => s.char !== this.pub.seats[i].char)) {
        this.pub.seats = fixed;
        changed = true;
      }
      if (changed) void this.publish();
    } else {
      this.presenceChanged();
    }
    this.w.fire();
  }

  private onActions(v: unknown) {
    if (!this.ref || !v || typeof v !== 'object') return;
    for (const [uid, raw] of Object.entries(v as Record<string, { n: number; seq?: number; a: string }>)) {
      const n = Number(raw?.n) || 0;
      if ((this.seen.get(uid) ?? 0) >= n) continue;
      this.seen.set(uid, n);
      const seat = this.pub.seats.findIndex((s) => s.uid === uid);
      const a = parse<Action | PauseRequest>(raw?.a);
      // 재접속·지연·재전송된 버튼 입력은 다음 선택에 적용하지 않는다.
      if (seat < 0 || !a || raw.seq !== this.ref.state.seq || this.isAway(seat)) continue;
      if (a.type === 'pause') {
        // The last action remains in Firebase. Never replay a completed pause.
        if (a.version === (this.pub.pauseVersion ?? 0) && typeof a.on === 'boolean') this.changePause(a.on, uid);
      } else this.ref.apply(seat, a);
    }
  }
}

// ======================= 참가자 =======================
export class GuestRoom implements Room {
  readonly kind = 'guest';
  readonly canEdit = false;
  private pub: RoomPublic | null = null;
  private view: GameState | null = null;
  private w = new Watchers();
  private stops: (() => void)[] = [];
  private n = 0;
  private online = true;
  private detached = false;
  private beat: ReturnType<typeof setInterval>;
  /** 내가 고른 캐릭터 (방장이 받아 자리에 적는다) */
  private char: string | undefined;
  /** 턴 맞추기: 이 화면에서 연출이 끝난 판 */
  private readySeq = -1;

  private constructor(
    private net: Net,
    readonly code: string,
    private name: string,
    private identity: {badge?: string},
  ) {
    this.stops.push(
      net.on(`${ROOT}/${code}/public`, (v) => {
        this.pub = (v as RoomPublic) ?? null;
        this.view = parse<GameState>(this.pub?.view);
        this.w.fire();
      }),
    );
    if (net.connection) {
      this.stops.push(net.connection(connected => {
        this.online = connected;
        if (!connected) return;
        // A true network loss, not an idle decision or a folded popup.
        void net.whenOffline?.(`${ROOT}/${code}/joinRequests/${net.uid}/at`, 0).catch(() => {});
        void this.ping();
      }));
    }
    this.beat = setInterval(() => { if (this.online) void this.ping(); }, HEARTBEAT_MS);
  }

  static async join(net: Net, code: string, name: string, char?: string): Promise<GuestRoom> {
    if (!isRoomCode(code)) throw new Error('방 번호는 숫자 4자리예요.');
    const pub = (await net.get(`${ROOT}/${code}/public`).catch(() => null)) as RoomPublic | null;
    if (!pub || pub.status === 'closed') throw new Error('그런 방이 없어요. 번호를 다시 확인해 주세요.');
    const seated = (pub.seats ?? []).some((s) => s.uid === net.uid);
    if (pub.status === 'play' && !seated && pub.displayUid !== net.uid) throw new Error('이미 시작한 방이에요.');
    if (pub.status === 'lobby' && !seated && (pub.seats ?? []).length >= MAX_PLAYERS) throw new Error('방이 꽉 찼어요.');
    const room = new GuestRoom(net, code, cleanName(name), pub.status === 'lobby' ? await newBadge() : {});
    if (!room.pub) {
      room.pub = pub;
      room.view = parse<GameState>(pub.view);
    }
    // 다시 들어오면 이미 앉은 자리의 캐릭터를, 처음이면 저장해 둔 캐릭터를 쓴다
    const mine = (pub.seats ?? []).find((s) => s.uid === net.uid);
    if (mine) room.name = mine.name;
    room.char = isCharId(mine?.char) ? mine.char : isCharId(char) ? char : undefined;
    const last = (await net.get(`${ROOT}/${code}/actions/${net.uid}`).catch(() => null)) as { n: number } | null;
    room.n = Number(last?.n) || 0;
    try { await room.ping(); } catch (e) { room.detach(); throw e; }
    room.remember();
    return room;
  }

  async checkpoint() {
    return ticketFor(this.pub, this.myUid, this.code);
  }
  private remember() {
    save(GUEST_KEY, JSON.stringify({ code: this.code, name: this.name, ...(this.char ? { char: this.char } : {}) }));
  }

  private async ping() {
    if (this.detached) return;
    await this.net.set(`${ROOT}/${this.code}/joinRequests/${this.net.uid}`, { name: this.name, at: Date.now(), relay: true, ...this.identity, ...(this.char ? { char: this.char } : {}), ...(this.readySeq >= 0 ? { ready: this.readySeq } : {}) });
  }

  get mode(): RoomMode {
    return this.pub?.mode ?? 'home';
  }
  get myUid() {
    return this.net.uid;
  }
  status(): RoomStatus {
    return this.pub?.status ?? 'lobby';
  }
  seats() {
    return this.pub?.seats ?? [];
  }
  turnLimit() {
    return this.pub?.turnLimit ?? 20;
  }
  pack() {
    return this.pub?.pack ?? 'dangjin';
  }
  mySeat() {
    const i = this.seats().findIndex((s) => s.uid === this.net.uid);
    return i >= 0 ? i : null;
  }
  state() {
    return this.view;
  }
  deadline() {
    return localDeadline(this.net, this.pub?.deadline);
  }
  away() {
    return this.pub?.away ?? [];
  }
  ready(seq: number) {
    if (seq <= this.readySeq) return;
    this.readySeq = seq;
    void this.ping(); // 바로 알린다 (8초 신호를 기다리지 않고)
  }
  isGo(seq: number) {
    const go = this.pub?.go;
    return go === undefined || go >= seq; // 옛 방장 화면(go 없음)이면 기다리지 않는다
  }
  pauseInfo() {
    const pause = this.pub?.pause;
    return pause && { ...pause, until: localDeadline(this.net, pause.until) };
  }
  setPause(on: boolean) {
    if (this.pub?.pause && this.pub.pause.uid !== this.net.uid) return;
    this.post({ type: 'pause', on, version: this.pub?.pauseVersion ?? 0 });
  }
  send(a: Action) {
    if (this.pub?.pause) return '잠시 멈춘 게임이에요.';
    return this.post(a);
  }
  private post(a: Action | PauseRequest) {
    if (this.detached || !this.online) return '다시 연결하고 있어요.';
    if (this.mySeat() === null) return '참가자가 아니에요.';
    this.n += 1;
    if (!this.view) return '아직 판이 열리지 않았어요.';
    void this.net.set(`${ROOT}/${this.code}/actions/${this.net.uid}`, { n: this.n, seq: this.view.seq, a: JSON.stringify(a), at: Date.now() });
    return null;
  }
  watch(cb: () => void) {
    return this.w.add(cb);
  }
  addBot() {}
  removeSeat() {}
  setTurnLimit() {}
  setChar(id: string) {
    const me = this.mySeat();
    if (me === null) return '참가자가 아니에요.';
    if (this.status() !== 'lobby') return '이미 시작했어요.';
    if (!pickChar(this.seats(), me, id)) return TAKEN;
    this.char = id;
    this.remember();
    void this.ping();
    return null;
  }
  start() {
    return '방장만 시작할 수 있어요.';
  }
  detach() {
    this.detached = true;
    this.online = false;
    clearInterval(this.beat);
    for (const s of this.stops) s();
    void this.net.cancelOffline?.(`${ROOT}/${this.code}/joinRequests/${this.net.uid}/at`).catch(() => {});
  }
  leave() {
    this.detach();
    void this.net.remove(`${ROOT}/${this.code}/joinRequests/${this.net.uid}`);
    save(GUEST_KEY, null);
  }
}
