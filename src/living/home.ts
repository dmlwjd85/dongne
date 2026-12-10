/* 홈 화면 (시안 D · 밤의 판)
 * 주소에 장면·방식이 없으면 app.js가 판을 멈춰 두고(window.__dn.atHome) 여기서 고를 때까지 기다린다.
 * 왼쪽 판에서 세 가지 중 하나를 고른다:
 *  - 이 기기로: 자리 4개를 사람·AI·빈자리로 정하고 바로 시작 (사람이 여럿이면 한 기기로 돌아가며)
 *  - 방 만들기: 교실(큰 화면에 판, 학생은 각자 기기) 또는 집(모두 각자 기기) 방을 열고, 4자리 번호로 모은 뒤 시작
 *  - 참가하기: 방 번호와 이름을 넣고 기다리면 방장이 시작할 때 판이 열린다
 * 턴 수(15·20·30·끝까지), AI 수준, 연출 속도는 공통 설정.
 * 위 띠의 "처음 화면" 단추로 언제든 돌아온다. */
import './home.css';
import { pwa, BUILD } from '../pwa';
import { getNet } from '../sync/net';
import { GuestRoom, HostRoom, isRoomCode, setSlowPace, type Room, type RoomMode } from '../sync/room';
import { CHARACTERS } from '../characters';

type SeatKind = 'human' | 'ai' | 'off';
interface Conf {
  seats: SeatKind[];
  names: string[];
  turnLimit: number;
  aiLevel: 1 | 2 | 3;
  speed: number;
}
interface Dn {
  atHome?: boolean;
  start(mode: 'direct' | 'auto', conf?: Conf): void;
  startRoom(room: Room, conf?: { speed: number }): void;
  stop(): void;
}
interface Mix {
  voiceOn: boolean;
  bgmOn: boolean;
  setTrack(name: string): void;
}

const w = window as unknown as { __dn: Dn; DN: { audio: Mix } };
const $ = (id: string) => document.getElementById(id) as HTMLElement;
const home = $('home');
const panel = $('hPanel');
const audio = w.DN.audio;

const COLORS = ['sejong', 'sunsin', 'yeongsil', 'heojun'].map((id) => CHARACTERS.find((c) => c.id === id)!);
const KEY = 'dongne-home-conf';
const esc = (t: string) => t.replace(/[&<>"']/g, (m) => `&#${m.charCodeAt(0)};`);

function load(): Conf & { myName: string; roomMode: RoomMode } {
  const d = { seats: ['human', 'ai', 'ai', 'ai'] as SeatKind[], names: ['하준', '서윤', '도윤', '지아'], turnLimit: 20, aiLevel: 2 as const, speed: 1, myName: '', roomMode: 'tv' as RoomMode };
  try {
    const v = JSON.parse(localStorage.getItem(KEY) ?? 'null');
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
let room: Room | null = null;
let unwatch: (() => void) | null = null;
let busy = false;
let msg = '';
let joinCode = '';

const seg = (name: string, cur: string | number, items: [string | number, string][]) =>
  `<div class="hseg" role="radiogroup" data-seg="${name}">${items
    .map(([v, l]) => `<button type="button" data-v="${v}" class="${String(v) === String(cur) ? 'on' : ''}" aria-pressed="${String(v) === String(cur)}">${l}</button>`)
    .join('')}</div>`;

function common(): string {
  return `<div class="hrow"><span>턴 수</span>${seg('turnLimit', conf.turnLimit, [[15, '15턴'], [20, '20턴'], [30, '30턴'], [0, '끝까지']])}</div>
    <div class="hrow"><span>AI 수준</span>${seg('aiLevel', conf.aiLevel, [[1, '쉬움'], [2, '보통'], [3, '어려움']])}</div>
    <div class="hrow"><span>연출 속도</span>${seg('speed', conf.speed, [[1, '1×'], [2, '2×'], [4, '4×']])}</div>`;
}

function hereHtml(): string {
  const rows = conf.seats
    .map((k, i) => {
      const c = COLORS[i];
      const name = k === 'human' ? `<input class="hname" data-i="${i}" value="${esc(conf.names[i] ?? '')}" maxlength="6" aria-label="${i + 1}번 자리 이름">` : `<em>${k === 'ai' ? `AI · ${c.name}` : '빈자리'}</em>`;
      return `<div class="hseat${k === 'off' ? ' off' : ''}" style="--c:${c.color}"><img src="img/${c.id}-front.webp" alt="${c.name}">${name}${seg(`seat${i}`, k, i === 0 ? [['human', '사람'], ['ai', 'AI']] : [['human', '사람'], ['ai', 'AI'], ['off', '빈자리']])}</div>`;
    })
    .join('');
  const people = conf.seats.filter((k) => k === 'human').length;
  return `<div class="hseats">${rows}</div>${common()}
    <button class="go primary" data-do="play">시작하기 <small>${people ? `사람 ${people} · AI ${conf.seats.filter((k) => k === 'ai').length}` : 'AI끼리'}</small></button>
    <button class="go" data-do="watch">자동 진행 구경 <small>AI 넷이 두는 판</small></button>`;
}

function makeHtml(): string {
  if (room && room.kind === 'host') return lobbyHtml();
  return `<div class="hrow"><span>내 이름</span><input class="hname" id="hMyName" value="${esc(conf.myName)}" maxlength="6" placeholder="이름"></div>
    <div class="hrow"><span>방 종류</span>${seg('roomMode', conf.roomMode, [['tv', '교실 (큰 화면)'], ['home', '집 (각자 기기)']])}</div>
    <p class="hhint">${conf.roomMode === 'tv' ? '이 기기는 판만 크게 보여 주고, 학생들은 각자 기기로 참가해요.' : '나도 한 자리에 앉고, 다른 사람은 각자 기기로 참가해요.'} 빈자리는 AI가 채워요.</p>
    ${common()}
    <button class="go primary" data-do="make" ${busy ? 'disabled' : ''}>${busy ? '여는 중…' : '방 만들기'}</button>`;
}

function seatList(r: Room): string {
  const seats = r.seats();
  const rows = seats
    .map((s, i) => `<li style="--c:${COLORS[i]?.color ?? '#888'}"><i></i><b>${esc(s.name)}</b>${s.bot ? '<small>AI</small>' : s.uid === r.myUid ? '<small>나</small>' : ''}${r.canEdit && s.uid !== r.myUid ? `<button class="ghost" data-do="kick" data-uid="${esc(s.uid)}" aria-label="${esc(s.name)} 빼기">빼기</button>` : ''}</li>`)
    .join('');
  const empty = Array.from({ length: Math.max(0, 4 - seats.length) }, () => '<li class="empty"><i></i>빈자리 (시작하면 AI)</li>').join('');
  return `<ol class="hlist">${rows}${empty}</ol>`;
}

function lobbyHtml(): string {
  const r = room!;
  return `<div class="hcode"><small>방 번호</small><b>${esc(r.code ?? '')}</b><span>${r.mode === 'tv' ? '교실 · 이 기기는 큰 화면' : '집 · 각자 기기'}</span></div>
    <p class="hhint">다른 기기에서 동네방네를 열고 <b>참가하기</b>에 이 번호를 넣으면 들어와요.</p>
    ${seatList(r)}
    <div class="hbtns"><button data-do="addBot" ${r.seats().length >= 4 ? 'disabled' : ''}>AI 넣기</button><button class="ghost" data-do="close">방 닫기</button></div>
    <button class="go primary" data-do="start">시작하기 <small>${r.turnLimit() ? `${r.turnLimit()}턴` : '끝까지'}</small></button>`;
}

function joinHtml(): string {
  if (room && room.kind === 'guest') {
    return `<div class="hcode"><small>방 번호</small><b>${esc(room.code ?? '')}</b><span>방장이 시작하기를 기다려요</span></div>
      ${seatList(room)}
      <button class="go" data-do="leave">나가기</button>`;
  }
  return `<div class="hrow"><span>방 번호</span><input class="hname" id="hCode" inputmode="numeric" maxlength="4" value="${esc(joinCode)}" placeholder="4자리"></div>
    <div class="hrow"><span>내 이름</span><input class="hname" id="hJoinName" value="${esc(conf.myName)}" maxlength="6" placeholder="이름"></div>
    <div class="hrow"><span>연출 속도</span>${seg('speed', conf.speed, [[1, '1×'], [2, '2×'], [4, '4×']])}</div>
    <button class="go primary" data-do="join" ${busy ? 'disabled' : ''}>${busy ? '들어가는 중…' : '참가하기'}</button>`;
}

function render(): void {
  const tabs = ([['here', '이 기기로'], ['make', '방 만들기'], ['join', '참가하기']] as const)
    .map(([k, l]) => `<button type="button" role="tab" data-tab="${k}" class="${tab === k ? 'on' : ''}" aria-selected="${tab === k}">${l}</button>`)
    .join('');
  const body = tab === 'here' ? hereHtml() : tab === 'make' ? makeHtml() : joinHtml();
  const focus = document.activeElement as HTMLInputElement | null;
  const keep = focus && panel.contains(focus) && focus.tagName === 'INPUT' ? { id: focus.id, i: focus.dataset.i, pos: focus.selectionStart } : null;
  panel.innerHTML = `<div class="htabs" role="tablist">${tabs}</div><div class="hbody">${body}${msg ? `<p class="hmsg" role="alert">${esc(msg)}</p>` : ''}</div>`;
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
  audio.setTrack('home');
  sound();
  render();
}

/** 방에 들어간 뒤: 판이 시작되면 홈을 닫고 판을 연다 */
function follow(r: Room): void {
  room = r;
  unwatch?.();
  unwatch = r.watch(() => {
    if (room !== r) return;
    if (r.status() === 'closed') {
      msg = '방이 닫혔어요.';
      drop(false);
      return render();
    }
    if (r.status() === 'play' && r.state()) {
      unwatch?.();
      unwatch = null;
      home.hidden = true;
      setSlowPace(true);
      w.__dn.startRoom(r, { speed: conf.speed });
      room = null; // 이제 판(app.js)이 방을 쥔다. 홈으로 돌아오면 그쪽에서 나간다
      return;
    }
    render();
  });
  render();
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
  const tb = t.closest<HTMLElement>('[data-tab]');
  if (tb) {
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
    else if (name === 'aiLevel') conf.aiLevel = Number(v) as 1 | 2 | 3;
    else if (name === 'speed') conf.speed = Number(v);
    else if (name === 'roomMode') conf.roomMode = v as RoomMode;
    save();
    return render();
  }
  const b = t.closest<HTMLElement>('[data-do]');
  if (!b) return;
  const act = b.dataset.do;
  if (act === 'play' || act === 'watch') {
    home.hidden = true;
    setSlowPace(false);
    w.__dn.start(act === 'play' ? 'direct' : 'auto', { seats: conf.seats, names: conf.names, turnLimit: conf.turnLimit, aiLevel: conf.aiLevel, speed: conf.speed });
    return;
  }
  if (act === 'make') {
    const name = conf.myName.trim() || '방장';
    setSlowPace(true);
    const r = await withNet(async () => HostRoom.create(await getNet(), conf.roomMode, name, conf.turnLimit, conf.aiLevel));
    if (r) follow(r);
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
    const r = await withNet(async () => GuestRoom.join(await getNet(), joinCode, name));
    if (r) follow(r);
    return;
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
  w.__dn.stop();
  drop(true);
  show();
});
// 소리 단추는 위 띠 단추를 그대로 눌러서 두 곳 표시가 늘 같게 한다
$('hVoice').addEventListener('click', () => { $('voiceBtn').click(); sound(); });
$('hBgm').addEventListener('click', () => { $('bgmBtn').click(); sound(); });
$('hInstall').addEventListener('click', () => {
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

if (w.__dn.atHome) show();
