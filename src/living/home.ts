import {openStore,playBuild,adsRemoved} from './play-store';
import {adsOffered,offerBonusStory,offerCheer} from './rewarded-ads';
import {beforeNewGame, cancelBreakIfLeftResult, classModeLabel, toggleClassMode} from './ad-breaks';
/* 홈 화면 (시안 D · 밤의 판)
 * 주소에 장면·방식이 없으면 게임을 시작할 때까지 판을 그리지 않는다.
 * 왼쪽 판에서 세 가지 중 하나를 고른다:
 *  - 이 기기로: 자리 4개를 사람·AI·빈자리로 정하고 바로 시작 (사람이 여럿이면 한 기기로 돌아가며)
 *  - 방 만들기: 교실(큰 화면에 판, 학생은 각자 기기) 또는 집(모두 각자 기기) 방을 열고, 4자리 번호로 모은 뒤 시작
 *  - 참가하기: 방 번호와 이름을 넣고 기다리면 방장이 시작할 때 판이 열린다
 * 턴 수(15·20·30·끝까지), AI 수준, 연출 속도는 공통 설정.
 * 위 띠의 "처음 화면" 단추로 언제든 돌아온다. */
import './home.css';
import {setupBoard} from './app.js';
import { setupAtlas } from './atlas';
import { setupFullscreen } from './fullscreen';
import { shouldAskHome } from './hometown';
import { bonusOf, finishPoints, isOpen, wallet } from './points';
import { pwa, BUILD } from '../pwa';
import { PACK_LIST, packId, packUi, setPack } from './packsel';
import { restoreSession } from '../sync/room-session';
import { interruptedRoom, resumeRoom, forgetRoom } from '../sync/reconnect';
import { getNet } from '../sync/net';
import { GuestRoom, HostRoom, isRoomCode, setSlowPace, type Room, type RoomMode } from '../sync/room';
import { CHARACTERS } from '../characters';
import { SKILLS, skillAt, skillTiming } from '../engine/skills';
import { getPack } from '../packs';

type SeatKind = 'human' | 'ai' | 'off';
interface Conf {
  seats: SeatKind[];
  names: string[];
  /** 자리별 말 캐릭터 id (게임에는 겹치지 않게 정리된 값을 넘긴다) */
  chars?: (string | null)[];
  turnLimit: number;
  aiLevel: 1 | 2 | 3 | 4;
}
interface Dn {
  start(mode: 'direct' | 'auto' | 'tutorial', conf?: Conf): void;
  restoreSolo(data: unknown): void;
  startRoom(room: Room): void;
  stop(): void;
}
interface Mix {
  voiceOn: boolean;
  bgmOn: boolean;
  setTrack(name: string): void;
}

export function setupHome() {
const w = window as unknown as { __dn: Dn; DN: { audio: Mix } };
const $ = (id: string) => document.getElementById(id) as HTMLElement;
const home = $('home');
const panel = $('hPanel');
const audio = w.DN.audio;

const COLORS = ['sejong', 'sunsin', 'yeongsil', 'heojun', 'jeongho', 'kimgu', 'gwansun', 'saimdang', 'seondeok'].map((id) => CHARACTERS.find((c) => c.id === id)!);
const KEY = 'dongne-home-conf';
const BLURB: Record<string, string> = { sejong: '한글을 만든 임금', sunsin: '바다를 지킨 장군', yeongsil: '하늘을 재는 과학자', heojun: '백성을 살린 의원', jeongho: '지도를 만든 지리학자', kimgu: '독립을 이끈 지도자', gwansun: '만세를 외친 독립운동가', saimdang: '풀벌레 그린 화가', seondeok: '첨성대 세운 여왕' };
const esc = (t: string) => t.replace(/[&<>"']/g, (m) => `&#${m.charCodeAt(0)};`);

// The display-only role is an explicit choice for this room, never a saved default.
let roomMode: RoomMode = 'home';
function load(): Conf & { myName: string } {
  const d = { seats: ['human', 'ai', 'ai', 'ai'] as SeatKind[], names: ['하준', '서윤', '도윤', '지아'], chars: [null, null, null, null] as (string | null)[], turnLimit: 20, aiLevel: 2 as const, myName: '' };
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? 'null');
    if (v) delete v.roomMode; // Older versions persisted the display-only role.
    return v ? { ...d, ...v } : d;
  } catch {
    return d;
  }
}
const conf = load();
function save() {
  try {
    localStorage.setItem(KEY, JSON.stringify(conf));
  } catch {
    /* 사생활 보호 모드 */
  }
}

let tab: 'here' | 'make' | 'join' = 'here';
try {
  if (sessionStorage.getItem('dongne-make') === packId) tab = 'make';
  sessionStorage.removeItem('dongne-make');
} catch { /* 사생활 보호 모드 */ }
let room: Room | null = null;
let unwatch: (() => void) | null = null;
let busy = false;
const restoreFullscreen = setupFullscreen();
const map = setupAtlas({
  select: (id) => {
    if (room || busy || tab === 'join' || id === packId || !isOpen(id)) return;
    if (tab === 'make') {
      try { sessionStorage.setItem('dongne-make', id); } catch { /* 사생활 보호 모드 */ }
    }
    setPack(id);
  },
  go: () => panel.querySelector<HTMLButtonElement>('.go.primary')?.click(),
  changed: () => render(),
});
let msg = '';
let joinCode = '';
let pickSeat = -1; // 이 기기로: 말을 고르는 중인 자리
let localPick = ''; // 참가자: 방장 화면에 반영되기 전까지 내가 고른 말을 보여 준다

/** 자리별 말 정하기: 사람이 고른 말을 먼저 지키고, 나머지(고르지 않은 사람·AI)는 남은 말을 차례로 받는다. 빈자리는 null */
function resolveHere(): (string | null)[] {
  const out: (string | null)[] = conf.seats.map(() => null);
  const used = new Set<string>();
  conf.seats.forEach((k, i) => {
    const c = conf.chars?.[i];
    if (k === 'human' && c && COLORS.some((x) => x.id === c) && !used.has(c)) {
      out[i] = c;
      used.add(c);
    }
  });
  const free = COLORS.map((c) => c.id).filter((id) => !used.has(id));
  conf.seats.forEach((k, i) => {
    if (k !== 'off' && !out[i]) out[i] = free.shift() ?? COLORS[0].id;
  });
  return out;
}

/** 말 고르기 카드: 이미 다른 사람이 고른 말은 잠겨서 못 누른다 */
function cardsHtml(cur: string | null | undefined, taken: Record<string, string>, who: string, region = packId): string {
  const cards = COLORS.map((c) => {
    const t = taken[c.id];
    const on = cur === c.id;
    return `<button type="button" class="ccard${on ? ' on' : ''}${t ? ' lock' : ''}" data-pick="${c.id}" style="--cc:${c.color}" ${t ? 'disabled' : ''} aria-pressed="${on}" aria-label="${c.name}${t ? `, ${esc(t)}님이 골랐어요` : on ? ', 선택됨' : ''}">
      <span class="cimg"><img src="img/${c.id}-front.webp" alt=""></span><b>${c.name}</b><small>${BLURB[c.id] ?? ''}</small>${SKILLS[c.id] ? `<i class="cskill">필살기 ${SKILLS[c.id].ult}</i>` : ''}${t ? `<em class="ctag lk">${esc(t)} 선택</em>` : on ? '<em class="ctag">내 말</em>' : ''}</button>`;
  }).join('');
  const sk = skillAt(cur, getPack(region).inflation);
  const info = sk ? `<div class="cskillinfo">
    <p><b>기본 능력 · ${esc(sk.passive)}</b> ${esc(sk.passiveText)}</p>
    <p><b>필살기 · ${esc(sk.ult)}</b> ${esc(sk.ultText)}</p>
    <p class="skill-when">${esc(skillTiming(sk))}</p>
    <p>${esc(sk.note)}</p>
    <p><b>예시</b> ${esc(sk.example)}</p></div>` : '';
  return `<div class="cpick"><h4>${who}</h4><div class="cgrid">${cards}</div>${info}</div>`;
}

const seg = (name: string, cur: string | number, items: [string | number, string][]) =>
  `<div class="hseg" role="radiogroup" data-seg="${name}">${items
    .map(([v, l]) => `<button type="button" data-v="${v}" class="${String(v) === String(cur) ? 'on' : ''}" aria-pressed="${String(v) === String(cur)}">${l}</button>`)
    .join('')}</div>`;

/** 어느 고장 판으로 할지 (바꾸면 화면을 다시 불러온다) */
const packName = (id: string): string => PACK_LIST.find((p) => p.id === id)?.name ?? id;
const packRow = (): string => `<div class="destination"><span>여행지</span><b>${packUi.region}편</b><button data-do="atlas">지도에서 변경</button></div>`;


function common(): string {
  return `<div class="hrow"><span>턴 수</span>${seg('turnLimit', conf.turnLimit, [[15, '15턴'], [20, '20턴'], [30, '30턴'], [0, '끝까지']])}</div>
    <div class="hrow"><span>AI 수준</span>${seg('aiLevel', conf.aiLevel, [[1, '부린이'], [2, '발품꾼'], [3, '집장이'], [4, '큰 손']])}</div>`;
}

/** 아직 열지 않은 도시에서는 새 판과 방 만들기 대신 지도로 안내한다. 튜토리얼과 시티투어는 모든 도시에서 해 볼 수 있다 */
const mapFirst = (): string => (wallet().home === null
  ? `<p class="hhint need">먼저 <b>시작 지역</b>을 골라 주세요. 그 도시는 무료로 열려요.</p>
  <button class="go primary" data-do="hometown">시작 지역 고르기</button>`
  : `<p class="hhint need"><b>${packUi.region}편</b>은 아직 잠겨 있어요. 지도에서 포인트로 열거나 이미 연 도시로 떠나 보세요.</p>
  <button class="go primary" data-do="atlas">지도에서 도시 고르기</button>`);

function hereHtml(): string {
  const res = resolveHere();
  if (pickSeat < 0 || conf.seats[pickSeat] !== 'human') pickSeat = conf.seats.findIndex((k) => k === 'human');
  const rows = conf.seats
    .map((k, i) => {
      const c = COLORS.find((x) => x.id === res[i]) ?? COLORS[i];
      const name = k === 'human' ? `<input class="hname" data-i="${i}" value="${esc(conf.names[i] ?? '')}" maxlength="6" aria-label="${i + 1}번 자리 이름">` : `<em>${k === 'ai' ? `AI · ${c.name}` : '빈자리'}</em>`;
      const face = k === 'off' ? `<img src="img/${c.id}-front.webp" alt="">` : `<button type="button" class="hpv${pickSeat === i ? ' on' : ''}" data-pickseat="${i}" aria-label="${i + 1}번 자리 말 고르기, 지금 ${c.name}" ${k === 'human' ? '' : 'disabled'}><img src="img/${c.id}-front.webp" alt=""></button>`;
      return `<div class="hseat${k === 'off' ? ' off' : ''}${pickSeat === i ? ' pk' : ''}" style="--c:${c.color}">${face}${name}${seg(`seat${i}`, k, i === 0 ? [['human', '사람'], ['ai', 'AI']] : [['human', '사람'], ['ai', 'AI'], ['off', '빈자리']])}</div>`;
    })
    .join('');
  const people = conf.seats.filter((k) => k === 'human').length;
  const places = conf.seats.filter(k=>k!=='off').length;
  const region = wallet().home;
  const prizes = Array.from({length:places},(_,i)=>finishPoints(people,i+1,region));
  let pick = '<p class="hhint">사람 자리가 없어요. AI는 남은 말을 알아서 골라요.</p>';
  if (pickSeat >= 0) {
    const taken: Record<string, string> = {};
    conf.seats.forEach((k, j) => {
      const id = conf.chars?.[j];
      if (k === 'human' && j !== pickSeat && id && res[j] === id) taken[id] = conf.names[j] || `${j + 1}번`;
    });
    pick = cardsHtml(res[pickSeat], taken, `말 고르기 <small>${esc(conf.names[pickSeat] || `${pickSeat + 1}번 자리`)} · 사람 자리를 눌러 바꿔요</small>`);
  }
  const ads = adsOffered()
    ? `<div class="hgo2"><button class="go" data-do="bonus">광고 보고 고장 이야기 <small>선택 · 승부는 그대로</small></button>
    <button class="go" data-do="cheer">무료 플레이 응원 <small>선택형 광고</small></button></div>`
    : '';
  const classBtn = playBuild
    ? `<div class="hgo2"><button class="go" data-do="classmode">${esc(classModeLabel())} <small>보호자 확인 뒤 바뀌어요</small></button></div>`
    : '';
  return `${packRow()}<div class="hseats">${rows}</div>${pick}${common()}
    ${isOpen(packId) ? `<button class="go primary" data-do="play">시작하기 <small>${people ? `${places>1 ? `1~${places}위` : '1위'} · ${prizes.join(' / ')}점` : 'AI끼리'}</small></button>` : mapFirst()}
    <div class="hgo2"><button class="go" data-do="tutorial">튜토리얼 <small>처음이라면 여기부터</small></button>
    <button class="go" data-do="watch">시티투어 <small>${packUi.region} 한 바퀴 · AI 훈수</small></button></div>${ads}${classBtn}`;
}

function makeHtml(): string {
  if (room && room.kind === 'host') return lobbyHtml();
  if (!isOpen(packId)) return packRow() + mapFirst();
  const bonus = bonusOf(wallet().home);
  const rewards = [1,2,3,4].map(rank=>finishPoints(2,rank)).join('·');
  return `${packRow()}<div class="hrow"><span>내 이름</span><input class="hname" id="hMyName" value="${esc(conf.myName)}" maxlength="6" placeholder="이름"></div>
    <div class="hrow"><span>방 종류</span>${seg('roomMode', roomMode, [['home', '각자 기기'], ['tv', '교실 (큰 화면)']])}</div>
    <p class="hhint">${roomMode === 'tv' ? '이 기기에는 게임판만 떠요. 방장도 플레이하려면 다른 기기로 참가하세요. 이 기기에는 학생 중 가장 높은 순위로 한 번만 포인트가 쌓여요.' : '방장도 이 기기에서 함께 플레이해요. 친구는 각자 기기로 참가해요.'} 빈자리는 AI가 채워요. 완주하면 1~4위 순서로 ${rewards}점을 받아요. 사람이 3명이면 2배, 4명이면 3배예요.${bonus ? ` 작은 도시 보너스 ${bonus}점도 더해요.` : ''}</p>
    ${common()}
    <button class="go primary" data-do="make" ${busy ? 'disabled' : ''}>${busy ? '여는 중…' : roomMode === 'tv' ? '판만 보여 주는 방 만들기' : '방 만들기'}</button>`;
}

function seatList(r: Room): string {
  const seats = r.seats();
  const rows = seats
    .map((s, i) => {
      const c = CHARACTERS.find((x) => x.id === s.char) ?? COLORS[i];
      return `<li style="--c:${c?.color ?? '#888'}"><img src="img/${c?.id ?? 'sejong'}-front.webp" alt=""><b>${esc(s.name)}</b><small class="who">${esc(c?.name ?? '')}</small>${s.bot ? '<small>AI</small>' : s.uid === r.myUid ? '<small>나</small>' : ''}${r.canEdit && s.uid !== r.myUid ? `<button class="ghost" data-do="kick" data-uid="${esc(s.uid)}" aria-label="${esc(s.name)} 빼기">빼기</button>` : ''}</li>`;
    })
    .join('');
  const empty = Array.from({ length: Math.max(0, 4 - seats.length) }, () => '<li class="empty"><i></i>빈자리 (시작하면 AI)</li>').join('');
  return `<ol class="hlist">${rows}${empty}</ol>${roomPick(r)}`;
}

/** 방 안에서 내 말 고르기 (방장·참가자 모두). 다른 사람이 고른 말은 잠긴다. 교실 방의 방장은 앉지 않으므로 없다 */
function roomPick(r: Room): string {
  const me = r.mySeat();
  if (me === null) return r.mode === 'tv' ? '<p class="hhint">학생들이 각자 기기에서 자기 말을 골라요.</p>' : '';
  const seats = r.seats();
  const taken: Record<string, string> = {};
  seats.forEach((s, j) => {
    if (j !== me && !s.bot && s.char) taken[s.char] = s.name;
  });
  let cur = seats[me]?.char;
  if (localPick && r.kind === 'guest') {
    if (cur === localPick) localPick = '';
    else if (!taken[localPick]) cur = localPick;
  }
  return cardsHtml(cur, taken, '내 말 고르기 <small>이미 고른 말은 잠겨요</small>', r.pack());
}

function lobbyHtml(): string {
  const r = room!;
  return `<div class="hcode"><small>방 번호</small><b>${esc(r.code ?? '')}</b><span>${esc(packName(r.pack()))} · ${r.mode === 'tv' ? '교실 · 이 기기는 큰 화면' : '각자 기기 · 방장도 참가'}</span></div>
    <p class="hhint">다른 기기에서 동네방네를 열고 <b>참가하기</b>에 이 번호를 넣으면 들어와요. 연결이 끊기면 AI가 이동만 해요.</p>
    ${seatList(r)}
    <div class="hbtns"><button data-do="addBot" ${r.seats().length >= 4 ? 'disabled' : ''}>AI 넣기</button><button class="ghost" data-do="close">방 닫기</button></div>
    <button class="go primary" data-do="start">시작하기 <small>${r.turnLimit() ? `${r.turnLimit()}턴` : '끝까지'}</small></button>`;
}

function joinHtml(): string {
  if (room && room.kind === 'guest') {
    return `<div class="hcode"><small>방 번호</small><b>${esc(room.code ?? '')}</b><span>${esc(packName(room.pack()))} · 방장이 시작하기를 기다려요</span></div>
      ${seatList(room)}
      <button class="go" data-do="leave">나가기</button>`;
  }
  return `<div class="hrow"><span>방 번호</span><input class="hname" id="hCode" inputmode="numeric" maxlength="4" value="${esc(joinCode)}" placeholder="4자리"></div>
    <div class="hrow"><span>내 이름</span><input class="hname" id="hJoinName" value="${esc(conf.myName)}" maxlength="6" placeholder="이름"></div>
    <button class="go primary" data-do="join" ${busy ? 'disabled' : ''}>${busy ? '들어가는 중…' : '참가하기'}</button>`;
}

function checkpoint() {
  const value = window.dongneCheckpoint?.value;
  return value && value.until > Date.now() && PACK_LIST.some(p => p.id === value.pack) ? value : null;
}
function continueButton() {
  const value = checkpoint();
  if (!value || room) return '';
  const minutes = Math.ceil((value.until - Date.now()) / 60000);
  return `<button class="go" data-do="continue" id="hContinue" ${busy ? 'disabled' : ''}>
    <span>${busy ? '불러오는 중…' : '▶ 이어서 하기'}</span><small>${esc(packName(value.pack))} · ${value.mode === 'room' ? '멀티' : '이 기기로'} · ${value.turn}턴 · ${minutes}분 남음</small></button>`;
}
function render(): void {
  const tabs = ([['here', '이 기기로'], ['make', '방 만들기'], ['join', '참가하기']] as const)
    .map(([k, l]) => `<button type="button" role="tab" data-tab="${k}" class="${tab === k ? 'on' : ''}" aria-selected="${tab === k}">${l}</button>`)
    .join('');
  // 방은 방장이 고른 판으로 한다(판이 몇 개가 되든). 참가자는 방의 판으로 바꿔 연다 (2026-12-11 요청)
  const body = tab === 'here' ? hereHtml() : tab === 'make' ? makeHtml() : joinHtml();
  map.update(!!room || busy || tab==='join', tab==='here' && !room && !busy && isOpen(packId)
    ? packUi.region+'편 시작하기' : '');
  const focus = document.activeElement as HTMLInputElement | null;
  const keep = focus && panel.contains(focus) && focus.tagName === 'INPUT' ? { id: focus.id, i: focus.dataset.i, pos: focus.selectionStart } : null;
  panel.innerHTML = `${continueButton()}<div class="htabs" role="tablist">${tabs}</div><div class="hbody">${body}${msg ? `<p class="hmsg" role="alert">${esc(msg)}</p>` : ''}</div>`;
  if (keep) {
    const el = (keep.id ? panel.querySelector(`#${keep.id}`) : panel.querySelector(`.hname[data-i="${keep.i}"]`)) as HTMLInputElement | null;
    if (el) {
      el.focus();
      if (keep.pos !== null) el.setSelectionRange(keep.pos, keep.pos);
    }
  }
}

function sound(): void {
  $('hVoice').textContent = audio.voiceOn ? '음성 켬' : '음성 끔';
  $('hBgm').textContent = audio.bgmOn ? '음악 켬' : '음악 끔';
}

let tip = '';
function app(): void {
  // 설치 단추는 늘 보인다: 바로 설치할 수 있으면 설치 창, 아니면 기기별 방법을 알려 준다
  const ib = $('hInstall') as HTMLButtonElement;
  if(playBuild){
    ib.textContent=adsRemoved()?'광고 제거됨 · 구매 복원':'광고 제거 · 구매 복원';
    return;
  }
  ib.textContent = pwa.installed ? '앱으로 설치됨' : '앱으로 설치';
  ib.disabled = pwa.installed;
  ib.classList.toggle('primary', pwa.canInstall);
  $('hIos').hidden = !tip;
  $('hIos').textContent = tip;
  const u = $('hUpdate') as HTMLButtonElement;
  u.textContent = { none: '업데이트 확인', checking: '확인하는 중…', latest: '최신 버전이에요', ready: '새 버전으로 바꾸기' }[pwa.update];
  u.disabled = pwa.update === 'checking';
  u.classList.toggle('primary', pwa.update === 'ready');
}

function show(): void {
  home.hidden = false;
  $('boarding').hidden = true;
  audio.setTrack('home');
  sound();
  render();
}

/** 참가하기: 방의 판이 이 기기에서 고른 판과 다르면, 방의 판으로 바꿔 다시 불러온 뒤 저절로 다시 들어간다 */
const AUTOJOIN = 'dongne-autojoin';
async function doJoin(name: string): Promise<void> {
  const r = await withNet(async () => GuestRoom.join(await getNet(), joinCode, name));
  if (!r) return;
  const want = r.pack();
  if (want !== packId) {
    if (!PACK_LIST.some((p) => p.id === want)) {
      r.leave();
      msg = '이 방의 판이 이 기기에 아직 없어요. 앱을 업데이트한 뒤 다시 들어와 주세요.';
      return render();
    }
    try { sessionStorage.setItem(AUTOJOIN, JSON.stringify({ code: joinCode, name })); } catch { /* 안 되면 번호를 다시 넣으면 된다 */ }
    msg = `${packName(want)} 방이에요. 판을 바꿔서 들어가요…`;
    render();
    return setPack(want, false); // 다시 불러온다
  }
  follow(r);
}

/** 방에 들어간 뒤: 판이 시작되면 홈을 닫고 판을 연다 */
function follow(r: Room): void {
  room = r;
  unwatch?.();
  const update = () => {
    if (room !== r) return;
    if (r.status() === 'closed') {
      msg = '방이 닫혔어요.';
      drop(false);
      return render();
    }
    if (r.status() === 'play' && r.state()) {
      unwatch?.();
      unwatch = null;
      setSlowPace(true);
      setupBoard();
      w.__dn.startRoom(r);
      room = null; // 이제 판(app.js)이 방을 쥔다. 홈으로 돌아오면 그쪽에서 나간다
      return;
    }
    render();
  };
  unwatch = r.watch(update);
  update();
}

function drop(leave = true): void {
  unwatch?.();
  unwatch = null;
  if (leave && room) room.leave();
  room = null;
}

async function withNet<T>(job: () => Promise<T>): Promise<T | null> {
  busy = true;
  msg = '';
  render();
  try {
    return await job();
  } catch (e) {
    msg = e instanceof Error ? e.message : '연결이 안 돼요. 잠시 뒤 다시 해 주세요.';
    return null;
  } finally {
    busy = false;
    render();
  }
}

panel.addEventListener('click', async (e) => {
  const t = e.target as HTMLElement;
  if (t.closest('[data-do=atlas]')) {
    $('atlas').scrollIntoView({block:'start'});
    $('atlas').querySelector<HTMLButtonElement>('[aria-pressed=true],.region.here')?.focus({preventScroll:true});
    return;
  }
  const tb = t.closest<HTMLElement>('[data-tab]');
  if (tb) {
    if (tab !== 'make' && tb.dataset.tab === 'make') roomMode = 'home';
    tab = tb.dataset.tab as typeof tab;
    msg = '';
    return render();
  }
  const sb = t.closest<HTMLElement>('[data-seg] button');
  if (sb) {
    const name = sb.closest<HTMLElement>('[data-seg]')!.dataset.seg!;
    const v = sb.dataset.v!;
    if (name.startsWith('seat')) conf.seats[Number(name.slice(4))] = v as SeatKind;
    else if (name === 'turnLimit') conf.turnLimit = Number(v);
    else if (name === 'aiLevel') conf.aiLevel = Number(v) as 1 | 2 | 3 | 4;
    else if (name === 'roomMode') roomMode = v as RoomMode;
    save();
    return render();
  }
  const ps = t.closest<HTMLElement>('[data-pickseat]');
  if (ps && !(ps as HTMLButtonElement).disabled) {
    pickSeat = Number(ps.dataset.pickseat);
    return render();
  }
  const pk = t.closest<HTMLElement>('[data-pick]');
  if (pk && !(pk as HTMLButtonElement).disabled) {
    const id = pk.dataset.pick!;
    if (room) {
      const err = room.setChar(id);
      msg = err ?? '';
      if (!err) localPick = id;
    } else if (pickSeat >= 0) {
      if (!conf.chars) conf.chars = [null, null, null, null];
      conf.chars[pickSeat] = id;
      save();
    }
    return render();
  }
  const b = t.closest<HTMLElement>('[data-do]');
  if (!b) return;
  const act = b.dataset.do;
  if(act==='continue')return void continueGame();
  if(act==='access')return openStore();
  if(act==='classmode'){void toggleClassMode().then(()=>render());return}
  if(act==='hometown')return void map.pickHome();
  if(act==='bonus'){void offerBonusStory();return}
  if(act==='cheer'){void offerCheer();return}
  if ((act === 'play' || act === 'make') && !isOpen(packId)) return render(); // 다른 탭에서 바뀐 경우
  if (act === 'play' || act === 'watch' || act === 'tutorial') {
    restoreFullscreen();
    setSlowPace(false);
    setupBoard();
    if (act !== 'tutorial') {
      const solo = act === 'watch' || conf.seats.filter((k) => k === 'human').length === 1;
      if (!(await beforeNewGame({ room: !!room, solo }))) return;
    }
    w.__dn.start(act === 'play' ? 'direct' : act === 'tutorial' ? 'tutorial' : 'auto', { seats: conf.seats, names: conf.names, chars: resolveHere(), turnLimit: conf.turnLimit, aiLevel: conf.aiLevel });
    return;
  }
  if (act === 'make') {
    restoreFullscreen();
    const name = conf.myName.trim() || '방장';
    setSlowPace(true);
    const r = await withNet(async () => HostRoom.create(await getNet(), roomMode, name, conf.turnLimit, conf.aiLevel, packId));
    if (r) { roomMode = 'home'; follow(r); }
    return;
  }
  if (act === 'join') {
    if (!isRoomCode(joinCode)) {
      msg = '방 번호는 숫자 4자리예요.';
      return render();
    }
    const name = conf.myName.trim();
    if (!name) {
      msg = '이름을 넣어 주세요.';
      return render();
    }
    restoreFullscreen();
    return void doJoin(name);
  }
  if (!room) return;
  if (act === 'addBot') room.addBot();
  else if (act === 'kick') room.removeSeat(b.dataset.uid!);
  else if (act === 'start') {
    const err = room.start();
    if (err) {
      msg = err;
      render();
    }
  } else if (act === 'close' || act === 'leave') {
    drop(true);
    render();
  }
});

panel.addEventListener('input', (e) => {
  const t = e.target as HTMLInputElement;
  if (t.dataset.i !== undefined) conf.names[Number(t.dataset.i)] = t.value.slice(0, 6);
  else if (t.id === 'hMyName' || t.id === 'hJoinName') conf.myName = t.value.slice(0, 6);
  else if (t.id === 'hCode') joinCode = t.value.replace(/\D/g, '').slice(0, 4);
  save();
});

$('homeBtn').addEventListener('click', () => {
  cancelBreakIfLeftResult();
  w.__dn.stop();
  drop(true);
  show();
});
// 소리 단추는 위 띠 단추를 그대로 눌러서 두 곳 표시가 늘 같게 한다
$('hVoice').addEventListener('click', () => { $('voiceBtn').click(); sound(); });
$('hBgm').addEventListener('click', () => { $('bgmBtn').click(); sound(); });
$('hInstall').addEventListener('click', () => {
  if(playBuild)return openStore();
  if (pwa.canInstall) {
    tip = '';
    void pwa.install();
  } else if (pwa.iosHint) tip = '아이폰·아이패드: 아래 공유 단추 → "홈 화면에 추가"를 눌러요.';
  else tip = '브라우저 메뉴(⋮ 또는 공유)에서 "앱 설치" 또는 "홈 화면에 추가"를 눌러요.';
  app();
});
$('hUpdate').addEventListener('click', () => void pwa.applyOrCheck());
$('hVer').textContent = `버전 ${BUILD}`;
pwa.onChange(app);
app();

if(playBuild)document.addEventListener('ads-changed',()=>{app();if(!home.hidden && !room)render()});
if (!w.__dn) show();
// 방의 판으로 바꿔 다시 불러왔으면 그 방에 저절로 다시 들어간다
try {
  const aj = JSON.parse(sessionStorage.getItem(AUTOJOIN) ?? 'null') as { code: string; name: string } | null;
  sessionStorage.removeItem(AUTOJOIN);
  if (aj && isRoomCode(aj.code)) {
    if (home.hidden) show();
    tab = 'join';
    joinCode = aj.code;
    void doJoin(aj.name);
  }
} catch { /* */ }
// 방에 다시 들어가는 중이거나 바로 판을 연 주소에서는 묻지 않는다
const AUTO_CONTINUE = 'dongne-open-checkpoint';
async function continueGame() {
  const value = checkpoint();
  if (!value || busy || room) return render();
  restoreFullscreen();
  if (value.pack !== packId) {
    try { sessionStorage.setItem(AUTO_CONTINUE,String(value.until)); } catch { /* second click */ }
    return setPack(value.pack,false);
  }
  try {
    const data = JSON.parse(value.body);
    if (value.mode === 'solo') {
      setSlowPace(false);
      setupBoard();
      w.__dn.restoreSolo(data);
      return;
    }
    setSlowPace(true);
    const live = await withNet(async () => resumeRoom(await getNet(), data.code, data));
    if (live) {
      if (!live.pauseInfo?.()) void window.dongneCheckpoint?.write(null).catch(() => {});
      return follow(live);
    }
    if (!msg) {
      msg = '이미 끝났거나 저장 시간이 지난 방이에요.';
      void window.dongneCheckpoint?.write(null).then(render).catch(() => {});
    }
  } catch { msg = '저장된 판을 불러오지 못했어요. 다시 시도해 주세요.'; }
  render();
}
async function resumeOrWelcome() {
  if (window.dongneResume?.data) await restoreSession();
  const saved = checkpoint();
  if (saved) {
    let auto = false;
    try {
      auto = sessionStorage.getItem(AUTO_CONTINUE) === String(saved.until);
      sessionStorage.removeItem(AUTO_CONTINUE);
    } catch { /* storage blocked */ }
    const timer = setInterval(() => {
      if (home.hidden || !checkpoint() || !document.getElementById('hContinue')) clearInterval(timer);
      if (!home.hidden && document.getElementById('hContinue')) render();
    },30000);
    return auto ? continueGame() : render();
  }
  const hint = interruptedRoom();
  if (hint && PACK_LIST.some(p => p.id === hint.pack)) {
    if (hint.pack !== packId) return setPack(hint.pack, false);
    setSlowPace(true);
    const live = await withNet(async () => resumeRoom(await getNet(), hint.code));
    if (live) return follow(live);
    if (msg) {
      msg = '이전 방에 연결하지 못했어요. 새로고침하면 다시 시도해요.';
      return render();
    }
    forgetRoom(hint.code);
  }
  if (shouldAskHome()) void map.pickHome();
}
if (!home.hidden && tab !== 'join') void resumeOrWelcome();
}
