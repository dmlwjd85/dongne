import { landOffer } from './land-offer';
import { Sfx } from '../audio/sfx';
import { assets, buyCost, baseToll, buildCost, hasGroup, ownedBy, sellValue, tileValue, toll, totalSell, tradeWorthPopup, won, money } from '../engine/engine';
import * as R from '../engine/rules';
import type { Action, GameEvent, GameState, Level, Owned, Pending } from '../engine/types';
import { getPack } from '../packs';
import type { RegionPack } from '../packs/types';
import { getNet } from '../sync/net';
import { GuestRoom, HostRoom, isRoomCode, NAME_MAX, savedGuest, savedHost, SoloRoom, type Room, type RoomMode } from '../sync/room';
import { renderBoard, shortName } from './board';
import { CHARACTERS, charById } from '../characters';
import { cheerFor } from '../cheers';
import {
  FxPrefs,
  ZOOM_DELAY_MS,
  ZOOM_IN_S,
  ZOOM_OUT_S,
  arriveMs,
  bubbleHtml,
  cardHtml,
  cardInfo,
  cheerOf,
  holdsFor,
  intensity,
  layerHtml,
  FOCUS_AT,
  planFx,
  purchaseBanner,
  purchaseMs,
  PURCHASE_FOCUS_Y,
  ZOOM_SCALE,
  zoomCss,
  zoomFor,
  HOLD_MAX_MS,
  type FxPlan,
} from './fx';
import { esc, seatColor } from './text';
import { BUILD, pwa } from '../pwa';

const OPENED_KEY = 'dongne-opened';
/** 처음 열 때 오프닝 장면. 같은 창에서 한 번 봤거나 ?fast 로 열면 바로 홈 */
function firstScreen(): 'opening' | 'home' {
  try {
    if (new URLSearchParams(location.search).has('fast') || sessionStorage.getItem(OPENED_KEY)) return 'home';
  } catch {
    return 'home';
  }
  return 'opening';
}

type Screen = 'opening' | 'home' | 'solo' | 'create' | 'join' | 'room';

const REASON: Record<string, string> = {
  bankrupt: '나머지 모두 파산',
  monopoly: '같은 색 땅 3묶음 독점',
  spots: '명소 7곳 보유',
  turns: '턴 끝 총재산 1등',
};

const PENDING_TEXT: Record<Pending['kind'], string> = {
  roll: '주사위를 굴려요',
  island: '무인도에서 고민 중이에요',
  travel: '여행 갈 곳을 골라요',
  buy: '땅을 살지 고민 중이에요',
  build: '건물을 지을지 고민 중이에요',
  salaryBuild: '월급날 증축을 고민 중이에요',
  saleOffer: '팔 땅을 고르고 있어요',
  saleAsk: '땅을 내놓았어요',
  saleBid: '내놓은 땅을 두고 값을 써내고 있어요',
  tradeOffer: '흥정할지 고민 중이에요',
  tradeOwner: '흥정에 답하는 중이에요',
  tradeBuyer: '되받은 값에 답하는 중이에요',
  festival: '축제를 열 땅을 골라요',
  pickSpot: '갈 명소를 골라요',
  raise: '땅을 팔아 돈을 마련해요',
  skillToll: '필살기를 쓸지 고민 중이에요',
  march: '만세 행진으로 살 땅을 골라요',
  chancePick: '찬스 카드를 골라요',
};

/** 지금 붙잡고 있는 도착·구매 연출 */
interface Focus {
  plan: FxPlan;
  /** 말이 선 사람이 AI(또는 끊겨서 AI가 대신)인가 */
  bot: boolean;
  /** 이 칸에서 고르는 동안 소개 카드를 붙잡아 두나 */
  hold: boolean;
  /** 확대·카드가 실제로 보이는 중인가 (말이 들어간 뒤 잠깐 기다림) */
  live: boolean;
  /** 내가 움직인 말인가 */
  mine: boolean;
  /** 보이기 시작한 시각(ms) */
  liveAt: number;
}

function man(n: number): number {
  return Math.round(n / R.MAN);
}

export class App {
  private screen: Screen = firstScreen();
  private room: Room | null = null;
  private unwatch: (() => void) | null = null;
  private tab: 'board' | 'me' = 'board';
  private err = '';
  private errTimer: ReturnType<typeof setTimeout> | null = null;
  private busy = false;
  private holding = false;
  /** '흥정하기' 버튼으로 흥정 창을 연 판 상태 번호 */
  private tradeOpenSeq = -1;
  private dirty = false;
  private gaugeStart = 0;
  private overlay: string | null = null;
  /** 연출은 처음 그릴 때만 (다시 그릴 때마다 처음부터 깜빡이지 않게) */
  private overlayFresh = false;
  private overlayTimer: ReturnType<typeof setTimeout> | null = null;
  private lastSeq = -1;
  private lastMine = '';
  private sfx = new Sfx(import.meta.env.BASE_URL);
  private pack: RegionPack = getPack('dangjin');
  private prefillCode = '';
  /** 도착·구매 연출 (src/ui/fx.ts) */
  private fxPrefs = new FxPrefs();
  private focus: Focus | null = null;
  private focusTimer: ReturnType<typeof setTimeout> | null = null;
  private focusDelay: ReturnType<typeof setTimeout> | null = null;
  private queuedPlan: FxPlan | null = null;
  /** 좁은 화면: 연출이 끝나면 '내 화면' 탭으로 */
  private tabAfterFocus = false;

  constructor(private root: HTMLElement) {
    const q = new URLSearchParams(location.search);
    const code = q.get('room') ?? '';
    if (isRoomCode(code)) {
      this.prefillCode = code;
      this.screen = 'join';
    }
    root.addEventListener('click', (e) => this.onClick(e));
    root.addEventListener('pointerdown', (e) => this.onDown(e));
    window.addEventListener('pointerup', () => this.onUp());
    window.addEventListener('pointercancel', () => this.onUp());
    setInterval(() => this.tick(), 250);
    this.render();
  }

  // ======================= 그리기 =======================

  private render() {
    if (this.holding) {
      this.dirty = true;
      return;
    }
    this.dirty = false;
    const keep = this.keepInputs();
    const oldBoard = this.root.querySelector<HTMLElement>('.board');
    const oldZoom = oldBoard ? getComputedStyle(oldBoard).transform : '';
    let html = '';
    if (this.screen === 'opening') html = this.openingView();
    else if (this.screen === 'home') html = this.homeView();
    else if (this.screen === 'solo') html = this.soloView();
    else if (this.screen === 'create') html = this.createView();
    else if (this.screen === 'join') html = this.joinView();
    else if (this.room) html = this.room.status() === 'play' && this.room.state() ? this.gameView(this.room) : this.lobbyView(this.room);
    const toast = this.err ? `<div class="toast" role="alert">${esc(this.err)}</div>` : '';
    this.root.innerHTML = html + toast;
    if (this.overlayFresh) this.overlayFresh = false;
    else this.root.querySelectorAll('.overlay').forEach((el) => el.classList.add('still'));
    this.restoreInputs(keep);
    this.applyZoom(oldZoom);
  }

  /** 다시 그려도 입력 중인 값이 지워지지 않게 */
  private keepInputs(): Record<string, string> {
    const out: Record<string, string> = {};
    this.root.querySelectorAll<HTMLInputElement>('input[id]').forEach((el) => {
      out[el.id] = el.type === 'radio' ? (el.checked ? '1' : '') : el.value;
    });
    return out;
  }
  private restoreInputs(v: Record<string, string>) {
    for (const [id, val] of Object.entries(v)) {
      const el = this.root.querySelector<HTMLInputElement>(`#${id}`);
      if (!el || el.dataset.fresh) continue;
      if (el.type === 'radio') el.checked = val === '1';
      else el.value = val;
    }
  }

  private soundBtn() {
    return `<button class="ghost sound" data-act="sound" aria-label="효과음">${this.sfx.on ? '🔊 소리 켬' : '🔇 소리 끔'}</button>`;
  }

  private reduceBtn() {
    const on = this.fxPrefs.reduced;
    return `<button class="ghost sound" data-act="fxReduce" aria-pressed="${on}" aria-label="연출 줄이기">${on ? '✨ 연출 줄임' : '✨ 연출 켬'}</button>`;
  }

  /** 홈 화면의 설치·업데이트 단추가 바뀌면 다시 그린다 */
  refreshHome(): void {
    if (this.screen === 'home') this.render();
  }

  /** 오프닝 장면. 지역팩에 오프닝 그림이 있으면 그것을, 없으면 가운데 지도를 천천히 비춘다 */
  private openingView(): string {
    const art = this.pack.art;
    const img = art ? `${import.meta.env.BASE_URL}${art.opening ?? art.map}` : '';
    return `<main class="opening${art?.opening ? ' has-art' : ''}" data-act="openDone">
      ${img ? `<img class="opening-bg" src="${esc(img)}" alt="" />` : ''}
      <div class="opening-title"><h1>동네방네</h1><p>${esc(this.pack.name)} · 우리 고장 한 바퀴</p></div>
      <button class="opening-go" data-act="openDone">눌러서 시작</button>
    </main>`;
  }

  private iosHintOpen = false;

  private static readonly IC_INSTALL = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 21h14"/></svg>';
  private static readonly IC_UPDATE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg>';

  private appRow(): string {
    const btns: string[] = [];
    if (pwa.canInstall) btns.push(`<button class="chip install" data-act="install">${App.IC_INSTALL}앱으로 설치</button>`);
    else if (pwa.iosHint) btns.push(`<button class="chip install" data-act="iosHint">${App.IC_INSTALL}홈 화면에 추가</button>`);
    const up =
      pwa.update === 'ready'
        ? `<button class="chip install update-ready" data-act="update">${App.IC_UPDATE}새 버전으로 업데이트</button>`
        : `<button class="chip" data-act="update" ${pwa.update === 'checking' ? 'disabled' : ''}>${App.IC_UPDATE}${pwa.update === 'checking' ? '확인 중…' : pwa.update === 'latest' ? '최신 버전이에요' : '업데이트 확인'}</button>`;
    btns.push(up);
    const hint = this.iosHintOpen
      ? `<p class="ios-hint">사파리 아래쪽의 <b>공유 버튼(□↑)</b>을 누르고 <b>홈 화면에 추가</b>를 고르면 앱처럼 쓸 수 있어요.</p>`
      : '';
    return `<div class="app-row">${btns.join('')}<span class="ver">버전 ${esc(BUILD)}</span></div>${hint}`;
  }

  private homeView(): string {
    const host = savedHost();
    const guest = savedGuest();
    const resume = [
      host ? `<button class="wide" data-act="resumeHost" data-code="${esc(host)}">방 ${esc(host)} 다시 열기 (방장)</button>` : '',
      guest ? `<button class="wide" data-act="resumeGuest">방 ${esc(guest.code)} 이어 하기</button>` : '',
    ].join('');
    const base = import.meta.env.BASE_URL;
    const board = this.pack.art?.board;
    return `<main class="home-a">
      <div class="home-art" aria-hidden="true">
        ${board ? `<img class="home-board" src="${esc(base + board)}" alt="" draggable="false" />` : ''}
        <img class="home-char c1" src="${base}chars/sejong-wave.webp" alt="" draggable="false" />
        <img class="home-char c2" src="${base}chars/kimgu-wave.webp" alt="" draggable="false" />
      </div>
      <div class="home-left">
        <span class="home-pack">${esc(this.pack.name)}</span>
        <h1 class="home-title">동네방네</h1>
        <p class="home-sub">우리 동네를 한 바퀴, 주사위 땅따먹기</p>
        <button class="home-solo" data-act="goSolo"><b>혼자 하기</b><small>AI 친구들과 바로 시작</small></button>
        <div class="home-two">
          <button class="home-room" data-act="goCreate"><b>방 만들기</b><small>교실 · 집 모드</small></button>
          <button class="home-room" data-act="goJoin"><b>방 들어가기</b><small>방 번호 4자리</small></button>
        </div>
        ${resume}
        <div class="home-foot">${this.appRow()}<div class="home-toggles">${this.soundBtn()} ${this.reduceBtn()}</div></div>
      </div>
    </main>`;
  }

  private limitPicker(cur: number, act = 'limitPick'): string {
    return `<div class="seg" role="radiogroup" aria-label="턴 수">${R.TURN_LIMITS.map(
      (n) => `<button class="${n === cur ? 'on' : ''}" data-act="${act}" data-n="${n}" aria-pressed="${n === cur}">${n ? `${n}턴` : "끝까지"}</button>`,
    ).join('')}</div>`;
  }

  private formLimit = 20;
  private formBots = 3;
  private formMode: RoomMode = 'tv';

  private soloView(): string {
    return `<main class="screen form">
      <h2>혼자 하기</h2>
      <label>내 이름 <input id="soloName" maxlength="${NAME_MAX}" placeholder="이름" autocomplete="off" /></label>
      <div class="field"><span>AI 수</span><div class="seg">${[1, 2, 3]
        .map((n) => `<button class="${n === this.formBots ? 'on' : ''}" data-act="botsPick" data-n="${n}">${n}명</button>`)
        .join('')}</div></div>
      <div class="field"><span>몇 턴 할까요?</span>${this.limitPicker(this.formLimit)}</div>
      <div class="row"><button data-act="back" class="ghost">뒤로</button><button class="primary" data-act="soloGo">대기실로</button></div>
    </main>`;
  }

  private createView(): string {
    return `<main class="screen form">
      <h2>방 만들기</h2>
      <div class="field"><span>어떻게 할까요?</span><div class="seg big">
        <button class="${this.formMode === 'tv' ? 'on' : ''}" data-act="modePick" data-mode="tv"><b>교실 모드</b><small>이 화면은 큰 화면(판 전체), 학생은 각자 기기로</small></button>
        <button class="${this.formMode === 'home' ? 'on' : ''}" data-act="modePick" data-mode="home"><b>집 모드</b><small>모두 각자 기기에서 판 화면·내 화면을 바꿔 가며</small></button>
      </div></div>
      ${this.formMode === 'home' ? `<label>내 이름 <input id="hostName" maxlength="${NAME_MAX}" placeholder="이름" autocomplete="off" /></label>` : ''}
      <div class="field"><span>몇 턴 할까요?</span>${this.limitPicker(this.formLimit)}</div>
      <div class="row"><button data-act="back" class="ghost">뒤로</button><button class="primary" data-act="create" ${this.busy ? 'disabled' : ''}>${this.busy ? '만드는 중…' : '방 만들기'}</button></div>
    </main>`;
  }

  private joinView(): string {
    return `<main class="screen form">
      <h2>방 들어가기</h2>
      <label>방 번호 <input id="joinCode" inputmode="numeric" maxlength="4" placeholder="1234" value="${esc(this.prefillCode)}" autocomplete="off" /></label>
      <label>내 이름 <input id="joinName" maxlength="${NAME_MAX}" placeholder="이름" value="${esc(savedGuest()?.name ?? '')}" autocomplete="off" /></label>
      <div class="row"><button data-act="back" class="ghost">뒤로</button><button class="primary" data-act="join" ${this.busy ? 'disabled' : ''}>${this.busy ? '들어가는 중…' : '들어가기'}</button></div>
    </main>`;
  }

  private charPicker(room: Room): string {
    const me = room.mySeat();
    if (me === null) return '';
    const seats = room.seats();
    const mine = seats[me]?.char;
    const btns = CHARACTERS.map((c) => {
      const holder = seats.findIndex((s, i) => i !== me && !s.bot && s.char === c.id);
      const taken = holder >= 0;
      return `<button class="charbtn${mine === c.id ? ' on' : ''}" style="--c:${c.color}" data-act="charPick" data-id="${c.id}" ${taken ? 'disabled' : ''} aria-pressed="${mine === c.id}"><i></i><b>${esc(c.name)}</b>${taken ? `<small>${esc(seats[holder].name)} 선택</small>` : mine === c.id ? '<small>내 캐릭터</small>' : ''}</button>`;
    }).join('');
    return `<div class="field chars"><span>내 말 캐릭터</span><div class="charlist">${btns}</div></div>`;
  }

  private lobbyView(room: Room): string {
    const seats = room.seats();
    const isTv = room.mode === 'tv';
    const url = room.code ? `${location.origin}${location.pathname}?room=${room.code}${location.search.includes('local=1') ? '&local=1' : ''}` : '';
    const list = seats
      .map(
        (s, i) => `<li><i class="dot" style="--c:${seatColor(s.char, i)}"></i><span>${esc(s.name)}${s.bot ? ' <em>AI</em>' : ''}${s.uid === room.myUid ? ' <em>나</em>' : ''}${charById(s.char) ? ` <b class="chip" style="--c:${seatColor(s.char, i)}">${esc(charById(s.char)!.name)}</b>` : ''}</span>${
          room.canEdit && s.uid !== room.myUid ? `<button class="ghost small" data-act="remove" data-uid="${esc(s.uid)}">빼기</button>` : ''
        }</li>`,
      )
      .join('');
    const empty = Array.from({ length: Math.max(0, 4 - seats.length) }, () => `<li class="empty"><i class="dot"></i><span>빈자리 (시작하면 AI가 채워요)</span></li>`).join('');
    return `<main class="screen lobby">
      <h2>대기실 <small>${isTv ? '교실 모드' : room.kind === 'solo' ? '혼자 하기' : '집 모드'}</small></h2>
      ${room.code ? `<div class="code"><span>방 번호</span><strong>${esc(room.code)}</strong><small>${esc(url)}</small></div>` : ''}
      ${isTv && room.kind === 'host' ? '<p class="hint">이 화면은 큰 화면이 돼요. 학생들은 각자 기기에서 「방 들어가기」로 방 번호를 넣어요.</p>' : ''}
      <ul class="seats">${list}${empty}</ul>
      ${this.charPicker(room)}
      <div class="field"><span>턴 수</span>${room.canEdit ? this.limitPicker(room.turnLimit(), 'roomLimit') : `<b>${room.turnLimit() ? `${room.turnLimit()}턴` : "끝까지"}</b>`}</div>
      <div class="row">
        <button class="ghost" data-act="leave">나가기</button>
        ${room.canEdit ? `<button data-act="addBot" ${seats.length >= 4 ? 'disabled' : ''}>AI 넣기</button><button class="primary" data-act="start" data-auto="1" ${seats.length < 1 ? 'disabled' : ''}>시작하기</button>` : '<p class="hint">방장이 시작하기를 기다려요…</p>'}
      </div>
    </main>`;
  }

  private gameView(room: Room): string {
    const s = room.state() as GameState;
    const me = room.mySeat();
    const isTvHost = room.mode === 'tv' && room.kind === 'host';
    const isTvGuest = room.mode === 'tv' && room.kind === 'guest';
    // 연출(도착·구매)이 보이는 동안에는 차례 표시(주황 테두리)를 끈다. 연출 칸(금빛·도착 테두리)과 다른 칸에 있으면 헷갈리기 때문
    const fxOn = !!this.focus && this.focus.live;
    const highlight = fxOn ? null : (s.players[s.turn]?.pos ?? null);
    const fx = this.fxView(s, room);
    const dedupe = this.focus && this.focus.live && this.focus.plan.kind === 'arrive' && typeof matchMedia === 'function' && matchMedia('(min-width: 1001px)').matches;
    const board = `<section class="view-board">${this.banner(s)}<div class="board-stage">${renderBoard(this.pack, s, { highlight, away: room.away(), hop: this.hops(s), extra: fx.layer })}</div>${fx.dock}${this.overlay ?? ''}</section>`;
    const corner = `<div class="corner">${this.soundBtn()}${this.reduceBtn()}<button class="ghost small" data-act="leave">${room.kind === 'host' && room.mode === 'tv' ? '방 닫기' : '나가기'}</button></div>`;
    const info = `<aside class="info">${corner}${this.playersView(s, room)}${this.logView(s)}</aside>`;
    const result = s.winner ? this.resultView(s) : '';
    if (isTvHost) {
      return `<main class="game tv">${board}${info}${result}</main>`;
    }
    const mine = me !== null ? this.meView(s, me, room) : '';
    if (isTvGuest) {
      return `<main class="game student"><section class="view-me">${mine}${this.overlay ?? ''}</section>${info}${result}</main>`;
    }
    return `<main class="game home tab-${this.tab}${dedupe ? ' fx-dedupe' : ''}">
      <nav class="tabs"><button class="${this.tab === 'board' ? 'on' : ''}" data-act="tab" data-tab="board">판 화면</button><button class="${this.tab === 'me' ? 'on' : ''}" data-act="tab" data-tab="me">내 화면${me !== null && s.pending?.actor === me ? ' <b class="badge">!</b>' : ''}</button></nav>
      ${board}<section class="view-me">${mine}</section>${info}${result}
    </main>`;
  }

  private banner(s: GameState): string {
    const p = s.pending;
    const turn = s.players[s.turn];
    let text = s.winner ? '판이 끝났어요!' : `${esc(turn.name)}님 차례 · ${p ? PENDING_TEXT[p.kind] : ''}`;
    if (p && (p.kind === 'tradeOwner' || p.kind === 'tradeBuyer')) {
      const buyer = p.kind === 'tradeOwner' ? p.buyer : p.actor;
      text = `<b class="trade">${esc(s.players[buyer].name)}님이 ${esc(this.pack.tiles[p.tile].name)} 흥정 중! ${won(p.price)}</b>`;
    }
    const dice = s.dice ? `<span class="dice">${s.dice.map((d) => `<i>${d}</i>`).join('')}</span>` : '';
    const dl = this.room?.deadline() ?? 0;
    const cd = dl && !s.winner ? `<span class="cd" data-deadline="${dl}"></span>` : '';
    const names = ['둘째', '셋째', '넷째'];
    const bonus =
      s.round === 1 && !s.winner && s.players.length >= 2
        ? `<span class="bonusnote">🎁 뒤 순서 보너스: ${s.players.slice(1).map((_, k) => `${names[k]} +${man(money(s, R.SEAT_BONUS * (k + 1)))}만`).join(' · ')} 원으로 시작해요</span>`
        : '';
    return `<div class="banner"><span class="round">${s.turnLimit ? `${Math.min(s.round, s.turnLimit)} / ${s.turnLimit}턴` : `${s.round}턴 · 끝까지`}</span><span class="what">${text}</span>${dice}${cd}${
      s.taxPool ? `<span class="pool">세금 모은 돈 ${won(s.taxPool)}</span>` : ''
    }${bonus}</div>`;
  }

  private playersView(s: GameState, room: Room): string {
    const away = room.away();
    return `<ol class="players">${s.players
      .map((p, i) => {
        const tags = [
          !p.alive ? '파산' : '',
          p.island ? `무인도 ${p.island}` : '',
          p.travel ? '여행 예약' : '',
          p.skip ? '쉬기' : '',
          p.oneDie ? '주사위 1개' : '',
          p.ticket ? '탈출권' : '',
          p.coupon ? '반값 쿠폰' : '',
          away.includes(i) ? '끊김(AI가 대신)' : '',
        ].filter(Boolean);
        return `<li class="${s.turn === i && !s.winner ? 'cur' : ''}${p.alive ? '' : ' out'}"><i class="dot" style="--c:${seatColor(p.char, i)}"></i><span class="nm">${esc(p.name)}${p.bot ? ' <em>AI</em>' : ''}</span><b>${won(p.cash)}</b><small>총재산 ${won(assets(s, i))} · 땅 ${ownedBy(s, i).length}${s.round === 1 && i > 0 ? ` · 뒤 순서 보너스 +${man(R.SEAT_BONUS * i)}만` : ''}</small>${
          tags.length ? `<span class="tags">${tags.map((t) => `<i>${t}</i>`).join('')}</span>` : ''
        }</li>`;
      })
      .join('')}</ol>`;
  }

  private logView(s: GameState): string {
    return `<ul class="log">${s.log
      .slice(-6)
      .reverse()
      .map((l) => `<li>${esc(l)}</li>`)
      .join('')}</ul>`;
  }

  private meView(s: GameState, me: number, room: Room): string {
    const p = s.players[me];
    const mine = ownedBy(s, me);
    const lands = mine.length
      ? `<ul class="mylands">${mine
          .map((i) => {
            const t = this.pack.tiles[i];
            const o = s.owners[i] as Owned;
            const mono = t.group !== undefined && hasGroup(s, me, t.group) ? ' <em>독점</em>' : '';
            return `<li><i class="sw" style="--c:${t.group !== undefined ? this.pack.groups[t.group].color : '#efe6d6'}"></i>${esc(t.name)} <small>${t.kind === 'spot' ? '명소' : R.LEVEL_NAMES[o.level]}${mono}${s.festival === i ? ' · 축제' : ''}</small><b>통행료 ${won(toll(s, i))}</b></li>`;
          })
          .join('')}</ul>`
      : '<p class="hint">아직 가진 땅이 없어요.</p>';
    const pend = s.pending;
    const myTurn = pend && pend.actor === me && !s.winner;
    const act = myTurn ? this.actionView(s, me, pend) : `<div class="wait">${s.winner ? '판이 끝났어요.' : `${esc(s.players[pend?.actor ?? s.turn].name)}님이 ${pend ? PENDING_TEXT[pend.kind] : ''}`}</div>`;
    const dl = room.deadline();
    return `<div class="me" style="--c:${seatColor(s.players[me]?.char, me)}">
      <header><i class="dot"></i><strong>${esc(p.name)}</strong><span class="cash">${won(p.cash)}</span></header>
      <div class="chips">${[
        p.island ? `무인도 (남은 ${p.island}차례)` : '',
        p.travel ? '다음 차례 여행' : '',
        p.ticket ? '무인도 탈출권' : '',
        p.coupon ? '통행료 반값 쿠폰' : '',
        p.oneDie ? '다음엔 주사위 1개' : '',
        !p.alive ? '파산' : '',
      ]
        .filter(Boolean)
        .map((c) => `<i>${c}</i>`)
        .join('')}</div>
      <div class="act ${myTurn ? 'mine' : ''}">${myTurn && dl ? `<span class="cd" data-deadline="${dl}"></span>` : ''}${act}</div>
      <h3>내 땅</h3>${lands}
    </div>`;
  }

  private introCard(i: number, extra = ''): string {
    const t = this.pack.tiles[i];
    const color = t.group !== undefined ? this.pack.groups[t.group].color : '#efe6d6';
    return `<div class="card intro${t.historic ? ' old' : ''}" style="--c:${color}"><div class="pic">${esc(shortName(t.name))}<small>사진 자리 (임시)</small></div><h4>${esc(t.name)}</h4><p>${esc(t.intro ?? '')}</p>${extra}</div>`;
  }

  private actionView(s: GameState, me: number, pend: Pending): string {
    const p = s.players[me];
    const tiles = this.pack.tiles;
    switch (pend.kind) {
      case 'roll':
        return this.rollButton(p.oneDie);
      case 'island':
        return `<p>무인도에 갇혔어요. 더블이 나오면 바로 나가요.</p><div class="btns">
          ${p.ticket ? '<button data-act="ticket">탈출권 쓰기</button>' : ''}
          <button data-act="payIsland" ${p.cash < money(s, R.ISLAND_FARE) ? 'disabled' : ''}>뱃삯 ${won(money(s, R.ISLAND_FARE))} 내고 나가기</button></div>${this.rollButton(p.oneDie, '굴리기 (더블이면 탈출)')}`;
      case 'travel': {
        const opts = tiles
          .map((t, i) => (t.kind === 'travel' ? '' : `<button class="tilebtn" data-act="pick" data-tile="${i}" ${p.cash < money(s, R.TRAVEL_FEE) ? 'disabled' : ''}>${esc(shortName(t.name))}</button>`))
          .join('');
        return `<p>여행비 ${won(money(s, R.TRAVEL_FEE))}로 원하는 칸에 가요. 출발칸을 지나면 월급도 받아요.</p><div class="tilegrid">${opts}</div><div class="btns"><button data-act="rollPlain" data-auto="1">여행 안 가고 굴리기</button></div>`;
      }
      case 'buy': {
        const t = tiles[pend.tile];
        if (t.kind === 'land') return this.introCard(pend.tile) + landOffer(s, pend.tile, 'classic');
        const price = buyCost(s, pend.tile);
        return `${this.introCard(pend.tile, `<p class="price">땅값 ${won(price)} · 통행료 ${won(baseToll(s, pend.tile))} (산 명소 수 × ${won(money(s, R.SPOT_TOLL))})</p>`)}
          <div class="btns">
            <button class="primary" data-act="buy" data-opt="land" data-auto="1">명소 사기 ${won(price)}</button>
            <button class="ghost" data-act="buy" data-opt="skip">안 사기</button>
          </div>`;
      }
      case 'build': {
        const o = s.owners[pend.tile] as Owned;
        const next = (o.level + 1) as Level;
        const story = next === 3 ? `<p class="story">신도시를 세우면: ${esc(tiles[pend.tile].intro ?? '')}</p>` : '';
        return `${this.introCard(pend.tile)}${story}<div class="btns"><button class="primary" data-act="build" data-yes="1" data-auto="1">${R.LEVEL_NAMES[next]} 짓기 ${won(buildCost(s, pend.tile, next))}</button><button class="ghost" data-act="build" data-yes="0">안 짓기</button></div>`;
      }
      case 'salaryBuild': {
        const o = s.owners[pend.tile] as Owned;
        const next = (o.level + 1) as Level;
        return `${this.introCard(pend.tile)}<p class="story">월급날 증축! <b>${esc(tiles[pend.tile].name)}</b>을(를) ${R.LEVEL_NAMES[o.level]}에서 ${R.LEVEL_NAMES[next]}(으)로 키울 수 있어요. 짓는 값의 반값 <b>${won(pend.cost)}</b>이에요.</p>
          <div class="btns"><button class="primary" data-act="salaryBuild" data-yes="1" data-auto="1">${R.LEVEL_NAMES[next]}(으)로 키우기 ${won(pend.cost)}</button><button class="ghost" data-act="salaryBuild" data-yes="0">안 키우기</button></div>`;
      }
      case 'tradeOffer': {
        const min = tileValue(s, pend.tile);
        const owner = (s.owners[pend.tile] as Owned).owner;
        // 같은 색을 완성하거나 명소가 4곳 이상이 될 때만 창을 저절로 연다. 그 밖에는 '흥정하기' 버튼만 둔다
        if (!tradeWorthPopup(s, me, pend.tile) && this.tradeOpenSeq !== s.seq) {
          return `<p>통행료를 냈어요. <b>${esc(tiles[pend.tile].name)}</b>을(를) ${esc(s.players[owner].name)}님에게 사 볼까요?</p>
          <div class="btns"><button data-act="openTrade">흥정하기</button><button class="ghost" data-act="noTrade" data-auto="1">넘어가기</button></div>`;
        }
        return `<p><b>${esc(tiles[pend.tile].name)}</b>을(를) ${esc(s.players[owner].name)}님에게 사고 싶나요? 최소 ${won(min)}부터 불러요.</p>
          <label class="money">부를 값 <input id="tradePrice" data-fresh="1" type="number" min="${man(min)}" max="${man(p.cash)}" step="1" value="${Math.ceil(man(min))}" />만 원</label>
          <div class="btns"><button class="primary" data-act="trade">흥정하기</button><button class="ghost" data-act="noTrade" data-auto="1">안 할래요</button></div>`;
      }
      case 'tradeOwner':
        return `<p><b>${esc(s.players[pend.buyer].name)}</b>님이 내 땅 <b>${esc(tiles[pend.tile].name)}</b>을(를) <b>${won(pend.price)}</b>에 사고 싶대요. (값어치 ${won(tileValue(s, pend.tile))})</p>
          <div class="btns"><button class="primary" data-act="answer" data-reply="accept">팔기</button><button class="ghost" data-act="answer" data-reply="reject" data-auto="1">거절</button></div>
          <label class="money">되받아 부르기 <input id="counterPrice" data-fresh="1" type="number" min="${man(pend.price) + 1}" step="1" value="${Math.ceil(man(pend.price * 1.3))}" />만 원</label>
          <div class="btns"><button data-act="counter">이 값으로 되받기 (한 번만)</button></div>`;
      case 'tradeBuyer':
        return `<p><b>${esc(s.players[pend.owner].name)}</b>님이 <b>${esc(tiles[pend.tile].name)}</b> 값으로 <b>${won(pend.price)}</b>을 되받아 불렀어요.</p>
          <div class="btns"><button class="primary" data-act="answer" data-reply="accept" ${p.cash < pend.price ? 'disabled' : ''}>사기</button><button class="ghost" data-act="answer" data-reply="reject" data-auto="1">안 살래요</button></div>`;
      case 'festival': {
        const mine = ownedBy(s, me);
        return `<p>내 땅 하나에 축제를 열면 통행료가 2배! 축제는 판 위에 하나만 열려요.</p><div class="tilegrid">${mine
          .map((i, k) => `<button class="tilebtn" data-act="festival" data-tile="${i}" ${k === 0 ? 'data-auto="1"' : ''}>${esc(tiles[i].name)}</button>`)
          .join('')}</div><div class="btns"><button class="ghost" data-act="festival" data-tile="none">안 열기</button></div>`;
      }
      case 'pickSpot':
        return `<p>원하는 명소로 가요.</p><div class="tilegrid">${tiles
          .map((t, i) => (t.kind === 'spot' ? `<button class="tilebtn" data-act="pick" data-tile="${i}" data-auto="1">${esc(t.name)}</button>` : ''))
          .join('')}</div>`;
      case 'raise': {
        const mine = ownedBy(s, me);
        return `<p>${won(pend.amount)}을 내야 하는데 ${won(p.cash)}뿐이에요. 땅을 반값에 팔아요. (모두 팔면 ${won(p.cash + totalSell(s, me))})</p><div class="tilegrid">${mine
          .map((i) => `<button class="tilebtn" data-act="sell" data-tile="${i}" data-auto="1">${esc(tiles[i].name)} <small>${won(sellValue(s, i))}</small></button>`)
          .join('')}</div>`;
      }
      default:
        return '<p>새 화면에서 고를 수 있어요.</p>';
    }
  }

  private rollButton(one: boolean, label = '길게 눌러 굴리기'): string {
    return `<div class="roll">
      <div class="gauge"><span class="odd">홀수 쪽</span><span class="even">짝수 쪽</span><i id="gaugeFill"></i></div>
      <button id="roll" class="primary big" data-auto="1">${label}${one ? ' (주사위 1개)' : ''}</button>
      <small>누르고 있으면 힘 게이지가 움직여요. 뗀 자리에 따라 홀수·짝수가 조금 더 잘 나와요.</small>
    </div>`;
  }

  private resultView(s: GameState): string {
    const w = s.winner!;
    const win = (i: number) => (w.seats.includes(i) ? 1 : 0);
    const rank = s.players.map((p, i) => ({ p, i, a: assets(s, i) })).sort((a, b) => win(b.i) - win(a.i) || Number(b.p.alive) - Number(a.p.alive) || b.a - a.a);
    return `<div class="result" role="dialog" aria-label="결과"><div class="panel">
      <h2>🎉 ${w.seats.map((i) => esc(s.players[i].name)).join(', ')}님 승리!</h2>
      <p class="why">${REASON[w.reason]}</p>
      <ol>${rank
        .map(
          (r, k) =>
            `<li><span class="rk">${k + 1}</span><i class="dot" style="--c:${seatColor(r.p.char, r.i)}"></i><span>${esc(r.p.name)}</span><b>${r.p.alive ? won(r.a) : '파산'}</b><small>현금 ${won(r.p.cash)} · 땅 ${ownedBy(s, r.i).length} · 명소 ${
              ownedBy(s, r.i).filter((t) => this.pack.tiles[t].kind === 'spot').length
            }</small></li>`,
        )
        .join('')}</ol>
      <div class="row"><button class="primary" data-act="leave" data-auto="1">첫 화면으로</button></div>
    </div></div>`;
  }

  // ======================= 사건 연출 =======================

  private onRoomChange() {
    const s = this.room?.state();
    if (s && s.seq !== this.lastSeq) {
      const first = this.lastSeq < 0;
      this.lastSeq = s.seq;
      this.sfx.events(s.seq, s.events);
      if (!first) {
        this.showOverlay(s, s.events);
        this.fxStep(s);
      }
      // 집 모드: 내가 고를 차례면 내 화면으로, 끝나면 판 화면으로
      const me = this.room?.mySeat() ?? null;
      const mineKey = me !== null && s.pending?.actor === me ? `${s.pending.kind}` : '';
      // 좁은 화면에서 내 말이 도착한 연출 중이면 연출이 끝난 뒤에 내 화면으로 (연출이 판 화면에 있어서)
      if (mineKey && !this.lastMine && !this.tabAfterFocus) this.tab = 'me';
      if (!mineKey && this.lastMine) {
        this.tab = 'board';
        this.tabAfterFocus = false;
      }
      this.lastMine = mineKey;
    }
    this.render();
  }

  // ======================= 도착 확대 · 구매 연출 =======================

  /** 이 화면에 판이 있나 (교실 모드의 학생 기기에는 판이 없다) */
  private hasBoard(): boolean {
    const r = this.room;
    return !!r && !(r.mode === 'tv' && r.kind === 'guest');
  }

  private narrowHome(): boolean {
    return this.room?.mode === 'home' && typeof matchMedia === 'function' && matchMedia('(max-width: 1000px)').matches;
  }

  /** 새 판 상태가 올 때마다: 연출을 새로 시작하거나, 고르기가 끝났으면 풀어 준다 */
  private fxStep(s: GameState) {
    if (!this.hasBoard()) return;
    const plan = planFx(this.pack, s, s.events);
    const f = this.focus;
    if (f && f.plan.kind === 'arrive' && f.hold && !plan && !holdsFor(s, f.plan.tile)) this.endFocus();
    if (plan) this.requestFocus(plan, s);
  }

  private requestFocus(plan: FxPlan, s: GameState) {
    const f = this.focus;
    // 구매 연출이 한창이거나, AI 도착 카드를 아직 다 못 보여 줬으면 다음 연출은 기다린다 (가장 새것 하나만)
    if (f && f.live && (f.plan.kind === 'purchase' || (f.bot && f.plan.kind === 'arrive'))) {
      this.queuedPlan = plan;
      return;
    }
    this.startFocus(plan, s);
  }

  private clearFocusTimers() {
    if (this.focusTimer) clearTimeout(this.focusTimer);
    if (this.focusDelay) clearTimeout(this.focusDelay);
    this.focusTimer = this.focusDelay = null;
  }

  private startFocus(plan: FxPlan, s: GameState) {
    this.clearFocusTimers();
    const bot = !!s.players[plan.seat]?.bot || !!this.room?.away().includes(plan.seat);
    const mine = this.room?.mySeat() === plan.seat;
    const phone = this.narrowHome() && mine;
    // 좁은 화면에서 내가 고를 차례면 카드를 오래 붙잡지 않는다 (고르는 단추는 '내 화면' 탭에 있다)
    // AI 차례는 고르는 것과 상관없이 약 1.2초만 보여 주고 넘어간다
    const hold = plan.kind === 'arrive' && holdsFor(s, plan.tile) && !phone && !bot;
    this.focus = { plan, bot, hold, live: false, mine, liveAt: 0 };
    if (plan.kind === 'arrive' && phone) {
      this.tab = 'board';
      this.tabAfterFocus = true;
    }
    const delay = plan.kind === 'arrive' && !this.fxPrefs.reduced ? ZOOM_DELAY_MS : 0;
    if (delay) this.focusDelay = setTimeout(() => this.goLive(), delay);
    else this.goLive();
  }

  private goLive() {
    const f = this.focus;
    const s = this.room?.state();
    if (!f || !s) return;
    f.live = true;
    f.liveAt = Date.now();
    // 말이 들어가는 사이에 고르기가 이미 끝났으면 잠깐만 보여 준다
    if (f.plan.kind === 'arrive' && f.hold && !holdsFor(s, f.plan.tile)) f.hold = false;
    if (f.plan.kind === 'purchase') this.sfx.stamp(f.plan.level);
    else this.sfx.arrive();
    const ms = f.plan.kind === 'purchase' ? purchaseMs(f.plan.level) : f.hold ? HOLD_MAX_MS : arriveMs(f.bot);
    this.focusTimer = setTimeout(() => this.endFocus(), ms);
    this.render();
    if (f.plan.kind === 'purchase' && !this.fxPrefs.reduced) this.shake(f.plan.level);
  }

  /** 화면이 살짝 흔들린다 (건물 단계가 높을수록 세게) */
  private shake(level: FxPlan['level']) {
    const st = this.root.querySelector<HTMLElement>('.board-stage');
    if (!st) return;
    st.style.setProperty('--shake', `${intensity(level).shake}px`);
    st.classList.remove('shake');
    void st.offsetWidth;
    st.classList.add('shake');
    setTimeout(() => st.classList.remove('shake'), 800);
  }

  /** 연출을 끝내고 원래 크기로. 기다리던 연출이 있으면 이어서 */
  private endFocus() {
    this.clearFocusTimers();
    this.focus = null;
    const s = this.room?.state();
    if (this.tabAfterFocus) {
      this.tabAfterFocus = false;
      const me = this.room?.mySeat() ?? null;
      if (s && me !== null && s.pending?.actor === me && !s.winner) this.tab = 'me';
    }
    const q = this.queuedPlan;
    this.queuedPlan = null;
    if (q && s) {
      this.startFocus(q, s);
      return;
    }
    this.render();
  }

  private dropFocus() {
    this.clearFocusTimers();
    this.focus = null;
    this.queuedPlan = null;
    this.tabAfterFocus = false;
  }

  /** 화면에 올릴 연출 조각: 판 위 효과(layer)와 아래쪽 카드·말풍선(dock) */
  private fxView(s: GameState, room: Room): { layer: string; dock: string } {
    const f = this.focus;
    if (!f || !f.live) return { layer: '', dock: '' };
    const reduced = this.fxPrefs.reduced;
    const plan = f.plan;
    const seatPlayer = s.players[plan.seat];
    const color = seatColor(seatPlayer?.char, plan.seat);
    const info = cardInfo(this.pack, s, plan.tile);
    // 시연 모드는 판 상태를 안 바꾸므로, 산 사람을 주인으로 보여 준다
    const d = this.demoOwner;
    if (d && plan.kind === 'purchase' && d.tile === plan.tile && !info.owner) {
      const pl = s.players[d.seat];
      info.owner = { seat: d.seat, name: pl?.name ?? '', charName: charById(pl?.char)?.name ?? '', levelName: this.pack.tiles[plan.tile].kind === 'spot' ? '명소' : R.LEVEL_NAMES[d.level], color: seatColor(pl?.char, d.seat) };
    }
    const elapsed = (Date.now() - f.liveAt) / 1000;
    const layer = layerHtml(plan, color, reduced, elapsed);
    let card: string;
    let bubble = '';
    if (plan.kind === 'purchase') {
      card = cardHtml(info, { banner: esc(purchaseBanner(plan, seatPlayer?.name ?? '')), gold: true });
      const c = cheerOf(s, plan);
      bubble = bubbleHtml(c.char, c.name, c.text, color);
    } else {
      const me = room.mySeat();
      const note = f.hold ? (me === plan.seat ? '고르면 원래 화면으로 돌아가요.' : `${seatPlayer?.name ?? ''}님이 고르는 중이에요…`) : '';
      card = cardHtml(info, { arrivedName: seatPlayer?.name ?? '', note });
    }
    return { layer, dock: `<div class="fx-dock${reduced ? ' calm' : ''}${bubble ? ' has-bubble' : ''}" style="--el:${elapsed.toFixed(2)}s">${bubble}${card}</div>` };
  }

  /**
   * 시연용: 주소에 ?fxdemo=1 을 붙여 열었을 때만 main.ts 가 연결한다.
   * 판 상태(돈·땅)는 하나도 바꾸지 않고 연출만 한 번 보여 준다.
   */
  private demoOwner: { tile: number; seat: number; level: Level } | null = null;

  demoFx(tile: number, level: FxPlan['level'], kind: FxPlan['kind'] = 'purchase') {
    const s = this.room?.state();
    if (!s || !this.hasBoard()) return;
    this.queuedPlan = null;
    this.demoOwner = kind === 'purchase' ? { tile, seat: s.turn, level } : null;
    this.startFocus({ kind, tile, seat: s.turn, level, how: kind === 'purchase' ? (level >= 2 ? 'build' : 'buy') : undefined, seq: s.seq }, s);
  }

  /** 도착한 칸으로 부드럽게 확대하고, 끝나면 원래 크기로. 다시 그려도 움직임이 이어지게 이전 모양에서 출발한다 */
  private applyZoom(prev: string) {
    const b = this.root.querySelector<HTMLElement>('.board');
    if (!b) return;
    const f = this.focus;
    const on = !!f && f.live && !this.fxPrefs.reduced && this.hasBoard();
    const target = zoomCss(on ? zoomFor(f!.plan.tile, ZOOM_SCALE, f!.plan.kind === 'purchase' ? PURCHASE_FOCUS_Y : FOCUS_AT.y) : null);
    const idle = !prev || prev === 'none' || prev === 'matrix(1, 0, 0, 1, 0, 0)';
    if (!on && idle) return;
    const from = idle ? zoomCss(null) : prev;
    b.style.transition = 'none';
    b.style.transform = from;
    void b.offsetWidth;
    b.style.transition = `transform ${on ? ZOOM_IN_S : ZOOM_OUT_S}s cubic-bezier(.3,.55,.3,1)`;
    b.style.transform = target;
  }

  private showOverlay(s: GameState, events: GameEvent[]) {
    let html: string | null = null;
    for (const e of events) {
      if (e.type === 'chance') {
        const c = this.pack.chance.find((x) => x.id === e.card);
        if (c) html = `<div class="card chance ${c.good ? 'good' : 'bad'}"><span class="tag">찬스</span><h4>${esc(c.title)}</h4><p>${esc(c.effect)}</p></div>`;
      } else if (e.type === 'buy' && !this.hasBoard()) {
        html = this.introCard(e.tile, `<p class="who">${esc(s.players[e.seat].name)}님이 샀어요!</p><p class="cheer">“${esc(cheerFor(s.players[e.seat].char, s.seq + e.tile))}”</p>`);
      } else if (e.type === 'build' && e.level === 3 && !this.hasBoard()) {
        html = this.introCard(e.tile, `<p class="who">🏙️ 신도시 완성! ${esc(s.players[e.seat].name)}님</p><p class="cheer">“${esc(cheerFor(s.players[e.seat].char, s.seq + e.tile, true))}”</p>`);
      } else if (e.type === 'tradeDone') {
        html = `<div class="card flash"><h4>흥정 성사!</h4><p>${esc(s.players[e.seat].name)}님이 ${esc(this.pack.tiles[e.tile].name)}을(를) ${won(e.price)}에 샀어요.</p></div>`;
      } else if (e.type === 'festival') {
        html = `<div class="card flash fest"><h4>기지시줄다리기 축제!</h4><p>${esc(this.pack.tiles[e.tile].name)} 통행료 2배</p></div>`;
      } else if (e.type === 'bankrupt') {
        html = `<div class="card flash bad"><h4>파산!</h4><p>${esc(s.players[e.seat].name)}님의 땅이 모두 빈 땅이 됐어요.</p></div>`;
      }
    }
    if (!html) return;
    this.overlay = `<div class="overlay" data-act="closeOverlay">${html}</div>`;
    this.overlayFresh = true;
    if (this.overlayTimer) clearTimeout(this.overlayTimer);
    this.overlayTimer = setTimeout(() => {
      this.overlay = null;
      this.render();
    }, 2600);
  }

  private tick() {
    this.root.querySelectorAll<HTMLElement>('[data-deadline]').forEach((el) => {
      const left = Math.max(0, Math.ceil((Number(el.dataset.deadline) - Date.now()) / 1000));
      el.textContent = `${left}초`;
      el.classList.toggle('low', left <= 5);
    });
    if (this.holding) {
      const fill = this.root.querySelector<HTMLElement>('#gaugeFill');
      if (fill) fill.style.width = `${(this.gauge() * 100).toFixed(1)}%`;
    }
  }

  private gauge(): number {
    // 0 → 1 → 0 을 1.2초마다
    const t = ((Date.now() - this.gaugeStart) / 1200) % 2;
    return t < 1 ? t : 2 - t;
  }

  private gaugeLoop = () => {
    if (!this.holding) return;
    const fill = this.root.querySelector<HTMLElement>('#gaugeFill');
    if (fill) fill.style.width = `${(this.gauge() * 100).toFixed(1)}%`;
    requestAnimationFrame(this.gaugeLoop);
  };

  // ======================= 입력 =======================

  private onDown(e: PointerEvent) {
    const btn = (e.target as HTMLElement).closest('#roll');
    if (!btn) return;
    e.preventDefault();
    this.holding = true;
    this.gaugeStart = Date.now();
    btn.classList.add('pressing');
    requestAnimationFrame(this.gaugeLoop);
  }

  private onUp() {
    if (!this.holding) return;
    const g = this.gauge();
    this.holding = false;
    this.sfx.play('click');
    this.send({ type: 'roll', gauge: g });
    if (this.dirty) this.render();
  }

  /** 지난 화면 뒤로 칸을 옮긴 자리 (그 한 번만 통통 튄다) */
  private lastPos: number[] = [];
  private hops(s: GameState): number[] {
    const now = s.players.map((p) => p.pos);
    const moved = now.map((_, i) => i).filter((i) => this.lastPos.length === now.length && this.lastPos[i] !== now[i]);
    this.lastPos = now;
    return moved;
  }

  private showError(msg: string) {
    this.err = msg;
    if (this.errTimer) clearTimeout(this.errTimer);
    this.errTimer = setTimeout(() => {
      this.err = '';
      this.render();
    }, 3000);
    this.render();
  }

  private send(a: Action) {
    if (!this.room) return;
    const err = this.room.send(a);
    if (err) this.showError(err);
  }

  private val(id: string): string {
    return this.root.querySelector<HTMLInputElement>(`#${id}`)?.value ?? '';
  }

  private enter(room: Room) {
    this.unwatch?.();
    this.room = room;
    this.screen = 'room';
    this.lastSeq = -1;
    this.lastMine = '';
    this.tab = 'board';
    this.dropFocus();
    this.unwatch = room.watch(() => this.onRoomChange());
    this.onRoomChange();
  }

  private leave() {
    this.unwatch?.();
    this.unwatch = null;
    this.room?.leave();
    this.room = null;
    this.overlay = null;
    this.dropFocus();
    this.demoOwner = null;
    this.screen = 'home';
    this.render();
  }

  private async withNet<T>(work: () => Promise<T>): Promise<T | null> {
    this.busy = true;
    this.render();
    try {
      return await work();
    } catch (err) {
      const msg = (err as Error)?.message ?? '';
      this.showError(/PERMISSION|permission/i.test(msg) ? '온라인 방은 아직 준비 중이에요. (서버 허락 필요)' : msg === 'timeout' ? '인터넷 연결을 확인해 주세요.' : msg || '연결이 안 돼요.');
      return null;
    } finally {
      this.busy = false;
      this.render();
    }
  }

  private async onClick(e: MouseEvent) {
    // 키보드(엔터·스페이스)로 누른 주사위 버튼
    if ((e.target as HTMLElement).closest('#roll') && e.detail === 0) return this.send({ type: 'roll', gauge: Math.random() });
    const el = (e.target as HTMLElement).closest<HTMLElement>('[data-act]');
    if (!el || (el as HTMLButtonElement).disabled) return;
    const act = el.dataset.act as string;
    const room = this.room;
    if (act !== 'closeOverlay' && act !== 'sound' && act !== 'fxClose') this.sfx.play('click');
    switch (act) {
      case 'sound':
        this.sfx.toggle();
        return this.render();
      case 'closeOverlay':
        this.overlay = null;
        return this.render();
      case 'fxClose':
        return this.endFocus();
      case 'fxReduce':
        this.fxPrefs.toggle();
        return this.render();
      case 'openDone':
        try {
          sessionStorage.setItem(OPENED_KEY, '1');
        } catch {
          /* 저장 못 해도 괜찮음 */
        }
        this.screen = 'home';
        return this.render();
      case 'install':
        return pwa.install();
      case 'iosHint':
        this.iosHintOpen = !this.iosHintOpen;
        return this.render();
      case 'update':
        return pwa.applyOrCheck();
      case 'goSolo':
        this.screen = 'solo';
        return this.render();
      case 'goCreate':
        this.screen = 'create';
        return this.render();
      case 'goJoin':
        this.screen = 'join';
        return this.render();
      case 'back':
        this.screen = 'home';
        return this.render();
      case 'limitPick':
        this.formLimit = Number(el.dataset.n);
        return this.render();
      case 'botsPick':
        this.formBots = Number(el.dataset.n);
        return this.render();
      case 'modePick':
        this.formMode = el.dataset.mode as RoomMode;
        return this.render();
      case 'soloGo': {
        const r = new SoloRoom(this.val('soloName') || '나', this.formBots);
        r.setTurnLimit(this.formLimit);
        return this.enter(r);
      }
      case 'create': {
        const name = this.val('hostName');
        if (this.formMode === 'home' && !name.trim()) return this.showError('이름을 넣어 주세요.');
        const r = await this.withNet(async () => HostRoom.create(await getNet(), this.formMode, name, this.formLimit));
        if (r) this.enter(r);
        return;
      }
      case 'join': {
        const code = this.val('joinCode').trim();
        const name = this.val('joinName');
        if (!isRoomCode(code)) return this.showError('방 번호는 숫자 4자리예요.');
        if (!name.trim()) return this.showError('이름을 넣어 주세요.');
        const r = await this.withNet(async () => GuestRoom.join(await getNet(), code, name));
        if (r) this.enter(r);
        return;
      }
      case 'resumeHost': {
        const code = el.dataset.code as string;
        const r = await this.withNet(async () => HostRoom.resume(await getNet(), code));
        if (r) this.enter(r);
        else if (!this.err) this.showError('그 방은 이미 닫혔어요.');
        return;
      }
      case 'resumeGuest': {
        const g = savedGuest();
        if (!g) return;
        const r = await this.withNet(async () => GuestRoom.join(await getNet(), g.code, g.name, g.char));
        if (r) this.enter(r);
        return;
      }
      case 'tab':
        this.tab = el.dataset.tab as 'board' | 'me';
        return this.render();
      case 'leave':
        return this.leave();
    }
    if (!room) return;
    switch (act) {
      case 'addBot':
        return room.addBot();
      case 'charPick': {
        const err = room.setChar(String(el.dataset.id));
        if (err) this.showError(err);
        return;
      }
      case 'remove':
        return room.removeSeat(el.dataset.uid as string);
      case 'roomLimit':
        return room.setTurnLimit(Number(el.dataset.n));
      case 'start': {
        const err = room.start();
        if (err) this.showError(err);
        return;
      }
      case 'rollPlain':
        return this.send({ type: 'roll', gauge: Math.random() });
      case 'payIsland':
        return this.send({ type: 'payIsland' });
      case 'ticket':
        return this.send({ type: 'ticket' });
      case 'buy':
        return this.send({ type: 'buy', option: el.dataset.opt as 'land' | 'house' | 'skip' });
      case 'build':
        return this.send({ type: 'build', yes: el.dataset.yes === '1' });
      case 'trade':
        return this.send({ type: 'trade', price: Math.round(Number(this.val('tradePrice')) * R.MAN) });
      case 'openTrade':
        this.tradeOpenSeq = (this.room?.state() as GameState | undefined)?.seq ?? -1;
        return this.render();
      case 'salaryBuild':
        return this.send({ type: 'salaryBuild', yes: el.dataset.yes === '1' });
      case 'noTrade':
        return this.send({ type: 'noTrade' });
      case 'answer':
        return this.send({ type: 'answer', reply: el.dataset.reply as 'accept' | 'reject' });
      case 'counter':
        return this.send({ type: 'answer', reply: 'counter', price: Math.round(Number(this.val('counterPrice')) * R.MAN) });
      case 'festival':
        return this.send({ type: 'festival', tile: el.dataset.tile === 'none' ? null : Number(el.dataset.tile) });
      case 'pick':
        return this.send({ type: 'pick', tile: Number(el.dataset.tile) });
      case 'sell':
        return this.send({ type: 'sell', tile: Number(el.dataset.tile) });
    }
  }
}
