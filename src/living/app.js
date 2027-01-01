import { monitorRoom, forgetRoom } from '../sync/reconnect';
import {sceneCues} from './sound-cues';
import {playMs, livePace, stepMs, cameraMs, purchaseRest, DICE_MS, ROLL_RATE, MOMENT_MS, GROWN_MS} from './turn-pace';
import {openMoment, landmarkCard, landmarkStage, storyFor, onceEach, nth} from './moment';
import {tileLife} from './tile-life.js';
import {setupPrices} from './prices';
import {decisionClock} from './decision-clock';
import {sellerChoices, bindCounter} from '../ui/trade';
import {setupChoices} from './choices.js';
import {choiceMap} from './choice-map.js';
import {landOffer} from '../ui/land-offer';
import {newSeed} from '../engine/rng';
import {setupScorebook, summary, standings, ultStatus, ultBlock, ultDescription, heojunPreview, fundPreview} from './scorebook.js';
import {playBuild} from './play-store';
import {adsOffered,offerBonusStory,offerCheer} from './rewarded-ads';
import {beforeNewGame,clearInterstitialDue,onSoloFinished} from './ad-breaks';
import {noteReviewFinished} from './review-flow';
import {bonusOf,claimFinish,finishRanks,roomReceipt,isOpen,stateOf,wallet} from './points';
import {PLACES} from './places';
import {collect} from './collection';
import {createTour} from './tour-view.js';
import {cast,complete,styles} from './tour';
import {construct,prepareSite} from './construction.js';
import {aimPanel,aimControl} from './aim.js';
import { burstDouble, prepareDouble } from './double.js';
import { arrivalZone, prepareArrival, traceArrival } from './arrival.js';
import {drop} from './canvas-care';
import {labelCache} from './labels.js';
import {rehearse,until} from './rehearsal.js';
import {shrink,unpack} from './tile-pictures.js';
import {mapLife,sparkCanvas} from './tablet.js';
import {layout36,wideButtons,hasCityMap} from './dangjin36.js';
import {citySkin} from './city-skin.js';
import {labelOf,spreadLabels} from './map-labels.js';
import {sinkRegions,sinkPoint} from './box-map.js';
import {preloadPop,popImages,popPlace,popAim,popOut,clearPop} from './pop-out.js';
import {preview,cityArt,cityBoard,pawnImage} from './city.js';
import {walkPlan} from './pawn-walk';
import * as SALE from './sale.js';
import {eul, uro} from '../ui/text';
import {saleBidOf,saleWant} from '../engine/ai';
import {turnSeat,holdSeat,TURN_RING_HTML,TURN_ARROW_HTML} from './turn-mark';
/* 동네방네 당진편 · 살아 있는 판
 * 규칙은 규칙 엔진(src/engine, dn.ts가 window.DN으로 넘겨 줌)이 정하고,
 * 이 파일은 판 위에 말·건물 조각을 놓고 움직이는 화면만 맡는다. */
// Let players browse the atlas without decoding the board, grayscale layer or room.
export function setupControls() {
  const $ = id => document.getElementById(id);
  const {audio} = window.DN, GFX=window.GFX;
  function soundLabels() {
    $('voiceBtn').textContent = audio.voiceOn ? '음성 켬' : '음성 끔';
    $('voiceBtn').classList.toggle('on', audio.voiceOn);
    $('bgmBtn').textContent = audio.bgmOn ? '음악 켬' : '음악 끔';
    $('bgmBtn').classList.toggle('on', audio.bgmOn);
  }
  function gfxLabels() {
    for (const id of ['gfxBtn', 'hGfx']) { const b = $(id); if (b) { b.textContent = GFX.gfxLabel(); b.classList.toggle('on', !GFX.isLite()); } }
  }
  for (const id of ['gfxBtn', 'hGfx']) $(id)?.addEventListener('click', () => { GFX.cycleGfx(); gfxLabels(); });
  // 화질: 고화질 ↔ 빠른 반응. 그리는 방식이 처음에 정해지므로 화면을 다시 불러온다(게임 중이면 먼저 묻는다).
  for (const id of ['resBtn', 'hRes']) {
    const b = $(id);
    if (!b || !GFX.resLabel) continue;
    b.textContent = GFX.resLabel();
    b.classList.toggle('on', !!GFX.fastRes);
    b.addEventListener('click', () => {
      const playing = $('home').hidden;
      const next = GFX.fastRes ? '고화질' : '빠른 반응';
      if (playing && !confirm(`화질을 '${next}'${uro(next).slice(next.length)} 바꾸려면 화면을 다시 불러와요. 지금 게임은 처음부터 다시 시작해요. 바꿀까요?`)) return;
      GFX.switchRes();
    });
  }
  // 가볍게로 바뀌면(사람이 고르거나, 버벅임을 재서 자동으로) 확대해 둔 화면을 판 전체로 되돌린다
  GFX.onGfxChange(() => gfxLabels());
  gfxLabels();
  $('voiceBtn').addEventListener('click', () => { audio.toggleVoice(); soundLabels(); });
  $('bgmBtn').addEventListener('click', () => { audio.toggleBgm(); soundLabels(); });
  soundLabels();
  // 단추는 손이 닿는 순간 '딸깍' 하고 대답한다. 밀어서 넘기는 목록에서는 눌렀을 때만 낸다
  audio.preloadFx(['click']);
  const press = (e) => {
    const b = e.target.closest?.('button,[role=button]'), list = b?.closest('.pick');
    if (b && !b.disabled && (e.type === 'click') === !!list) audio.fx('click', 1, .32);
  };
  addEventListener('pointerdown', press, { capture: true, passive: true });
  addEventListener('click', press, true);
  const qs = new URLSearchParams(location.search);
  if (!playBuild && (qs.get('scene') || qs.has('mode') || qs.get('promo')==='1' || qs.has('seed') || qs.has('play'))) setupBoard();
}

export function setupBoard() {
'use strict';
const home=document.getElementById('home');
if (window.__dn) {
  if (document.getElementById('world').classList.contains('ready')) home.hidden=true;
  return;
}
const { E, R, SK, botAction, BOT_LEVEL_NAMES, TOUR, pack, ui: PUI, FX, TR, seatColor, esc, charById, audio, arriveLine, buyLine, guideLine, gradeOf, SEASONS, seasonOf, seasonSpan, Weather } = window.DN;
const PIMG = PUI.img; // 이 판의 그림 폴더 (판 바탕·칸 그림)
const board36=pack.tiles.length===36;
const fileId=i=>board36 && +i>13 ? +i-1 : i;
const adjusted=board36 ? layout36(window.GEO,window.ART,window.REGIONS) : null;
const GEO = adjusted?.geo ?? window.PACKART?.[pack.id]?.GEO ?? window.GEO;
if(adjusted){window.ART=adjusted.art;window.REGIONS=adjusted.regions;}
const $ = (id) => document.getElementById(id);
const won = E.won;
// 잠시 멈춤: 멈춰 있는 동안 기다림(sleep)이 끝나도 다음 단계로 가지 않고, 연출(Web Animations)·말 걸음·소리도 그 자리에서 선다
let paused = false;
let resumeWaiters = [];
const untilResumed = () => (paused ? new Promise((r) => resumeWaiters.push(r)) : Promise.resolve());
const sleep = (ms) => new Promise((r) => setTimeout(r, ms)).then(untilResumed);
/** 지금까지 바뀐 것이 한 장면으로 화면에 나갈 틈을 준다 */
const shown = () => new Promise((resolve) => {
  const late = setTimeout(resolve, 80); // 숨긴 화면에는 장면이 오지 않는다
  requestAnimationFrame(() => setTimeout(() => { clearTimeout(late); resolve(); }));
});
/** 태블릿: 카드, 안내판, 지도가 한꺼번에 바뀌면 약한 그래픽 칩은 그 한 장면에서 멈칫한다. 한 장면씩 나눠 보인다 */
const beat = () => (window.GFX?.tablet ? shown() : Promise.resolve());

// ---------------------------------------------------------------- 칸 모양 (판 그림 위에서 찍은 칸 윗면 네 꼭짓점)
const railTiles = GEO.tiles.map((t) => {
  // The board art already has a vanishing point. Increase the apparent
  // size of each button around its fixed centre once, before caching it.
  const depth = board36 ? 1 / (1 - Math.max(0,t.c[1]-470)/20500) : 1;
  const q = t.q.map(([x,y]) => [t.c[0]+(x-t.c[0])*depth,t.c[1]+(y-t.c[1])*depth]);
  const [tl, tr, br, bl] = q;
  const u = [(tr[0] - tl[0] + br[0] - bl[0]) / 2, (tr[1] - tl[1] + br[1] - bl[1]) / 2]; // 칸 가로(판 x축)
  const v = [(bl[0] - tl[0] + br[0] - tr[0]) / 2, (bl[1] - tl[1] + br[1] - tr[1]) / 2]; // 칸 세로(판 y축, 앞쪽 +)
  return { c: t.c, q, depth, u, v, w: Math.hypot(u[0], u[1]), d: Math.hypot(v[0], v[1]), ang: Math.atan2(u[1], u[0]) };
});
const TILES = board36 && (preview || hasCityMap(pack.id))
  ? wideButtons(railTiles) : railTiles;
const N = TILES.length;
const kindAt = (k) => pack.tiles.findIndex((t) => t.kind === k);
const I_START = 0, I_ISLAND = kindAt('island'), I_FEST = kindAt('festival'), I_TRAVEL = kindAt('travel');
const quadPts = (i, grow = 0) => {
  const t = TILES[i];
  return t.q.map(([x, y]) => {
    const dx = x - t.c[0], dy = y - t.c[1], l = Math.hypot(dx, dy) || 1;
    return `${(x + (dx / l) * grow).toFixed(1)},${(y + (dy / l) * grow).toFixed(1)}`;
  }).join(' ');
};
// 4분면: 0 뒤왼쪽 · 1 뒤오른쪽 · 2 앞왼쪽 · 3 앞오른쪽 (자리마다 자기 분면이 정해져 있어 서로 겹치지 않는다)
// 건물이 선 칸에서는 그 칸 그림의 건물 모양을 피해 미리 계산한 자리(ART slots)에 선다.
const QS = [[-1, -1], [1, -1], [-1, 1], [1, 1]];
// 산 칸은 버튼처럼 이만큼 튀어나와 있다 (말도 그 위에 선다)
const POP = 11;
// 무인도 구덩이(corner-<칸>-pit.webp): 들른 말은 구덩이 테두리에 서고, 갇힌 말은 구덩이 바닥에 선다.
// 구덩이 그림이 없는 도시는 예전 귀퉁이 그림 그대로 쓴다 (makeCorners가 끈다)
let islandPit = false;
const quadPos = (i, q, built = false) => {
  const t = TILES[i], [sx, sy] = QS[q];
  const a = window.ART.tiles[String(i)];
  const [ka, kb] = built && a && a.slots ? a.slots[q] : islandPit && i === I_ISLAND ? [0.47, 0.45] : [0.3, 0.27];
  return [t.c[0] + sx * ka * t.u[0] + sy * kb * t.v[0], t.c[1] + sx * ka * t.u[1] + sy * kb * t.v[1] - (built ? POP : 0)];
};
const HOME = [2, 3, 0, 1]; // 자리마다 늘 쓰는 분면
/** 구덩이 바닥에서 자리마다 서는 곳: 뒤쪽 벽에 붙어 서로 가리지 않게 */
const PIT_DROP = 19;
const pitPos = (q) => {
  const t = TILES[I_ISLAND], [sx, sy] = QS[q];
  const a = sx * 0.15, b = 0.03 + sy * 0.07;
  return [t.c[0] + a * t.u[0] + b * t.v[0], t.c[1] + a * t.u[1] + b * t.v[1] + PIT_DROP * t.depth];
};
const inPit = (s, k) => islandPit && !!s && s.players[k].alive && s.players[k].island > 0 && view.pos[k] === I_ISLAND && !view.moving.has(k);

// ---------------------------------------------------------------- 사람
const ART_CHARS = ['sejong', 'sunsin', 'yeongsil', 'heojun', 'jeongho', 'kimgu', 'gwansun', 'saimdang', 'seondeok']; // 판 위 그림이 있는 말 캐릭터
let CHARS = [...ART_CHARS];
/** 자리별로 겹치지 않는 캐릭터 목록: 사람이 고른 것을 먼저 지키고, 남은 자리(AI·고르지 않은 사람)는 남은 캐릭터를 차례로 받는다 */
function resolveChars(wants, humanFlags) {
  const out = wants.map(() => null), used = new Set();
  for (const pass of [true, false]) wants.forEach((w, k) => {
    if (humanFlags[k] !== pass || !w || !ART_CHARS.includes(w) || used.has(w) || out[k]) return;
    out[k] = w; used.add(w);
  });
  const free = ART_CHARS.filter((c) => !used.has(c));
  return out.map((c) => c ?? free.shift() ?? ART_CHARS[0]);
}
const NAMES = ['하준', '서윤', '도윤', '지아'];
const colorOf = (seat) => seatColor(CHARS[seat], seat);

// ---------------------------------------------------------------- 게임 설정 (홈 화면에서 고른다)
// seats: 자리 4개 각각 'human'(이 기기 사람) · 'ai' · 'off'(빈자리). 첫 자리는 늘 사람 또는 AI
const cfg = { seats: ['human', 'ai', 'ai', 'ai'], names: ['하준', '서윤', '도윤', '지아'], chars: [null, null, null, null], turnLimit: 20, aiLevel: 2 };
const humans = new Set(); // 이 기기에서 버튼을 누를 자리
const roomArrived = new Map(); // 판 번호(seq) → 이 기기가 그 판을 받은 때
let stopMonitor = null;
let room = null; // 온라인 방(src/sync/room.ts). 있으면 판은 방에서 받는다
let roomQueue = [];
let roomWake = null;
let roomUnwatch = null;
const NP = () => (S ? S.players.length : 4);
const isMine = (k) => humans.has(k);
// A shared device follows the person taking the turn. A connected device
// always marks its own seat, including during an opponent's turn.
const highlightedSeat = s => humans.size === 1 ? humans.values().next().value :
  isMine(s?.turn) ? s.turn : -1;

// ---------------------------------------------------------------- 상태
const qs = new URLSearchParams(location.search);
let S = null;
let mode = ['direct', 'tutorial'].includes(qs.get('mode')) ? qs.get('mode') : 'auto';
// 배속 단추는 없앴다(2026-12-11 "배속 기능 없애자"). speed는 1(보통) 하나이고,
// 4는 시험용(?speed=4)과 방 판이 많이 밀렸을 때 그 판 하나만 잠깐 쓴다.
const baseSpeed = Number(qs.get('speed')) >= 4 ? 4 : 1;
let speed = baseSpeed;
function setSpeed(v) { speed = v >= 4 ? 4 : 1; }
let gen = 0; // 새 게임·장면마다 올려서 이전 흐름을 멈춘다
let running = false;
const cues=sceneCues(audio,()=>gen,()=>paused);
const warm=line=>{ if(speed<4 && audio.voiceOn && line?.key)audio.preload(line.key) };
let visit=null;
function stopTour(){visit?.stop();visit=null;}
let humanResolve = null;
let tradeOpenSeq = -1; // '흥정하기'를 눌러 흥정 창을 연 판 상태 번호
const view = { pos: [0, 0, 0, 0], moving: new Set(), pawnXY: [null, null, null, null], heading: new Map() }; // heading: 걷는 말이 가고 있는 자리
let lettering = null; // 굳힌 판에 굽는 글자 (labels.js). 태블릿 그리기에서만 쓴다
const pieces = new Map(); // tile -> {el, key, owner}
const errors = [];
window.addEventListener('error', (e) => errors.push(String(e.message)));
window.addEventListener('unhandledrejection', (e) => errors.push(String(e.reason)));

// Keep the reading time in practice and city tours. Catch-up is driven by roomLoop.
const playing = () => livePace(mode, speed);
const D = ms => speed >= 4 ? ms / 4 : playing() ? playMs(ms) : ms * (visit?.promo ? .75 : visit ? .82 : 1.5);

// 화면 가볍게(약한 기기): 확대·먼지·그림자 번짐 같은 무거운 연출을 건너뛴다
const GFX = window.GFX || { isLite: () => false, cycleGfx() {}, gfxLabel: () => '', onGfxChange() {} };
const lite = () => GFX.isLite();
/** 덜 그리기 단계(frame-governor.ts): 약한 칩에 화소가 많은 화면에서 0 → 1로 스스로 내려간다 */
const gfxTier = () => GFX.tier?.() ?? 0;
/** 말 걷기·화면 이동·주사위 동안 장면 간격을 재게 한다 */
function watchMotion(run) {
  const end = GFX.motion?.();
  return end ? run.finally(end) : run;
}
const tablet = GFX.tablet, phone = !!GFX.phone; // phone: 휴대폰도 판은 태블릿처럼 한 장으로 그리지만, 흔들림과 조각 수는 휴대폰의 것을 지킨다

// ---------------------------------------------------------------- 카메라
const stage = $('stage'), world = $('world');
// ---------------------------------------------------------------- 큰 그림 = 조각 그림 (scripts/tile-board.py 와 같은 값)
// 휴대폰은 확대가 시작될 때 판 그림을 더 큰 크기로 다시 풀어(decode) 그리느라 0.1~0.3초씩 멈췄다(2026-12-12).
// 조각으로 깔면 화면에 보이는 조각 몇 개만 풀면 된다. 조각끼리 2px씩 겹친다.
const TILESETS = { base: { W: 2048, H: 2048, cols: 4, rows: 4 }, room: { W: 2720, H: 1530, cols: 4, rows: 2 } };
function tileBoxes({ W, H, cols, rows }) {
  const tw = Math.floor(W / cols), th = Math.floor(H / rows), OV = 2, out = [];
  for (let r = 0; r < rows; r += 1) for (let c = 0; c < cols; c += 1) {
    const x = Math.max(0, c * tw - OV), y = Math.max(0, r * th - OV);
    out.push({ k: `${r}${c}`, x, y, w: Math.min(W, (c + 1) * tw + OV) - x, h: Math.min(H, (r + 1) * th + OV) - y });
  }
  return out;
}
function layTiles() {
  // 판 바탕: 2048 좌표 그대로
  world.querySelector('.base').innerHTML = tileBoxes(TILESETS.base).map((t) => `<img class="tl" data-k="${t.k}" src="${PIMG}tiles/base-${t.k}.webp" alt="" decoding="async" style="left:${t.x}px;top:${t.y}px;width:${t.w}px;height:${t.h}px">`).join('');
  // 거실: 원본 2720×1530을 4720×2655로 늘려 깐다 → 위치·크기는 %로
  const R = TILESETS.room;
  const roomArt = citySkin(pack.id)?.room ?? 'img/tiles/room'; // 고장마다 다른 자리(city-skin.js)
  world.querySelector('.room').innerHTML = tileBoxes(R).map((t) => `<img class="tl" src="${roomArt}-${t.k}.webp" alt="" decoding="async" style="left:${(t.x / R.W * 100).toFixed(4)}%;top:${(t.y / R.H * 100).toFixed(4)}%;width:${(t.w / R.W * 100).toFixed(4)}%;height:${(t.h / R.H * 100).toFixed(4)}%">`).join('');
}
layTiles();
const city = cityArt(pack,TILES);
// 깊은 상자 판(box-map.js): 지도가 상자 바닥으로 내려가므로 지도 위의 자리도 모두 같이 옮긴다
if(city?.box){
  window.REGIONS=city.regions=sinkRegions(window.REGIONS || {},city.box.sink,city.box.floor);
  if(window.MAPLAND)window.MAPLAND=window.MAPLAND.map(poly=>poly.map(p=>sinkPoint(city.box.sink,p)));
}
world.classList.toggle("raised-board",!!city);
const board = city && cityBoard(world,stage,city,PIMG,tileBoxes(TILESETS.base));
const boardReady = board?.init();
const boarding=$('boarding');
boarding.classList.toggle('departing',!home.hidden);
boarding.querySelector('span').textContent=PUI.region+'편을 펼치는 중…';
boarding.hidden=false;
home.inert=$('top').inert=$('main').inert=true;
const retryTimer=setTimeout(()=>{boarding.querySelector('a').hidden=false},8000);
// 판(마름모처럼 돌아간 네모)의 실제 꼭짓점: 위 (504,138) · 오른쪽 (1946,412) · 아래 (1690,1900) · 왼쪽 (86,1547)
// 화면에 꽉 차게: 위·아래 꼭짓점(화면 왼쪽 위·오른쪽 아래 테두리 끝)이 살짝 잘릴 만큼 키운다
const VB = board36 ? {x:116,y:126,w:1800,h:1750} : { x: 86 + 30, y: 138 + 60, w: 1860 - 60, h: 1762 - 120 };
let camZ = null; // null이면 판 전체
let camNow = [0,0,1,1]; // 지금(또는 옮겨 가는 끝의) 화면 자리: 화면 x = [0] + 판 x × [2], 화면 y = [1] + 판 y × [3]
const CAM_CURVE = '.37,0,.63,1'; // city.js easing()과 같은 곡선
function camFit() {
  const W = stage.clientWidth, H = Math.max(1,stage.clientHeight - $('travelBar').offsetHeight);
  return { W, H, s: Math.min(W / VB.w, H / VB.h) };
}
/** 굳힌 판(tablet.js)을 판 전체를 볼 때의 화면 화소에 맞춘다. 창 크기가 바뀌면 다시 굽는다 */
function fitBoard() {
  const { W, s } = camFit(), dot = window.devicePixelRatio || 1;
  if (s > 0 && city?.models?.fit(s * Math.min(1.28, W / (1860 * s)) * dot, s * dot)) lettering?.update();
}
/** 배율 k로 다가갔을 때 판 한 눈금이 차지하는 화소. 그보다 촘촘히 그려 봐야 줄여서 보일 뿐이다 */
const pxAt = (k) => camFit().s * k * (window.devicePixelRatio || 1);
/** 도착한 고장을 보는 배율, 칸을 보는 배율 */
const regionZoom = () => (stage.clientWidth < 700 ? 2.5 : tablet ? 1.72 : 2.2);
const lotZoom = () => (stage.clientWidth < 700 ? 3.4 : tablet ? 2.45 : 3.0);
const edgeScale = () => Math.min(2, Math.max(1, Math.ceil(pxAt(lite() || reduceMotion() ? 1 : regionZoom()) * 4) / 4));
let closeSpot = null; // 다가가 멈출(멈춘) 자리. 판 전체를 볼 때는 null
/** 그 화면 자리에서 보이는 판의 네모와 한 눈금의 화소 */
function spotOf([x, y, sx, sy]) {
  const dot = window.devicePixelRatio || 1, w = Math.ceil(stage.clientWidth * dot), h = Math.ceil(stage.clientHeight * dot);
  const kx = sx * dot, ky = sy * dot, l = -x / sx, t = -y / sy;
  return { l, t, w, h, kx, ky, r: l + w / kx, b: t + h / ky };
}
/** z(camZ 꼴)를 볼 때의 화면 자리 [x, y, 가로 배율, 세로 배율] */
function camAt(z) {
  const { W, H, s } = camFit();
  let cx = VB.x + VB.w / 2, cy = VB.y + VB.h / 2, sc = s, fx = 0.5, fy = 0.5;
  if (z) {
    const small = W < 700;
    sc = s * (z.k ?? lotZoom());
    if (z.pt) { [cx, cy] = z.pt; fy = board36 ? 0.5 : small ? 0.42 : 0.46; if (z.at) [fx, fy] = z.at; } else {
      [cx, cy] = TILES[z.tile].c;
      if (!board36) {
        cy -= 30;
        fy = small ? 0.34 : 0.36;
      }
    }
  }
  // Fit the landscape stage without cropping the rail on narrow screens.
  // Keep zoom/pan affine, so the tablet can move a single cached texture.
  const sx = board36 && s ? sc * Math.min(1.28, W / (1860 * s)) : sc;
  const cam = [W*fx-cx*sx,H*fy-cy*sc,sx,sc];
  if (tablet && board36) {
    // 멈춘 자리에서는 판의 화소와 화면의 화소가 딱 맞게 선다. 어긋나면 한 장으로 구운 판(tablet.js)의 글자가 흐려진다
    const { left, top } = stage.getBoundingClientRect(), dot = window.devicePixelRatio || 1;
    cam[0] = Math.round((left + cam[0]) * dot) / dot - left;
    cam[1] = Math.round((top + cam[1]) * dot) / dot - top;
  }
  return cam;
}
function camApply(ms = 0) {
  const { W, H, s } = camFit(), camera = camNow = camAt(camZ), [, , sx, sc] = camera;
  // 작은 화면(판이 작게 보일 때)에서는 말의 받침과 소유자 표식을 조금 더 키운다
  const fk = Math.min(2.2, Math.max(1, 0.4 / s)).toFixed(2);
  if (world._fk !== fk) { world.style.setProperty('--marker-scale', fk); world._fk = fk; }
  const aspect = sx ? (sc/sx).toFixed(3) : '1';
  if (world._sealAspect !== aspect) {
    world.style.setProperty('--seal-aspect',aspect);
    world._sealAspect = aspect;
  }
  if (tablet && board36) {
    fitBoard();
    closeSpot = camZ && spotOf(camera);
    city?.models?.approach(closeSpot);
    city?.models?.camera({ moving: ms > 0, far: !camZ });
    lettering?.settle();
  }
  if (board?.move) {
    clearTimeout(world._wc);
    if(ms && !lite()){
      camHush(true);
      world._wc=setTimeout(()=>camHush(false),ms+60);
    }else camHush(false);
    board.move(camera,ms);
    return;
  }
  // 화면 이동 곡선: 양 끝에서 속도가 0이고 가운데도 완만하다(가장 빠를 때가 평균의 1.6배).
  // 예전 곡선(.45,.05,.25,1)은 시작하자마자 평균의 2.6배까지 빨라졌다가 길게 느려져서,
  // 한 장면에 옮기는 거리가 커지는 앞부분이 뚝뚝 끊겨 보였다(2026-12-13 "일정한 속도로 부드럽게").
  const curve=tablet && board36 ? (camZ ? '.38,0,.72,1' : '.28,0,.62,1') : CAM_CURVE;
  world.style.transition = ms ? `transform ${ms}ms cubic-bezier(${curve})` : 'none';
  // 화려하게: 판은 늘 한 장짜리 층으로 들고 있다(camLift). 예전에는 움직일 때마다 들었다 내려놓아,
  // 그때마다 휴대폰이 판 전체를 두 번씩 새로 그리느라 확대 시작·끝에 0.2초쯤 멈췄다(2026-12-12).
  clearTimeout(world._wc);
  if (ms && !lite()) {
    camLift();
    camHush(true);
    if (!tablet || !board36) world._wc = setTimeout(() => { camHush(false); if (!camZ) camRelift(); }, ms + 60);
  } else { camHush(false); if (!lite()) camRelift(); }
  world.style.transform = `translate(${camera[0]}px,${camera[1]}px) scale(${sx},${sc})`;
}
/**
 * 판(#world)을 한 장짜리 층으로 들고 있기(will-change).
 * 들 때 그 순간 크기로 그려 두고, 그 뒤로는 그 크기 그림을 늘이고 줄이기만 한다. 그래서:
 *  - 처음엔 판 전체가 보이는 크기가 정해진 뒤에 든다(크기가 정해지기 전 1배로 들면 거실 그림 4720px × 화소 배율로 그려 메모리가 바닥난다, 예전 #world 주석).
 *  - 확대했다가 판 전체로 돌아오면(camRelift) 내려놓았다 다시 들어, 확대 크기로 그려 둔 큰 그림을 버리고 작은 크기로 다시 그린다.
 *    판이 가만히 있을 때 한 번이라 눈에 띄지 않는다.
 * 가볍게 모드는 들지 않는다(움직일 때마다 화면을 새로 그리지만, 확대를 거의 안 한다).
 */
function camLift() {
  if (tablet || lite()) { world.style.willChange = ''; return; }
  world.style.willChange = 'transform';
}
function camRelift() {
  if(board?.move)return;
  if (tablet || lite()) { world.style.willChange = ''; return; }
  world.style.willChange = '';
  requestAnimationFrame(() => requestAnimationFrame(() => { if (!lite() && !camZ) world.style.willChange = 'transform'; }));
}
GFX.onGfxChange(() => camRelift());
/** 확대하는 동안에는 배·자동차·물고기·연기·흩날림을 잠깐 세워 둔다(사용자 "확대할 때 다 멈추고 확대만 하면?").
 *  휴대폰이 확대 한 가지만 하게 해서 덜 끊기게. 확대가 끝나면 그 자리에서 다시 움직인다 */
let hushed = [], cameraMoving=false;
function camHush(on) {
  if(tablet && board36){cameraMoving=on;return}
  if (on) {
    if (hushed.length) return;
    hushed = document.getAnimations().filter((a) => {
      const t = a.effect?.target;
      return a.playState === 'running' && t && t.closest?.('#amb, #weather');
    });
    for (const a of hushed) a.pause();
  } else {
    const list = hushed;
    hushed = [];
    if (paused) return; // 잠시 멈춤 중이면 풀 때 한꺼번에 다시 움직인다
    for (const a of list) a.play();
  }
}
// A cancelled animation or a lost completion callback cannot hold the turn.
async function waitForEffect(animation) {
  const duration=animation.effect?.getComputedTiming().endTime ?? 1000;
  let timer;
  const limit=new Promise(resolve=>{
    function expire(){
      if(paused){timer=setTimeout(expire,duration+1200);return}
      resolve();
      animation.cancel();
    }
    timer=setTimeout(expire,duration+1200);
  });
  try { await Promise.race([animation.finished.catch(()=>{}),limit]); }
  finally { clearTimeout(timer); }
  await untilResumed();
}
/**
 * 칸으로 다가간다(클로즈업). 가벼운 화면에서는 땅을 사거나 건물을 올릴 때(buy)만, 조금 덜 당겨서 한다:
 * 확대할 때마다 화면을 새 크기로 다시 그리므로, 도착할 때마다 하지 않고 볼거리가 있는 순간에만 쓴다.
 */
/** 칸 하나를 보는 화면. 가볍게에서는 덜 다가간다 */
const lotView = (tile) => (lite() ? { tile, k: stage.clientWidth < 700 ? 2.6 : 2.2 } : { tile });
async function zoomTo(tile, buy = false) {
  if (speed >= 4 || (lite() && !buy)) return;
  if (camZ && camZ.tile === tile) return;
  camZ = lotView(tile);
  await moveCamera(lotZoomMs());
}
function lotZoomMs() { return playing() ? cameraMs('lot',tablet) : D(600); }
async function zoomOut() {
  if (!camZ) return;
  camZ = null;
  releaseReveals();
  await moveCamera(playing() ? cameraMs('out',tablet) : D(450));
}
/** 지금 카메라에 보이는 판의 네모와 한 눈금의 화소 수 */
function mapView(camera=camNow) {
  const [x,y,sx,sy]=camera,{W,H}=camFit();
  return {l:-x/sx,r:(W-x)/sx,t:-y/sy,b:(H-y)/sy,k:Math.min(2.5,devicePixelRatio || 1)*sy};
}
/** 멈춘 자리에서 지도를 자세히 덧그릴까. 잠깐 들르는 고장에서는 판을 구운 그림으로 넉넉하면 그대로 둔다 */
const wantsDetail=z=>z && board36 && gfxTier()<1 && !(z.pt && pxAt(z.k)<1.6);
/** 곧 멈출 자리의 자세한 지도를 말이 걷는 동안 미리 그려 둔다 */
function foresee(tile) {
  if(!tablet || !board?.foresee || speed>=4)return;
  const z=lotView(tile),reg=REGIONS[tile];
  if(wantsDetail(z))board.foresee(mapView(camAt(z)));
  // 고장을 보는 자리, 칸을 보는 자리
  for(const next of [!lite() && reg?.c && reg.zone && {pt:reg.c,k:regionZoom()},z]){
    if(!next)continue;
    const spot=spotOf(camAt(next));
    lettering?.foresee(spot);
    void city?.models?.foresee(spot);
  }
}
// Wait for the actual transform, including a slow first frame. A timer can
// otherwise start the highlight while the camera is still moving.
let cameraRun=0;
function moveCamera(ms) { return watchMotion(moveCameraRun(ms)); }
async function moveCameraRun(ms) {
  const run=++cameraRun;
  const measure=ms && qs.has('fps');
  if(measure)window.dispatchEvent(new CustomEvent('dongne-zoom',{detail:ms}));
  try {
    // Read stage dimensions before switching layers to avoid a second style flush.
    board?.detail?.();
    camApply(ms);
    if(city?.models && wantsDetail(camZ))board.detail(mapView());
    if (!board36 || board?.move) { await sleep(ms); return; }
    const transition = world.getAnimations().find(a => a.transitionProperty === 'transform');
    if (transition) await waitForEffect(transition); // resize or new game
  } finally {
    if(run===cameraRun){
      if(tablet && board36){city?.models?.camera({moving:false,far:!camZ});lettering?.settle()}
      if(!city?.models && wantsDetail(camZ))board?.detail?.(mapView());
      if(tablet && board36)camHush(false);
      if(measure)window.dispatchEvent(new Event('dongne-zoom-end'));
    }
  }
  await untilResumed();
}
window.addEventListener('resize', () => camApply(0));

// ---------------------------------------------------------------- 칸 그림 (판 그림에서 오려 낸 그 칸의 건물 그림)
// 주인 없는 칸: 판 바탕(base.webp)에 건물 그림이 칸 바닥에 눕듯 평면으로 찍혀 있다.
// 땅을 사면: 같은 그림이 칸 앞쪽 바닥선을 축으로 일어서서, 판을 그린 각도 그대로의 입체 건물이 된다.
// 판 그림과 같은 구도로 그린 단계 그림(ART.stages)이 있으면 단계마다 그 그림으로 바뀐다.
const ART = window.ART;
const artOf = (i) => ART.tiles[String(i)] || null;
/** 칸 그림 단계: 동네 0 땅·1 한옥(조선시대)·2 아파트(근대)·3 신도시(현대), 명소는 주인이 가진 명소 수(1~3) */
function look(s, i) {
  const o = s.owners[i];
  if (!o) return null;
  const t = pack.tiles[i];
  if (t.kind === 'spot') {
    const st = Math.min(3, E.spotCount(s, o.owner));
    // 명소도 키울 수 있다(이름난 명소·대표 명소): 단계는 마름모(pips)로, 대표 명소는 금빛
    return { owner: o.owner, rank: st - 1 + o.level * 3, lm: o.level === R.SPOT_TOP, stage: `spot${st}`, pips: o.level, key: `s${st}-${o.level}-${o.owner}` };
  }
  return { owner: o.owner, rank: o.level, lm: o.level === R.TOP_LEVEL, stage: `lv${Math.min(R.TOP_LEVEL, o.level)}`, pips: o.level, key: `t${o.level}-${o.owner}` };
}
/** 단계 그림: 같은 구도 단계 그림이 있으면 그 그림과 자리(box), 없으면 그 칸의 원래 그림 */
function stageOf(i, lk) {
  const st = ART.stages && ART.stages[lk.stage];
  const box = st && st[String(i)];
  return box ? { src: `${PIMG}t/${lk.stage}-${fileId(i)}.webp`, box } : { src: `${PIMG}t/o${fileId(i)}.webp`, box: null };
}
const backY = (i) => Math.min(...TILES[i].q.map((p) => p[1]));
/** 일어서는 정도 k(0 평면 ~ 1 선 모습)를 판 기울기에 맞춘 변환으로: 바닥선은 그대로 두고 세로만 접었다 편다 */
function standMatrix(a, k) {
  const s = a.s + (1 - a.s) * k;
  return `matrix(1,${((1 - s) * a.tn).toFixed(4)},0,${s.toFixed(4)},0,0)`;
}
function pieceHtml(i, lk) {
  const a = artOf(i);
  const pips = lk.pips > 0 ? `<span class="pips" style="left:${(TILES[i].q[3][0] - a.x + 6).toFixed(1)}px;top:${(TILES[i].q[3][1] - a.y - 4).toFixed(1)}px;--c:${colorOf(lk.owner)}">${'<i></i>'.repeat(Math.min(4, lk.pips))}</span>` : '';
  if(city?.slots[i])return pips;
  const g = stageOf(i, lk);
  const [bx, by, bw, bh] = g.box ? [g.box[0] - a.x, g.box[1] - a.y, g.box[2], g.box[3]] : [0, 0, a.w, a.h];
  return `<img class="st" src="${g.src}" alt="" width="${bw}" height="${bh}" style="left:${bx}px;top:${by}px;width:${bw}px;height:${bh}px;transform-origin:${(a.ox - bx).toFixed(1)}px ${(a.oy - by).toFixed(1)}px">${pips}`;
}
const ents = $('ents'), nms = $('nms'), signs = $('signs');
/** 화면의 건물을 판 상태에 맞춘다. how: 칸별 연출 이름 */
async function syncPieces(s, how = {}, presented) {
  const jobs = [];
  for (let i = 0; i < N; i += 1) {
    const lk = look(s, i);
    const cur = pieces.get(i);
    if (!lk && cur) { jobs.push(sinkPiece(i, cur)); pieces.delete(i); continue; }
    if (!lk || !artOf(i)) continue;
    if (cur && cur.key === lk.key) continue;
    const a = artOf(i);
    const el = document.createElement('div');
    el.className = 'piece' + (lk.lm ? ' lm' : '');
    el.dataset.tile = String(i);
    el.style.cssText = `left:${a.x}px;top:${a.y}px;width:${a.w}px;height:${a.h}px;z-index:${Math.round(backY(i)) - 2}`; // 칸 그림은 그 칸에 선 말보다 아래
    el.innerHTML = pieceHtml(i, lk);
    if(city?.slots[i]){
      el.classList.add('city-piece');
      const slot=city.slots[i];
      el.append(slot.preload?.getAttribute('src')===slot.path(lk.pips)?slot.preload:city.node(i,lk.pips,a.x,a.y));
      slot.preload=null;
    }
    ents.appendChild(el);
    const kind = how[i] ?? (cur ? (lk.rank > cur.rank ? 'up' : lk.rank < cur.rank ? 'down' : 'swap') : 'rise');
    pieces.set(i, { el, key: lk.key, rank: lk.rank, owner: lk.owner });
    jobs.push(animatePiece(i, el, kind, cur, lk, presented));
  }
  if (!jobs.length) return;
  drawMarks(s);
  await Promise.all(jobs);
  if(s===S) refreshTileLife();
}
/** 일어서기 연출: 깨끗한 칸을 깔고(평면 그림 가리기), 그림이 바닥선을 축으로 일어선다 */
function riseFrames(a) {
  if (lite()) return [
    { transform: standMatrix(a, 0), offset: 0 },
    { transform: standMatrix(a, 1.1), offset: 0.55 },
    { transform: standMatrix(a, 0.95), offset: 0.74 },
    { transform: standMatrix(a, 1.02), offset: 0.88 },
    { transform: standMatrix(a, 1), offset: 1 },
  ];
  return [
    { transform: standMatrix(a, 0), filter: 'saturate(.8) brightness(1.04)', offset: 0 },
    { transform: standMatrix(a, 1.1), filter: 'none', offset: 0.55 },
    { transform: standMatrix(a, 0.95), offset: 0.74 },
    { transform: standMatrix(a, 1.02), offset: 0.88 },
    { transform: standMatrix(a, 1), filter: 'none', offset: 1 },
  ];
}
function cleanUnder(i, el) {
  const a = artOf(i);
  const c = document.createElement('img');
  c.className = 'clean'; c.src = `${PIMG}t/c${fileId(i)}.webp`; c.alt = ''; c.width = a.w; c.height = a.h;
  el.prepend(c);
  return c;
}
async function raiseCity(i,el,kind,old,level,presented){
  const slot=city.slots[i];
  const img=el.querySelector('.city-model');
  el.style.visibility='hidden';
  const building=kind==='construct';
  const prior=old?.el.querySelector('.city-model')??slot.cap;
  // Foundation art is optional. Never wait for a second network request here.
  if(building)prepareSite();
  let timer;
  try{
    // 짓는 동안에는 그림을 종이에 옮겨 그린다. 화면에 크게 보일 때만 원래 크기로 풀어 둔다
    const large=building && pxAt(camZ ? lotZoom() : 1)>1.25;
    const ready=[img.decode().catch(()=>{}),tablet && shrink(img.src),large && unpack(img.src),large && unpack(prior.src)];
    await Promise.race([Promise.all(ready),new Promise(resolve=>{timer=setTimeout(resolve,2000)})]);
  }finally{clearTimeout(timer)}
  const current=()=>el.isConnected && pieces.get(i)?.el===el;
  if(!current()){el.remove();return}
  try{city.models?.release(i)}
  catch(error){slot.cap.style.visibility='';console.warn('기존 건물 표시 해제 실패',error)}
  old?.el.remove();
  const settle=()=>{
    if(!current())return;
    try{city.models?.bind(i,img,POP)}
    catch(error){img.style.visibility='';console.warn('건물 이미지로 표시합니다',error)}
  };
  const reveal=()=>{
    if(!current())return;
    slot.cap.hidden=true;
    el.style.visibility='';
  };
  if(!img.naturalWidth){
    slot.cap.hidden=false;
    // A late image may only replace its own placeholder, never a later upgrade.
    img.addEventListener('load',()=>{reveal();settle()},{once:true});
    // One delayed retry after a transient HTTP error, only while this lot still exists.
    const retry=()=>setTimeout(()=>{
      if(current() && !img.naturalWidth)img.src=img.src;
    },60000);
    if(img.complete)retry();
    else img.addEventListener('error',retry,{once:true});
    return;
  }
  slot.cap.hidden=true;
  if(building){
    try{
      // 명소가 자랄 때는 내려앉는 순간 판이 함께 울린다
      const quake=n=>{
        if(tablet && !phone || lite() || speed>=4 || reduceMotion())return;
        const k=1.6+1.3*Math.min(n,3);
        stage.animate([{transform:'none'},{transform:`translate(${-k*.5}px,${k}px)`},{transform:`translate(${k*.7}px,${-k*.6}px)`},{transform:`translate(${-k*.3}px,${k*.4}px)`},{transform:'none'}],{duration:250+60*n,easing:'ease-out'});
      };
      const work=construct({slot,prior:prior.naturalWidth?prior:img,img,level,host:ents,first:!old,cues,quake});
      presented?.(i);
      await work;
    }
    catch(error){console.warn('건축 연출을 건너뜁니다',error)}
    if(!current())return;
  }
  reveal();
  if(!building)presented?.(i);
  if(kind!=='rise' && kind!=='up'){settle();return}
  if(!lite() && speed<4 && !reduceMotion()){
    dust(i,tablet && !phone?6:10,D(900));
    if(tablet){
      const flash=document.createElement('div');
      flash.className='build-rays';
      const [x,y]=TILES[i].c;
      flash.style.left=x+'px';flash.style.top=y+'px';
      flash.reach={l:x-160,t:y-148,r:x+160,b:y+148};
      $('tfxl').append(flash);
      flash.animate([{opacity:0,transform:'scale(.35)'},{opacity:1,offset:.32},
        {opacity:0,transform:'scale(1.2)'}],{duration:950}).finished.then(()=>flash.remove());
    }
  }
  const y=h=>'translateY('+(-POP*h)+'px)';
  const a=artOf(i), [cx,cy]=TILES[i].c;
  el.style.transformOrigin=(cx-a.x)+'px '+(cy-a.y+slot.tile.d*.54)+'px';
  await waitForEffect(el.animate([
    {transform:y(old?1:0)+' scaleY('+(old?1:.94)+')'},
    {transform:y(1.55),offset:.53},
    {transform:y(.91),offset:.79},
    {transform:y(1)}
  ],{duration:D(kind==='rise'?560:420),easing:'ease-in-out'}));
  settle();
}
function animatePiece(i, el, kind, old, lk, presented) {
  const a = artOf(i);
  if(city?.slots[i]){
    return raiseCity(i, el, kind, old, lk.pips, presented);
  }
  const img = el.querySelector('img.st');
  const fast = speed >= 4 || lite();
  const dur = D(kind === 'rise' ? 950 : 750);
  const done = [];
  if (old) done.push(old.el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: D(260), delay: D(180), fill: 'forwards' }).finished.then(() => old.el.remove()));
  if (kind === 'rise' || kind === 'up') {
    // 눌려 있던 버튼이 톡 튀어나온다
    el.animate([
      { transform: 'translateY(0)', ...(lite() ? {} : { filter: 'drop-shadow(0 0 0 rgb(0 0 0 / 0))' }) },
      { transform: `translateY(${-POP * 2.2}px)`, ...(lite() ? {} : { filter: 'drop-shadow(0 22px 10px rgb(0 0 0 / .5))' }), offset: 0.45 },
      { transform: `translateY(${-POP * 0.7}px)`, offset: 0.7 },
      { transform: `translateY(${-POP * 1.15}px)`, offset: 0.85 },
      { transform: `translateY(${-POP}px)` },
    ], { duration: D(kind === 'rise' ? 700 : 520), easing: 'cubic-bezier(.3,.7,.3,1)' });
  }
  if (kind === 'rise') {
    const c = cleanUnder(i, el);
    c.animate([{ opacity: 0 }, { opacity: 1 }], { duration: D(140), fill: 'backwards' });
    done.push(img.animate(riseFrames(a), { duration: dur, easing: 'cubic-bezier(.25,.7,.3,1)', fill: 'backwards' }).finished.then(() => c.remove()));
    if (!fast) dust(i, 10, D(1000));
  } else if (kind === 'up' || kind === 'swap') {
    const c = cleanUnder(i, el);
    done.push(img.animate([
      { transform: standMatrix(a, 0.72), opacity: 0.2 },
      { transform: standMatrix(a, 1.08), opacity: 1, offset: 0.55 },
      { transform: standMatrix(a, 0.97), offset: 0.78 },
      { transform: standMatrix(a, 1), opacity: 1 },
    ], { duration: dur, delay: D(120), easing: 'cubic-bezier(.25,.7,.3,1)', fill: 'backwards' }).finished.then(() => c.remove()));
    if (!fast) dust(i, 7 + lk.rank * 2, D(900));
  } else if (kind === 'down') {
    done.push(img.animate([{ transform: standMatrix(a, 0.85), opacity: 0.3 }, { transform: standMatrix(a, 1), opacity: 1 }], { duration: dur, fill: 'backwards' }).finished);
  }
  return Promise.all(done);
}
/** 땅을 잃으면 그림이 다시 칸 바닥에 눕는다 */
function sinkPiece(i, cur) {
  if(city?.slots[i]){
    city.models?.release(i);
    return cur.el.animate([{transform:'translateY(-11px)'},{transform:'translateY(0)'}],{duration:D(360)}).finished.then(()=>{
      cur.el.remove();
      if(!pieces.has(i)){
        city.slots[i].cap.hidden=false;
        city.models?.bind(i,city.slots[i].cap);
      }
    });
  }
  const a = artOf(i);
  const img = cur.el.querySelector('img.st');
  const c = cleanUnder(i, cur.el);
  cur.el.querySelectorAll('.pips').forEach((p) => p.remove());
  return img.animate([{ transform: standMatrix(a, 1), opacity: 1 }, { transform: standMatrix(a, 0), opacity: 0.85 }], { duration: D(650), fill: 'forwards', easing: 'ease-in' })
    .finished.then(() => c.animate([{ opacity: 1 }, { opacity: 0 }], { duration: D(220), fill: 'forwards' }).finished).then(() => cur.el.remove());
}
/** 먼지·흙 연기 (칸 테두리에서 바깥으로 번진다) */
function dust(i, n, dur) {
  const t = TILES[i];
  const d = document.createElement('div');
  d.className = 'dust';
  d.style.left = `${t.c[0]}px`; d.style.top = `${t.c[1]}px`; d.style.zIndex = String(Math.round(t.c[1] + t.d));
  let h = '';
  for (let k = 0; k < n; k += 1) {
    const a = (k / n) * Math.PI * 2 + 0.3;
    const x = Math.cos(a) * t.w * 0.5, y = Math.sin(a) * t.d * 0.5;
    const sz = 26 + ((k * 37) % 20);
    h += `<i style="width:${sz}px;height:${sz}px;left:${x.toFixed(1)}px;top:${y.toFixed(1)}px" data-a="${a.toFixed(3)}"></i>`;
  }
  d.innerHTML = h;
  ents.appendChild(d);
  d.querySelectorAll('i').forEach((el) => {
    const a = Number(el.dataset.a);
    el.animate([
      { transform: 'translate(-50%,-50%) scale(.3)', opacity: 0.95 },
      { transform: `translate(calc(-50% + ${(Math.cos(a) * 46).toFixed(1)}px),calc(-50% + ${(Math.sin(a) * 26 - 18).toFixed(1)}px)) scale(1.5)`, opacity: 0 },
    ], { duration: dur, easing: 'cubic-bezier(.1,.6,.3,1)', fill: 'forwards' });
  });
  setTimeout(() => d.remove(), dur + 60);
}
const CORNER_TILES = new Set([I_START, I_ISLAND, I_FEST, I_TRAVEL]);
// 가운데 지도 구역: 지도 안쪽 네모를 장소(REGIONS의 c)마다 가장 가까운 곳끼리 나눈 조각(보로노이).
// 테두리와 중앙 지도 모두 매입 가능한 땅과 명소만 소유 전까지 흑백이다.
const properties = new Set(pack.tiles.flatMap(({kind},i) => kind==='land'||kind==='spot' ? [i] : []));
let zoneCache = null;
function mapZones() {
  if (zoneCache) return zoneCache;
  const regs = window.REGIONS || {};
  const keys = Object.keys(regs).filter((k) => regs[k].c);
  const cen = [TILES.reduce((a, t) => a + t.c[0], 0) / N, TILES.reduce((a, t) => a + t.c[1], 0) / N];
  const d2 = (p) => (p[0] - cen[0]) ** 2 + (p[1] - cen[1]) ** 2;
  // 지도 테두리: 네 귀퉁이 칸에서 판 가운데와 가장 가까운 꼭짓점
  const inner = [...CORNER_TILES].sort((a, b) => a - b).map((i) => TILES[i].q.reduce((b, p) => (d2(p) < d2(b) ? p : b)));
  const cut = (poly, a, b, c) => {
    const out = [];
    for (let i = 0; i < poly.length; i += 1) {
      const P = poly[i], Q = poly[(i + 1) % poly.length];
      const fp = a * P[0] + b * P[1] - c, fq = a * Q[0] + b * Q[1] - c;
      if (fp <= 0) out.push(P);
      if ((fp < 0) !== (fq < 0) && fp !== fq) { const t = fp / (fp - fq); out.push([P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])]); }
    }
    return out;
  };
  const zones = {};
  // 판이 실제 경계로 그린 구역(zone: SVG 길 d)을 주면 그대로 쓴다. 땅만 나뉘고 바다·이웃 고장은 들어가지 않는다
  if (keys.some((k) => regs[k].zone)) {
    for (const k of keys) if (regs[k].zone) zones[k] = regs[k].zone;
    return (zoneCache = zones);
  }
  for (const k of keys) {
    const [x1, y1] = regs[k].c;
    let poly = inner;
    for (const j of keys) {
      if (j === k) continue;
      const [x2, y2] = regs[j].c;
      poly = cut(poly, x2 - x1, y2 - y1, (x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1) / 2);
    }
    if (poly.length > 2) zones[k] = `M${poly.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join('L')}Z`;
  }
  return (zoneCache = zones);
}
// 확대 중에는 회색 조각을 남겨 두고, 카메라가 물러나며 지도가 보일 때 걷어 낸다.
// 방에 다시 들어오거나 새 판을 시작하면 기존 소유권은 연출 없이 복원한다.
let zonesLit = new Set(), markGen = -1;
const reveals = new Map();
let painted = Promise.resolve(); // 새 땅의 색이 판에 다 칠해졌는가. 덜 칠해졌으면 덮개를 걷지 않고 기다린다
function releaseReveals() {
  const veils = [...reveals.values()];
  reveals.clear();
  if (veils.length) void painted.then(() => liftVeils(veils));
}
function liftVeils(veils) {
  for (const el of veils) {
    const run = el.animate([{opacity:1},{opacity:1,offset:.17},{opacity:0}],
      {duration:playing() ? playMs(930) : D(1100), easing:'ease-in-out', fill:'forwards'});
    run.onfinish = run.oncancel = () => drop(el);
  }
}
/** 판이 땅 테두리(window.MAPLAND: 다각형 목록)를 주면 #mapland 잘라내기를 한 번 만든다 */
let landOk = null;
function landClip() {
  if (landOk !== null) return landOk;
  const polys = window.MAPLAND;
  landOk = Array.isArray(polys) && polys.length > 0;
  if (landOk) {
    const cp = document.createElementNS('http://www.w3.org/2000/svg', 'clipPath');
    cp.id = 'mapland';
    cp.innerHTML = polys.map((p) => `<polygon points="${p.map((q) => q.join(',')).join(' ')}"/>`).join('');
    $('grayl').querySelector('defs').appendChild(cp);
  }
  return landOk;
}
// A change to the pulse does not invalidate ownership paths. The mask may
// contain thousands of coastline points even on a turn with no purchases.
// Each badge uses the same seat number on the board and on the player card.
// Keep it separate from the building sprites so a taller roof cannot hide it.
function seatSeal(seat, mine) {
  const me = seat === mine;
  return `<span class="seat-seal${me?' personal':''}" aria-hidden="true">${me?'나':seat+1}</span>`;
}
function lotSeal(i, seat, mine) {
  // Keep the badge upright at the middle of the front edge. No pawn waits there: at the edge
  // nearest the name it hid 70% of the first player's pawn on the left rail and 54% of the second's on the right.
  const {c,v}=TILES[i];
  const x=c[0]+v[0]*.4, y=c[1]+v[1]*.4;
  return `<div class="lot-seal" data-i="${i}" data-owner="${seat}" style="left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;--c:${colorOf(seat)}">${seatSeal(seat,mine)}</div>`;
}
let markKey = '';
function drawMarks(s, pulse = null) {
  // 깜빡이는 칸 표시는 따로 둔 층(#pulse)에서 투명도만 바꾼다: 판 표시 층을 매 프레임 다시 그리지 않게
  const ph = pulse !== null ? `<polygon class="pulse" points="${quadPts(pulse, 6)}"/>` : '';
  const pl = $('pulse');
  const blink = pl._h !== ph;
  if (blink) {
    pl.innerHTML = ph; pl._h = ph; pl.classList.toggle('on', !!ph);
    if (phone && ph) { // 휴대폰에서는 깜빡이므로 판에 굽지 않고, 글자와 지붕 아래에 둔다 (tablet.js shelter)
      const xs = TILES[pulse].q.map(p => p[0]), ys = TILES[pulse].q.map(p => p[1]);
      pl.firstElementChild.reach = { l: Math.min(...xs) - 16, r: Math.max(...xs) + 16, t: Math.min(...ys) - 16, b: Math.max(...ys) + 16 };
    }
  }

  const mine = highlightedSeat(s);
  const key = `${gen}/${mine}/${stage.dataset.renderer}/${s.owners.map(o=>o ? o.owner*4+o.level : '').join(',')}`;
  if(key===markKey){if(blink)lettering?.update();return}
  // 특수 칸은 처음부터 컬러이며 매입 연출 대상에서도 제외한다.
  const zones = mapZones(), lit = new Set();
  const openKeys = new Set(); // 상자 바닥에서 흑백으로 남을 구역: 아직 아무도 안 산 땅과 명소
  let zh = '';
  for (const [k, pts] of Object.entries(zones)) {
    if (!properties.has(Number(k))) continue;
    const o = s.owners[Number(k)];
    if (!o) { openKeys.add(k); continue; }
    lit.add(k);
    zh += `<path class="zone${o.owner === mine ? ' mine' : ''}" d="${pts}" fill-rule="evenodd" stroke="${colorOf(o.owner)}"/>`;
  }
  if (zh && landClip()) zh = `<g clip-path="url(#mapland)">${zh}</g>`; // 구역 점선은 땅 안에만 (바다·다른 지역으로 번지지 않게)
  if (markGen !== gen) {
    reveals.clear();
    world.querySelectorAll('.grayfade').forEach(el => drop(el));
    markGen = gen;
  } else if (!reduceMotion() && speed < 4) {
    for (const k of lit) {
      if (zonesLit.has(k)) continue;
      const el = board?.veil?.(k, zones[k]);
      if (el) reveals.set(k, el);
    }
  }
  zonesLit = lit;
  painted = Promise.resolve(board?.mask?.({paths:zones,keys:openKeys})).catch(() => {});
  let h = zh, seals = '';
  for (let i = 0; i < N; i += 1) {
    const o = s.owners[i];
    if (!o) continue;
    seals += lotSeal(i,o.owner,mine);
    if (o.owner === mine) h += `<polygon class="my-base" data-i="${i}" points="${quadPts(i, 5)}"/>`;
    if (city?.slots[i]) continue;
    const c = colorOf(o.owner);
    h += `<polygon class="ownfill" points="${quadPts(i, 8)}" fill="${c}"/><polygon class="own" points="${quadPts(i, 8)}" stroke="${c}"/>`;
  }
  const badges = $('lotSeals');
  if (badges._h !== seals) { badges.innerHTML = seals; badges._h = seals; }
  const mk = $('marks');
  if (mk._h !== h) { mk.innerHTML = h; mk._h = h; } // 같은 표시면 다시 그리지 않는다 (깜빡임 방지)
  paintNames(s);
  lettering?.update();
  if (!camZ) releaseReveals();
  markKey=key;
}

// ---------------------------------------------------------------- 지명: 칸 이름표(현판)와 가운데 당진 지도 지명
// 이름표는 말·건물 그림 아래 층(#nms)에 있어 말이나 그림을 가리지 않는다. 글자 크기는 화면에서 늘 읽히는 크기(PC 12.5px·휴대폰 9.5px 이상)로 맞춘다.
const TILE_NAME = { [I_FEST]: PUI.festName };
const MAP_NAME = Object.fromEntries([I_START, I_ISLAND, I_FEST, I_TRAVEL].map((k, j) => [k, PUI.mapNames[j]]).filter(([, v]) => v));
const nmEls = [];
// 확대하는 동안 쓸 글자 (labels.js). 이름·구역선·표식이 바뀔 때마다 부르면 한가할 때 바뀐 것만 다시 굳힌다
if(tablet && board36)lettering=labelCache(()=>city?.models,
  // 서 있는 말과 가고 있는 칸. 그 자리의 표식은 말 위에 보여야 한다
  ()=>[...view.pawnXY,...view.heading.values()].filter(Boolean).map(([x,y])=>({l:x-30,t:y-116,r:x+30,b:y+12})),
  ()=>closeSpot);
if(lettering)Promise.all([document.fonts.ready,boardReady]).then(()=>{fitBoard();lettering.update()});
const nameLen = (t) => [...t].reduce((a, c) => a + (/[()·]/.test(c) ? 0.5 : c === ' ' ? 0.4 : 1), 0);
// 두 줄로 나눌 때 단어 단위로 끊는다 (정해 둔 이름은 그 자리에서만)
const SPLIT_AT = PUI.splitAt;
function splitName(t) {
  if (SPLIT_AT[t]) { const c = [...t], k = SPLIT_AT[t]; return [c.slice(0, k).join(''), c.slice(k).join('')]; }
  const m = t.match(/^(.*?)(\(.*\))$/);
  if (m && m[1]) return [m[1], m[2]];
  const c = [...t], h = Math.ceil(c.length / 2);
  const dot = c.indexOf('·');
  if (dot > 0 && dot < c.length - 1) return [c.slice(0, dot).join(''), c.slice(dot + 1).join('')];
  return [c.slice(0, h).join(''), c.slice(h).join('')];
}
// 테두리 이름 칸: 윗줄은 칸 앞, 다른 줄은 바깥 단청 띠 위에 깐다 (땅은 색 묶음 색, 명소는 남색+금빛, 찬스·세금은 회색).
// 글자는 판 바깥에서 볼 때 바로 읽히게: 아래·왼쪽·오른쪽 줄은 글자 위쪽이 판 가운데를 향하고, 위쪽 줄은 아래에서 읽히게 바로 세운다.
// 띠 자리(칸 바깥 변에서 떨어진 거리, 안쪽·바깥쪽)는 판 그림에서 잰 값. 바깥 변 번호: 0 위 · 1 오른쪽 · 2 아래 · 3 왼쪽
// 왼쪽 줄은 판 가장자리가 칸에 가까워(약 80) 바깥 끝을 66으로 줄인다 (예전 82: 이름 칸이 판 밖으로 튀어나왔다)
const BAND = { 0: [26, 63], 1: [31, 75], 2: [35, 82], 3: [19, 60] };
// 판 한 변에 놓인 칸은 바깥 변이 같다 (모서리 바로 옆 칸은 가장 먼 변으로 고르면 옆 변이 잡혀서 변 번호로 정한다)
const sideOf = (i) => (i > I_START && i < I_ISLAND ? 1 : i > I_ISLAND && i < I_FEST ? 0 : i > I_FEST && i < I_TRAVEL ? 3 : 2);
function plaqueEdge(i) {
  // 윗줄은 실제 버튼의 앞변을 따라간다. 다른 세 줄과 양 끝 귀퉁이는 기존 위치 유지.
  const k = sideOf(i);
  const q = k===0 ? TILES[i].q : railTiles[i].q;
  const edge = k===0 ? 2 : k, a = q[edge], b = q[(edge + 1) % 4];
  return { k, a, b, m: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] };
}
/** 이름 칸 글자: 한 줄로 넉넉히 들어가면 한 줄, 아니면 두 줄. 크기는 판 전체가 같게(uniform) 맞춘다 */
function plaqueLen(i) {
  const t = TILES[i], k = sideOf(i), q = t.q, a = q[k], b = q[(k + 1) % 4];
  const nb = [i - 1, i + 1].filter((j) => j >= 0 && j < N && !CORNER_TILES.has(j) && sideOf(j) === k).map((j) => Math.hypot(TILES[j].c[0] - t.c[0], TILES[j].c[1] - t.c[1]));
  return (nb.length ? Math.min(...nb) : Math.hypot(b[0] - a[0], b[1] - a[1]) * 1.3) * 0.975;
}
// Use the tangent of each edge, not the normal of an individual projected square.
// Fit the complete place name, reserving room for the landmark star.
function plaqueFrame(i) {
  const {k,m}=plaqueEdge(i);
  const first=[I_ISLAND+1,1,I_TRAVEL+1,I_FEST+1][k];
  const last=[I_FEST-1,I_ISLAND-1,N-1,I_TRAVEL-1][k];
  const A=plaqueEdge(first).m,B=plaqueEdge(last).m;
  const dx=B[0]-A[0],dy=B[1]-A[1],len=Math.hypot(dx,dy);
  const ux=dx/len,uy=dy/len;
  const d=(m[0]-A[0])*ux+(m[1]-A[1])*uy;
  // Leave room for the bevel below a purchased tile. Keep the baseline fixed before and after purchase.
  const [inner,outer]=BAND[k], mid=k===0 ? -((outer-inner)/2+19) : (inner+outer)/2;
  const cx=A[0]+d*ux-uy*mid,cy=A[1]+d*uy+ux*mid;
  const ang=Math.atan2(k===0?-uy:uy,k===0?-ux:ux)*180/Math.PI;
  return {k,cx,cy,ang,inner,outer,L:plaqueLen(i)};
}
function plaqueHtml(i,f) {
  const tile=pack.tiles[i];
  const {k,cx,cy,ang,inner,outer,L}=plaqueFrame(i);
  const label=PUI.shortNames?.[tile.name] ?? tile.name;
  const units=nameLen(label)+(tile.kind==='spot'?.72:0);
  const fs=Math.min(f,31,(L-8)/units*1.16);
  const fit=Math.min(1,(L-8)/(fs*units));
  const kind = tile.kind === 'land' ? 'land' : tile.kind === 'spot' ? `spot${tile.historic ? ' old' : ''}` : 'etc';
  const g = tile.kind === 'land' ? pack.groups[tile.group]?.color : '';
  const textTransform=`scaleX(${fit})`;
  const tag = tile.kind === 'spot' ? '<i class="st" aria-hidden="true">★</i>' : '';
  return `<div class="bp ${kind}${k === 0 ? ' tp' : ''}" data-i="${i}" style="left:${cx.toFixed(1)}px;top:${cy.toFixed(1)}px;width:${L.toFixed(1)}px;height:${(outer-inner).toFixed(1)}px;font-size:${fs.toFixed(1)}px;transform:translate(-50%,-50%) rotate(${ang.toFixed(2)}deg)${g ? `;--g:${g}` : ''}"><span style="transform:${textTransform}">${tag}${esc(label)}</span></div>`;
}
function layoutNames() {
  const { W, s } = camFit();
  if (!s || !W) return;
  const small = W < 700;
  const px = small ? 9.5 : 12.5;
  const f = Math.min(40, Math.max(18, px / s));
  let h = '';
  nmEls.length = 0;
  const nameEls = [];
  for (let i = 0; i < N; i += 1) {
    const t = TILES[i], q = t.q;
    const label = TILE_NAME[i] ?? pack.tiles[i].name;
    const bx = (q[3][0] + q[2][0]) / 2, by = (q[3][1] + q[2][1]) / 2;
    const L = Math.hypot(q[2][0] - q[3][0], q[2][1] - q[3][1]);
    const ang = Math.atan2(q[2][1] - q[3][1], q[2][0] - q[3][0]);
    let fs = f;
    let lines = [label];
    if (nameLen(label) * fs > L * 0.96) {
      // 좁은 칸: 먼저 글씨를 조금 줄여 한 줄로 넣고, 그래도 안 되면 두 줄로
      const fit = (L * 0.96) / nameLen(label);
      if (fit >= f * 0.72) fs = fit; else lines = splitName(label);
    }
    const ux = (q[0][0] + q[1][0]) / 2 - bx, uy = (q[0][1] + q[1][1]) / 2 - by, ul = Math.hypot(ux, uy) || 1;
    const hh = fs * (1.12 * lines.length + 0.3);
    const lift = hh * 0.34 - 2; // 앞 가장자리(나무 테두리) 위에 걸쳐 건물 그림은 덜 가린다
    nameEls.push({ i, label, cx: bx + (ux / ul) * lift, cy: by + (uy / ul) * lift, fs, lines, ang, f0: f });
    const cx = bx + (ux / ul) * lift, cy = by + (uy / ul) * lift;
  }
  // 가운데 지도: 장소 아래쪽에 두고, 겹치면 위·옆으로 비켜 놓는다
  const mf = Math.min(46, Math.max(20, (small ? 10 : 13) / s));
  // Avoid spilling the map captions across the enlarged rim, including the islands.
  const placed = TILES.filter(t=>t.wide).map(t=>{
    const xs=t.q.map(p=>p[0]),ys=t.q.map(p=>p[1]);
    return {x:Math.min(...xs),y:Math.min(...ys),w:Math.max(...xs)-Math.min(...xs),h:Math.max(...ys)-Math.min(...ys)};
  });
  const inter = (a, b) => Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
  // Keep the older illustrated maps' auto-placed captions clear of the new nameplates.
  for(let i=I_ISLAND+1;i<I_FEST;i++){
    const {cx,cy,ang,L,inner,outer}=plaqueFrame(i);
    const a=ang*Math.PI/180, h=outer-inner;
    const wBox=Math.abs(L*Math.cos(a))+Math.abs(h*Math.sin(a));
    const hBox=Math.abs(L*Math.sin(a))+Math.abs(h*Math.cos(a));
    placed.push({x:cx-wBox/2,y:cy-hBox/2,w:wBox,h:hBox});
  }
  const pad = mf * 0.18;
  const keys = Object.keys(REGIONS).sort((a, b) => REGIONS[a].c[1] - REGIONS[b].c[1] || REGIONS[a].c[0] - REGIONS[b].c[0]);
  // Keep each caption with its illustration. Share tight gaps between the
  // labels on either side, without changing the POI or camera coordinates.
  const illustrated=hasCityMap(pack.id);
  const labels=illustrated ? spreadLabels(keys.map(k=>{
    const r=REGIONS[k];
    return labelOf(k,r,pack.tiles[k].kind,MAP_NAME[k] ?? PUI.shortNames?.[r.name] ?? r.name,mf);
  })) : [];
  for(const {k,kind,label,x,y,size} of labels){
    h += `<div class="mn pt-map-name ${kind}" data-region="${k}" style="left:${x}px;top:${y}px;font-size:${size.toFixed(1)}px">${esc(label)}</div>`;
  }
  for (const k of illustrated ? [] : keys) {
    const r = REGIONS[k];
    const label = MAP_NAME[k] ?? r.name;
    const w = nameLen(label) * mf + mf * 0.7, hgt = mf * 1.3;
    const [bx0, by0, bw, bh] = r.box ?? [r.c[0] - 25, r.c[1] - 25, 50, 50];
    const ccx = bx0 + bw / 2;
    const cand = [];
    for (const dy of [0, hgt * 0.95, hgt * 1.9]) for (const dx of [0, -0.55, 0.55, -1.1, 1.1, -1.55, 1.55]) cand.push({ x: ccx - w / 2 + dx * w, y: by0 + bh + 2 + dy });
    for (const dx of [0, -0.55, 0.55]) cand.push({ x: ccx - w / 2 + dx * w, y: by0 - hgt - 2 });
    cand.push({ x: bx0 + bw + 4, y: by0 + bh / 2 - hgt / 2 }, { x: bx0 - w - 4, y: by0 + bh / 2 - hgt / 2 });
    const ok = (c) => c.x > 380 && c.x + w < 1670 && c.y > 395 && c.y + hgt < 1640;
    let best = null, bestV = Infinity;
    for (const c of cand) {
      const rc = { x: c.x - pad, y: c.y - pad, w: w + pad * 2, h: hgt + pad * 2 };
      const v = placed.reduce((a, o) => a + inter(rc, o), 0) + (ok(c) ? 0 : 1e6);
      if (v < bestV) { bestV = v; best = c; }
      if (v === 0) break;
    }
    placed.push({ x: best.x - pad, y: best.y - pad, w: w + pad * 2, h: hgt + pad * 2 });
    h += `<div class="mn" data-region="${k}" style="left:${(best.x + w / 2).toFixed(1)}px;top:${(best.y + hgt / 2).toFixed(1)}px;font-size:${mf.toFixed(1)}px">${esc(label)}</div>`;
  }
  // 모서리 칸 현판: 그림이 칸을 거의 다 채워서 칸 바깥 장식 테두리 쪽으로 비킨다(글자는 줄과 나란히).

  for (const n of nameEls) {
    const i = n.i, t = TILES[i], q = t.q;
    if (!CORNER_TILES.has(i)) { h += plaqueHtml(i, n.f0 * 1.12); continue; }
    const ul = Math.hypot(t.u[0], t.u[1]), vl = Math.hypot(t.v[0], t.v[1]);
    const U = [t.u[0] / ul, t.u[1] / ul], V = [t.v[0] / vl, t.v[1] / vl];
    let lines = n.lines, fs = n.fs;
    n.ang = Math.atan2(t.u[1], t.u[0]);
    if (CORNER_TILES.has(i)) {
      // 귀퉁이 이름: 크고 또렷하게. 긴 이름은 두 줄로 나눠 칸 앞 테두리 폭 안에 넣는다
      const cw = Math.hypot(t.u[0], t.u[1]) * 1.14; // 귀퉁이 이름표는 칸보다 조금 넓어도 된다
      const lab = i === I_ISLAND ? PUI.islandLabel : (TILE_NAME[i] ?? pack.tiles[i].name);
      fs = n.f0 * (small ? 1.3 : 1.3);
      if ([...lab].length > 3 && nameLen(lab) * fs + fs * 0.9 > cw) { lines = splitName(lab); fs = Math.min(fs, (cw - fs * 0.7) / Math.max(...lines.map(nameLen))); }
      else lines = [lab];
    }
    if (CORNER_TILES.has(i)) {
      if (board36 && (i === I_FEST || i === I_ISLAND)) {
        // Use the same upper rail and tangent as the neighbouring plaques.
        const [a,b] = q;
        const lab = i === I_ISLAND ? PUI.islandLabel : TILE_NAME[i];
        lines = [lab];
        const width = Math.hypot(b[0]-a[0],b[1]-a[1]);
        fs = Math.min(23,(width+12)/(nameLen(lab)*1.06+1.2));
        n.ang = Math.atan2(b[1]-a[1],b[0]-a[0]);
        // Keep the lettering above each pack's corner illustration.
        const top=t.c[1]+((ART.corners?.[i]?.[1] ?? Infinity)-t.c[1])*t.depth;
        const clearance=((a[1]+b[1])/2-top+fs*.77+2)/Math.cos(n.ang);
        const offset=Math.max(i===I_FEST ? 52 : 56,clearance);
        n.cx = (a[0]+b[0])/2 + Math.sin(n.ang)*offset;
        n.cy = (a[1]+b[1])/2 - Math.cos(n.ang)*offset;
      } else if (i === I_FEST || i === I_ISLAND) {
        // 위 두 귀퉁이: 아래 귀퉁이 이름처럼 칸 아래쪽 나무 테두리에 걸치되, 바로 아래 칸을 덜 가리게 테두리 안쪽에 붙인다
        const far = Math.max(...q.map((p) => (p[0] - t.c[0]) * V[0] + (p[1] - t.c[1]) * V[1]));
        const hh = fs * (1.12 * lines.length + 0.3);
        const d = far - hh * 0.36;
        n.cx = t.c[0] + V[0] * d;
        n.cy = t.c[1] + V[1] * d;
      } else {
        const [dx, dy] = V; // 아래 귀퉁이 둘과 무인도: 칸 앞쪽(아래) 나무 테두리 바깥에 같은 방식으로
        const hh = fs * (1.12 * lines.length + 0.3), ww = Math.max(...lines.map(nameLen)) * fs + fs * 0.9;
        const cr = Math.cos(n.ang), sr = Math.sin(n.ang);
        const ext = (Math.abs(dx * cr + dy * sr) * ww + Math.abs(-dx * sr + dy * cr) * hh) / 2;
        const far = Math.max(...q.map((p) => (p[0] - t.c[0]) * dx + (p[1] - t.c[1]) * dy));
        n.cx = t.c[0] + dx * (far + ext + fs * 0.15);
        n.cy = t.c[1] + dy * (far + ext + fs * 0.15);
      }
    }
    // 산 칸의 현판 자리: 튀어나온 칸의 앞 가장자리 바로 아래에 세워 매단다
    const fx = (q[3][0] + q[2][0]) / 2, fy = (q[3][1] + q[2][1]) / 2;
    const sxp = fx + V[0] * fs * 0.78, syp = fy + V[1] * fs * 0.78 - POP + fs * 0.18;
    h += `<div class="nm${CORNER_TILES.has(i) ? ' cor' : ''}" data-i="${i}" data-x="${n.cx.toFixed(1)}" data-y="${n.cy.toFixed(1)}" data-sx="${sxp.toFixed(1)}" data-sy="${syp.toFixed(1)}" style="left:${n.cx.toFixed(1)}px;top:${n.cy.toFixed(1)}px;z-index:${i === I_ISLAND ? Math.round(backY(i)) + 1 : 5};font-size:${fs.toFixed(1)}px;transform:translate(-50%,-50%) rotate(${(n.ang * 180 / Math.PI).toFixed(2)}deg)">${lines.map(esc).join('<br>')}</div>`;
  }
  signs.innerHTML = '';
  nms.innerHTML = h;
  nms.querySelectorAll('.nm,.bp').forEach((el) => { nmEls[Number(el.dataset.i)] = el; });
  // Keep the rim lettering on the wood underneath the raised models.
  if(city) nms.querySelectorAll('.bp').forEach(el=>signs.append(el));
  paintNames(S);
  lettering?.update();
}
/** 산 칸 이름표는 주인 색 테두리 */
function paintNames(s) {
  if (!s || !nmEls.length) return;
  const me = highlightedSeat(s);
  for (const title of nms.querySelectorAll('.mn[data-region]')) {
    const o = s.owners[Number(title.dataset.region)];
    title.classList.toggle('personal', !!o && o.owner === me);
    if (o) title.style.setProperty('--o',colorOf(o.owner));
    else title.style.removeProperty('--o');
    title.classList.toggle('owned', !!o);
  }
  for (let i = 0; i < N; i += 1) {
    const el = nmEls[i];
    if (!el) continue;
    const o = s.owners[i];
    const mine = !!o && o.owner === me;
    if(lettering){
      const state=o ? colorOf(o.owner)+'/'+mine : '';
      if(el._owner===state)continue;
      el._owner=state;
    }
    el.classList.toggle('mine', mine);
    el.classList.toggle('own', !!o);
    if (o) el.style.setProperty('--o', colorOf(o.owner)); else el.style.removeProperty('--o');
    if (el.classList.contains('bp')) continue; // 테두리 이름 칸은 제자리에서 주인 색 줄만 붙는다
    // 산 칸: 건물 그림이 이름을 가리지 않도록 칸 앞에 세운 현판으로 (말·건물보다 위 층)
    const want = o ? signs : nms;
    if (el.parentNode !== want) {
      want.appendChild(el);
      el.classList.toggle('sign', !!o);
      el.style.left = `${o ? el.dataset.sx : el.dataset.x}px`;
      el.style.top = `${o ? el.dataset.sy : el.dataset.y}px`;
    }
  }
}
let nmTimer = 0;
window.addEventListener('resize', () => { cancelAnimationFrame(nmTimer); nmTimer = requestAnimationFrame(layoutNames); });
let pulseTile = null;

// ---------------------------------------------------------------- 말
const pawnEls = [];
function makePawns() {
  for(const el of pawnEls){
    for(const animation of el.getAnimations({subtree:true}))animation.cancel();
    el.remove();
  }
  pawnEls.length = 0;
  view.heading.clear();
  for (let k = 0; k < NP(); k += 1) {
    const el = document.createElement('div');
    el.className = 'pawn';
    el.dataset.seat = String(k);
    el.setAttribute('role','button');
    el.setAttribute('aria-label',NAMES[k]+' 캐릭터 살펴보기');
    el.tabIndex=0;
    el.style.setProperty('--c', colorOf(k));
    // 자기 색 받침과 자기 색 테두리: 비슷한 옷 색이라도 누구 말인지 바로 보이게
    // 차례 표시(turn-mark.ts): 발밑 금빛 고리는 받침 아래에, 머리 위 화살표는 맨 위에. 차례일 때만 보인다
    el.innerHTML = `<div class="figure">${TURN_RING_HTML}<div class="sh"></div><div class="base"></div><img src="${pawnImage(CHARS[k],'front')}" alt="${NAMES[k]}">${TURN_ARROW_HTML}</div>`;
    ents.appendChild(el);
    pawnEls.push(el);
  }
  prepareSite();
  audio.preloadFx(['sweep','tick','build','step','roll', 'hop', 'myturn', 'coin', 'stamp', 'double', 'hammer', 'bankrupt', 'landmark', 'drum', 'click']);
  audio.preload('double');
  audio.preload('salary-double');
  audio.preload(arriveLine(I_ISLAND)?.key ?? 'arrive-9');
  preloadPop(CHARS);
  preloadPoses(); // 모습을 바꿀 때 새로 불러오느라 깜빡이지 않게
}
/** 말이 보는 쪽 (화면 기준, 그림은 모두 좌우 반전 없이 쓴다).
 *  front = 오른쪽 앞, front34 = 왼쪽 앞, back = 오른쪽 뒤, back34 = 왼쪽 뒤 */
const POSE = { F: { R: 'front', L: 'front34' }, B: { R: 'back', L: 'back34' } };
const POSES = ['front', 'front34', 'back', 'back34', 'cheer-body', 'surprise'];
const posePre = new Map();
function preloadPoses() {
  for (const c of new Set(CHARS)) for (const p of POSES) {
    const src = pawnImage(c,p);
    if (!posePre.has(src)) { const im = new Image(); im.src = src; posePre.set(src, im); }
  }
}
/** 말 그림 바꾸기. 모습 그림은 높이 360 기준이라, 더 큰 그림(팔 든 기쁜 자세 등)은 그만큼 키운다 */
function pawnSrc(k, src) {
  const el = pawnEls[k];
  if (!el || el._src === src) return;
  const img = (el._img ??= el.querySelector('img'));
  el._src = src; img.src = src;
  const pre = posePre.get(src), h = pre && pre.complete ? pre.naturalHeight : 360;
  img.style.height = h > 362 ? `${(75 * h / 360).toFixed(1)}px` : '';
}
function facePawn(k, dx, dy) {
  const el = pawnEls[k];
  if (!el) return;
  if (Math.abs(dx) > 0.5) el._lr = dx < 0 ? 'L' : 'R';
  el.classList.remove('posed'); // 보통 모습으로 돌아오면 머리 위 차례 화살표도 다시 보인다
  pawnSrc(k, pawnImage(CHARS[k],POSE[dy < -0.5 ? 'B' : 'F'][el._lr ?? 'R']));
}
/** 기쁜 자세(땅 살 때)·놀란 자세(통행료 낼 때). 끝나면 다시 앞모습 */
function posePawn(k, pose) {
  pawnEls[k]?.classList.toggle('posed', !!pose); // 팔을 든 그림은 키가 커서 머리 위 화살표와 겹친다. 그동안 화살표를 감춘다
  if (pose) pawnSrc(k, `img/${CHARS[k]}-${pose}.webp`);
  else facePawn(k, 0, 1);
}
function setPawn(k, x, y, lift = 0) {
  const el = pawnEls[k];
  view.pawnXY[k] = [x, y];
  // 자리는 transform으로만 옮긴다: left/top을 바꾸면 한 걸음마다 판 전체를 다시 그려서 휴대폰에서 버벅였다
  el.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0)`;
  const z = String(Math.round(y) + 1);
  if (el.style.zIndex !== z) el.style.zIndex = z;
  (el._img ??= el.querySelector('img')).style.transform = `translate(-50%,${(-lift).toFixed(1)}px)`;
}
/** 칸에 서 있는 말 자리: 사람마다 자기 분면 */
const isBuilt = (s, tile) => !!pieces.get(tile) || !!(s && s.owners[tile]);
function slotsFor(s, tile, seats) {
  const out = new Map();
  seats.forEach((k) => out.set(k, HOME[k]));
  return out;
}
function layoutPawns(s, animate = true) {
  const by = new Map();
  for (let k = 0; k < NP(); k += 1) {
    if (view.moving.has(k)) continue;
    const t = view.pos[k];
    if (!by.has(t)) by.set(t, []);
    by.get(t).push(k);
  }
  for (const [t, seats] of by) {
    const sl = slotsFor(s, t, seats);
    for (const k of seats) {
      const deep = inPit(s, k);
      const [x, y] = deep ? pitPos(sl.get(k)) : quadPos(t, sl.get(k), isBuilt(s, t));
      const el = pawnEls[k];
      el.classList.toggle('inpit', deep);
      if (animate && view.pawnXY[k]) {
        el.style.transition = `transform ${D(260)}ms ease`;
        setTimeout(() => { el.style.transition = ''; }, D(300));
      }
      setPawn(k, x, y);
    }
  }
  for (let k = 0; k < NP(); k += 1) pawnEls[k].classList.toggle('out', !!s && !s.players[k].alive);
  markTurn(s);
  lettering?.settle();
}
// 차례 표시: 차례인 말 머리 위에 금빛 화살표가 까딱이고 발밑에 금빛 고리가 선다(app.css .pawn .mk, .rg).
// 한 행동의 연출이 도는 동안에는 그 행동을 한 사람에게 붙잡아 둔다(turnHold): 엔진은 차례를 이미 넘겼어도
// 화면에서는 그 말이 아직 걷고 있기 때문이다. 걷는 동안(go)에는 화살표만 감춘다(콩콩 뛰는 머리와 겹치지 않게).
let turnHold = null;
function markTurn(s) {
  const seat = turnSeat(s, turnHold);
  for (let k = 0; k < pawnEls.length; k += 1) {
    const list = pawnEls[k].classList;
    list.toggle('turn', k === seat);
    list.toggle('go', view.moving.has(k));
  }
}
// 말 걸음: 가는 길 전체를 연출 하나로 걷는다. 바닥을 따라가는 속도는 처음부터 끝까지 같고, 칸마다 콩 뛰기만 오르내린다.
// 예전에는 칸마다 연출을 새로 만들어 이어 붙였다. 칸마다 속도가 0이 되고 잠깐 섰다 가서 멈칫멈칫 보였고,
// 기기가 바쁠 때는 다음 칸 연출이 늦게 시작되어 그 자리에서 더 오래 서 있었다(사용자 "끊겨 보인다, 일정한 속도로", 2026-12-13).
// 자리·높이·그림자 모두 transform/opacity만 바꾸므로, 브라우저가 화면 주사율(60·120·144Hz) 그대로 사이를 채운다.
/** 연출 시계가 ms에 닿을 때까지 기다린다. 잠시 멈춤이면 풀릴 때까지, 연출이 끝나거나 취소되면 바로 돌아온다 */
async function clockAt(run, ms) {
  const done = run.finished.catch(() => {});
  for (;;) {
    const t = run.currentTime;
    if (t == null || t >= ms - 1 || run.playState === 'finished' || run.playState === 'idle') return;
    if (paused) await untilResumed();
    else await Promise.race([done, new Promise((r) => setTimeout(r, run.playState === 'paused' ? 50 : Math.max(8, ms - t)))]);
  }
}
/** plan(pawn-walk.ts)대로 걷는다. 칸으로 뛰기 시작할 때마다 onStep. 끝까지 갔으면 true, 새 판이 시작되어 그만두었으면 false */
function walkPawn(k, plan, onStep, alive) { return watchMotion(walkPawnRun(k, plan, onStep, alive)); }
async function walkPawnRun(k, plan, onStep, alive) {
  const el = pawnEls[k], img = el._img ?? el.querySelector('img'), sh = (el._sh ??= el.querySelector('.sh'));
  const timing = { duration: plan.duration, fill: 'both' };
  el.style.transition = 'none';
  const runs = [el.animate(plan.travel, timing), img.animate(plan.jump, timing)];
  if (sh) runs.push(sh.animate(plan.shadow, timing));
  for (const run of runs) run.finished.catch(() => {}); // 새 판이 시작되어 취소될 때
  if (paused) for (const run of runs) run.pause();
  try {
    for (const [i, step] of plan.steps.entries()) {
      el.style.zIndex = String(Math.round(Math.max(step.from[1], step.to[1])) + 1);
      onStep(i, step, runs[0]);
      await clockAt(runs[0], step.end);
      if (!alive() || pawnEls[k] !== el) return false;
      view.pawnXY[k] = [step.to[0], step.to[1]];
    }
    await Promise.allSettled(runs.map((run) => run.finished));
    if (!alive() || pawnEls[k] !== el) return false;
    setPawn(k, ...plan.steps[plan.steps.length - 1].to);
    return true;
  } finally {
    for (const run of runs) run.cancel();
    el.style.transition = '';
  }
}
async function movePawn(s, k, from, to, opt = {}) {
  if (board36) prepareArrival(REGIONS[to], edgeScale());
  const turn=gen;
  view.moving.add(k);
  pawnEls[k].classList.remove('inpit');
  const q = HOME[k];
  view.heading.set(k, quadPos(to, q, isBuilt(s, to)));
  foresee(to);
  layoutPawns(s, true); // 남은 사람들 자리 정리
  const steps = [];
  // 여행·무인도·찬스로 멀리 갈 때도 판을 가로지르지 않고 칸을 따라 돈다 (출발을 지나는 게 보이게, 2026-12-11 요청). 대신 빠르게 종종걸음
  const quick = !!opt.jump;
  if (opt.back) { let i = from; while (i !== to) { i = (i - 1 + N) % N; steps.push(i); } }
  else { let i = from; while (i !== to) { i = (i + 1) % N; steps.push(i); } }
  const cur = view.pawnXY[k] ?? quadPos(from, q, isBuilt(s, from));
  // 한 칸씩 콩콩: 칸마다 뛰어올랐다 내려앉는다 (주사위 수만큼 세어 볼 수 있게). 칸 사이에서 서지 않고 같은 속도로 간다.
  // 예전에 칸마다 쉬던 시간(45)은 걸음 시간에 넣어, 세는 빠르기는 그대로다
  const per = playing() ? stepMs(steps.length,quick) : quick ? D(Math.max(95, Math.min(200, 3200 / Math.max(1, steps.length)))) : D(Math.max(240, 340 - steps.length * 8) + 45);
  const H = playing() ? (quick ? 10 : 22) : (quick ? 16 : 30);
  const landing = !quick && speed < 4 && !reduceMotion();
  const plan = walkPlan([cur, ...steps.map((st) => quadPos(st, q, isBuilt(s, st)))], per,
    steps.map((st) => (landing && st === to ? H * 1.5 : H)), reduceMotion() ? 0 : .05);
  if (plan) {
    const arrived = await walkPawn(k, plan, (i, step, run) => {
      const st = steps[i];
      if (i) view.pos[k] = steps[i - 1];
      facePawn(k, step.to[0] - step.from[0], step.to[1] - step.from[1]); // 가는 쪽을 보고 걷는다
      if (st === I_START && st !== to) caption(opt.pay ? `출발을 지나요 · 월급 <em>${won(opt.pay)}</em>` : opt.island ? '출발을 지나요 · 무인도로 가는 길은 월급이 없어요' : '출발을 지나요', D(1100));
      cues.fx(pawnEls[k], 'hop', 0.94 + Math.random() * 0.14, quick ? 0.35 : 0.55,
        {run, at:step.start+Math.min(18,(step.end-step.start)*.1), current:()=>run.currentTime!=null && run.currentTime<step.end});
    }, () => turn === gen);
    if (!arrived) return;
    if (landing) {
      const bounce=[{translate:'0 0'},{translate:'0 6px',offset:.16},{translate:'0 -5px',offset:.57},{translate:'0 0'}];
      const timing={duration:playing()?playMs(155):235,easing:'ease-out'};
      const impact=pawnEls[k].animate(bounce,timing);
      cues.fx(pawnEls[k],'step',.84,.79,{run:impact,at:16});
      const slot=city?.slots[to],piece=pieces.get(to)?.el;
      if(slot && piece){
        city.models?.release(to);
        await piece.animate(bounce,timing).finished.catch(()=>{});
        if(turn===gen && piece.isConnected)city.models?.bind(to,piece.querySelector('.city-model'),POP);
      }
      if(turn!==gen)return;
    }
  }
  view.moving.delete(k);
  view.heading.delete(k);
  view.pos[k] = to;
  facePawn(k, 0, 1); // 도착하면 다시 앞을 본다 (왼쪽 앞/오른쪽 앞은 걸어온 쪽 그대로)
  layoutPawns(s, true);
  if(quick || speed>=4 || reduceMotion())await sleep(D(120));
}

// ---------------------------------------------------------------- 필살기 연출: 인물이 판 액자를 뚫고 튀어나온다 (pop-out.js)
/** 튀어나왔으면 true. 그림이 없거나 늦으면 아무것도 하지 않고 false (예전처럼 안내 띠만 보인다) */
async function leapOut(seat, char) {
  if (speed >= 4 || !ART_CHARS.includes(char)) return false;
  const turn = gen, still = reduceMotion(), light = lite();
  const art = await popImages(char);
  if (!art || turn !== gen || view.moving.has(seat)) return turn !== gen;
  const main = $('main'), a = stage.getBoundingClientRect(), b = main.getBoundingClientRect();
  const W = stage.clientWidth, H = stage.clientHeight;
  // 옆 안내판에는 손끝만, 위 띠에는 머리 끝만 걸친다
  const frame = { W, H, right: Math.min(64, Math.max(0, b.right - a.right)), above: Math.min(H * .06, Math.max(0, a.top)), aspect: art.aspect };
  const at = view.pawnXY[seat], prior = camZ, near = !still && !light;
  if (near) {
    const k = W < 700 ? 2.3 : 2.2, aim = popAim(frame);
    // 위쪽 칸에서는 거실 그림 밖이 보이지 않을 만큼만 발밑을 내린다
    const s = camFit().s;
    aim[1] = Math.max(.5, Math.min(aim[1], (at[1] + 290) * s * k / H));
    // 왼쪽 칸에서는 빈 탁자 대신 판이 보이게 인물이 왼쪽에 선다
    aim[0] = Math.max(.24, Math.min(aim[0], (at[0] + 60) * s * k * (board36 ? Math.min(1.28, W / (1860 * s)) : 1) / W));
    camZ = { pt: at, k, at: aim };
    await moveCamera(D(420));
    if (turn !== gen) return true;
  }
  const pawn = pawnEls[seat];
  const from = { x: camNow[0] + at[0] * camNow[2], y: camNow[1] + at[1] * camNow[3], h: 118 * camNow[3] };
  pawn.classList.add('leapt'); // 같은 사람이 둘로 보이지 않게
  try {
    if (!still) cues.fx(pawn, 'sweep', 1.1, .7);
    await watchMotion(popOut(main, { art, from, ms: D(near ? 1700 : 1800), fade: still, dim: light ? null : [W, H],
      origin: [a.left - b.left, a.top - b.top], place: popPlace({ ...frame, foot: [from.x, from.y] }) }));
  } finally { pawn.classList.remove('leapt'); }
  await untilResumed();
  if (turn !== gen) return true;
  if (near) { camZ = prior; await moveCamera(D(420)); }
  return true;
}

// ---------------------------------------------------------------- 도착 연출: 지도 구역 → 칸 (규칙 계산은 기다리기만 하고 건드리지 않는다)
const REGIONS = window.REGIONS || {};
const reduceMotion = () => window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const fxl = $('fxl');
/** 판 그림 일부를 오려 낸 조각 (지도 구역·빈 칸을 솟게 할 때 쓴다) */
function baseCut(x0, y0, w, h, clip) {
  const el = document.createElement('div');
  el.className = 'cut';
  // 판 바탕 조각 그림 중 이 상자에 걸치는 것만 겹쳐 깐다 (통째 그림을 쓰면 확대할 때 2048 그림을 통째로 다시 푼다)
  const bg = tileBoxes(TILESETS.base).filter((t) => t.x < x0 + w && t.x + t.w > x0 && t.y < y0 + h && t.y + t.h > y0);
  el.style.cssText = `left:${x0.toFixed(1)}px;top:${y0.toFixed(1)}px;width:${w.toFixed(1)}px;height:${h.toFixed(1)}px;clip-path:${clip};`
    + `background-image:${bg.map((t) => `url(${PIMG}tiles/base-${t.k}.webp)`).join(',')};`
    + `background-size:${bg.map((t) => `${t.w}px ${t.h}px`).join(',')};`
    + `background-position:${bg.map((t) => `${(t.x - x0).toFixed(1)}px ${(t.y - y0).toFixed(1)}px`).join(',')}`;
  return el;
}
function mapHighlight(reg) {
  if (!reg.img || !reg.box) return mapHighlightRing(reg);
  const [bx, by, bw, bh] = reg.box;
  const g = document.createElement('div');
  g.className = 'mapfx';
  g.innerHTML = '<div class="mdimall"></div>';
  const shadow = document.createElement('div');
  shadow.className = 'mshadow';
  shadow.style.cssText = `left:${(bx + bw * 0.1).toFixed(1)}px;top:${(by + bh * 0.55).toFixed(1)}px;width:${(bw * 0.8).toFixed(1)}px;height:${(bh * 0.5).toFixed(1)}px`;
  // 판 바탕에서 그대로 오린 그 장소 그림 (투명 배경). 금빛 빛은 그림 모양(알파)을 따라 번진다
  const cut = document.createElement('img');
  cut.className = 'mobj mpop'; cut.src = reg.img; cut.alt = '';
  cut.style.cssText = `left:${bx}px;top:${by}px;width:${bw}px;height:${bh}px`;
  cut.style.transformOrigin = '50% 90%';
  const lab = document.createElement('div');
  lab.className = 'mlabel';
  lab.style.cssText = `left:${(bx + bw / 2).toFixed(1)}px;top:${(by - 6).toFixed(1)}px`;
  lab.textContent = (reg.name || '').replace(/\(.*\)/, '');
  g.append(shadow, cut, lab);
  fxl.appendChild(g);
  return { g, cut, shadow, lab, R: Math.max(bw, bh) / 2, glow: true };
}
/** 솟는 조각을 같은 자리·같은 크기의 바깥 상자에 넣는다 (움직임은 상자, 필터는 안쪽 그림) */
function popWrap(cut) {
  const w = document.createElement('div');
  w.className = 'mpopw';
  const st = cut.style;
  w.style.cssText = `left:${st.left};top:${st.top};width:${st.width};height:${st.height};transform-origin:${st.transformOrigin || '50% 50%'}`;
  st.left = '0px'; st.top = '0px';
  cut.replaceWith(w);
  w.append(cut);
  return w;
}
// 오린 그림의 외곽선을 따라 번지는 금빛 (그림 알파 모양 그대로)
const GLOW = 'drop-shadow(0 0 1.2px #fff3c4) drop-shadow(0 0 4px rgba(236,211,152,.95)) drop-shadow(0 0 11px rgba(201,165,92,.85))';
/** 오린 그림이 없는 구역(넓은 들판 등): 둥근 빛 */
function mapHighlightRing(reg) {
  const [x, y] = reg.c, r = reg.r;
  const g = document.createElement('div');
  g.className = 'mapfx';
  g.innerHTML = `<svg viewBox="0 0 2048 2048" aria-hidden="true"><defs><filter id="mglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter></defs>
    <path class="mdim" fill-rule="evenodd" d="M0 0H2048V2048H0Z M${x - r * 1.25} ${y}a${r * 1.25} ${r * 1.18} 0 1 0 ${r * 2.5} 0a${r * 1.25} ${r * 1.18} 0 1 0 ${-r * 2.5} 0Z"/>
    <ellipse class="mglow" cx="${x}" cy="${y}" rx="${r * 1.25}" ry="${r * 1.18}" filter="url(#mglow)"/>
    <ellipse class="mring" cx="${x}" cy="${y}" rx="${r * 1.25}" ry="${r * 1.18}"/>
    <ellipse class="mring2" cx="${x}" cy="${y}" rx="${r * 1.36}" ry="${r * 1.29}"/></svg>`;
  const R = r * 1.12;
  const shadow = document.createElement('div');
  shadow.className = 'mshadow';
  shadow.style.cssText = `left:${(x - R).toFixed(1)}px;top:${(y - R * 0.95).toFixed(1)}px;width:${(2 * R).toFixed(1)}px;height:${(1.9 * R).toFixed(1)}px`;
  // 둥근 빛(테두리 선)은 지도 바닥 층에 둔다: 입체로 솟는 조각(cut)보다 아래
  const base = document.createElement('div');
  base.className = 'mbase';
  base.innerHTML = g.querySelector('svg').outerHTML;
  g.querySelector('svg').remove();
  $('tfxl').appendChild(base);
  const cut = baseCut(x - R, y - R, 2 * R, 2 * R, 'ellipse(50% 47% at 50% 50%)');
  cut.classList.add('mpop');
  cut.style.transformOrigin = '50% 100%';
  const lab = document.createElement('div');
  lab.className = 'mlabel';
  lab.style.cssText = `left:${x}px;top:${(y - R * 1.15).toFixed(1)}px`;
  lab.textContent = (reg.name || '').replace(/\(.*\)/, '');
  g.append(shadow, cut, lab);
  fxl.appendChild(g);
  return { g, cut, shadow, lab, R, base };
}
async function arriveFx(s, tile) {
  if (board36) prepareArrival(REGIONS[tile], edgeScale());
  const reg = REGIONS[String(tile)];
  const turn = gen;
  const reduce = reduceMotion();
  let hl = null;
  if (reg) {
    if (!reduce && speed < 4 && !lite()) {
      camZ = { pt: reg.c, k: regionZoom() };
      await moveCamera(playing() ? cameraMs('region',tablet) : D(480));
    }
    if (turn !== gen) return;
  }
  const zone = board36 && reg?.zone && arrivalZone(reg, edgeScale());
  if (zone) {
    fxl.append(zone.layer);
    try {
      const outline=zone.show(reduce, D);
      if (outline && speed<4) cues.fx(zone.layer,'stamp',1.05,.85,{run:outline,at:D(115)});
      await sleep(playing() ? playMs(reduce ? 360 : 515) : D(reduce ? 620 : 890));
      if (turn !== gen) return;
      if (!reduce && speed < 4) {
        const ms = lotZoomMs();
        traceArrival($('tfxl'), reg.c, TILES[tile], ms, tablet ? '.38,0,.72,1' : CAM_CURVE);
        // 테두리를 지웠다가 다시 출발하지 않고, 하이라이트가 옅어지는 동안 칸으로 이동한다.
        await Promise.all([zone.hide(ms * .48), zoomTo(tile)]);
      } else await zone.hide(playing() ? playMs(90) : D(reduce ? 80 : 150));
    } finally {
      zone.layer.querySelectorAll('canvas').forEach(el => drop(el));
      zone.layer.remove();
    }
  } else if (reg && !board36) {
    hl = mapHighlight(reg);
    const up = -Math.min(hl.R * 0.22, 16);
    hl.g.animate([{ opacity: 0 }, { opacity: 1 }], { duration: D(reduce ? 120 : 200), fill: 'backwards' });
    if (!reduce) {
      const G = hl.glow ? GLOW + ' ' : '';
      // 가벼운 화면: 번지는 빛(필터) 없이 그림만 솟고, 대신 금빛 도장이 '팡' 찍힌다
      // 솟는 움직임은 바깥 상자(pop)에, 빛·그림자 필터는 안쪽 그림에 가만히 둔다.
      // 예전에는 필터까지 움직여서 솟는 동안 매 순간 확대된 큰 그림의 빛 번짐을 다시 계산했다(휴대폰에서 도착할 때마다 끊김)
      if (!lite() && !tablet) hl.cut.style.filter = G + 'drop-shadow(0 16px 10px rgba(0,0,0,.5))';
      hl.pop = popWrap(hl.cut);
      hl.pop.animate([
        { transform: 'translateY(0) scale(1)' },
        { transform: `translateY(${(up * 1.5).toFixed(1)}px) scale(${hl.glow ? 1.1 : 1.2})`, offset: 0.5 },
        { transform: `translateY(${(up * 0.8).toFixed(1)}px) scale(${hl.glow ? 1.04 : 1.1})`, offset: 0.75 },
        { transform: `translateY(${up.toFixed(1)}px) scale(${hl.glow ? 1.06 : 1.13})` },
      ], { duration: D(560), easing: 'cubic-bezier(.3,.7,.3,1)', fill: 'forwards' });
      if (lite() || tablet) {
        const [sx, sy] = reg.c ?? [reg.box[0] + reg.box[2] / 2, reg.box[1] + reg.box[3] / 2];
        const st = document.createElement('i');
        st.className = 'mstamp';
        st.style.cssText = `left:${sx.toFixed(1)}px;top:${sy.toFixed(1)}px;width:${(board36 ? Math.max(146,hl.R*2.8) : Math.max(330, hl.R * 3.4)).toFixed(1)}px;height:${(board36 ? Math.max(138,hl.R*2.65) : Math.max(305, hl.R * 3.15)).toFixed(1)}px`;
        hl.g.appendChild(st);
        // 도장 쾅: 위에서 크게 내려와 꾹 눌리고, 찍히는 순간 판이 살짝 흔들리며 금빛 테가 퍼진다 (모두 크기·위치·투명도만 바꿔 가볍다)
        const hit = D(190);
        st.animate([
          { transform: 'translate(-50%,-50%) scale(3.2) rotate(-9deg)', opacity: 0 },
          { transform: 'translate(-50%,-50%) scale(2.2) rotate(-6deg)', opacity: 1, offset: 0.35 },
          { transform: 'translate(-50%,-50%) scale(.84) rotate(0deg)', opacity: 1, offset: 0.62, easing: 'cubic-bezier(.3,1.6,.5,1)' },
          { transform: 'translate(-50%,-50%) scale(1.06)', opacity: 1, offset: 0.82 },
          { transform: 'translate(-50%,-50%) scale(1)', opacity: 1 },
        ], { duration: D(520), easing: 'cubic-bezier(.7,0,.9,.5)', fill: 'both' });
        const ring = document.createElement('i');
        ring.className = 'mstamp ring';
        ring.style.cssText = st.style.cssText;
        hl.g.appendChild(ring);
        const impact=ring.animate([
          { transform: 'translate(-50%,-50%) scale(.9)', opacity: 0.9 },
          { transform: 'translate(-50%,-50%) scale(1.9)', opacity: 0 },
        ], { duration: D(460), delay: hit, easing: 'cubic-bezier(.1,.7,.3,1)', fill: 'both' });
        if (speed < 4) cues.fx(ring,'stamp',1.05,.85,{run:impact,at:hit});
        if (speed < 4) setTimeout(() => {
          if(turn!==gen || !ring.isConnected)return;
          if (tablet) return;
          stage.animate([{ transform: 'none' }, { transform: 'translate(-4px,3px)' }, { transform: 'translate(3px,-2px)' }, { transform: 'translate(-1px,1px)' }, { transform: 'none' }], { duration: 220 });
        }, hit);
      }
      hl.shadow.animate([{ opacity: 0, transform: 'scale(.7)' }, { opacity: 1, transform: 'none' }], { duration: D(460), fill: 'forwards' });
      hl.lab.animate([{ opacity: 0, transform: 'translate(-50%,-60%)' }, { opacity: 1, transform: 'translate(-50%,-100%)' }], { duration: D(380), delay: D(200), fill: 'both' });
    }
    await sleep(D(reduce ? 260 : 640));
    if (!reduce && speed < 4) {
      (hl.pop ?? hl.cut).animate([{ transform: `translateY(${up.toFixed(1)}px) scale(${hl.glow ? 1.06 : 1.13})` }, { transform: 'none' }], { duration: D(260), fill: 'forwards', easing: 'ease-in' });
    }
  }
  // Clear the large map dimmer before panning to the edge on a tablet.
  if (tablet && hl && !reduce) {
    const layers=[hl.g,hl.base].filter(Boolean);
    await Promise.all(layers.map(el=>el.animate([{opacity:1},{opacity:0}],{duration:D(155)}).finished));
    layers.forEach(el=>el.remove());
    hl=null;
  }
  if (turn !== gen) return;
  if (!reduce && !zone) await zoomTo(tile);
  if (hl) { const g = hl.g; g.animate([{ opacity: 1 }, { opacity: 0 }], { duration: D(260), fill: 'forwards' }).finished.then(() => g.remove());
    if (hl.base) { const bs = hl.base; bs.animate([{ opacity: 1 }, { opacity: 0 }], { duration: D(260), fill: 'forwards' }).finished.then(() => bs.remove()); } }
  await tilePop(tile, reduce);
}
/** 미구매 칸은 테두리만 강조하고, 소유한 칸과 행동 칸은 통통 튄다. */
async function tilePop(i, reduce) {
  const t = TILES[i];
  const dur = playing() ? playMs(reduce ? 90 : 340) : D(reduce ? 200 : 540);
  const glow = document.createElement('div');
  glow.className = 'tfx';
  glow.innerHTML = `<svg viewBox="0 0 2048 2048" aria-hidden="true"><polygon class="tring" points="${quadPts(i, 10)}"/></svg>`;
  if(tablet) localRing(glow,t);
  $('tfxl').appendChild(glow); // 판 바닥 바로 위 층: 건물·말·귀퉁이 그림을 가리지 않는다
  glow.animate([{ opacity: 0 }, { opacity: 1, offset: 0.3 }, { opacity: 0 }], { duration: dur * 1.6, fill: 'forwards' }).finished.then(() => glow.remove());
  if (reduce) { await sleep(dur); return; }
  const cur = pieces.get(i);
  const corner = cornerEls.get(i);
  const bounce = (lift) => [
    { translate: '0 0', scale: '1' },
    { translate: `0 ${-lift}px`, scale: '1.12', offset: 0.42 },
    { translate: `0 ${(lift * 0.12).toFixed(1)}px`, scale: '.97', offset: 0.7 },
    { translate: `0 ${(-lift * 0.15).toFixed(1)}px`, scale: '1.02', offset: 0.86 },
    { translate: '0 0', scale: '1' },
  ];
  if (cur) {
    city?.models?.release(i);
    await cur.el.animate(bounce(14), { duration: dur, easing: 'cubic-bezier(.3,.7,.3,1)' }).finished;
    if(pieces.get(i)===cur)city?.models?.bind(i,cur.el.querySelector('.city-model'),POP);
    return;
  }
  // Before purchase the ring is the entire arrival effect. The printed
  // face stays on the board, including in the cached zoom texture.
  if(city?.slots[i]){
    // On a flat, unowned tile only the border animates. Accept input at peak brightness.
    await sleep(playing() ? dur*1.6*.3 : dur);
    return;
  }
  if (t.wide && city?.actions.has(i)) {
    // The illustrated action is already on the ground. Bounce only its matching face.
    const face=document.createElement('div');
    face.style.cssText=`position:absolute;inset:0;pointer-events:none;z-index:${Math.round(backY(i))-2};transform-origin:${t.c[0]}px ${t.c[1]}px`;
    face.append(city.actionFace(i));
    ents.appendChild(face);
    const undo = city.models?.protectFront(i);
    try { await face.animate(bounce(10),{duration:dur,easing:'ease-in-out'}).finished; }
    finally { face.remove(); undo?.(); }
    return;
  }
  const xs = t.q.map((p) => p[0]), ys = t.q.map((p) => p[1]);
  const pad = 14, x0 = Math.min(...xs) - pad, y0 = Math.min(...ys) - pad, w = Math.max(...xs) - x0 + pad, h = Math.max(...ys) - y0 + pad + 10;
  const poly = t.q.map(([x, y]) => { const dx = x - t.c[0], dy = y - t.c[1], l = Math.hypot(dx, dy); return `${(x + dx / l * 9 - x0).toFixed(1)}px ${(y + dy / l * 9 + 6 - y0).toFixed(1)}px`; }).join(',');
  const cut = baseCut(x0, y0, w, h, `polygon(${poly})`);
  cut.style.zIndex = String(Math.round(Math.min(...ys)) - 1);
  cut.style.transformOrigin = '50% 85%';
  const holder = document.createElement('div'); holder.className = 'tpop'; holder.style.zIndex = cut.style.zIndex;
  holder.appendChild(cut);
  if (corner) holder.appendChild(corner.cloneNode(true)).style.cssText += ';position:absolute';
  ents.appendChild(holder);
  const still = [corner, cornerTops.get(i)].filter(Boolean);
  for (const el of still) el.style.visibility = 'hidden';
  const kids = [...holder.children];
  await Promise.all(kids.map((k) => k.animate(bounce(12), { duration: dur, easing: 'cubic-bezier(.3,.7,.3,1)' }).finished));
  holder.remove();
  for (const el of still) el.style.visibility = '';
}


// ---------------------------------------------------------------- 산 땅의 지도 구역이 살아 움직인다 (배 왕복, 굴뚝 연기, 빛 스침). 그림은 지도에서 오린 것만 쓴다
const ambEls = new Map();
const AMB_TINT = { sway: 'rgb(236 255 200 / .30)', ripple: 'rgb(220 245 255 / .40)', glow: 'rgb(255 238 190 / .34)' };
const rnd = (a, b) => a + Math.random() * (b - a);
/** 배: 뱃머리 쪽으로만 간다(옆으로 미끄러지지 않게). 그림의 뱃머리(앞 유리 쪽)는 오른쪽 아래를 본다.
 *  끝에서 스르르 사라졌다가 다시 출발점에서 나타난다 */
const BOAT_BOW = 34;
function ambBoat(el, a) {
  const img = document.createElement('img');
  img.className = 'boat'; img.src = 'img/s/boat.webp'; img.alt = '';
  const mv = moverOf(el, img);
  const [ax, ay] = a.a, [bx, by] = a.b, L = Math.hypot(bx - ax, by - ay);
  // 뱃머리가 가는 쪽을 보게: 그림의 배는 오른쪽 아래(약 34°)로 뱃머리를 둔다. 왼쪽으로 가면 반전하고, 남는 각도만큼 돌린다
  const ang = Math.atan2(by - ay, bx - ax) * 180 / Math.PI;
  const f = bx >= ax ? 1 : -1, rot = (f > 0 ? ang - BOAT_BOW : ang - (180 - BOAT_BOW)).toFixed(1);
  const run = Math.max(14000, L * 140); // 아주 천천히 (초당 7px 정도)
  const dur = run + rnd(2500, 5000), e = run / dur;
  const at = (u) => `translate(${(ax + (bx - ax) * u).toFixed(1)}px,${(ay + (by - ay) * u).toFixed(1)}px) rotate(${rot}deg) scaleX(${f})`;
  whenDrawn([img], () => mv.animate([
    { opacity: 0, transform: at(0) },
    { opacity: 1, transform: at(0.1), offset: e * 0.1 },
    { opacity: 1, transform: at(0.9), offset: e * 0.9 },
    { opacity: 0, transform: at(1), offset: e },
    { opacity: 0, transform: at(1) },
  ], { duration: dur, iterations: Infinity, easing: 'linear', delay: -Math.random() * dur }));
}
/** 움직일 그림을 바깥 상자(.mv)에 넣는다: 그림자 필터는 그림에, 움직임은 상자에 (화면 합성 쪽에서 돌게) */
function moverOf(el, img) {
  const mv = document.createElement('span');
  mv.className = 'mv';
  mv.style.opacity = '0'; // 움직임이 걸리기 전(그림 받는 중)에는 숨김
  mv.append(img);
  el.appendChild(mv);
  return mv;
}
/** 그림이 다 받아져 그려질 수 있을 때 움직임을 건다.
 *  그림이 아직 없을 때 건 움직임은 브라우저가 '보이는 변화 없음'으로 보고 끝까지 매 순간 다시 계산해서 휴대폰에서 무거웠다 */
function whenDrawn(imgs, go) {
  Promise.all(imgs.map((im) => im.decode().catch(() => {}))).then(() => { if (imgs[0].isConnected) go(); });
}
/** 바닷가: 물고기가 가끔(10~14초에 한 번) 톡 튀어 올랐다가 물보라와 함께 들어간다 */
function ambFish(el, [x, y]) {
  const w = document.createElement('div');
  w.className = 'fishw'; w.style.cssText = `left:${x}px;top:${y}px`;
  w.innerHTML = '<img class="splash" src="img/s/splash.webp" alt=""><img class="fish" src="img/s/fish.webp" alt="">';
  el.appendChild(w);
  const dur = rnd(10000, 14000), delay = -rnd(0, dur), dir = Math.random() < 0.5 ? 1 : -1;
  const [sp, fi] = w.children;
  whenDrawn([fi, sp], () => fishGo(fi, sp, dur, delay, dir));
}
function fishGo(fi, sp, dur, delay, dir) {
  fi.animate([
    { opacity: 0, transform: `translate(${-7 * dir}px,2px) scaleX(${dir}) rotate(-35deg)` },
    { opacity: 0, transform: `translate(${-7 * dir}px,2px) scaleX(${dir}) rotate(-35deg)`, offset: 0.80 },
    { opacity: 1, transform: `translate(${-3 * dir}px,-12px) scaleX(${dir}) rotate(-10deg)`, offset: 0.84 },
    { opacity: 1, transform: `translate(${2 * dir}px,-15px) scaleX(${dir}) rotate(15deg)`, offset: 0.87 },
    { opacity: 0, transform: `translate(${7 * dir}px,1px) scaleX(${dir}) rotate(45deg)`, offset: 0.91 },
    { opacity: 0, transform: `translate(${7 * dir}px,1px) scaleX(${dir}) rotate(45deg)` },
  ], { duration: dur, delay, iterations: Infinity, easing: 'ease-in-out' });
  sp.animate([
    { opacity: 0, transform: 'scale(.5)' }, { opacity: 0, transform: 'scale(.5)', offset: 0.79 },
    { opacity: 0.85, transform: 'scale(1)', offset: 0.82 }, { opacity: 0, transform: 'scale(1.1)', offset: 0.85 },
    { opacity: 0, transform: 'scale(.5)', offset: 0.89 }, { opacity: 0.85, transform: 'scale(1)', offset: 0.915 },
    { opacity: 0, transform: 'scale(1.15)', offset: 0.96 }, { opacity: 0, transform: 'scale(.5)' },
  ], { duration: dur, delay, iterations: Infinity });
}
/** 도로: 차 한 대가 길을 따라 한쪽으로 지나가고, 끝에서 사라졌다가 다시 온다. 방향은 좌우 반전만 쓴다 */
function ambCar(el, a) {
  const img = document.createElement('img');
  img.className = 'car'; img.src = `img/s/${a.car}.webp`; img.alt = '';
  const mv = moverOf(el, img);
  const [ax, ay] = a.a, [bx, by] = a.b, L = Math.hypot(bx - ax, by - ay), f = a.flip ? -1 : 1;
  const run = Math.max(7000, L * 110), dur = run + rnd(3000, 7000), e = run / dur;
  whenDrawn([img], () => mv.animate([
    { opacity: 0, transform: `translate(${ax}px,${ay}px) scaleX(${f})` },
    { opacity: 1, transform: `translate(${ax + (bx - ax) * 0.08}px,${ay + (by - ay) * 0.08}px) scaleX(${f})`, offset: e * 0.08 },
    { opacity: 1, transform: `translate(${ax + (bx - ax) * 0.92}px,${ay + (by - ay) * 0.92}px) scaleX(${f})`, offset: e * 0.92 },
    { opacity: 0, transform: `translate(${bx}px,${by}px) scaleX(${f})`, offset: e },
    { opacity: 0, transform: `translate(${bx}px,${by}px) scaleX(${f})` },
  ], { duration: dur, iterations: Infinity, easing: 'linear', delay: -Math.random() * dur }));
}
function ambSmoke(el, a) {
  a.pts.forEach(([x, y], n) => {
    for (let j = 0; j < 3; j += 1) {
      const p = document.createElement('i');
      p.className = 'puff';
      p.style.cssText = `left:${x}px;top:${y}px;animation-delay:${(-(j * 1.4 + n * 0.7)).toFixed(1)}s`;
      el.appendChild(p);
    }
  });
}
function ambShine(el, reg, t) {
  if (!reg.img || !reg.box) return;
  const [x, y, w, h] = reg.box;
  const d = document.createElement('div');
  d.className = 'shine';
  d.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px;-webkit-mask-image:url(${reg.img});mask-image:url(${reg.img});--k:${AMB_TINT[t] || AMB_TINT.glow};--d:${(7 + Math.random() * 4).toFixed(1)}s;--t:${(-Math.random() * 8).toFixed(1)}s`;
  d.appendChild(document.createElement('i'));
  el.appendChild(d);
}
function ambMake(k, reg) {
  const a = reg.amb, el = document.createElement('div');
  el.className = 'ambk'; el.dataset.tile = k;
  const kinds = [a.t, a.base].filter(Boolean);
  for (const t of kinds) {
    if (t === 'boat') { ambBoat(el, a); if (a.fish) ambFish(el, a.fish); }
    else if (t === 'car') ambCar(el, a);
    else if (t === 'smoke') ambSmoke(el, a.pts ? a : (REGIONS[k].amb.pts ? REGIONS[k].amb : { pts: [[1231, 648], [1243, 655]] }));
    else ambShine(el, reg, t);
  }
  return el.childElementCount ? el : null;
}
const accents=city && tileLife(city,()=>({
  off:lite() || reduceMotion(),
  hold:paused || document.hidden || !$('home').hidden || cameraMoving || !!GFX.inMotion?.() || view.moving.size>0 || !!$('rollStops') || !!stage.querySelector('.construction,.moment'),
}));
function refreshTileLife(){ if(S && accents) accents(S,pieces); }
GFX.onGfxChange(refreshTileLife);
window.matchMedia('(prefers-reduced-motion: reduce)').addEventListener?.('change',refreshTileLife);
const life=tablet && board36 && mapLife($('amb'),REGIONS);
function syncAmbient(s) {
  const want = new Set();
  if (s && !reduceMotion()) {
    // 귀퉁이 칸(난지도·서해대교)은 살 수 없지만 배가 늘 다닌다: reg.amb.always
    // 도로의 차는 땅 주인과 상관없이 늘 다닌다
    for (const [k, reg] of Object.entries(REGIONS)) if (reg.amb && (reg.amb.always || reg.amb.t === 'car' || s.owners[Number(k)])) want.add(k);
  }
  if(life){life(want);return}
  for (const [k, el] of ambEls) if (!want.has(k)) { el.remove(); ambEls.delete(k); }
  for (const k of want) {
    if (ambEls.has(k)) continue;
    const el = ambMake(k, REGIONS[k]);
    if (!el) continue;
    $('amb').appendChild(el); ambEls.set(k, el);
    el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 900 });
  }
}

// ---------------------------------------------------------------- 네 귀퉁이 칸 (그림이 들어오기 전까지 금선 문양)
const CORNERS = Object.fromEntries([I_START, I_ISLAND, I_FEST, I_TRAVEL].map((k, j) => [k, PUI.corners[j]]));
const cornerEls = new Map();
// 앞줄 귀퉁이(출발·여행)에 선 집은 뒤 칸보다 앞에 있다. 그런데 귀퉁이 층은 칸 그림보다 아래라 지붕이 뒤 칸에 가렸다.
// 뒤 칸과 겹치는 윗부분만 한 장 더 떠서 그 칸 그림 바로 위에 세운다. 그 칸에 선 말보다는 아래다.
const cornerTops = new Map();
function raiseCorner(i, el, [x, y, w]) {
  const t = TILES[i], [a, b] = t.q.map((p) => p.map((v, k) => t.c[k] + (v - t.c[k]) / t.depth - (k ? y : x)));
  const edge = (px) => `${px}px ${(a[1] + (px - a[0]) * (b[1] - a[1]) / (b[0] - a[0]) + 6).toFixed(1)}px`;
  const top = el.cloneNode();
  top.className = 'corner-top'; top.alt = ''; top.removeAttribute('data-tile');
  top.style.clipPath = `polygon(0 0,${w}px 0,${edge(w)},${edge(0)})`;
  top.style.zIndex = String(Math.round(backY(i === I_START ? i + 1 : i - 1)) - 1);
  cornerTops.set(i, top);
  ents.appendChild(top);
}
function makeCorners() {
  for (const [k, [name, sub]] of Object.entries(CORNERS)) {
    const i = Number(k), t = TILES[i];
    const img = ART.corners && ART.corners[k];
    if (img) {
      // 판과 같은 구도로 그린 귀퉁이 그림을 그 자리에 그대로 얹는다 (corner-<칸>.webp, 상자 [x,y,w,h])
      const el = document.createElement('img'), src = `${PIMG}t/corner-${fileId(k)}.webp`;
      el.className = 'corner art'; el.dataset.tile = k; el.alt = name;
      islandPit ||= i === I_ISLAND && !!city?.box;
      if (i === I_ISLAND && islandPit) {
        el.onerror = () => { el.onerror = null; islandPit = false; el.src = src; if (S && pawnEls.length) layoutPawns(S, false); };
        el.src = src.replace('.webp', '-pit.webp');
      } else el.src = src;
      el.style.cssText = `left:${img[0]}px;top:${img[1]}px;width:${img[2]}px;height:${img[3]}px;z-index:${Math.round(backY(i))}`;
      el.style.transformOrigin = `${t.c[0]-img[0]}px ${t.c[1]-img[1]}px`;
      el.style.transform = `scale(${t.depth})`;
      $('corners').appendChild(el);
      cornerEls.set(i, el);
      if (city && (i === I_START || i === I_TRAVEL)) raiseCorner(i, el, img);
      continue;
    }
    const el = document.createElement('div');
    el.className = 'corner' + (img ? ' art' : '');
    el.dataset.tile = k;
    el.style.cssText = `left:${t.c[0]}px;top:${t.c[1]}px;width:${t.w.toFixed(1)}px;height:${t.d.toFixed(1)}px;transform:translate(-50%,-50%) rotate(${(t.ang * 180 / Math.PI).toFixed(2)}deg);z-index:${Math.round(backY(i))}`;
    el.innerHTML = img ? '' : `<i class="c1"></i><i class="c2"></i><b>${esc(name)}</b><small>${esc(sub)}</small>`;
    $('corners').appendChild(el);
    cornerEls.set(i, el);
  }
}

// ---------------------------------------------------------------- 땅 문서 + 계약 완료 도장 (산 뒤에 칸 그림이 일어선다)
function deedPaper(place, buyer, character, amount, round) {
  const d = document.createElement('div');
  d.className = 'deed';
  const titleScale = Math.min(2.15, 14 / [...place].length);
  d.innerHTML = `<div class="paper"><small class="hd">토지 문서</small>
    <h3 style="font-size:${titleScale}em">${esc(place)}</h3>
    <dl><div><dt>값</dt><dd>${won(amount)}</dd></div>
    <div><dt>산 사람</dt><dd><span>${esc(buyer)}</span>${character && buyer !== character ? ` <span>· ${esc(character)}</span>` : ''}</dd></div>
    <div><dt>때</dt><dd>${round}번째 턴</dd></div></dl>
    <div class="signing"><p class="foot">위 땅을 사고팔기로<br>서로 약속함</p>
    <img class="seal" src="img/stamp.webp" alt="계약 완료"></div></div>`;
  return d;
}
async function deedFx(s, plan, prev) {
  const t = pack.tiles[plan.tile];
  const p = s.players[plan.seat];
  const paid = Math.max(0, prev.players[plan.seat].cash - p.cash);
  const reduce = reduceMotion();
  const d = deedPaper(t.name, p.name, charById(CHARS[plan.seat])?.name, paid || t.price || 0, s.round);
  stage.appendChild(d);
  try {
    const paper = d.querySelector('.paper'), seal = d.querySelector('.seal');
    const f = ms => reduce ? D(Math.min(ms,160)) : playing() ? playMs(ms*.64) : D(ms);
    // ① 판 가운데에 문서가 크게 펼쳐진다
    d.animate([{ opacity: 0 }, { opacity: 1 }], { duration: f(220), fill: 'backwards' });
    paper.animate([{ opacity: 0, transform: 'translateY(30px) scale(.86)' }, { opacity: 1, transform: 'none' }], { duration: f(320), fill: 'backwards', easing: 'cubic-bezier(.2,.8,.3,1)' });
    await sleep(f(380));
    // ② 도장 쾅
    if (reduce) seal.style.opacity = '1';
    else {
      await waitForEffect(seal.animate([
        { opacity: 0, transform: 'rotate(-14deg) translateY(-120px) scale(2.2)' },
        { opacity: 1, transform: 'rotate(-8deg) scale(.92)', offset: 0.82 },
        { opacity: 1, transform: 'rotate(-8deg) scale(1)' },
      ], { duration: f(240), easing: 'cubic-bezier(.6,0,.9,.6)', fill: 'forwards' }));
      if (speed < 4) cues.fx(seal,'stamp');
      paper.animate([{ transform: 'none' }, { transform: 'translate(-5px,4px) rotate(-.5deg)' }, { transform: 'translate(4px,-3px) rotate(.4deg)' }, { transform: 'translate(-1px,1px)' }, { transform: 'none' }], { duration: f(280) });
      stage.animate([{ transform: 'none' }, { transform: 'translate(-3px,2px)' }, { transform: 'translate(2px,-1px)' }, { transform: 'none' }], { duration: f(200) });
    }
    await sleep(f(1100)); // 도장을 충분히 보여 준다
    // ③ 반으로 접혀 사라진다 (위쪽 절반이 아래로 접히고, 접힌 문서가 작아지며 흐려진다)
    if (reduce) await waitForEffect(d.animate([{ opacity: 1 }, { opacity: 0 }], { duration: f(160), fill: 'forwards' }));
    else {
      d.animate([{ opacity: 1 }, { opacity: 0 }], { duration: f(260), delay: f(380), fill: 'forwards' });
      await waitForEffect(paper.animate([
        { transform: 'perspective(900px) rotateX(0deg)', opacity: 1 },
        { transform: 'perspective(900px) rotateX(70deg) scaleY(.6)', opacity: 1, offset: 0.55 },
        { transform: 'perspective(900px) rotateX(88deg) scale(.5) translateY(80px)', opacity: 0 },
      ], { duration: f(620), fill: 'forwards', easing: 'cubic-bezier(.5,0,.7,.4)' }));
    }
  } finally { d.remove(); }
}

// ---------------------------------------------------------------- 옆 패널
function playersHtml(s) {
  return s.players.map((p, k) => {
    const n = E.ownedBy(s, k).length-E.spotCount(s,k);
    const {rank}=standings(s,k);
    const st = !p.alive ? '파산' : p.island ? `무인도 ${p.island}` : `${pack.tiles[p.pos].name}`;
    const w = E.winProgress(s, k), near = p.alive && threatOf(s, k);
    const low = p.alive && E.isFinale(s) && E.lastPlace(s).includes(k);
    const sk = SK.skillAt(p.char, pack.inflation), status = ultStatus(s,k);
    const ultTag = sk && p.alive ? `<em class="ultTag${p.ult ? ' used' : status.ready ? ' ready' : ''}" title="${esc(sk.passive)}: ${esc(sk.passiveText)} / 필살기 ${esc(sk.ult)}: ${esc(ultDescription(s,p.char))}">${esc(sk.ult)} · ${status.text}</em>` : '';
    const rail=(n,total)=>`<i style="--count:${total};--fill:${Math.min(100,100*n/total)}%"></i>`;
    const roads=`<span class="roads" aria-hidden="true">${rail(w.spots,w.spotsNeed)}${rail(w.groups,w.groupsNeed)}</span>`;
    const prog = `<em class="wp${near ? ' near' : ''}" title="바로 승리까지">명소 ${w.spots}/${w.spotsNeed} · 독점 ${w.groups}/${w.groupsNeed}${w.groups >= w.groupsNeed && !w.top ? ' · 신도시 필요' : ''}${low ? ' · <span class="low">꼴찌 찬스</span>' : ''}</em>`;
    return `<div class="pc${s.turn === k && !s.winner ? ' on' : ''}${p.alive ? '' : ' dead'}" style="--c:${colorOf(k)}" data-seat="${k}" role="button" tabindex="0" aria-haspopup="dialog" aria-label="${k===highlightedSeat(s)?'내 땅':(k+1)+'번'} · ${esc(p.name)} ${esc(charById(CHARS[k])?.name??'')} 능력과 승리 조건">
      ${seatSeal(k,highlightedSeat(s))}<div class="ph"><img src="${pawnImage(CHARS[k],'front')}" alt=""></div>
      <div class="tx"><b>${esc(p.name)}${isMine(k) && humans.size === 1 ? ' (나)' : isMine(k) ? ' (사람)' : p.bot ? ` <i class="ai" title="AI ${esc(BOT_LEVEL_NAMES[p.botLevel ?? 2] ?? '')}">${visit ? (p.laps?'완주':'AI') : 'AI '+(p.botLevel??2)}</i>` : ''}</b><small>${rank} · 땅 ${n}곳 · ${esc(st.split('(')[0])}</small><span class="cash">${won(p.cash)}</span>${prog}${ultTag}</div>${roads}</div>`;
  }).join('');
}
const PIPS = { 1: [4], 2: [0, 8], 3: [0, 4, 8], 4: [0, 2, 6, 8], 5: [0, 2, 4, 6, 8], 6: [0, 2, 3, 5, 6, 8] };
const pipsHtml = (v) => { let i = ''; for (let k = 0; k < 9; k += 1) i += `<i class="${v && PIPS[v].includes(k) ? 'on' : ''}${v === 1 ? ' red' : ''}"></i>`; return i; };
const CUBE_FACES = [['front', 1], ['back', 6], ['right', 2], ['left', 5], ['top', 3], ['bottom', 4]];
// 속심(core): 둥근 모서리 틈이나 돌 때 면이 잠깐 비어 보여도 속이 꽉 찬 주사위로 보이게 세 장을 십자로 넣는다 ("주사위가 투명해진다")
const cubeHtml = () => `<div class="cube3"><div class="cube"><i class="core cx"></i><i class="core cy"></i><i class="core cz"></i>${CUBE_FACES.map(([f, v]) => `<div class="cf ${f}">${dieHtml(v, false, ' big')}</div>`).join('')}</div></div>`;
const dieHtml = (v, roll = false, extra = '') => `<div class="die${roll ? ' roll' : ''}${extra}">${pipsHtml(v)}</div>`;
let lastDice = null, lastDbl = '';
function turnHtml(s, rolling = null) {
  const k = s.winner ? s.winner.seats[0] : s.turn;
  const p = s.players[k];
  const d = rolling ?? lastDice;
  const dice = d ? d.map((v) => dieHtml(v, !!rolling)).join('') : '<i class="turn-compass" aria-hidden="true"></i>';
  const sum = d && !rolling ? `${d.reduce((a, b) => a + b, 0)}칸` : '';
  if(visit)return `<div class="who"><small>${PUI.region} 시티투어 · 완주 ${s.players.filter(x=>x.laps).length}/4 · ${SEASONS[visit.season()].name}</small>${esc(p.name)} · ${styles[p.char]}</div><div class="dice">${dice}</div><b>${sum}</b>`;
  return `<div class="who"><small>${s.round}번째 턴 / ${s.turnLimit ? `${s.turnLimit}턴` : "끝까지"} · <b class="sea">${SEASONS[seasonOf(s.round)].name}</b> · 이번 차례${E.isFinale(s) ? ' · <b class="fin">막판 대축제</b>' : ''}</small>${esc(p.name)} · ${esc(charById(CHARS[k])?.name ?? '')}${lastDbl && !rolling ? `<em class="dbltag">${esc(lastDbl)}</em>` : ''}</div><div class="dice">${dice}</div><b>${sum}</b>`;
}
const prices=setupPrices(()=>S,TILES,()=>paused || !home.hidden || !$('win').hidden);
const book=setupScorebook({state:()=>S,me:()=>meSeat(),chars:()=>CHARS,img:pawnImage,paused:()=>paused});
const stats=document.createElement('button');
stats.type='button';stats.id='standings';stats.hidden=true;
stats.setAttribute('aria-haspopup','dialog');
$('turn').after(stats);
function renderSide(s) {
  book.update(s);
  prices.update(s);
  stats.hidden=tourOn() || !!s.winner;
  if(!stats.hidden){
    const me=meSeat(), k=me>=0?me:(s.pending?.actor??s.turn);
    stats.dataset.seat=String(k);
    setHtml(stats,summary(s,k,me===k));
  }
  setHtml($('players'), playersHtml(s));
  setHtml($('chips'), chipsHtml(s));
  setHtml($('mine'), tourOn() ? passportHtml() : mineHtml(s));
  setHtml($('turn'), turnHtml(s));
  setHtml($('log'), s.log.slice(-6).reverse().map((l) => `<li>${esc(l)}</li>`).join(''));
}

// ---------------------------------------------------------------- 판 바깥 네 귀퉁이: 다른 사람 간단 정보
// 이 기기에서 하는 사람이 한 명이면 그 사람(나)은 왼쪽 아래에 따로 눈에 띄게, 아니면 모두. 판이 가리지 않는 화면 네 귀퉁이에 차례로 둔다
const CHIP_AT = ['tl', 'tr', 'br', 'bl'];
const meSeat = () => (humans.size === 1 ? [...humans][0] : -1);
function chipsHtml(s) {
  const me = meSeat();
  // 한 기기에서 한 명이 하면 나(me)는 왼쪽 아래(bl)에, 다른 사람들은 나머지 귀퉁이(tl·tr·br)에 차례로
  const others = ['tl', 'tr', 'br'];
  let j = 0;
  return s.players.map((p, k) => {
    const at = me < 0 ? CHIP_AT[k] : k === me ? 'bl' : others[j++];
    const lands = E.ownedBy(s, k).length-E.spotCount(s,k);
    const mine = me >= 0 && k === me;
    return `<div class="chip ${at}${mine ? ' me' : ''}${s.turn === k && !s.winner ? ' on' : ''}${p.alive ? '' : ' dead'}" style="--c:${colorOf(k)}" data-seat="${k}" role="button" tabindex="0" aria-haspopup="dialog" aria-label="${k===highlightedSeat(s)?'내 땅':(k+1)+'번'} · ${esc(p.name)} ${esc(charById(CHARS[k])?.name??'')} 능력과 승리 조건">
      ${seatSeal(k,highlightedSeat(s))}<span class="ph"><img src="${pawnImage(CHARS[k],'front')}" alt=""></span>
      <span class="tx"><b>${esc(p.name)}</b><small>${p.alive ? won(p.cash) : '파산'}</small><i>땅 ${lands} · 명소 ${E.spotCount(s, k)}</i></span></div>`;
  }).join('');
}

// ---------------------------------------------------------------- 내 땅 모음 (수집 도감): 색 묶음과 명소. 아직 없는 칸은 그림자로
let mineSeatPick = null;
let mineByWin = false; // 기본은 '산 땅만 모아 보기', 단추를 누르면 승리 조건별로 (2026-12-11 요청)
// Give long names a word boundary on narrow collection cards.
function deedName(name) {
  const split = SPLIT_AT[name] ?? ({'한국소리터':2,'평택호예술관':3,'농업생태원':2,'신장쇼핑몰':2,'독립기념관':2})[name];
  return split ? esc(name.slice(0,split))+'<wbr>'+esc(name.slice(split)) : esc(name);
}
function mineHtml(s) {
  const me = meSeat();
  const k = mineSeatPick ?? (me >= 0 ? me : s.turn);
  const p = s.players[k];
  const mine = (i) => s.owners[i]?.owner === k;
  const card = (i) => {
    const t = pack.tiles[i], o = s.owners[i];
    const cls = mine(i) ? 'got' : o ? 'other' : 'none';
    const lv = mine(i) ? E.levelName(s, i, o.level) : o ? `${esc(s.players[o.owner].name)} 땅` : '아직 없음';
    const pips = mine(i) && o.level > 0 ? `<span class="lv">${'<i></i>'.repeat(o.level)}</span>` : '';
    return `<div class="mc ${cls}" style="${o ? `--o:${colorOf(o.owner)}` : ''}"><span class="art"><img src="${city?.slots[i]?.path(o?.level??-1)??PIMG+'t/o'+fileId(i)+'.webp'}" alt="" loading="lazy"></span><b>${deedName(t.name)}</b><small>${lv}</small>${pips}</div>`;
  };
  const groups = pack.groups.map((g, gi) => {
    const tiles = pack.tiles.map((t, i) => (t.group === gi && t.kind === 'land' ? i : -1)).filter((i) => i >= 0);
    const done = tiles.every(mine);
    return `<div class="mset${done ? ' done' : ''}" style="--g:${g.color}"><div class="mh"><span>${esc(g.name)}</span>${done ? '<em>완성!</em>' : `<small>${tiles.filter(mine).length}/${tiles.length}</small>`}</div><div class="mrow">${tiles.map(card).join('')}</div></div>`;
  }).join('');
  const spots = pack.tiles.map((t, i) => (t.kind === 'spot' ? i : -1)).filter((i) => i >= 0);
  const lands = pack.tiles.filter((t) => t.kind === 'land').length;
  const gotLand = pack.tiles.filter((t, i) => t.kind === 'land' && mine(i)).length, gotSpot = spots.filter(mine).length;
  const sets = pack.groups.filter((_, gi) => pack.tiles.every((t, i) => t.group !== gi || t.kind !== 'land' || mine(i))).length;
  const bar = (a, b) => `<span class="bar"><i style="width:${Math.round((a / b) * 100)}%"></i></span>`;
  const pick = s.players.map((q, j) => `<button class="mp${j === k ? ' on' : ''}" data-mine="${j}" style="--c:${colorOf(j)}" title="${esc(q.name)}"><img src="${pawnImage(CHARS[j],'front')}" alt="${esc(q.name)}"></button>`).join('');
  const top = `<div class="mtop"><div class="mpick">${pick}</div><div class="mwho"><b>${esc(p.name)}</b>${k === me ? ' (나)' : ''}의 땅 문서함</div></div>`;
  if (!mineByWin) {
    const owned = pack.tiles.map((t, i) => ((t.kind === 'land' || t.kind === 'spot') && mine(i) ? i : -1)).filter((i) => i >= 0);
    return `${top}
    <div class="mbar"><span>산 땅 <b>${gotLand}</b>곳 · 명소 <b>${gotSpot}</b>곳</span><button type="button" class="mview" data-view="win">승리 조건별로 보기</button></div>
    ${owned.length ? `<div class="mown">${owned.map(card).join('')}</div>` : '<p class="mnone">아직 산 땅이 없어요. 빈 땅에 도착하면 살 수 있어요.</p>'}`;
  }
  return `${top}
    <div class="mbar"><span>승리 조건별로 모아 보기</span><button type="button" class="mview" data-view="mine">산 땅만 보기</button></div>
    ${stratHtml(s, k)}
    <div class="msum"><div><span>땅</span><b>${gotLand}/${lands}</b>${bar(gotLand, lands)}</div><div><span>명소</span><b>${gotSpot}/${spots.length}</b>${bar(gotSpot, spots.length)}</div><div><span>색 묶음</span><b>${sets}/${pack.groups.length}</b>${bar(sets, pack.groups.length)}</div></div>
    <h3 class="msub">동네 (같은 색 묶음을 완성하면 기본 통행료 2배)</h3><div class="msets">${groups}</div>
    <h3 class="msub">명소 (${R.WIN_SPOTS}곳 모으면 바로 승리)</h3><div class="mspots">${spots.map(card).join('')}</div>`;
}
/** 승리 길 셋(명소·독점·재산)을 지금 형편으로 견주어, 가장 가까운 길을 '추천'으로 보여 준다 */
function stratHtml(s, k) {
  const tname = (i) => esc(pack.tiles[i].name);
  // ① 명소
  const spotIdx = pack.tiles.map((t, i) => (t.kind === 'spot' ? i : -1)).filter((i) => i >= 0);
  const have = E.spotCount(s, k), need = R.WIN_SPOTS;
  const free = spotIdx.filter((i) => !s.owners[i]), others = spotIdx.filter((i) => s.owners[i] && s.owners[i].owner !== k);
  const spotLeft = Math.max(0, need - have);
  const spotScore = have / need - (have + free.length < need ? 0.25 : 0);
  const spotHint = spotLeft === 0 ? '조건 달성!' : have + free.length >= need ? `${spotLeft}곳 더 · 아직 빈 명소 ${free.length}곳` : `${spotLeft}곳 더 · 빈 명소가 모자라 흥정 ${need - have - free.length}곳 필요`;
  // ② 같은 색 독점 (+신도시)
  const sets = [], half = [], halfBuy = [];
  pack.groups.forEach((_, gi) => {
    const ts = pack.tiles.map((t, i) => (t.group === gi && t.kind === 'land' ? i : -1)).filter((i) => i >= 0);
    const mineN = ts.filter((i) => s.owners[i]?.owner === k).length;
    if (mineN === ts.length) sets.push(gi);
    else if (mineN > 0) {
      const rest = ts.filter((i) => s.owners[i]?.owner !== k);
      if (rest.every((i) => !s.owners[i])) half.push(...rest); else halfBuy.push(...rest);
    }
  });
  const gNeed = E.winGroups(s), top = E.topInGroups(s, k) >= R.WIN_GROUPS_NEED_TOP;
  const monoScore = Math.min(1, (sets.length + half.length * 0.5 + halfBuy.length * 0.3) / gNeed) - (sets.length >= gNeed && !top ? 0.05 : 0);
  const monoHint = sets.length >= gNeed ? (top ? '조건 달성!' : '묶음 안에 신도시 하나만 지으면 승리') : half.length ? `한 곳만 더: ${half.slice(0, 3).map(tname).join('·')}` : halfBuy.length ? `흥정으로: ${halfBuy.slice(0, 3).map(tname).join('·')}` : '아직 시작한 색 묶음이 없어요';
  // ③ 턴 끝 총재산
  const alive = E.alive(s);
  const rank = alive.map((i) => ({ i, a: E.assets(s, i) })).sort((x, y) => y.a - x.a);
  const myA = E.assets(s, k), topA = rank[0]?.a || 1;
  const standing=standings(s,k), first=standing.rank.endsWith('1위');
  const left = s.turnLimit ? Math.max(0, s.turnLimit - s.round + 1) : null;
  const richScore = s.turnLimit ? (myA / topA) * (first ? 1 : 0.85) : -1;
  const richHint = !s.turnLimit ? "'끝까지' 판이라 재산 승리는 없어요" : `${standing.rank} · ${standing.gap} · 남은 ${left}턴`;
  const ways = [
    { key: 'spot', name: '명소 모으기', meter: `${have}/${need}`, pct: have / need, hint: spotHint, score: spotScore },
    { key: 'mono', name: '같은 색 독점', meter: `${sets.length}/${gNeed}`, pct: Math.min(1, sets.length / gNeed), hint: monoHint + (sets.length && !top ? ' · 신도시 필요' : ''), score: monoScore },
    { key: 'rich', name: '턴 끝 재산 1등', meter: s.turnLimit ? standing.rank : '—', pct: s.turnLimit ? myA / topA : 0, hint: richHint, score: richScore },
  ];
  const best = ways.reduce((a2, b2) => (b2.score > a2.score ? b2 : a2));
  const threat = s.players.map((_, j) => j).filter((j) => j !== k && s.players[j].alive && threatOf(s, j)).map((j) => esc(s.players[j].name));
  return `<div class="strat"><div class="sh">승리 길 <small>가장 가까운 길에 ★</small></div>
    ${ways.map((w) => `<div class="way${w === best ? ' best' : ''}" data-w="${w.key}"><div class="wl"><b>${w === best ? '★ ' : ''}${w.name}</b><em>${w.meter}</em></div><span class="bar"><i style="width:${Math.round(Math.max(0, Math.min(1, w.pct)) * 100)}%"></i></span><small>${w.hint}</small></div>`).join('')}
    ${threat.length ? `<p class="warnx">조심: ${threat.join(', ')}님이 바로 승리에 가까워요</p>` : ''}</div>`;
}
$('mine').addEventListener('click', (ev) => {
  const ad = ev.target.closest('[data-ad]');
  if (ad?.dataset.ad === 'story') { void offerBonusStory(); return; }
  const v = ev.target.closest('[data-view]');
  if (v && S) { mineByWin = v.dataset.view === 'win'; renderSide(S); return; }
  const b = ev.target.closest('[data-mine]');
  if (!b || !S) return;
  mineSeatPick = Number(b.dataset.mine);
  renderSide(S);
});

// ---------------------------------------------------------------- 아래 메뉴: 휴대폰에서는 판을 고정하고 옆으로 넘기는 쪽들, '전체 보기'는 화면 가득
const pagesEl = $('pages');
$('tabs').addEventListener('click', (ev) => {
  const b = ev.target.closest('button');
  if (!b) return;
  if (b.id === 'fullBtn') {
    const on = !document.body.classList.contains('sidefull');
    document.body.classList.toggle('sidefull', on);
    b.setAttribute('aria-pressed', String(on)); b.textContent = on ? '판 보기' : '전체 보기';
    return;
  }
  showPage(b.dataset.pg, true);
});
function showPage(id, scrollDesk = false) {
  const pg = $(id);
  if (!pg) return;
  const ox = getComputedStyle(pagesEl).overflowX;
  if (ox === 'auto' || ox === 'scroll') pagesEl.scrollTo({ left: pg.offsetLeft - pagesEl.offsetLeft, behavior: 'smooth' });
  else if (scrollDesk) pg.scrollIntoView({ behavior: 'smooth', block: 'start' });
  tabOn(id);
}
function tabOn(id) { $('tabs').querySelectorAll('button[data-pg]').forEach((x) => x.classList.toggle('on', x.dataset.pg === id)); }
pagesEl.addEventListener('scroll', () => {
  if (!pagesEl.clientWidth) return;
  const i = Math.round(pagesEl.scrollLeft / pagesEl.clientWidth);
  const pg = pagesEl.children[i];
  if (pg) tabOn(pg.id);
}, { passive: true });
/** 내용이 같으면 다시 그리지 않는다: 얼굴 그림이 다시 그려지며 깜빡이는 것을 막는다 */
// 옆 패널·귀퉁이 정보는 통째로 갈아 끼우지 않고 바뀐 곳만 고친다.
// innerHTML로 다시 그리면 얼굴·땅 그림(img)이 새로 만들어지면서 한 박자 비어 보여 차례가 넘어갈 때 메뉴가 깜빡이고 사라져 보였다.
function setHtml(el, html) {
  if (el._h === html && el.childElementCount) return;
  el._h = html;
  if (!el.childNodes.length) { el.innerHTML = html; return; }
  const t = document.createElement('div');
  t.innerHTML = html;
  patchKids(el, t);
}
const keepNode = (n) => n.nodeType === 1 && n.classList.contains('delta'); // 돈 +/− 떠오르는 글자는 그대로 둔다
function patchKids(a, b) {
  const an = [...a.childNodes].filter((n) => !keepNode(n)), bn = [...b.childNodes];
  bn.forEach((y, i) => {
    const x = an[i];
    if (!x) { a.appendChild(y); return; }
    if (x.nodeType !== y.nodeType || x.nodeName !== y.nodeName || (x.nodeType !== 1 && x.nodeType !== 3)) { a.replaceChild(y, x); return; }
    if (x.nodeType === 3) { if (x.data !== y.data) x.data = y.data; return; }
    for (const at of [...x.attributes]) if (!y.hasAttribute(at.name)) x.removeAttribute(at.name);
    for (const at of [...y.attributes]) if (x.getAttribute(at.name) !== at.value) x.setAttribute(at.name, at.value);
    patchKids(x, y);
  });
  for (let i = an.length - 1; i >= bn.length; i -= 1) a.removeChild(an[i]);
}
function delta(seat, amount) {
  if (!amount) return;
  for (const card of document.querySelectorAll(`#players .pc[data-seat="${seat}"], #chips .chip[data-seat="${seat}"]`)) {
    const b = document.createElement('span');
    b.className = `delta ${amount < 0 ? 'm' : 'p'}`;
    b.textContent = `${amount < 0 ? '−' : '+'}${won(Math.abs(amount))}`;
    card.appendChild(b);
    setTimeout(() => b.remove(), 1700);
  }
}
// One small composited overlay while the existing arrival camera is moving.
async function paydayFx(amount) {
  const banner = document.createElement('div');
  banner.className = 'payday';
  banner.setAttribute('role','status');
  banner.innerHTML = `<span aria-hidden="true">×2</span><b>월급 두 배~!</b><strong>+${won(amount)}</strong>`;
  stage.appendChild(banner);
  const ms = D(1640);
  const appear=(!reduceMotion() && !lite()) && banner.animate([
    {transform:'translateY(9px) scale(.86)',opacity:0},
    {transform:'translateY(0) scale(1.05)',opacity:1,offset:.13},
    {transform:'scale(1)',opacity:1,offset:.23},
    {transform:'scale(1)',opacity:1,offset:.86},
    {transform:'translateY(-8px)',opacity:0}
  ],{duration:ms,fill:'forwards'});
  try { await holdWith(ms, talk(guideLine('salary-double'),banner,appear?{run:appear,at:Math.min(60,ms*.055)}:undefined)); }
  finally { banner.remove(); }
}
function caption(html, ms = 0) {
  const c = $('cap');
  if (!html) { c.hidden = true; return; }
  c.innerHTML = html; c.hidden = false;
  if (ms) setTimeout(() => { if (c.innerHTML === html) c.hidden = true; }, ms);
}

// ---------------------------------------------------------------- 소개 카드·구매 연출 (저장소 연출 코드 fx.ts 그대로)
const dock = $('dock');
const faceFix = (html, char) => html.replace(/<b class="fx-face">[^<]*<\/b>/, `<b class="fx-face pt" style="background-image:url(img/${char}-cheer.webp)"></b>`);
function showArrive(s, tile, seat) {
  dock.innerHTML = FX.cardHtml(FX.cardInfo(pack, s, tile), { arrivedName: s.players[seat].name, closable: false });
}
function showPurchase(s, plan) {
  const color = colorOf(plan.seat);
  const c = FX.cheerOf(s, plan);
  const vl = voiceOfPurchase(s, plan);
  if (vl) c.text = vl.text;
  const card = FX.cardHtml(FX.cardInfo(pack, s, plan.tile), { banner: esc(FX.purchaseBanner(plan, s.players[plan.seat].name, pack.tiles[plan.tile].kind === 'spot')), gold: true, closable: false });
  dock.innerHTML = (faceFix(FX.bubbleHtml(c.char, c.name, c.text, color), CHARS[plan.seat]) + card).replace(/🎉\s*/g, '');
}
/** 땅에 건물이 올라가는 동안은 화면 아래 얇은 띠 하나만 둔다. 카드, 대사, 통행료 알림을 쌓으면 짓는 건물이 안 보인다 */
function showGrowth(prev, next, plan, evs, line, salary) {
  const { name, kind } = pack.tiles[plan.tile], who = next.players[plan.seat].name;
  const after = E.toll(next, plan.tile), rises = TR.tollRises(prev, next, evs);
  dock.innerHTML = TR.growthHtml({
    title: salary ? `월급날 증축 · ${who}님` : FX.purchaseBanner(plan, who, kind === 'spot').replace(/^\S+\s/, ''),
    rows: rises.length ? rises : [{ name, fromName: '', toName: E.levelName(next, plan.tile, plan.level), before: 0, after, diff: after }],
    face: `img/${CHARS[plan.seat]}-cheer.webp`, color: colorOf(plan.seat), say: (line ?? FX.cheerOf(next, plan)).text,
  });
}
function hideDock() { dock.innerHTML = ''; }

// ---------------------------------------------------------------- 더빙 음성 (안내원 도착 멘트 · 내 캐릭터 구매 멘트)
// 4배속에서는 말하지 않는다. 음성 파일이 아직 없으면 조용히 넘어가고 자막만 나온다.
function voiceOfPurchase(s, plan) {
  return buyLine(s.players[plan.seat]?.char, gradeOf(plan.how, pack.tiles[plan.tile].kind, plan.level));
}
const cheers = onceEach();
/** 명소 앞에서 하는 말은 한 판에 한 번씩만 한다. 사고 키울 때마다 같은 말을 하면 물린다 */
function landmarkLine(s, plan) {
  const lines = [voiceOfPurchase(s, plan), TOUR.spotLine?.(s.players[plan.seat]?.char)];
  return lines.find(line => line && cheers.first(plan.seat, line.key)) ?? null;
}
/** 엽서와 무대가 덮는 동안 판에서 끝없이 도는 것(배, 꽃잎, 금빛 테두리, 차례 고리)을 세운다.
 * 그 밑에서 하나라도 움직이면 덮은 큰 층까지 장면마다 다시 섞는다. 돌려받은 함수를 부르면 이어서 돈다 */
function calmBoard() {
  const loops = stage.getAnimations({ subtree: true }).filter(a => a.playState === 'running' && a.effect?.getTiming().iterations === Infinity);
  loops.forEach(a => a.pause());
  return () => { if (!paused) loops.forEach(a => { if (a.playState === 'paused') a.play(); }); };
}
/** 화면에서 이 칸이 있는 자리 */
function lotAt(tile) {
  const box = stage.getBoundingClientRect(), [x, y, sx, sy] = camNow, [cx, cy] = TILES[tile].c;
  return { x: box.x + x + cx * sx, y: box.y + y + cy * sy };
}
/** 명소를 사거나 키운 뒤: 그림엽서. 랜드마크가 되면 명소만 남은 무대 (moment.ts) */
async function landmarkMoment(prev, next, plan, { art, earlier, line, said, salary }) {
  const t = pack.tiles[plan.tile], p = next.players[plan.seat], my = gen;
  const deal = plan.how !== 'build', grand = plan.level === R.TOP_LEVEL && !deal;
  const { spots, spotsNeed } = E.winProgress(next, plan.seat);
  const now = won(E.toll(next, plan.tile)), stageName = E.levelName(next, plan.tile, plan.level);
  const info = {
    art: art.src, name: t.name, stage: stageName, level: plan.level, deal, region: PUI.region,
    story: storyFor(TOUR.STORIES[plan.tile], t.intro, plan.level),
    toll: deal ? `<b>${now}</b>` : `${won(E.toll(prev, plan.tile))} → <b>${now}</b>`,
    who: salary ? `월급날 증축 · ${p.name}님의 명소` : deal ? `${p.name}님의 ${nth(spots)} 명소${spots < spotsNeed && p.name.length < 5 ? ` · ${spotsNeed}곳이면 승리` : ''}` : `${p.name}님의 명소`,
    mark: FX.stampText(plan.level, true), hero: `img/${CHARS[plan.seat]}-cheer-body.webp`,
    say: line && { face: `img/${CHARS[plan.seat]}-cheer.webp`, name: charById(CHARS[plan.seat])?.name ?? p.name, text: line.text },
  };
  const live = playing();
  caption('');
  const wake = calmBoard();
  const moment = openMoment(stage, grand ? landmarkStage(info) : landmarkCard(info), {
    grand, art, earlier: earlier.every(img => img.decoded) ? earlier : [], from: lotAt(plan.tile), color: colorOf(plan.seat), still: reduceMotion(), ms: live ? undefined : D,
    label: `${t.name}, ${stageName}. ${info.who}`,
  });
  if (moment.pressed) cues.fx(moment.seal, 'stamp', deal ? 1 : 1.12, .85, { run: moment.pressed, at: live ? 500 : D(500) });
  const { grown } = moment, top = grown.at(-1);
  grown.slice(0, -1).forEach((step, i) => cues.fx(moment.el, 'build', 1.08 + .14 * i, .7, step));
  if (grand) cues.fx(moment.el, 'landmark', 1.12, .9, top);
  const hold = MOMENT_MS[deal ? 'buy' : grand ? 'grand' : 'grow'];
  // 잠시 멈춤이면 화면의 움직임과 함께 이 시계도 선다. 풀면 못 본 만큼 마저 보여 준다
  const total = live ? hold : D(hold), watch = moment.el.animate([{ outlineWidth: 0 }, { outlineWidth: 0 }], total);
  const seen = async () => {
    await (live ? sleep(hold) : holdWith(total, said));
    const left = total - Number(watch.currentTime ?? total);
    if (watch.playState === 'running' && left > 100) await sleep(left);
  };
  await Promise.race([seen(), moment.skipped.then(untilResumed)]);
  wake();
  if (my === gen) await moment.close();
  else moment.el.remove();
}
function talk(line,node=stage,frame) {
  if (!line?.key || speed >= 4) return Promise.resolve();
  return cues.say(node,line.key,frame);
}
/** 연출 시간과 음성 중 긴 쪽까지 기다린다 (1배속일 때만 음성을 끝까지 들려준다) */
function holdWith(ms, voice) {
  return Promise.all([sleep(ms), speed === 1 ? voice : null]).then(untilResumed);
}
/** 칸 둘레만 한 작은 층. grow배까지 퍼지는 빛이면 그만큼을 글자와 지붕 아래에 둔다 (tablet.js shelter) */
function localRing(layer,t,grow=0) {
  const [x,y]=t.c,half=Math.max(...t.q.map(([a,b])=>Math.max(Math.abs(a-x),Math.abs(b-y))));
  const side=Math.ceil(half*3+48);
  const left=x-side/2,top=y-side/2,wide=Math.max(side/2,grow*(half+10));
  layer.reach={l:x-wide,t:y-wide,r:x+wide,b:y+wide};
  layer.style.cssText+=';inset:auto;left:'+left+'px;top:'+top+'px;width:'+side+'px;height:'+side+'px';
  const svg=layer.querySelector('svg');
  svg.style.cssText='width:100%;height:100%';
  svg.setAttribute('viewBox',[left,top,side,side].join(' '));
}
function burst(s, plan) {
  const t = TILES[plan.tile];
  const color = colorOf(plan.seat);
  const it = FX.intensity(plan.level, pack.tiles[plan.tile].kind === 'spot'); // 명소는 도장도 명소 단계 이름으로
  const specs = FX.sparkSpecs(plan.seq + plan.tile, plan.level, color);
  const useCanvas=tablet && !lite() && !reduceMotion() && speed<4;
  const makeSparks = () => specs.filter((_,i)=>!tablet || phone || i%2===0).map((p) =>
    `<i class="fx-spark ${p.shape}" style="--dx:${(p.dx * .55).toFixed(2)}cqw;--dy:${(p.dy * .55).toFixed(2)}cqw;--sz:${(p.size * .7).toFixed(2)}cqw;--r:${p.rot}deg;--t:${p.delay.toFixed(2)}s;--k:${p.color}"></i>`).join('');
  const lk = look(s, plan.tile);
  const slot = city?.slots[plan.tile];
  const top = slot ? t.c[1] - Math.min(slot.m.f,slot.m.f+13*slot.m.b) + POP + 12
    : lk && artOf(plan.tile) ? t.c[1] - artOf(plan.tile).y : 80;
  const lay = document.createElement('div');
  lay.className = `fx-layer buy lv${plan.level}`;
  lay.style.cssText = `--el:0s;animation-duration:${D(1000)}ms`;
  // 금빛 테두리는 칸 바닥 층(#tfxl, 말·건물 아래)에: 말을 가리지 않게
  const ring = document.createElement('div');
  ring.className = `fx-layer buy lv${plan.level} ring-only`;
  ring.style.cssText = lay.style.cssText = `--el:0s;animation-duration:${D(1000)}ms`;
  ring.innerHTML = `<svg viewBox="0 0 2048 2048"><polygon class="fx-ring" points="${quadPts(plan.tile, 8)}"/><polygon class="fx-gold" points="${quadPts(plan.tile, 8)}" style="stroke-width:7"/><polygon class="fx-gold2" points="${quadPts(plan.tile, 16)}" style="stroke-width:3"/></svg>`;
  if(tablet) localRing(ring,t,2.6);
  $('tfxl').appendChild(ring);
  lay._ring = ring;
  lay.innerHTML = `<div class="fx-at" style="left:${t.c[0]}px;top:${t.c[1] - 20}px">${useCanvas?'':makeSparks()}</div>
    <div class="fx-at" style="left:${t.c[0]}px;top:${(t.c[1] - top - 6).toFixed(1)}px"><span class="fx-stamp" style="--c:${color};--z:${(it.stampSize * 1.25).toFixed(2)}">${esc(it.stamp)}</span></div>`;
  if (speed > 1) [lay, ring].forEach((l) => l.querySelectorAll('*').forEach((e) => { e.style.animationDuration = ''; }));
  $('fxl').appendChild(lay);
  const particles=lay.firstElementChild;
  if (city) {
    // Local SVG rings have their own origin. Sparks use board coordinates.
    particles.style.left=(t.c[0]-(parseFloat(ring.style.left)||0))+'px';
    particles.style.top=(t.c[1]-20-(parseFloat(ring.style.top)||0))+'px';
    ring.append(particles);
  }
  if(useCanvas){
    try{if(!sparkCanvas(particles,specs,()=>paused))particles.innerHTML=makeSparks()}
    catch{particles.innerHTML=makeSparks()}
  }
  return lay;
}
function chanceHtml(id) {
  const c = pack.chance.find((x) => x.id === id);
  if (!c) return '';
  return `<div class="chance${c.good ? '' : ' bad'}"><b>찬스 카드 ${c.id}번</b><h4>${esc(c.title)}</h4><p>${esc(c.effect)}</p></div>`;
}

// ---------------------------------------------------------------- 주사위 던지기: 말 자리에서 판 가운데로 던져져 구르다 멈추고, 결과를 크게 보인다. 더블이면 큰 효과와 안내
// A double can land on the island naturally or draw a card that sends the
// player there. Only a third consecutive double has no ordinary move.
function islandDouble(evs) {
  if (evs.some(e=>e.type==='leaveIsland')) return 'double';
  if (!evs.some(e=>e.type==='island')) return null;
  return evs.some(e=>e.type==='chance'||(e.type==='move' && !e.jump)) ? 'land' : 'triple';
}
function dblText(evs) {
  if (islandDouble(evs)==='land') return {big:'더블!',sub:'',full:'더블!'};
  if (islandDouble(evs)==='triple') return { big: '더블 세 번!', sub: '무인도로 가요', full: '더블 세 번! 무인도로' };
  if (evs.some((x) => x.type === 'leaveIsland')) return { big: '더블!', sub: '무인도 탈출', full: '더블! 무인도 탈출' };
  return { big: '더블!', sub: '한 번 더', full: '더블! 한 번 더' };
}
/** 주사위가 놓이는 층: 판 한가운데에 주사위 하나씩, 뒤에 옅은 어둠 */
const diceStage = ({ width: w, height: h }, ds, offs, flat) =>
  `<div class="dt" style="--ds:${ds}px;--dim:${(Math.min(w, h) * .85).toFixed(1)}px">${offs.map((o, k) => `<div class="dw" data-k="${k}" style="left:${(w / 2 + o).toFixed(1)}px;top:${(h / 2).toFixed(1)}px">${flat ? dieHtml(1, false, ' big') : cubeHtml()}</div>`).join('')}</div>`;
function throwDice(next, e, evs) { return watchMotion(throwDiceRun(next, e, evs)); }
async function throwDiceRun(next, e, evs) {
  const layer = $('dicefx'), turn = gen;
  const fast = speed >= 4, reduce = reduceMotion();
  if (camZ) await zoomOut();
  if (turn !== gen) return;
  const sr = stage.getBoundingClientRect();
  // 주사위·더블 연출은 화면(판) 한가운데에: 예전에는 #world 상자(방 배경 그림까지 포함) 가운데를 써서 오른쪽 아래로 치우쳤다
  const cx = sr.width / 2, cy = sr.height / 2;
  const ds = Math.round(Math.min(136, Math.max(60, sr.width * 0.17)));
  const pe = pawnEls[e.seat];
  let sx = cx - sr.width * 0.35, sy = sr.height * 0.92;
  if (pe) { const pr = pe.getBoundingClientRect(); sx = pr.left + pr.width / 2 - sr.left; sy = pr.top + pr.height / 2 - sr.top; }
  // 화면 가볍게: 여섯 면이 따로 도는 입체 주사위 대신, 눈이 바뀌며 구르는 납작한 주사위를 쓴다
  const flat = lite();
  const n = e.dice.length;
  const gap = ds * 0.72;
  const offs = n === 2 ? [-gap, gap] : [0];
  layer.innerHTML = diceStage(sr, ds, offs, flat);
  const dt = layer.firstChild, dws = [...layer.querySelectorAll('.dw')];
  const dimmer=dt.animate([{ opacity: 0 }, { opacity: 1 }], { duration: fast ? 80 : playing() ? playMs(110) : 220, fill: 'backwards' }); // 어둠막이 한 번에 덮이면 화면이 깜빡여 보인다
  const cubes = flat ? [] : dws.map((d) => d.querySelector('.cube'));
  // 입체 주사위: 앞 1 · 뒤 6 · 오른쪽 2 · 왼쪽 5 · 위 3 · 아래 4. 결과 눈이 앞(보는 쪽)에 오도록 돌림
  const SHOW = { 1: [0, 0], 6: [0, 180], 2: [0, -90], 5: [0, 90], 3: [-90, 0], 4: [90, 0] };
  const TILT = 'rotateX(-16deg) rotateY(20deg)'; // 멈췄을 때 세 면이 보이게 살짝 기울임
  // 착지 직전 누적 회전을 0으로 되돌리면 마지막 순간 두 바퀴를 역회전한다.
  const pose = (v, turns) => `${TILT} rotateX(${SHOW[v][0] + turns}deg) rotateY(${SHOW[v][1] + turns}deg) rotateZ(0deg)`;
  const faces = (vals) => dws.forEach((d, k) => { d.firstElementChild.innerHTML = pipsHtml(vals[k] || 1); });
  const fireworks = e.double && !fast && !reduce;
  if (fireworks) prepareDouble();
  const rnd = () => e.dice.map(() => 1 + Math.floor(Math.random() * 6));
  setHtml($('turn'), turnHtml(next, rnd()));
  // 누른 사람에게는 구르는 소리가 곧 대답이다. 주사위가 나타나는 첫 장면에 맞춰 바로 낸다.
  cues.fx(dt,'roll',fast?1.25:playing()?ROLL_RATE:1,1,{run:dimmer,at:cues.lag});
  // 주사위가 구르는 모습은 빠르기와 상관없이 1초 가까이 꼭 보이게 (설치판에서 "주사위 도는 게 안 보인다")
  // The rolling sample lasts 1.35 s. Land just after its last bounce.
  const T = fast ? 520 : playing() ? DICE_MS : Math.min(1560,Math.max(950,D(1350)));
  if (flat) {
    // 납작한 주사위도 빙그르르 돌다가 천천히 멈춘다: 눈만 0.09초마다 바뀌면 뚝뚝 끊겨 보인다. 도는 것은 transform이라 화면 주사율 그대로 그려진다
    dws.forEach((d, k) => {
      const turn = (a) => (reduce ? '' : ` rotate(${(k ? 1 : -1) * a}deg)`);
      d.animate([
        { opacity: 0, transform: `scale(.6)${turn(600)}`, easing: 'linear' },
        { opacity: 1, transform: `scale(1.12)${turn(420)}`, offset: 0.2, easing: 'cubic-bezier(.3,.4,.4,1)' },
        { opacity: 1, transform: `scale(1.06)${turn(0)}`, offset: 0.8 },
        { opacity: 1, transform: `scale(1)${turn(0)}` },
      ], { duration: T, fill: 'forwards' });
    });
    const tick = setInterval(() => { if (!paused) faces(rnd()); }, 90);
    await sleep(T * 0.8);
    clearInterval(tick); faces(e.dice);
    await sleep(T * 0.2);
  } else if (reduce) {
    // 컴퓨터에서 '애니메이션 효과'를 꺼 두어도 주사위는 제자리에서 굴러 보인다 (날아오는 움직임만 뺌)
    dws.forEach((d, k) => {
      const v = e.dice[k] || 1;
      d.animate([{ opacity: 0 }, { opacity: 1, offset: 0.15 }, { opacity: 1 }], { duration: T, fill: 'forwards' });
      cubes[k].animate([
        { transform: `${TILT} rotateX(0deg) rotateY(0deg)` },
        { transform: pose(v, 360) },
      ], { duration: T, fill: 'forwards', easing: 'cubic-bezier(.25,.4,.5,1)' });
    });
  } else {
    dws.forEach((d, k) => {
      const o = offs[k], dir = k ? 1 : -1, sdx = sx - (cx + o), sdy = sy - cy;
      const spin = (a) => `rotate(${dir * a}deg)`;
      d.animate([
        { transform: `translate(${sdx}px,${sdy}px) scale(.3) ${spin(0)}`, opacity: 0, offset: 0 },
        { transform: `translate(${sdx * 0.7}px,${sdy * 0.7 - ds}px) scale(.8) ${spin(180)}`, opacity: 1, offset: 0.12 },
        { transform: `translate(${sdx * 0.18}px,${-ds * 1.5}px) scale(1.5) ${spin(540)}`, offset: 0.4 },
        { transform: `translate(0,0) scale(1.18) ${spin(780)}`, offset: 0.58 },
        { transform: `translate(${dir * ds * 0.42}px,${-ds * 0.5}px) scale(1.15) ${spin(900)}`, offset: 0.72 },
        { transform: `translate(${dir * ds * 0.1}px,0) scale(1.06) ${spin(1010)}`, offset: 0.86 },
        { transform: `translate(0,${-ds * 0.1}px) scale(1.08) ${spin(1064)}`, offset: 0.93 },
        { transform: `translate(0,0) scale(1) ${spin(1080)}`, offset: 1 },
      ], { duration: T, fill: 'forwards', easing: 'cubic-bezier(.3,.1,.6,1)' });
      const v = e.dice[k] || 1, [ex, ey] = SHOW[v], ez = k ? -12 : 9;
      cubes[k].animate([
        { transform: `${TILT} rotateX(0deg) rotateY(0deg) rotateZ(${-ez * 3}deg)` },
        { transform: `${TILT} rotateX(${ex + 540}deg) rotateY(${ey + 360}deg) rotateZ(${-ez}deg)`, offset: 0.62 },
        { transform: `${TILT} rotateX(${ex + 720 - 14}deg) rotateY(${ey + 720 + 10}deg) rotateZ(${ez * 0.4}deg)`, offset: 0.86 },
        { transform: pose(v, 720) },
      ], { duration: T, fill: 'forwards', easing: 'cubic-bezier(.25,.4,.5,1)' });
    });
  }
  // 느린 기기나 일시 정지 후에도 두 주사위가 실제로 멈춘 다음 결과를 띄운다.
  await Promise.all(dt.getAnimations({ subtree: true }).map(a => a.finished.catch(() => {})));
  if (turn !== gen || !dt.isConnected) return;
  if (e.double) dt.classList.add('dbl');
  // 결과를 크게
  const sum = e.dice.reduce((a, b) => a + b, 0);
  const res = document.createElement('div');
  res.className = 'dsum';
  res.style.cssText = `left:${cx}px;top:${cy + ds * 0.95}px`;
  res.innerHTML = `<b>${sum}</b><small>칸</small>`;
  dt.appendChild(res);
  if (!reduce) res.animate([{ transform: 'translate(-50%,0) scale(.4)', opacity: 0 }, { transform: 'translate(-50%,0) scale(1.18)', opacity: 1, offset: 0.55 }, { transform: 'translate(-50%,0) scale(1)', opacity: 1 }], { duration: fast ? 140 : 340, fill: 'forwards' });
  let hold = fast ? 300 : playing() ? playMs(430) : Math.max(650, D(600));
  if (e.double) {
    const t = dblText(evs);
    // 무인도 탈출 / 세 번째 더블에는 추가 턴 안내를 하지 않는다.
    const cue=islandDouble(evs);
    const ban = document.createElement('div');
    ban.className = 'dban';
    ban.innerHTML = `<b>${t.big}</b><span>${esc(t.sub)}</span>`;
    ban.style.cssText = `left:${cx}px;top:${Math.max(ds * 1.15, cy - ds * 1.7)}px`;
    dt.appendChild(ban);
    let appear;
    if (!fast) {
      if (fireworks) {
        burstDouble(dt, Math.min(ds * 6, sr.width * .98, sr.height), D(1180));
        appear=ban.animate([
          { transform: 'translate(-50%,-42%) scale(.86)', opacity: 0 },
          { transform: 'translate(-50%,-50%) scale(1)', opacity: 1 }
        ], { duration: D(260), easing: 'ease-out' });
      }
      hold = playing() ? playMs(1200) : D(1500);
    } else hold = 260;
    const frame=appear ? {run:appear,at:36} : undefined;
    cues.fx(ban,'double',fast?1.25:1,.84,frame);
    if(!fast && cue!=='land')void cues.say(ban,cue?'island-'+cue:'double',frame);
  }
  await sleep(hold);
  if (!dt.isConnected) return;
  await dt.animate([{ opacity: 1 }, { opacity: 0 }], { duration: fast ? 80 : playing() ? playMs(140) : 240, fill: 'forwards' }).finished.catch(() => {});
  dt.remove();
}

// ---------------------------------------------------------------- 한 행동 적용 + 화면 연출
let seededGame = false;
async function apply(actor, action, myGen) {
  const act = seededGame ? E.act : E.actLive;
  let r = act(S, actor, action);
  if (!r.ok) {
    if (isMine(actor) && mode === 'direct') {
      caption(esc(r.error), 2400);
      return true; // Keep the pending choice, never substitute an unrelated action.
    }
    const t = E.timeoutAction(S);
    r = t ? act(S, actor, t) : r;
    if (!r.ok) { errors.push(`엔진 거절: ${r.error}`); console.error(r.error); return false; }
  }
  const prev = S, next = r.state;
  $('pauseQuestion').close();
  S = next;
  visit?.record(next);
  await playEvents(prev, next, myGen);
  return true;
}
async function playEvents(prev, next, myGen) {
  // 이 행동의 연출이 끝날 때까지 차례 표시는 방금 차례였던 사람에게 둔다
  for (const e of next.events) if (e.type === 'buy' || e.type === 'tradeDone') gather(e.seat, e.tile);
  turnHold = holdSeat(prev);
  try { await playEventsRun(prev, next, myGen); }
  finally { if (myGen === gen && turnHold !== null) { turnHold = null; markTurn(S); } }
}
async function playEventsRun(prev, next, myGen) {
  const evs = next.events;
  const plan = FX.planFx(pack, next, evs);
  if(plan?.kind==='arrive')warm(arriveLine(plan.tile));
  if(plan?.kind==='purchase')warm(voiceOfPurchase(next,plan));
  const lastMove = [...evs].reverse().find((x) => x.type === 'move');
  const how = {};
  async function islandNotice(key,seat) {
    const line=key==='arrival' ? arriveLine(I_ISLAND) : guideLine('island-'+key);
    if (!line) return;
    const left=next.players[seat].island;
    const suffix=left ? ' · 남은 기회 '+left+'번' : '';
    caption('<em>'+esc(next.players[seat].name)+'</em> · '+esc(line.text)+suffix);
    try { await holdWith(D(key==='arrival'?1300:950), talk(line,$('cap'))); }
    finally { if (myGen===gen) caption(''); }
  }
  let chanceRes = null; // 찬스 카드를 뽑았으면, 이 행동의 연출이 끝난 뒤 '어떻게 됐는지' 팝업을 띄운다
  for (const e of evs) {
    if (myGen !== gen) return;
    switch (e.type) {
      case 'dice': {
        lastDbl = '';
        await throwDice(next, e, evs);
        if (myGen !== gen) return;
        lastDice = e.dice;
        lastDbl = e.double ? dblText(evs).full : '';
        setHtml($('turn'), turnHtml(next));
        if (prev.pending?.kind==='island' && !e.double)
          await islandNotice(next.players[e.seat].island?'wait':'free',e.seat);
        else if (!playing()) await sleep(D(80));
        break;
      }
      case 'leaveIsland': {
        if (!evs.some(x=>x.type==='dice')) {
          renderSide(next);
          await islandNotice(prev.players[e.seat].ticket && !next.players[e.seat].ticket ? 'ticket':'fare',e.seat);
        }
        break;
      }
      case 'move':
        { const ix = evs.indexOf(e), nx = evs[ix + 1]; // 이 이동 바로 뒤에 월급이 오면 출발을 지날 때 알려 준다
          await movePawn(next, e.seat, view.pos[e.seat], e.to, { back: e.back, jump: e.jump, pay: nx && nx.type === 'salary' && nx.seat === e.seat ? nx.amount : 0, island: evs.some((x) => x.type === 'island' && x.seat === e.seat) }); }
        if (e === lastMove && myGen === gen) {
          visit?.feature(prev,e.to);
          const pay = evs.find(x => x.type === 'salary' && x.exact && x.seat === e.seat);
          const island=e.to===I_ISLAND && evs.some(x=>x.type==='island');
          await Promise.all([arriveFx(next,e.to), pay && e.to === I_START ? paydayFx(pay.amount) : null,
            island ? islandNotice('arrival',e.seat) : null]);
        }
        break;
      case 'salary': renderSide(next); delta(e.seat, e.amount); break;
      case 'toll': posePawn(e.seat, 'surprise'); setTimeout(() => { if (!view.moving.has(e.seat)) posePawn(e.seat, null); }, D(1900));
        renderSide(next); delta(e.seat, -e.amount); delta(e.owner, e.amount);
        if (speed >= 4) { caption(`${esc(next.players[e.seat].name)} → ${esc(next.players[e.owner].name)} 통행료 <em>${won(e.amount)}</em>`, D(1400)); await sleep(D(500)); }
        else await tollPopup(next, e);
        break;
      case 'pay': renderSide(next); delta(e.seat, -e.amount); break;
      case 'taxPool': renderSide(next); delta(e.seat, e.amount); break;
      case 'chance':
        dock.innerHTML = chanceHtml(e.card);
        await sleep(D(speed >= 4 ? 500 : 1500));
        hideDock();
        chanceRes = e;
        break;
      case 'skill': {
        const nm = esc(charById(e.char)?.name ?? next.players[e.seat].name);
        renderSide(next);
        if (e.ult) {
          posePawn(e.seat, 'cheer-body'); setTimeout(() => { if (!view.moving.has(e.seat)) posePawn(e.seat, null); }, D(2200));
          caption(`<b class="ultcap">필살기</b> ${nm} · ${esc(e.text.replace(/^[^!]*! ?/, ''))}`, D(3200));
          $('players').querySelector(`.pc[data-seat="${e.seat}"]`)?.animate([{ boxShadow: '0 0 0 0 rgb(240 190 60 / .95)' }, { boxShadow: '0 0 0 12px rgb(240 190 60 / 0)' }], { duration: 800, iterations: 2 });
          if (!(await leapOut(e.seat, e.char)) && myGen === gen) await sleep(D(speed >= 4 ? 600 : 1800));
        } else { caption(`${nm} <b class="pascap">${esc(SK.skillOf(e.char)?.passive ?? '')}</b> ${esc(e.text.replace(/^[^!]*! ?/, ''))}`, D(2200)); await sleep(D(speed >= 4 ? 300 : 900)); }
        break;
      }
      case 'festival': caption(`축제가 <em>${esc(pack.tiles[e.tile].name)}</em>에서 열려요 (기본 통행료 2배)`, D(1500)); break;
      case 'sell': renderSide(next); delta(e.seat, e.amount); break;
      case 'tradeDone': how[e.tile] = 'swap';
        if (e.sale) { renderSide(next); caption(SALE.doneText(next, e), D(e.bids ? 3400 : 2200)); await sleep(D(speed >= 4 ? 300 : e.bids ? 1700 : 700)); }
        break;
      case 'saleOpen': caption(`<em>${esc(next.players[e.seat].name)}</em>님이 <b>${esc(eul(pack.tiles[e.tile].name))}</b> ${won(e.price)}에 내놓았어요`, D(2600)); await sleep(D(speed >= 4 ? 300 : 1000)); break;
      case 'saleRace': caption(`${e.buyers.map((k) => esc(next.players[k].name)).join(' · ')}님이 모두 사고 싶어 해요. <em>값을 써내요!</em>`, D(2600)); await sleep(D(speed >= 4 ? 300 : 1000)); break;
      case 'saleNo': caption(`<b>${esc(eul(pack.tiles[e.tile].name))}</b> 사겠다는 사람이 없어요`, D(1800)); await sleep(D(speed >= 4 ? 200 : 700)); break;
      case 'bankrupt': caption(`${esc(next.players[e.seat].name)}님 파산!`, D(1600)); break;
      case 'finale': {
        document.body.classList.add('finale');
        const low = e.seats.map((k) => esc(next.players[k].name)).join(', ');
        caption(`<b class="warn">막판 대축제</b> 남은 ${R.FINALE_TURNS}턴, 기본 통행료 ${R.FINALE_TOLL}배!${low ? ` 꼴찌 ${low}님은 홀짝 조준 성공률 ${SK.aimPercent(R.FINALE_CONTROL)}%` : ''}`, D(3200));
        renderSide(next);
        await holdWith(D(1800), talk(guideLine('finale'),$('cap')));
        break;
      }
      default: break;
    }
  }
  if (myGen !== gen) return;
  if (chanceRes) { await chancePopup(prev, next, chanceRes, evs); if (myGen !== gen) return; }
  // 시티투어: 찬스·귀퉁이처럼 소개 카드가 없는 칸에 서도 도장을 찍고 엽서를 잠깐 보여 준다
  if (tourOn() && !visit?.promo && lastMove && !(plan && plan.tile === lastMove.to)) {
    const tv = tourVisit(lastMove.to);
    if (!plan && speed < 4 && !visit?.promo) {
      dock.innerHTML = postcardHtml(next, lastMove.to, lastMove.seat, tv);
      renderSide(next);
      await sleep(D(3200));
      if (myGen !== gen) return;
      hideDock();
    }
  }
  // 도착: 확대 + 소개 카드
  if (plan && plan.kind === 'arrive') {
    pulseTile = plan.tile;
    drawMarks(next, pulseTile);
    await zoomTo(plan.tile);
    const tv = tourOn() && !visit?.promo ? tourVisit(plan.tile) : null;
    let tvLine = null;
    if (visit?.promo) hideDock();
    else if (tv) {
      // 시티투어: 그림엽서 + 그 칸에 인연 있는 캐릭터의 한마디
      const line = TOUR.charLine(next.players[plan.seat].char, plan.tile, pack.tiles[plan.tile].kind === 'spot', next.seq);
      dock.innerHTML = (line ? faceFix(FX.bubbleHtml(next.players[plan.seat].char, next.players[plan.seat].name, line.t, colorOf(plan.seat)), CHARS[plan.seat]) : '') + postcardHtml(next, plan.tile, plan.seat, tv);
      tvLine = line;
    } else showArrive(next, plan.tile, plan.seat);
    // AI 차례에도 안내원이 끝까지 말한다. 캐릭터 한마디는 안내원 말이 끝난 뒤에 (음성끼리 겹치지 않게 차례로)
    let said = talk(arriveLine(plan.tile),dock.firstElementChild);
    await beat();
    if (myGen !== gen) return;
    renderSide(next);
    if (tvLine) { const k = tvLine.key; said = Promise.all([said, talk({ key: k },dock.firstElementChild)]); tvLine = null; }
    if (visit || !FX.holdsFor(next, plan.tile)) {
      await holdWith(D(visit ? (visit.promo?1400:2600) : FX.arriveMs(!isMine(plan.seat)) + (tv ? 2600 : 0)), said); // 엽서 이야기를 읽을 틈
      if(myGen!==gen)return;
      if(!FX.holdsFor(next,plan.tile)){
        hideDock(); pulseTile = null; drawMarks(next);
        await zoomOut();
      }
    }
  }
  // 구매·짓기: 땅 조각이 솟고 건물이 자란다
  if (plan && plan.kind === 'purchase') {
    pulseTile = null;
    let lay, site;
    try {
      const slot=city?.slots[plan.tile];
      const salary = evs.find(e => e.type === 'build' && e.salary && e.seat === plan.seat && e.tile === plan.tile);
      // 명소는 짓는 동안 아무것도 덮지 않고, 다 지은 뒤 엽서나 무대로 크게 보인다
      site = slot && speed < 4 && pack.tiles[plan.tile].kind === 'spot';
      const line = site ? landmarkLine(next, plan) : voiceOfPurchase(next, plan);
      const art = site && new Image();
      if (art) { art.src = slot.path(plan.level); art.ready = art.decode().catch(() => {}); }
      // 랜드마크 무대는 처음 모습부터 자라난다. 짓는 동안 미리 풀어 두고, 늦으면 기다리지 않고 완성된 모습만 보인다
      const earlier = site && plan.how === 'build' && plan.level === R.TOP_LEVEL && !reduceMotion() ? [0, 1, 2].map(level => {
        const img = new Image();
        img.src = slot.path(level);
        img.decode().then(() => { img.decoded = true; }, () => {});
        return img;
      }) : [];
      if(slot)slot.preload=city.node(plan.tile,plan.level,artOf(plan.tile).x,artOf(plan.tile).y);
      slot?.preload.decode().catch(()=>{});
      await zoomTo(plan.tile, true);
      if(myGen!==gen)return;
      const isDeal = plan.how === 'buy' || plan.how === 'trade';
      posePawn(plan.seat, 'cheer-body');
      if (isDeal && !site) await deedFx(next, plan, prev); // 명소의 계약 도장은 엽서에 찍는다
      if (myGen !== gen) return;
      const building=plan.how==='build' || (plan.how==='buy' && plan.level>0);
      if(building && slot && speed<4 && (!reduceMotion() || qs.get('construction')==='on'))how[plan.tile]='construct';
      lay = burst(next, plan);
      if (isDeal || site) lay.classList.add('deal'); // 도장은 토지 문서나 엽서에 찍는다
      if (site) {
        hideDock();
        const { name } = pack.tiles[plan.tile];
        caption(`<em>${esc(next.players[plan.seat].name)}</em>님이 <b>${esc(eul(name))}</b> ${isDeal ? '샀어요' : '키우고 있어요'}`);
      } else if (building) showGrowth(prev, next, plan, evs, line, salary);
      else showPurchase(next, plan);
      await beat();
      if (myGen !== gen) return;
      // Start the line once this lot actually appears, not while its sprite
      // is decoding. Play over the animation so it doesn't add another wait.
      const card=dock.firstElementChild ?? $('cap');
      let said, visibleAt;
      const presented=i=>{
        if(i!==plan.tile || said || myGen!==gen)return;
        if(building && how[i]!=='construct')cues.fx(card,'hammer',speed>=4?1.4:1,.8);
        visibleAt=performance.now();
        said=talk(line,card);
      };
      renderSide(next);
      delta(plan.seat, next.players[plan.seat].cash - prev.players[plan.seat].cash);
      if ((!tablet || phone) && plan.level >= 2 && speed < 4 && !reduceMotion()) stage.animate([{ transform: 'none' }, { transform: 'translate(-3px,2px)' }, { transform: 'translate(3px,-2px)' }, { transform: 'none' }], { duration: 260, iterations: 2 });
      await beat();
      if (myGen !== gen) return;
      const raised = syncPieces(next, how, presented);
      if (site && how[plan.tile]==='construct') await Promise.race([raised, sleep(GROWN_MS)]); // 남은 반짝임은 엽서 뒤에서 마저 돈다
      else await raised;
      if(myGen!==gen)return;
      presented(plan.tile); // non-model or unavailable artwork: the card is still visible
      layoutPawns(next, true);
      const total=FX.purchaseMs(plan.level);
      if(site){
        await Promise.race([art.ready, sleep(900)]);
        if(myGen!==gen)return;
        await landmarkMoment(prev, next, plan, { art, earlier, line, said, salary: !!salary });
        await raised;
      } else if(playing()){
        const rest=purchaseRest(total,performance.now()-visibleAt,!!salary);
        // Narration can finish during the pullback. A slow download must not block input.
        await sleep(rest);
      } else {
        const hold = D(Math.max(600, total - (how[plan.tile]==='construct'?1500:900)));
        await holdWith(salary ? Math.max(hold, 2000) : hold, said);
      }
    } catch (error) {
      // The engine already committed this purchase. Do not resubmit it.
      console.warn('구매 연출 복구',error);
      if(myGen===gen)await syncPieces(next).catch(e=>console.warn('건물 표시 실패',e));
    } finally {
      lay?.remove(); lay?._ring?.remove();
      if(myGen===gen){
        posePawn(plan.seat, null);
        turnHold = null; markTurn(next); // 장면이 끝났으니 화면이 물러날 때 표시는 이미 다음 사람에게 가 있게 한다
        hideDock(); if (site) caption('');
        await zoomOut();
      }
    }
    if(myGen!==gen)return;
  } else {
    if (!(plan && plan.kind === 'arrive' && FX.holdsFor(next, plan.tile))) { hideDock(); pulseTile = null; await zoomOut(); }
    await syncPieces(next, how);
    layoutPawns(next, true);
  }
  turnHold = null; markTurn(next); // 연출이 다 끝났으니 표시를 다음 차례 사람에게 넘긴다
  drawMarks(next, pulseTile);
  renderSide(next);
  syncAmbient(next);
  if (tut && myGen === gen) await tutAfter(next, evs, plan);
  if (myGen === gen && !next.winner) await seasonCheck(next);
  if (myGen === gen && !next.winner) await warnThreats(next);
}

// ---------------------------------------------------------------- 사계절: 5턴마다 한 계절 (화면만 바뀐다)
const weather = new Weather($('stage'));
let seasonNow = -1;
let seasonIntro = false; // 새 판 첫 차례 전에 봄 카드를 한 번 보여 준다
function seasonLine(se) {
  return se.key==='summer' ? guideLine('summer-rain') :
    (PUI.voice ? guideLine(`${PUI.voice}season-${se.key}`) : null) ?? guideLine(`season-${se.key}`);
}
function applySeason(i) {
  warm(seasonLine(SEASONS[i]));
  seasonNow = i;
  document.body.dataset.season = SEASONS[i].key;
  weather.set(SEASONS[i].key);
  seasonBase();
}
/** 가운데 지도에 계절 색감을 입힌다. 화려하게면 봄여름가을겨울, 가볍게면 원래 색. 그림을 새로 받지 않고 판을 한 번 다시 그린다. */
let baseWant;
function seasonBase() {
  const name = !lite() && seasonNow >= 0 ? SEASONS[seasonNow].key : undefined;
  if (name === baseWant) return;
  baseWant = name;
  board?.season?.(name); // 판을 펼치기 전이면 색만 정해 두고, 처음부터 그 색으로 한 번에 그린다
}
GFX.onGfxChange(seasonBase);
const seasonSpots = (i) => (tourOn() ? TOUR.SEASON_SPOTS[i] ?? [] : []);
function seasonHtml(round, i) {
  const se = SEASONS[i], [a, b] = seasonSpan(round), spots = seasonSpots(i);
  return `<b>${se.han}</b><h3>${se.name}</h3><p>${esc(se.note)}</p>${spots.length ? `<ul class="sspots"><li class="h">이 계절에 가 볼 곳</li>${spots.map((x) => `<li>${esc(x.text)}</li>`).join('')}</ul>` : ''}<small>${visit ? PUI.region+' 시티투어' : a+'~'+b+'턴'}</small>`;
}
async function showSeason(round, i) {
  const se = SEASONS[i], el = $('seasonCard');
  el.dataset.k = se.key;
  const spots = seasonSpots(i);
  el.innerHTML = seasonHtml(round, i);
  el.hidden = false;
  const fast = speed >= 4;
  const appear=el.animate([{ opacity: 0, transform: 'translate(-50%,-46%) scale(.92)' }, { opacity: 1, transform: 'translate(-50%,-50%) scale(1)' }], { duration: fast ? 160 : 420, easing: 'cubic-bezier(.2,.8,.3,1)', fill: 'both' });
  await holdWith(D(fast ? 900 : spots.length ? 4200 : 2200), talk(seasonLine(se),el,{run:appear,at:42}));
  await el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: fast ? 160 : 500, fill: 'both' }).finished;
  el.hidden = true;
}
async function seasonCheck(s) {
  const i = visit ? visit.season() : seasonOf(s.round);
  if (i === seasonNow) {
    const next = visit ? i : seasonOf(s.round + 1);
    if (next !== i && !lite()) void board?.prepare?.(SEASONS[next].key); // 다음 턴에 계절이 바뀐다
    return;
  }
  applySeason(i);
  renderSide(s);
  await showSeason(s.round, i);
}

// ---------------------------------------------------------------- 바로 승리 경고: 한 걸음 남은 사람이 생기면 한 번씩 알린다
let threatSeen = new Set();
function threatOf(s, k) {
  const w = E.winProgress(s, k);
  if (w.groups >= w.groupsNeed && !w.top) return { kind: 'top', text: '독점한 묶음 안에 신도시 하나를 지으면 승리' };
  if (w.top && w.groups === w.groupsNeed - 1) return { kind: 'mono', text: '같은 색 한 묶음만 더 가지면 승리' };
  if (w.spots === w.spotsNeed - 1) return { kind: 'spots', text: `명소 ${w.spotsNeed}곳 중 ${w.spots}곳, 한 곳만 더 모으면 승리` };
  return null;
}
async function warnThreats(s) {
  for (let k = 0; k < s.players.length; k += 1) {
    if (!s.players[k].alive) continue;
    const t = threatOf(s, k);
    if (!t || threatSeen.has(`${k}-${t.kind}`)) continue;
    threatSeen.add(`${k}-${t.kind}`);
    caption(`<b class="warn">승리 경고</b> ${esc(s.players[k].name)}님, ${t.text}!`, D(3000));
    $('players').querySelector(`.pc[data-seat="${k}"]`)?.animate([{ boxShadow: '0 0 0 0 rgb(224 122 110 / .9)' }, { boxShadow: '0 0 0 8px rgb(224 122 110 / 0)' }], { duration: 700, iterations: 3 });
    await holdWith(D(1600), talk(guideLine(`threat-${t.kind}`),$('cap')));
    await coach('threat');
  }
}

// ---------------------------------------------------------------- 사람 차례 단추
// Position possible sums at the inside edge of the board only while holding.
function showStops(odd){
  let layer=$('rollStops');
  if(odd==null || !S?.pending){layer?.remove();return}
  // Reuse the two sets of stops until release, instead of rebuilding them on every tick.
  if(layer){layer.className=odd?'odd':'even';return}
  const origin=S.players[S.pending.actor].pos;
  layer=document.createElement('div');
  layer.id='rollStops';
  layer.setAttribute('aria-hidden','true');
  layer.className=odd?'odd':'even';
  for(let d=2;d<=12;d++){
    const i=(origin+d)%pack.tiles.length;
    const {c:[x,y],u,v}=TILES[i];
    const edge=Math.floor(i/(pack.tiles.length/4));
    const [dx,dy]=[[-u[0],-u[1]],v,u,[-v[0],-v[1]]][edge];
    const badge=document.createElement('span');
    badge.className=d%2?'odd':'even';
    badge.textContent=d;
    badge.style.left=(x+.39*dx)+'px';
    badge.style.top=(y+.39*dy)+'px';
    layer.appendChild(badge);
  }
  $('world').appendChild(layer);
}
const cancelAim=aimControl($('act'),()=>!!humanResolve && !paused,cues,showStops);
const choices = setupChoices(cancelAim);
bindCounter($('act'));
const clock = decisionClock(seconds => {
  for (const el of document.querySelectorAll('[data-choice-time]')) {
    el.hidden = seconds === null;
    el.textContent = seconds === null ? '' : seconds+'초';
    el.classList.toggle('urgent',seconds !== null && seconds <= 5);
  }
});
function actSet(html) {
  choices.close();
  $('act').innerHTML = html;
}
function humanButtons(s, skill) {
  const pend = s.pending, p = s.players[pend.actor];
  const t = pend.tile !== undefined ? pack.tiles[pend.tile] : null;
  const B = (label, act, cls = '', dis = false) => `<button class="${cls}" data-a='${JSON.stringify(act)}' ${dis ? 'disabled' : ''}>${label}</button>`;
  switch (pend.kind) {
    case 'roll': {
      const sk = SK.skillAt(p.char, pack.inflation);
      if (skill) return ultPanel(s, pend, p, sk, B);
      const blocked = ultBlock(s,pend.actor);
      const ultBtn = sk && !blocked ? `<button class="ult" data-open-ult="1">필살기 <b>${esc(sk.ult)}</b></button>` : '';
      const note = sk && !p.ult && blocked ? `<small class="ultNote">${esc(sk.ult)} · ${E.canUlt(s,pend.actor) ? blocked : sk.pick==='toll' ? '첫 바퀴 뒤 통행료를 내기 직전에 선택' : '첫 바퀴를 마친 뒤 사용 가능'}</small>` : '';
      if(!p.oneDie && !tut && !s.forced?.length){
        return aimPanel(s,pend.actor,window.DN)+`<div class="btns">${B('주사위 굴리기',{type:'roll'},'primary aim-roll')}${ultBtn}</div>${note}`;
      }
      return `${note}<div class="btns">${B(`주사위 굴리기${p.oneDie ? ' (1개)' : ''}`, { type: 'roll' }, 'primary')}${ultBtn}</div>`;
    }
    case 'skillToll': {
      const amt = E.toll(s, pend.tile), due = E.tollAfterCoupon(s,pend.actor,pend.tile);
      return `<p class="ultHead">필살기 <b>명량</b> · 한 판에 한 번</p>
        <p>${esc(t.name)} 통행료 ${won(amt)}</p>
        <p class="pay"><b>명량 사용</b> · 은행에서 +${won(amt)}<br>내 현금 ${won(p.cash)} → ${won(p.cash+amt)}
        <small>주인은 0원을 받아요. ${p.coupon?'반값 쿠폰은 남아요.':''}</small></p>
        <p><b>명량 아끼기</b> · ${p.coupon?'쿠폰을 써서 ':''}주인에게 ${won(due)} 지급</p>
        <div class="btns">${B(`명량! ${won(amt)} 받기`, { type: 'skill' }, 'primary ult')}${B(`${p.coupon?'쿠폰으로 ':''}${won(due)} 내기`, { type: 'noSkill' }, 'ghost')}</div>`;
    }
    case 'march': {
      const cells = pend.tiles.map((i) => `<button class="tog" data-tog="${i}" aria-pressed="false" data-cost="${E.marchCost(s, i)}"><b>${esc(pack.tiles[i].name)}</b><small>${won(E.marchCost(s, i))} (60% 할인)</small></button>`).join('');
      return `<p class="ultHead">지나온 빈 땅·명소 60% 할인 · 도착 칸 제외</p><p class="muted" data-selection role="status">도착 칸에 낼 돈도 남겨 두세요.</p><div class="btns pick" data-multi="march" data-max="99" data-cash="${p.cash}">${cells}</div><div class="btns">${B('고른 땅 사기', { type: 'march', tiles: [] }, 'primary', true).replace('<button ', '<button data-multi-go="1" ')}${B('안 사기', { type: 'march', tiles: [] }, 'ghost')}</div>`;
    }
    case 'chancePick': {
      const cards = pend.cards.map((c) => { const info = pack.chance.find((x) => x.id === c); return B(`<b>${esc(info?.title ?? '')}</b><small>${esc(info?.effect ?? '')}</small>`, { type: 'card', card: c }, info?.good ? 'primary' : ''); }).join('');
      return `<p class="ultHead">첨성대! 찬스 카드 ${pend.cards.length}장 중 하나를 골라요. 고른 카드만 적용돼요.</p><div class="btns pick">${cards}</div>`;
    }
    case 'island': return `<p>무인도 탈출 기회 ${p.island}번 · 더블이면 바로 나가요.</p><div class="btns">${p.ticket ? B('탈출권 쓰기', { type: 'ticket' }) : ''}${B(`뱃삯 ${won(E.money(S, R.ISLAND_FARE))} 내기`, { type: 'payIsland' }, '', p.cash < E.money(S, R.ISLAND_FARE))}${B('굴리기', { type: 'roll' }, 'primary')}</div>`;
    case 'buy': {
      if (t.kind === 'land') return landOffer(s, pend.tile, 'living', citySkin(pack.id)?.land?.(t));
      const price = E.buyCost(s, pend.tile);
      const art = city?.slots[pend.tile]?.path(0);
      const card = `<div class="choice-spot">${art ? `<img alt="" src="${art}">` : ''}<div><strong>${esc(t.name)}</strong><small>${esc(t.intro || '')}</small></div></div>`;
      return `${card}<p>${p.foreseen===pend.tile?'지기삼사 · 명소 매입비 반값<br>':''}통행료 <b>${won(E.baseToll(s, pend.tile))}</b>부터</p><div class="btns">${B(`명소 사기 ${won(price)}`, { type: 'buy', option: 'land' }, 'primary', p.cash < price)}${B('안 사기', { type: 'buy', option: 'skip' }, 'ghost')}</div>`;
    }
    case 'build': {
      const o = s.owners[pend.tile], next = o.level + 1;
      const target = E.levelName(s, pend.tile, next);
      const up = t.kind === 'spot' ? uro(target) + ' 키우기' : target + ' 짓기';
      const tp = TR.tollPreview(s, pend.tile, next);
      const tip = tp.diff > 0 ? `<p class="pay tollhint">통행료 ${won(tp.before)} → <b>${won(tp.after)}</b> <em>+${won(tp.diff)}</em></p>` : '';
      return `<p><b>${esc(t.name)}</b>에 투자할까요?</p>${tip}<div class="btns">${B(`${up} ${won(E.buildCost(s, pend.tile, next))}`, { type: 'build', yes: true }, 'primary')}${B('그만두기', { type: 'build', yes: false }, 'ghost')}</div>`;
    }
    case 'saleOffer':
    case 'salaryBuild': {
      const canSell = pend.kind === 'saleOffer';
      if (canSell && saleDraft?.seq === s.seq) return SALE.offerHtml(s, saleDraft.tile == null ? null : saleDraft);
      const sell = canSell ? '<button type="button" data-sale-open>땅 팔기</button>' : '';
      // 내 땅·명소를 모두 보여 주고 원하는 곳을 고른다(2026-12-12). 안 되는 칸은 까닭을 적어 흐리게
      const all = E.salaryChoices(s, pend.actor);
      if (!all.some(x => x.ok)) return `<p>월급을 받았어요. 지금은 증축할 곳이 없어요.</p>
        <div class="btns">${B('계속하기', {type:'salaryBuild',yes:false}, 'primary')}${sell}</div>`;
      const recT = all.some((x) => x.ok && x.tile === pend.tile) ? pend.tile : all.find((x) => x.ok)?.tile;
      const cell = (x) => {
        const nm = esc(pack.tiles[x.tile].name), cur = esc(E.levelName(s, x.tile, s.owners[x.tile].level));
        if (!x.ok) return `<button class="ghost no" disabled><b>${nm}</b><small>${cur} · ${esc(x.why)}</small></button>`;
        const up = TR.tollPreview(s, x.tile, x.next).diff;
        return B(`<b>${nm}</b><small>${cur} → ${esc(E.levelName(s, x.tile, x.next))} · ${won(x.cost)}${x.tile === recT ? ' · 추천' : ''}</small>${up > 0 ? `<small class="tollhint">통행료 +${won(up)}</small>` : ''}`, { type: 'salaryBuild', yes: true, tile: x.tile }, x.tile === recT ? 'primary' : '');
      };
      const rules = `<ul class="rules"><li>짓는 값의 <b>반값</b>으로 한 단계</li><li>키운 뒤 <b>${won(E.money(S, R.SALARY_BUILD_KEEP))}</b>은 남아야 해요</li><li>신도시·랜드마크는 <b>한 바퀴 돈 뒤</b>부터</li></ul>`;
      return `<p class="pay">월급날 증축! 키울 곳을 골라요.</p>${rules}<div class="btns pick">${all.map(cell).join('')}</div><div class="btns">${B('안 키우기', { type: 'salaryBuild', yes: false }, 'ghost')}${sell}</div>`;
    }
    case 'tradeOffer': {
      const min = E.tileValue(s, pend.tile), owner = s.owners[pend.tile].owner;
      // 같은 색을 완성하거나 명소가 4곳 이상이 될 때만 흥정 창을 바로 연다. 그 밖에는 '흥정하기' 단추만 둔다
      if (!E.tradeWorthPopup(s, pend.actor, pend.tile) && tradeOpenSeq !== s.seq) {
        return `<p>통행료를 냈어요. <b>${esc(t.name)}</b> 주인에게 구매를 제안할까요?</p><div class="btns"><button data-open-trade="1">흥정하기</button>${B('넘어가기', { type: 'noTrade' }, 'ghost')}</div>`;
      }
      const maxMan = Math.floor(p.cash / 10000), minMan = Math.ceil(min / 10000);
      return `<p><b>${esc(t.name)}</b> 주인 ${esc(s.players[owner].name)}님에게 얼마를 제안할까요? 최소 ${won(min)}이에요.</p><label class="money">살 가격 <input id="tradePrice" required type="number" min="${minMan}" max="${maxMan}" step="1" value="${minMan}"> 만 원</label><div class="btns">${B('구매 가격 보내기', { type: 'trade', price: min }, 'primary', p.cash < min)}${B('안 할래요', { type: 'noTrade' }, 'ghost')}</div>`;
    }
    case 'tradeOwner':
      return sellerChoices(s,pend,t.name,'living',!tut);
    case 'tradeBuyer': {
      const short = p.cash < pend.price;
      return `<p>${esc(s.players[pend.owner].name)}님의 판매가 · <b>${esc(t.name)} ${won(pend.price)}</b></p>
        <div class="btns">${B(short ? won(pend.price-p.cash)+' 부족' : won(pend.price)+'에 사기', {type:'answer',reply:'accept'}, 'primary',short)}${B('거절하기', {type:'answer',reply:'reject'}, 'ghost')}</div>
        ${tut ? '' : '<p class="muted">시간 안에 답하지 않으면 거절돼요.</p>'}`;
    }
    case 'pickSpot': case 'travel': case 'festival': case 'raise': return pickButtons(s, pend, p, B);
    default: return '<p>선택할 수 있는 행동을 확인해 주세요.</p>';
  }
}
/** 칸을 직접 고르는 차례(명소 순례·여행·축제·땅 팔기): 고를 수 있는 칸을 모두 단추로 보여 준다. 추천 칸은 맨 앞 */
function pickButtons(s, pend, p, B) {
  const rec = botAction(s, pend.actor);
  const recTile = rec && typeof rec.tile === 'number' ? rec.tile : null;
  const st = (i) => {
    const o = s.owners[i], t = pack.tiles[i];
    if (!o) return t.price ? `빈 ${t.kind === 'spot' ? '명소' : '땅'} · ${won(t.price)}` : ({ start: '월급', island: '쉬어 가기', festival: '축제', chance: '찬스 카드', tax: '세금' })[t.kind] ?? '';
    if (o.owner === pend.actor) return `내 ${t.kind === 'spot' ? '명소' : '땅'} · ${esc(E.levelName(s, i, o.level))}`;
    return `${esc(s.players[o.owner].name)} · 통행료 ${won(E.tollAfterCoupon(s, pend.actor, i))}`;
  };
  const cell = (i, act, sub) => B(`<b>${esc(pack.tiles[i].name)}</b><small>${sub ?? st(i)}${i === recTile ? ' · 추천' : ''}</small>`, act, i === recTile ? 'primary' : '');
  const order = (list) => (recTile !== null && list.includes(recTile) ? [recTile, ...list.filter((i) => i !== recTile)] : list);
  const tiles = pack.tiles.map((_, i) => i);
  if (pend.kind === 'pickSpot') {
    const spots = order(tiles.filter((i) => pack.tiles[i].kind === 'spot'));
    return `<p>찬스! <b>가고 싶은 명소</b>를 골라요. 출발을 지나면 월급도 받아요.${tut ? '' : ' 시간이 지나면 이동하지 않아요.'}</p><div class="btns pick">${spots.map((i) => cell(i, { type: 'pick', tile: i })).join('')}</div>`;
  }
  if (pend.kind === 'travel') {
    const fee = E.travelFee(s, pend.actor);
    const can = p.cash >= fee;
    if (pend.now) {
      const dest = order(tiles.filter((i) => pack.tiles[i].kind !== 'travel'));
      return `<p>발로 그린 지도 · <b>여행비 0원</b><small>지금 떠나거나 여기서 차례를 마쳐요. 목적지의 통행료는 내요.</small></p><div class="btns pick">${dest.map((i) => cell(i, { type: 'pick', tile: i })).join('')}</div><div class="btns">${B('여기 머물기', { type: 'roll' }, 'ghost')}</div>`;
    }
    const dest = order(tiles.filter((i) => pack.tiles[i].kind !== 'travel'));
    const intro = pend.double ? '더블! 지금 바로 여행하거나 한 번 더 굴려요.' : '여행할 칸을 고르거나 주사위를 굴려요.';
    return `<p>${intro}<small>여행비 <b>${won(fee)}</b> · 도착지 통행료 별도</small></p><div class="btns pick">${can ? dest.map((i) => cell(i, { type: 'pick', tile: i })).join('') : '<p class="muted">여행비가 모자라요.</p>'}</div><div class="btns">${B(pend.double ? '여행 대신 한 번 더 굴리기' : '그냥 주사위 굴리기', { type: 'roll' }, can ? 'ghost' : 'primary')}</div>`;
  }
  if (pend.kind === 'festival') {
    const mine = order(E.ownedBy(s, pend.actor));
    return `<p>축제! <b>내 땅 하나</b>를 골라 축제를 열어요. 통행료가 2배가 돼요.</p><div class="btns pick">${mine.map((i) => cell(i, { type: 'festival', tile: i }, `통행료 ${won(E.toll(s, i))} → ${won(E.toll({...s,festival:i}, i))}`)).join('')}</div><div class="btns">${B('안 열기', { type: 'festival', tile: null }, 'ghost')}</div>`;
  }
  // raise: 돈이 모자라 팔 땅 고르기
  const mine = order(E.ownedBy(s, pend.actor));
  return `<p><b>${won(pend.amount)}</b>을 내야 해요. 반값에 팔 땅을 고르세요.${tut ? '' : ' 시간이 지나면 가장 싼 곳부터 팔아요.'}</p><div class="btns pick">${mine.map((i) => cell(i, { type: 'sell', tile: i }, `${won(E.sellValue(s, i))}에 팔기`)).join('')}</div>`;
}
/** 필살기 고르기 화면 (주사위 굴릴 차례에 '필살기' 단추를 누르면) */
let ultOpenSeq = -1;
function ultPanel(s, pend, p, sk, B) {
  const head = `<p class="ultHead">필살기 <b>${esc(sk.ult)}</b> · 한 판에 한 번
    <small>${esc(ultDescription(s,p.char))}</small>${p.char==='heojun'?'':`<small>${esc(sk.note)}</small>`}</p>`;
  const back = `<button class="ghost" data-close-ult="1">돌아가기</button>`;
  const seat = pend.actor, all = pack.tiles.map((_, i) => i);
  const nm = (i) => esc(pack.tiles[i].name);
  const multi = (list, sub, max, label) => {
    const cells = list.map(i=>{
      const {cost,text}=sub(i);
      return `<button class="tog" data-tog="${i}" data-cost="${cost}" aria-pressed="false"><b>${nm(i)}</b><small>${text}</small></button>`;
    }).join('');
    return `<div class="btns pick" data-multi="skill" data-max="${max}" data-cash="${p.cash}">${cells}</div>
      <p class="muted" data-selection role="status">보유 현금 안에서 최대 ${max}곳까지 골라요.</p>
      <div class="btns"><button class="primary ult" data-multi-go="1" data-a='${JSON.stringify({ type: 'skill', tiles: [] })}' disabled>${label}</button>${back}</div>`;
  };
  const destination = (i,discount=false) => {
    const o=s.owners[i], t=pack.tiles[i];
    if(o) return o.owner===seat ? (t.kind==='spot'?'내 명소':'내 땅') : `통행료 ${won(E.tollAfterCoupon(s,seat,i))}`;
    if(t.price) return discount ? `매입 ${won(E.seondeokCost(s,i))}` : `빈 ${t.kind==='spot'?'명소':'땅'} · ${won(t.price)}`;
    return ({start:`월급 +${won(2*E.regularSalary(s,seat))}`,island:'무인도에 갇혀요',travel:'여행 칸',tax:'세금',chance:'찬스 카드',festival:'축제'})[t.kind] ?? '';
  };
  switch (p.char) {
    case 'jeongho':
      return `${head}<div class="btns pick">${all.filter(i=>i!==p.pos).map(i=>B(`<b>${nm(i)}</b><small>${destination(i)}</small>`, {type:'skill',tiles:[i]})).join('')}</div><div class="btns">${back}</div>`;
    case 'sejong': {
      const list = E.emptyLots(s).filter((i) => E.sejongCost(s, i) <= p.cash);
      return head + multi(list, (i) => ({ cost: E.sejongCost(s, i), text: `${won(E.sejongCost(s, i))} (원래 ${won(pack.tiles[i].price)})` }), SK.SEJONG_TILES, '고른 땅 사기');
    }
    case 'yeongsil': {
      const list = E.yeongsilTiles(s, seat);
      return head + multi(list, (i) => ({ cost: E.yeongsilCost(s,i), text: `${esc(E.levelName(s, i, s.owners[i].level))} → ${esc(E.levelName(s, i, s.owners[i].level + 1))}<br>${won(E.buildCost(s,i,s.owners[i].level+1))} → ${won(E.yeongsilCost(s,i))}` }), SK.YEONGSIL_TILES, '70% 할인 증축');
    }
    case 'saimdang': {
      const list = E.saimdangTiles(s, seat);
      return `${head}<div class="btns pick">${list.map((i) => B(`<b>${nm(i)}</b><small>${s.owners[i] ? `내 명소 · 무료` : `매입비 ${won(pack.tiles[i].price)}`}<br>→ ${esc(E.levelName(s,i,E.topLevel(s,i)))}</small>`, { type: 'skill', tiles: [i] })).join('') || '<p class="muted">고를 명소가 없어요.</p>'}</div><div class="btns">${back}</div>`;
    }
    case 'seondeok': {
      const n = pack.tiles.length;
      const cells = [];
      for (let k = 2; k <= 12; k += 1) { const i = (p.pos + k) % n; cells.push(B(`<b>${k}칸</b><small>${nm(i)}<br>${destination(i,true)}</small>`, { type: 'skill', sum: k })); }
      return `${head}<div class="btns pick sums">${cells.join('')}</div><div class="btns">${back}</div>`;
    }
    case 'heojun': {
      const amount = E.heojunRefund(s, seat);
      return `${head}${heojunPreview(s,seat)}
        <p>내 현금 ${won(p.cash)} → <b>${won(p.cash + amount)}</b>
        <small>상대가 받은 돈은 그대로예요. 지금 쓰면 다음에 낼 통행료는 포함되지 않아요. 사용 후 주사위를 굴려요.</small></p>
        <div class="btns">${B(`기사회생! ${won(amount)} 받기`, { type: 'skill' }, 'primary ult', amount <= 0)}${back}</div>`;
    }
    case 'kimgu': {
      const {total,html}=fundPreview(s,seat);
      return `${head}${html}<p>내 현금 ${won(p.cash)} → <b>${won(p.cash+total)}</b></p>
        <div class="btns">${B(total ? `독립자금! ${won(total)} 모으기` : '추가 굴림만 받기', { type: 'skill' }, 'primary ult')}${back}</div>`;
    }
    case 'gwansun':
      return `${head}<p>${p.doubles===2?'더블이 또 나오면 이동 없이 무인도로 가요.':esc(sk.example)}</p><div class="btns">${B('만세 행진하며 굴리기', { type: 'skill' }, 'primary ult')}${back}</div>`;
    default:
      return `${head}<p class="muted">이 필살기는 남의 땅에 걸렸을 때 쓸 수 있어요.</p><div class="btns">${back}</div>`;
  }
}
function showChoices() {
  const {actor, kind, tile} = S.pending;
  const p = S.players[actor];
  const skill = kind === 'roll' && ultOpenSeq === S.seq && !ultBlock(S, actor);
  const payday = kind === 'saleOffer' && saleDraft?.seq !== S.seq;
  const action = payday ? 'payday' : skill ? 'skill' : pack.tiles[tile]?.kind === 'spot' ? ({ buy: 'spot', build: 'grow' })[kind] ?? kind : kind;
  const heroName = charById(CHARS[actor])?.name;
  const label = heroName && p.name !== heroName ? p.name + ' · ' + heroName : p.name;
  const turn = S;
  choices.open({ action, hero: CHARS[actor], color: colorOf(actor), label, cash: won(p.cash),
    html: humanButtons(S,skill), paused,
    makeMap: host => choiceMap({
      state:turn, action, host, world, tiles:TILES, regions:REGIONS, zones:mapZones, fit:()=>camApply(0),
      activate(button) {
        if (S !== turn || !humanResolve || paused || !choices.onMap() || clock.expired() ||
            !home.hidden || !host.contains(button) || button.disabled) return;
        activateChoice(button);
      }
    })
  });
}
// ---------------------------------------------------------------- 출발선 땅 팔기: 값 정하기 → 5초 고민 → 둘 이상이면 값 써내기
let saleDraft = null; // 내놓을 땅과 값 (판 번호가 바뀌면 버린다)
let saleForm = null;  // 지금 답을 받는 창 { html, tap, stop }
function dropSale() { saleForm?.stop?.(); saleForm = saleDraft = null; saleReplied = -1; }
const saleOpen = (s) => s.pending?.kind === 'saleAsk' || s.pending?.kind === 'saleBid';
const saleArt = (s) => { const i = s.pending.tile; return city?.slots[i]?.path(s.owners[i].level); };
function redrawSale() {
  const top = $('act').scrollTop, focus = document.activeElement?.dataset, was = focus && Object.entries(focus).find(([k]) => k.startsWith('sale'));
  const time = $('act').querySelector('.sale-clock');
  $('act').innerHTML = saleForm ? saleForm.html() : humanButtons(S, false);
  if (time) $('act').querySelector('.sale-clock')?.replaceWith(time); // 남은 시간 막대는 그대로 이어 간다
  $('act').scrollTop = top;
  if (was) $('act').querySelector(`[data-${was[0].replace(/[A-Z]/g, (c) => '-' + c.toLowerCase())}="${was[1]}"]`)?.focus({ preventScroll: true });
}
/** 시간이 다 되거나 다 고르면 done(값). 방에서 새 판이 먼저 오면 null */
function saleWindow(seat, ms, form, turn) {
  return new Promise((res) => {
    const end = (v) => { stop(); if (saleForm === mine) saleForm = null; if (humanResolve === end) { humanResolve = null; choices.close(); } res(v); };
    const mine = { html: form.html, tap: (d) => form.tap(d, end) };
    prices.close(); book.close();
    saleForm = mine; humanResolve = end;
    if (!document.body.classList.contains('sidefull')) showPage('pgTurn');
    const p = S.players[seat];
    choices.open({ action: S.pending.kind, hero: CHARS[seat], color: colorOf(seat), label: p.name, cash: won(p.cash), html: form.html(), paused });
    const left = !room && savedClock?.seq === S.seq ? savedClock.left : null;
    savedClock = null;
    const stop = SALE.startClock($('act'), ms, () => paused, () => { if (turn === gen) end(form.late()); }, () => room?.deadline(), left);
    mine.draft = form.draft;
    mine.stop = stop;
  });
}
/** 이 기기에 앉은 seats의 답을 모은다: 매입을 누른 차례대로 */
async function askSale(seats, turn) {
  const prior = !room && savedClock?.seq === S.seq ? savedClock.draft?.answers : null;
  const answers = new Map(prior ?? []), yes = [...answers].filter(([,v]) => v).map(([k]) => k);
  const art = saleArt(S);
  return saleWindow(seats[0], R.SALE_ASK_MS, {
    draft: () => ({answers:[...answers]}),
    html: () => SALE.askHtml(S, seats, answers, art), late: () => yes,
    tap(d, end) {
      const k = Number(d.saleYes ?? d.saleNo);
      if (!seats.includes(k) || answers.has(k)) return;
      answers.set(k, d.saleYes !== undefined);
      if (d.saleYes !== undefined) yes.push(k);
      if (answers.size === seats.length) end(yes); else redrawSale();
    },
  }, turn);
}
async function askBid(seat, crowd, turn, bids=[]) {
  const least = S.pending.price, most = Math.max(least, Math.floor(S.players[seat].cash / R.MAN) * R.MAN), art = saleArt(S);
  let price = (!room && savedClock?.seq === S.seq ? savedClock.draft?.price : null) ?? least;
  return saleWindow(seat, R.DECISION_MS, {
    draft: () => ({bids,price}),
    html: () => SALE.bidHtml(S, seat, price, crowd, art), late: () => price,
    tap(d, end) {
      if (d.saleAdd !== undefined) { price = SALE.clampPrice(S, price + Number(d.saleAdd) * R.MAN, least, most); redrawSale(); }
      else if (d.saleBid !== undefined) end(price);
    },
  }, turn);
}
/** 한 기기에서 하는 판: 사람 답과 AI 답을 모아 엔진에 한 번에 넣을 행동 */
async function saleRound(turn) {
  const pend = S.pending, seats = pend.buyers.filter(isMine), rest = pend.buyers.filter((k) => !isMine(k));
  if (!seats.length) {
    actSet('<p class="muted">살 사람을 찾고 있어요…</p>');
    await sleep(playing() ? 1100 : D(900));
    return botAction(S, pend.actor);
  }
  if (pend.kind === 'saleAsk') {
    const yes = await askSale(seats, turn);
    return { type: 'saleAnswers', yes: [...yes, ...rest.filter((k) => saleWant(S, k))] };
  }
  const bids = (savedClock?.seq === S.seq ? savedClock.draft?.bids : null) ?? [];
  for (const seat of seats.slice(bids.length)) {
    bids.push({ seat, price: await askBid(seat, seats.length > 1, turn, bids) });
    if (turn !== gen) return null;
  }
  return { type: 'saleBids', bids: [...bids, ...rest.map((seat) => ({ seat, price: saleBidOf(S, seat) }))] };
}
$('act').addEventListener('click', (e) => {
  if (!humanResolve || paused || !choices.visible()) return;
  const b = e.target.closest('button');
  if (!b || b.disabled) return;
  const d = b.dataset;
  if (saleForm) { saleForm.tap(d); return; }
  if (S.pending?.kind !== 'saleOffer') return;
  if (saleDraft?.seq !== S.seq) return;
  if (d.saleAdd !== undefined || d.saleSet !== undefined) {
    const price = d.saleSet !== undefined ? Number(d.saleSet) : saleDraft.price + Number(d.saleAdd) * R.MAN;
    saleDraft = { ...saleDraft, price: SALE.clampPrice(S, price, E.saleFloor(S, saleDraft.tile), R.SALE_MAX) };
  } else return;
  redrawSale();
});
function askHuman() {
  return new Promise((res) => {
    prices.close();
    book.close();
    humanResolve = res;
    ultOpenSeq = tradeOpenSeq = -1;
    if (!document.body.classList.contains('sidefull')) showPage('pgTurn');
    showChoices();
    if (room) clock.start(room.deadline());
    else if (mode === 'direct') {
      const left = savedClock?.seq === S.seq ? savedClock.left : null;
      savedClock = null;
      clock.start(Date.now() + (left ?? E.timeLimit(S.pending)), () => finishChoice(E.timeoutAction(S)));
    }
    if (paused) clock.pause(true);
    myTurnStart(S.pending.actor);
  });
}
function finishChoice(action) {
  const resolve = humanResolve;
  if (!resolve) return;
  humanResolve = null;
  clock.stop();
  prices.close();
  book.close();
  choices.close();
  resolve(action);
}

// Only the final confirmation sends a skill. Keep the original draft for Back.
function reviewSkill(action, button) {
  const restorePicker = choices.review();
  const host = $('act'), p = S.players[S.pending.actor];
  const name = SK.skillOf(p.char).ult;
  const targets = action.tiles?.map(i => pack.tiles[i].name).join(' · ');
  const detail = [...button.childNodes].map(n=>n.innerText ?? n.textContent).join(' · ');
  const form = document.createDocumentFragment();
  const scroll = host.scrollTop;
  const seq = S.seq;
  form.append(...host.childNodes);
  host.innerHTML = `<p class="ultHead">필살기 <b>‘${esc(name)}’</b> 사용을 확정할까요?</p>
    <p class="pay">${targets && !detail.includes(targets) ? esc(targets)+'<br>' : ''}${esc(detail)}</p>
    <p class="muted">한 판에 한 번만 쓸 수 있어요.${tut ? '' : ' 시간이 지나면 사용하지 않아요.'}</p>
    <div class="btns"><button type="button" class="ghost" data-review-back>돌아가기</button>
    <button type="button" class="primary" data-confirm-skill>${esc(name)} 사용 확정</button></div>`;
  const back = host.querySelector('[data-review-back]');
  back.onclick = () => {
    if (S.seq !== seq || !humanResolve || paused || clock.expired()) return;
    host.replaceChildren(form);
    host.scrollTop = scroll;
    button.focus({preventScroll:true});
    restorePicker();
  };
  back.focus({preventScroll:true});
  host.querySelector('[data-confirm-skill]').onclick = e => {
    if (e.detail > 1 || !humanResolve || paused || !choices.visible() || clock.expired() || S.seq !== seq) return;
    finishChoice(action);
  };
}

$('act').addEventListener('click', (e) => {
  if (!humanResolve || paused || !choices.visible() || clock.expired()) return;
  const button = e.target.closest('button');
  if (button && !button.disabled) activateChoice(button);
});

// Both the map and list use the same controls, budget checks and action objects.
function activateChoice(b) {
  if (b.matches('[data-open-trade]')) { tradeOpenSeq = S.seq; showChoices(); return; }
  if (b.matches('[data-open-ult]')) { ultOpenSeq = S.seq; showChoices(); return; }
  if (b.matches('[data-close-ult]')) { ultOpenSeq = -1; showChoices(); return; }
  if (S.pending?.kind === 'saleOffer' && b.matches('[data-sale-open],[data-sale-back]')) {
    saleDraft = b.hasAttribute('data-sale-open') ? {seq:S.seq} : null;
    showChoices();
    return;
  }
  if (S.pending?.kind === 'saleOffer' && saleDraft?.seq === S.seq) {
    if (b.hasAttribute('data-sale-reselect')) {
      saleDraft = {seq:S.seq};
      return showChoices();
    }
    if (b.hasAttribute('data-sale-tile')) {
      const tile = Number(b.dataset.saleTile);
      if (!E.saleTiles(S,S.pending.actor).includes(tile)) return;
      saleDraft = {seq:S.seq, tile, price:E.tileValue(S,tile)};
      return showChoices();
    }
  }
  const tog = b.matches('[data-tog]') && b;
  if (tog) {
    // 여러 칸 고르기 (세종·장영실 필살기, 유관순 만세 행진): 최대 개수와 가진 돈 안에서만 켜진다
    const box = tog.closest('[data-multi]'), max = Number(box.dataset.max), cash = Number(box.dataset.cash);
    const on = () => [...box.querySelectorAll('button.tog.on')];
    const feedback = $('act').querySelector('[data-selection]');
    if (!tog.classList.contains('on')) {
      const cost = on().reduce((a, x) => a + Number(x.dataset.cost), 0) + Number(tog.dataset.cost);
      if (on().length >= max || cost > cash) {
        feedback.textContent=on().length>=max ? `최대 ${max}곳까지 골라요. 먼저 고른 곳을 눌러 해제하세요.` : `현금이 ${won(cost-cash)} 부족해요.`;
        tog.animate([{ transform: 'translateX(-4px)' }, { transform: 'translateX(4px)' }, { transform: 'none' }], { duration: 220 }); return; }
    }
    tog.setAttribute('aria-pressed',String(tog.classList.toggle('on')));
    const go = $('act').querySelector('button[data-multi-go]');
    if (go) {
      const a = JSON.parse(go.dataset.a); a.tiles = on().map((x) => Number(x.dataset.tog));
      go.dataset.a = JSON.stringify(a);
      const upgrade = a.type==='skill' && S.players[S.pending.actor].char==='yeongsil';
      const total = on().reduce((n,b)=>n+Number(b.dataset.cost),0);
      go.disabled = a.tiles.length === 0;
      feedback.textContent=go.disabled ? '원하는 곳을 골라 주세요.' : `내 현금 ${won(cash)} → ${won(cash-total)}`;
      go.textContent = go.disabled ? (upgrade ? '70% 할인 증축' : '고른 땅 사기')
        : `${a.tiles.length}곳 ${upgrade ? '증축' : '사기'} · ${won(total)}`;
    }
    return;
  }
  if (!b.dataset.a) return;
  const a = JSON.parse(b.dataset.a);
  if(a.type==='roll' && b.dataset.gauge)a.gauge=Number(b.dataset.gauge);
  if (a.type === 'trade' || a.reply === 'counter') {
    const inp = $(a.type === 'trade' ? 'tradePrice' : 'counterPrice');
    if (!inp.reportValidity()) return;
    a.price = inp.valueAsNumber * R.MAN;
  }
  if (a.type === 'skill') return reviewSkill(a,b);
  finishChoice(a);
}

// ---------------------------------------------------------------- 시티투어: 칸마다 이야기 · 그림엽서 · 여행 도장 수첩 · 계절 명소 · 캐릭터 한마디 · 여행 일기
// 시티투어(AI 넷이 도는 판)에서만 켠다. 도장과 들은 이야기 차례는 이 기기에 남겨 판이 바뀌어도 이어진다.
const TOUR_KEY = pack.id === 'dangjin' ? 'dongne-tour-v2-36' : `dongne-tour-v2-36-${pack.id}`;
const tourOn = () => mode === 'auto' && !room;
const TB = (() => {
  const empty = { stamps: {}, told: {} };
  try {
    const current = localStorage.getItem(TOUR_KEY);
    if (current) return { ...empty, ...JSON.parse(current) };
    if (pack.id !== 'chungnam') return empty;
    // 35칸 충남편에 서해대교(13번)를 끼워 넣어 공산성부터 한 칸씩 옮긴다.
    const old = JSON.parse(localStorage.getItem('dongne-tour-v1-chungnam') ?? '{}');
    const shift = entries => Object.fromEntries(Object.entries(entries ?? {}).map(([i, v]) =>
      [Number(i) >= 13 ? Number(i) + 1 : i, v]));
    return { stamps: shift(old.stamps), told: shift(old.told) };
  } catch (e) { return empty; }
})();
const saveTB = () => { try { localStorage.setItem(TOUR_KEY, JSON.stringify(TB)); } catch (e) { /* 사생활 보호 모드 */ } };
let trip = []; // 이번 판에 들른 곳 (처음 들른 차례대로) { tile, story }
const stampCount = () => Object.keys(TB.stamps).length;
/** 이 칸에서 들려줄 다음 이야기 (같은 칸에 다시 오면 다음 것) */
function nextStory(tile) {
  const list = TOUR.STORIES[tile] ?? [];
  if (!list.length) return null;
  const n = TB.told[tile] ?? 0;
  TB.told[tile] = n + 1;
  return list[n % list.length];
}
function tourVisit(tile) {
  const story = nextStory(tile);
  const fresh = !TB.stamps[tile];
  if (fresh) TB.stamps[tile] = Date.now();
  saveTB();
  if (!trip.some((x) => x.tile === tile)) trip.push({ tile, story });
  else if (story) trip.find((x) => x.tile === tile).story = story;
  return { story, fresh };
}
/** 엽서 사진: 가운데 당진 지도에서 그 동네 둘레를 잘라 보여 준다 (판 그림 2048 좌표) */
function picStyle(tile, w = 168, h = 112) {
  const r = REGIONS[String(tile)];
  const [cx, cy] = r ? r.c : TILES[tile].c;
  const span = 420, k = w / span;
  const x = Math.max(0, Math.min(2048 - span, cx - span / 2)), y = Math.max(0, Math.min(2048 - span * h / w, cy - (span * h / w) / 2));
  return `background-image:url(${PIMG}base.webp);background-size:${(2048 * k).toFixed(0)}px;background-position:${(-x * k).toFixed(1)}px ${(-y * k).toFixed(1)}px`;
}
function postcardHtml(s, tile, seat, v) {
  const t = pack.tiles[tile];
  const color = t.kind === 'land' ? pack.groups[t.group].color : t.kind === 'spot' ? (t.historic ? '#8a3a30' : '#2c3f6b') : '#b9ab90';
  const bld = !['land','spot'].includes(t.kind) ? '' : `<img class="bld" src="${city?.slots[tile]?.path(0)??PIMG+'t/c'+fileId(tile)+'.webp'}"  alt="" onerror="this.remove()">`;
  const kind = t.kind === 'spot' ? '명소' : t.kind === 'land' ? `땅 · ${pack.groups[t.group].name}` : '';
  const st = v.story ? `<p class="pstory"><em class="k-${v.story.k}">${TOUR.STORY_KIND_NAME[v.story.k]}</em>${esc(v.story.t)}</p>` : (t.intro ? `<p class="pstory">${esc(t.intro)}</p>` : '');
  return `<div class="pcard" style="--c:${color}" role="dialog" aria-label="${esc(t.name)} 그림엽서">
    <div class="pic" style="${picStyle(tile)}">${bld}<span class="pstamp${v.fresh ? ' new' : ''}">${v.fresh ? '도장 쾅!' : '다시 왔어요'}</span></div>
    <div class="ptx"><small class="pwho">${esc(s.players[seat].name)}님이 도착!${kind ? ` · ${esc(kind)}` : ''}</small><h4>${esc(t.name)}</h4>${st}<small class="pmeta">여행 도장 ${stampCount()}/${N}</small></div></div>`;
}
/** 여행 수첩: 칸별 도장 (시티투어에서 '땅문서 보기' 자리) */
function passportHtml() {
  const n = stampCount(), here = new Set(trip.map((x) => x.tile));
  const cells = pack.tiles.map((t, i) => {
    const got = !!TB.stamps[i];
    const kind = t.kind === 'spot' ? ' spot' : t.kind === 'land' ? '' : ' etc';
    const g = t.kind === 'land' ? `--g:${pack.groups[t.group].color}` : '';
    return `<div class="ps${got ? ' got' : ''}${kind}${here.has(i) ? ' now' : ''}" style="${g}" title="${esc(t.name)}"><i>${got ? '✓' : '?'}</i><span>${esc(t.name.replace(/\(.*\)/, ''))}</span></div>`;
  }).join('');
  return `<div class="pass"><div class="phead"><b>${PUI.region} 여행 수첩</b><span>도장 <em>${n}</em>/${N}</span>${n >= N ? '<strong class="dr">${PUI.region} 박사!</strong>' : ''}</div>
    <div class="pbar"><i style="width:${(n / N * 100).toFixed(1)}%"></i></div>
    <p class="hint">시티투어에서 말이 선 칸마다 도장이 찍혀요. ${N}칸을 다 모으면 ${PUI.region} 박사! 이번 여행에서 들른 곳은 빛나요.</p>
    ${adsOffered() ? '<button type="button" class="pass-ad" data-ad="story">광고 보고 숨은 이야기 듣기</button>' : ''}
    <div class="pgrid">${cells}</div></div>`;
}
function diaryHtml() {
  if (!trip.length) return '';
  return `<div class="diary"><h3>${PUI.region} 여행 일기 <small>${trip.length}곳 · 도장 ${stampCount()}/${N}</small></h3><ol>${trip.map((x) => `<li><b>${esc(pack.tiles[x.tile].name)}</b>${x.story ? ` ${esc(x.story.t)}` : ''}</li>`).join('')}</ol></div>`;
}

// ---------------------------------------------------------------- 튜토리얼: 나 + AI 부린이 둘, 10턴 연습 판
// 첫 세 바퀴 주사위는 정해 둔다(땅 → 명소 → 찬스를 차례로 겪게). 그 뒤로는 처음 겪는 일마다 길잡이가 짧게 알려 준다.
const TUT_TURNS = 10;
const TUT_DICE = [[2, 3], [1, 2], [3, 4], [2, 4], [2, 3], [2, 4], [4, 6]]; // 나 우강면 · AI 대호지면 · AI 순성면 · 나 면천읍성 · AI 아미미술관 · AI 송산면 · 나 찬스
const TUT_CARD = 2; // 첫 찬스는 좋은 일(실치축제)
const TIPS = {
  intro: () => ['동네방네에 온 걸 환영해요!', `주사위를 굴려 ${PUI.region}을 한 바퀴씩 돌며 땅과 명소를 모으는 게임이에요. 이기는 길은 셋이에요.<ul><li>명소 ${pack.tiles.filter((t) => t.kind === 'spot').length}곳 중 <b>${R.WIN_SPOTS}곳</b> 모으기</li><li><b>같은 색 땅 ${pack.winGroups ?? R.WIN_GROUPS}묶음</b> + 신도시 하나</li><li>정해진 턴이 끝났을 때 <b>재산 1등</b></li></ul>이 연습 판은 ${TUT_TURNS}턴이고, 상대는 AI 부린이 둘이에요.`],
  roll: () => ['주사위 굴리기', '<b>주사위 굴리기</b>를 누르면 두 주사위 합만큼 앞으로 가요. 같은 눈(더블)이 나오면 한 번 더! 단, 세 번 연속 더블이면 무인도로 가요.'],
  buyLand: () => ['빈 땅에 왔어요', `다른 사람이 내 땅에 오면 <b>통행료</b>를 받아요. <b>땅만 사기</b>는 돈을 아낄 수 있고, <b>땅+한옥 사기</b>는 지금 바로 한옥을 지어 통행료를 더 받아요. 두 그림에서 통행료와 사고 난 뒤의 잔액을 비교해 보세요.`],
  buySpot: (s) => ['명소에 왔어요', `명소는 ${PUI.region}의 이름난 곳이에요. 값은 ${won(E.buyCost(s,s.pending.tile))}이고, 많이 모을수록 통행료가 올라요(한 곳당 ${won(E.money(S, R.SPOT_TOLL))}). <b>${R.WIN_SPOTS}곳</b>을 모으면 바로 이겨요. 아래 소개 카드도 읽어 보세요.`],
  deed: () => ['땅문서가 생겼어요', '산 땅과 명소는 <b>땅문서 보기</b>에 모여요. 색 묶음·명소 도감을 채워 가고, 세 가지 승리 길 가운데 지금 나에게 유리한 길에 ★이 붙어요.'],
  // 내 명소에 다시 섰을 때는 명소 단계 이름으로 알려 준다(한옥·아파트·신도시는 땅 이야기)
  build: (s) => s?.pending && pack.tiles[s.pending.tile]?.kind === 'spot'
    ? ['내 명소에 다시 왔어요', `내 명소에 다시 서면 명소를 한 단계 키울 수 있어요. ${(pack.tiles[s.pending.tile].stageNames ?? R.SPOT_LEVEL_NAMES).slice(1).join(' → ')} 순서로 통행료가 커져요. 마지막 단계는 출발칸을 한 번 지난 뒤부터 지을 수 있어요.`]
    : ['내 땅에 다시 왔어요', `내 땅에 다시 서면 건물을 한 단계 올릴 수 있어요. ${R.LEVEL_NAMES[1]} → ${R.LEVEL_NAMES[2]} → ${R.LEVEL_NAMES[3]} 순서로 통행료가 훌쩍 커져요. ${R.LEVEL_NAMES[3]}은 출발칸을 한 번 지난 뒤부터 지을 수 있어요.`],
  chance: () => ['찬스 카드', CHARS[0] === 'seondeok' ? SK.SKILLS.seondeok.passiveText : `찬스칸에 서면 카드를 한 장 뽑아요. 16장 가운데 좋은 일과 나쁜 일이 반반이에요. ${PUI.region} 이야기가 들어 있는 카드예요.`],
  salary: () => ['월급날!', `출발을 지나면 월급 ${won(E.regularSalary(S,0))}, 딱 멈추면 두 배인 ${won(2*E.regularSalary(S,0))}을 받아요. 월급날에는 내 땅 하나를 반값에 키울 기회도 와요.`],
  saleOffer: () => ['땅 팔기', '출발을 지날 때 내 땅이나 명소 하나를 다른 사람에게 팔 수 있어요. 값을 정해 내놓으면 다른 사람들이 5초 동안 고민해요. 한 명이 매입을 누르면 그 값에, 둘 이상이 누르면 가장 높은 값을 써낸 사람에게 팔려요.'],
  salaryBuild: () => ['월급날 증축', '월급날에는 내 땅이나 명소 하나를 짓는 값의 반값으로 한 단계 키울 수 있어요. 키운 뒤 ' + won(E.money(S, R.SALARY_BUILD_KEEP)) + '은 남아야 해요. 신도시·랜드마크는 첫 바퀴 뒤부터예요. 노란 단추가 추천이고, 내 땅 어디든 골라도 돼요.'],
  tollPay: () => ['통행료를 냈어요', '남의 땅에 서면 통행료를 내요. 건물이 클수록, 같은 색을 모은 땅일수록 비싸요. 통행료를 낸 뒤 조건이 맞으면 <b>흥정</b>할 수 있어요. 이순신의 거북선이 보호하는 칸은 제외돼요.'],
  tollGet: () => ['통행료를 받았어요!', '남이 내 땅에 서서 통행료를 냈어요. 땅을 많이, 크게 가질수록 가만히 있어도 돈이 들어와요.'],
  trade: () => ['흥정하기', '통행료를 낸 그 땅을 주인에게 사겠다고 값을 불러 볼 수 있어요. 가장 낮은 값은 땅값+건물값이에요. 주인은 팔거나 거절할 수 있고, 더 높은 가격을 한 번 제시할 수도 있어요. 같은 색을 채울 때 쓰면 좋아요.'],
  tradeOwner: () => ['누가 내 땅을 사고 싶대요', '제시된 금액에 바로 팔거나 거절할 수 있어요. 더 받고 싶으면 내가 원하는 판매가를 직접 입력해서 보내세요. 상대가 동의해야 팔려요.'],
  tradeBuyer: () => ['주인이 더 높은 가격에 팔겠대요', '그 값에 살지, 그만둘지 골라요.'],
  island: () => [PUI.islandLabel, `무인도에서는 최대 ${CHARS[0]==='heojun'?R.ISLAND_TURNS-1:R.ISLAND_TURNS}차례 쉬어요. 더블이 나오거나 뱃삯 ${won(E.money(S, R.ISLAND_FARE))}을 내면 바로 나가요. 갇혀 있어도 내 땅 통행료는 받아요.`],
  travel: () => ['여행', CHARS[0]==='jeongho' ? SK.SKILLS.jeongho.passiveText : `여행 칸에 더블로 도착하면 즉시, 보통은 다음 차례에 원하는 칸으로 갈 수 있어요(${won(E.money(S, R.TRAVEL_FEE))}). 사고 싶은 빈 땅으로 가 보세요.`],
  festival: () => [`축제(${PUI.festName})`, '내 땅 한 곳을 골라 축제를 열면 기본 통행료가 2배예요. 세금칸에서 모인 돈도 여기서 받아요.'],
  tax: () => ['세금', CHARS[0]==='sejong' ? SK.SKILLS.sejong.passiveText : pack.taxLand
    ? '세금 칸에서는 가진 땅의 정가와 건물값을 합쳐 10%를 내요. 명소는 증축한 값만 더해요. 모인 세금은 축제 칸에서 받아요.'
    : '세금칸에서는 건물값의 10%를 내요. 모인 세금은 축제칸에 서는 사람이 가져가요.'],
  pickSpot: () => ['명소로 순례', '가고 싶은 명소를 골라요. 빈 명소라면 바로 살 수 있어요.'],
  raise: () => ['돈이 모자라요', '내 땅을 반값에 팔아서 갚아야 해요. 다 팔아도 모자라면 파산이에요.'],
  threat: () => ['승리 경고', '누군가 이기기 직전이면 이렇게 알려 줘요. 그 사람이 노리는 땅을 흥정으로 사 오거나, 노리는 명소를 먼저 사서 막아요.'],
  finale: () => ['막판 대축제', `마지막 ${R.FINALE_TURNS}턴은 기본 통행료가 ${R.FINALE_TOLL}배! 꼴찌는 주사위를 원하는 쪽(홀·짝)으로 조금 더 잘 맞춰요.`],
};
const TIP_COUNT = Object.keys(TIPS).length;
let tut = null; // 튜토리얼 판이면 { seen, quiet }
let coachDone = null;
function coach(key, s) {
  if (!tut || tut.quiet || tut.seen.has(key) || !TIPS[key]) return Promise.resolve();
  tut.seen.add(key);
  const [title, body] = TIPS[key](s);
  const box = $('coach');
  box.innerHTML = `<div class="ch"><small>길잡이 · 배운 것 ${tut.seen.size}/${TIP_COUNT}</small><b>${title}</b></div><div class="cb">${body}</div><div class="btns"><button class="primary" data-coach="ok">알겠어요</button><button class="ghost" data-coach="quiet">설명 그만</button></div>`;
  box.hidden = false;
  box.querySelector('button.primary').focus({ preventScroll: true });
  return new Promise((res) => { coachDone = () => { box.hidden = true; coachDone = null; res(); }; });
}
$('coach').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-coach]');
  if (!b || !coachDone) return;
  if (b.dataset.coach === 'quiet' && tut) tut.quiet = true;
  coachDone();
});
const PEND_TIP = { roll: 'roll', island: 'island', travel: 'travel', build: 'build', saleOffer: 'saleOffer', salaryBuild: 'salaryBuild', tradeOffer: 'trade', tradeOwner: 'tradeOwner', tradeBuyer: 'tradeBuyer', festival: 'festival', pickSpot: 'pickSpot', raise: 'raise' };
function tipForPending(s) {
  const p = s.pending;
  if (p.kind === 'saleOffer') return E.salaryOffer(s, p.actor) ? 'salaryBuild' : null;
  if (p.kind === 'buy') return pack.tiles[p.tile].kind === 'spot' ? 'buySpot' : 'buyLand';
  return PEND_TIP[p.kind];
}
/** 연출이 끝난 뒤: 내 일에 처음 생긴 것을 알려 준다 */
async function tutAfter(next, evs, plan) {
  const g = gen;
  for (const e of evs) {
    if (g !== gen) return;
    if (e.type === 'toll' && isMine(e.seat)) await coach('tollPay');
    else if (e.type === 'toll' && isMine(e.owner)) await coach('tollGet');
    else if (e.type === 'salary' && isMine(e.seat) && evs.some(x=>x.type==='move' && x.seat===e.seat)) await coach('salary');
    else if (e.type === 'chance' && isMine(e.seat)) await coach('chance');
    else if (e.type === 'finale') await coach('finale');
  }
  if (plan && plan.kind === 'arrive' && isMine(plan.seat) && pack.tiles[plan.tile].kind === 'tax') await coach('tax');
  if (plan && plan.kind === 'purchase' && isMine(plan.seat)) await coach('deed');
}

// 실제 이체 시점의 잔액을 쓴다. 월급·매각·캐릭터 기술은 통행료와 따로 계산한다.
async function tollPopup(s, e, demo = false) {
  const money = n => n === 0 ? '0원' : won(n);
  // 이전 버전 방에서 올라온 이벤트는 이체 직후의 잔액으로 복원한다.
  const payer = e.before?.payer ?? s.players[e.seat].cash + e.amount;
  const owner = e.before?.owner ?? s.players[e.owner].cash - e.amount;
  const card = (k, before, paying) => {
    const portrait = paying ? `<img src="img/${CHARS[k]}-surprise.webp" alt="">`
      : `<i class="face" style="background-image:url(img/${CHARS[k]}-cheer.webp)"></i>`;
    const after = before + (paying ? -e.amount : e.amount);
    return `<div class="tp ${paying ? 'pay' : 'get'}" style="--c:${colorOf(k)}">
      <span class="ph">${portrait}</span>
      <b class="tname">${esc(s.players[k].name)}${isMine(k) ? ' <small>나</small>' : ''}</b>
      <span class="trole">${paying ? '내는 사람' : '받는 사람'}</span>
      <div class="tledger">
        <div class="tbefore"><small>보유액</small><span>${money(before)}</span></div>
        <div class="tchange">${paying ? '−' : '+'} ${money(e.amount)}</div>
        <div class="tafter"><small>잔액</small><strong>${money(after)}</strong></div>
      </div>
    </div>`;
  };
  const note = e.liquidation != null
    ? '파산 정산 · ' + (e.liquidation ? '땅 매각액 ' + money(e.liquidation) + ' 포함' : '남은 현금 전액 지급')
    : e.coupon ? '반값 쿠폰 적용' : '';
  const el = document.createElement('div');
  el.id = 'tollPop';
  el.setAttribute('role', 'status');
  el.innerHTML = `<div class="tbox">
    <h4>${esc(pack.tiles[e.tile].name)} 통행료</h4>
    <div class="trow">${card(e.seat, payer, true)}
      <div class="tmid"><b>${money(e.amount)}</b>
        <svg viewBox="0 0 120 24" aria-hidden="true"><path fill="currentColor" d="M0 10H96L92 1 120 12 92 23 96 14H0Z"/></svg>
        <i class="coin"></i><i class="coin"></i><i class="coin"></i>
      </div>${card(e.owner, owner, false)}
    </div>${note ? `<p>${note}</p>` : ''}
  </div>`;
  stage.appendChild(el);
  const reduce = reduceMotion();
  if (!reduce) {
    el.querySelector('.tbox').animate([{opacity:0,transform:'scale(.94)'},{opacity:1,transform:'scale(1)'}],
      {duration:210,easing:'ease-out'});
    const reach=Math.min(60,el.querySelector('.tmid').clientWidth/2-10);
    el.querySelectorAll('.coin').forEach((c,i)=>{
      const flight=c.animate([
        {opacity:0,transform:`translate(-${reach}px,0) scale(.6)`},
        {opacity:1,transform:`translate(-${reach*.45}px,-21px)`,offset:.35},
        {opacity:1,transform:`translate(${reach*.45}px,-17px)`,offset:.75},
        {opacity:0,transform:`translate(${reach}px,0) scale(.8)`},
      ],{duration:570,delay:300+i*125,easing:'ease-in-out',fill:'backwards'});
      if(i===0)cues.fx(c,'coin',1,.8,{run:flight,at:350});
    });
    el.querySelectorAll('.tafter strong').forEach((balance,i)=>balance.animate([
      {transform:'scale(1)'},{transform:'scale(1.12)'},{transform:'scale(1)'}
    ],{duration:350,delay:i ? 820 : 230,easing:'ease-out'}));
  }
  if(reduce)cues.fx(el,'coin',1,.8);
  if (demo) return;
  await sleep(D(note ? 2600 : 2300));
  if (!reduce && el.isConnected) await el.animate([{opacity:1},{opacity:0}],{duration:160,fill:'forwards'}).finished.catch(()=>{});
  el.remove();
}

// ---------------------------------------------------------------- 찬스 결과 팝업: 카드를 뽑은 뒤 실제로 무엇이 바뀌었는지(돈·이동·건물·권리) 한눈에
// 엔진 상태를 카드 뽑기 앞(prev)과 이 행동 뒤(next)로 비교해 만든다. 카드 번호별 문구를 따로 외우지 않아 어느 판(당진·충남)에서도 맞다.
function chanceOutcome(prev, next, e, evs) {
  const at = evs.indexOf(e), after = evs.slice(at + 1), seat = e.seat;
  const nm = (k) => `${esc(next.players[k].name)}${isMine(k) ? '<small>나</small>' : ''}`;
  const tn = (i) => esc(pack.tiles[i].name);
  const rows = []; // { ic, html }
  // 이동
  for (const m of after.filter((x) => x.type === 'move' && x.seat === seat)) {
    const n = pack.tiles.length, back = m.back ? (m.from - m.to + n) % n : 0;
    rows.push({ ic: '🚶', html: back ? `뒤로 <b>${back}칸</b> → <b>${tn(m.to)}</b>` : `<b>${tn(m.to)}</b>${uro(pack.tiles[m.to].name).slice(pack.tiles[m.to].name.length)} 이동` });
  }
  for (const x of after.filter((x) => x.type === 'salary')) rows.push({ ic: '🎉', html: `${x.exact ? '출발 도착! 월급 두 배' : '출발을 지나 월급'} <b class="p">+${won(x.amount)}</b>` });
  // 건물이 낮아진 칸 (태풍)
  next.owners.forEach((o, i) => {
    const q = prev.owners[i];
    if (o && q && o.owner === q.owner && o.level < q.level) rows.push({ ic: '🌀', html: `${nm(o.owner)} <b>${tn(i)}</b>: ${esc(E.levelName(next, i, q.level))} → <b class="m">${esc(E.levelName(next, i, o.level))}</b>` });
  });
  // 권리·벌칙
  const a = prev.players[seat], b = next.players[seat];
  if (b.ticket && !a.ticket) rows.push({ ic: '🎫', html: '<b>무인도 탈출권</b>을 받았어요. 무인도에 가면 바로 나올 수 있어요.' });
  if (b.coupon && !a.coupon) rows.push({ ic: '🎟️', html: '<b>통행료 반값 쿠폰</b>을 받았어요. 다음 통행료를 반만 내요.' });
  if (b.skip > a.skip) rows.push({ ic: '💤', html: `<b>${b.skip}차례</b> 쉬어요.` });
  if (b.oneDie && !a.oneDie) rows.push({ ic: '🎲', html: '다음 차례엔 <b>주사위 하나</b>만 굴려요.' });
  if (b.island > a.island) rows.push({ ic: '🏝️', html: `<b>무인도</b>에 갇혔어요 (${b.island}차례).` });
  // 돈: 카드를 뽑기 전(출발 월급까지 받은 뒤)과 비교한 사람별 변화
  const before = prev.players.map((p) => p.cash);
  for (const x of evs.slice(0, at)) {
    if (x.type === 'salary' || x.type === 'taxPool' || x.type === 'sell') before[x.seat] += x.amount;
    else if (x.type === 'pay') before[x.seat] -= x.amount;
    else if (x.type === 'toll') { before[x.seat] -= x.amount; before[x.owner] += x.amount; }
  }
  const money = next.players.map((p, k) => ({ k, d: p.cash - before[k] })).filter((x) => x.d !== 0 && (next.players[x.k].alive || x.k === seat));
  const pays = after.filter((x) => x.type === 'pay' && x.seat === seat);
  if (pays.length) rows.push({ ic: '🧾', html: `${pays[0].to === 'pool' ? '세금' : '은행에'} <b class="m">${won(pays.reduce((t, x) => t + x.amount, 0))}</b> 냈어요` });
  for (const x of after.filter((x) => x.type === 'toll')) rows.push({ ic: '💸', html: `${nm(x.seat)} → ${nm(x.owner)} 통행료 <b class="m">${won(x.amount)}</b>` });
  // 엔진이 남긴 설명 중 '못 했다'는 말 (가진 땅이 없어 축제를 못 연다 등)
  const li = next.log.map((t) => t.startsWith('찬스!')).lastIndexOf(true);
  if (li >= 0) for (const t of next.log.slice(li + 1)) if (/없어|모자라/.test(t)) rows.push({ ic: '⚠️', html: esc(t) });
  if (after.some((x) => x.type === 'bankrupt')) rows.push({ ic: '💥', html: `${nm(seat)} <b class="m">파산</b>` });
  // 이어서 고를 것
  const pend = next.pending && next.pending.actor === seat ? next.pending.kind : '';
  if (pend === 'pickSpot') rows.push({ ic: '👉', html: '이제 <b>가고 싶은 명소</b>를 골라요.' });
  if (pend === 'festival') rows.push({ ic: '👉', html: '이제 <b>축제를 열 내 땅</b>을 골라요.' });
  if (!rows.length && !money.length) rows.push({ ic: '·', html: '이번엔 달라진 게 없어요.' });
  return { rows, money };
}
async function chancePopup(prev, next, e, evs) {
  const c = pack.chance.find((x) => x.id === e.card);
  if (!c) return;
  const { rows, money } = chanceOutcome(prev, next, e, evs);
  const who = esc(next.players[e.seat].name);
  if (speed >= 4) { // 빠른 진행: 한 줄 자막만
    const m = money.map((x) => `${esc(next.players[x.k].name)} ${x.d > 0 ? '+' : '−'}${won(Math.abs(x.d))}`).join(', ');
    caption(`찬스 · ${esc(c.title)}${m ? ` · ${m}` : ''}`, D(1600));
    return;
  }
  const el = document.createElement('div');
  el.id = 'chancePop';
  el.setAttribute('role', 'status');
  el.style.setProperty('--c', colorOf(e.seat));
  const moneyHtml = money.length ? `<div class="cmoney">${money.map((x) => `<span style="--c:${colorOf(x.k)}"><i>${esc(next.players[x.k].name)}${isMine(x.k) ? '<small>나</small>' : ''}</i><b class="${x.d > 0 ? 'p' : 'm'}">${x.d > 0 ? '+' : '−'}${won(Math.abs(x.d))}</b></span>`).join('')}</div>` : '';
  el.innerHTML = `<div class="cbox${c.good ? '' : ' bad'}"><div class="chead"><small>찬스 카드 · ${who}님</small><h4>${esc(c.title)}</h4><p>${esc(c.effect)}</p></div>
    <h5>이렇게 됐어요</h5>${moneyHtml}<ul>${rows.map((r) => `<li><i>${r.ic}</i><span>${r.html}</span></li>`).join('')}</ul><em>눌러서 닫기</em></div>`;
  stage.appendChild(el);
  const reduce = reduceMotion();
  const box = el.querySelector('.cbox');
  const appear=box.animate([{ opacity: 0, transform: 'translate(-50%,-50%) scale(.75)' }, { opacity: 1, transform: 'translate(-50%,-50%) scale(1.03)', offset: 0.7 }, { opacity: 1, transform: 'translate(-50%,-50%) scale(1)' }], { duration: reduce ? 120 : 320, easing: 'ease-out', fill: 'backwards' });
  if (!reduce) el.querySelectorAll('li, .cmoney span').forEach((li, i) => li.animate([{ opacity: 0, transform: 'translateY(6px)' }, { opacity: 1, transform: 'none' }], { duration: 260, delay: 220 + i * 140, fill: 'backwards' }));
  cues.fx(box,c.good?'coin':'bankrupt',1,.6,{run:appear,at:reduce?45:240});
  // 읽을 틈: 줄 수만큼 길게. 누르면 바로 닫힌다
  let done;
  const closed = new Promise((r) => { done = r; });
  el.addEventListener('click', () => done(), { once: true });
  await Promise.race([sleep(Math.max(2200, D(2200)) + (rows.length + money.length) * 450), closed]);
  await el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, fill: 'forwards' }).finished.catch(() => {});
  el.remove();
}

// ---------------------------------------------------------------- 내 차례 알림: 화면을 살짝 어둡게 덮는 팝업 (기쁜 자세 캐릭터 + 딩동 + 휴대폰 진동)
// 2.2초 뒤 저절로 닫히고, 아무 데나 누르면 바로 닫힌다
// 차례 알림과 실제 선택을 한 창에 담아 두 번 닫지 않아도 된다.
let bannerTurn = '';
function myTurnStart(actor) {
  const tk = `${S.round}:${actor}`;
  if (tk === bannerTurn || speed >= 4) return;
  bannerTurn = tk;
  const node=$('choiceDialog');
  const seq=S.seq;
  const frame={current:()=>choices.visible() && bannerTurn===tk && S.seq===seq};
  cues.fx(node,'myturn',1,1,frame);
  void cues.after(node,()=>{try { navigator.vibrate?.([120,60,120]); } catch { /* */ }},frame);
}

// ---------------------------------------------------------------- 진행
async function loop() {
  const my = gen;
  if (running) return;
  running = true;
  try {
    await firstPaint;
    if (my !== gen) return;
    let n = 0;
    if (seasonIntro && S && S.round === 1) { seasonIntro = false; await showSeason(S.round, seasonNow); }
    if (tut) await coach('intro');
    while (my === gen && S && !S.winner && S.pending) {
      if(visit && complete(S))break;
      const actor = S.pending.actor;
      let action;
      if (saleOpen(S)) {
        action = await saleRound(my);
        if (my !== gen) break;
      } else if (isMine(actor)) {
        if (tut) { await coach(tipForPending(S), S); if (my !== gen) break; }
        action = await askHuman();
        if (my !== gen) break;
        await shown(); // 고른 창이 닫히는 것이 먼저 보여야 눌린 줄 안다. 셈과 연출은 그다음 장면부터
        if (my !== gen) break;
      } else if(visit){
        action=await visit.step(S);
        await untilResumed();
        if(my!==gen)break;
      } else {
        actSet(`<p class="muted">${esc(S.players[actor].name)}님(AI)이 생각 중…</p>`);
        const rolling = S.pending.kind === 'roll';
        await sleep(playing() ? playMs(rolling ? 220 : 320) : D(rolling ? 350 : 500));
        if (my !== gen) break;
        action = botAction(S, actor, S.players[actor].botLevel ?? cfg.aiLevel);
      }
      const ok = await apply(actor, action, my);
      if (!ok) break;
      n += 1;
      window.__dn.actions = (window.__dn.actions || 0) + 1;
    }
    if(my===gen && visit && complete(S)){
      window.__dn.finished=true;
      await visit.finish(S);
    }else if (my === gen && S && S.winner) showWin(S);
  } finally {
    if (my === gen) running = false;
  }
}
/** 진짜로 하는 판인가. 튜토리얼·시티투어·검수용 판에서는 포인트도 명소도 모으지 않는다 */
const counts = () => !tut && mode === 'direct' && (!!room || !seededGame);
const found = []; // 이번 판에서 컬렉션에 처음 넣은 명소
/** 이 기기의 사람이 산 명소를 컬렉션에 적는다(칸에서 산 것과 흥정으로 산 것) */
function gather(seat, tile) {
  const { kind, name } = pack.tiles[tile];
  if (counts() && kind === 'spot' && humans.has(seat) && collect(pack.id, name)) found.push(name);
}
// Each connected player receives their own rank. A shared wallet (hot seat
// or classroom display) receives the highest human result exactly once.
let gameId = '';
function finishGain(s) {
  if (!counts()) return '';
  const classScreen = room?.mode === 'tv' && room.mySeat() === null;
  const ranks = finishRanks(s);
  const seats = ranks.map((_,k)=>k).filter(k=>!s.players[k].bot && (classScreen || humans.has(k)));
  if (!seats.length) return '';
  const place = Math.min(...seats.map(k=>ranks[k]));
  const people = s.players.filter(p=>!p.bot).length;
  const { gained, points } = claimFinish(room ? roomReceipt(s) : gameId, people, place);
  const w = wallet(), bonus = bonusOf(w.home);
  const next = PLACES.some(p=>stateOf(w, p.id) === 'ready');
  const share = classScreen ? '우리 반 최고 순위' : seats.length > 1 ? '이 기기 최고 순위' : '내 순위';
  const joint = ranks.filter(rank=>rank===place).length>1 ? '공동 ' : '';
  const rows = ranks.map((rank,k)=>({rank,k})).sort((a,b)=>a.rank-b.rank).map(({rank,k})=>{
    const p=s.players[k];
    return `<li class="${seats.includes(k)?'local':''}"><strong>${rank}위</strong><span>${esc(p.name)}${p.bot?' (AI)':''}</span><span>${p.alive?won(E.assets(s,k)):'파산'}</span></li>`;
  }).join('');
  return `<ol class="finish-ranks" aria-label="최종 순위와 재산">${rows}</ol>
    <div class="gain" role="status"><span>${share} · ${joint}${place}위</span>
      <b>${gained ? `+${gained} 포인트` : '이미 받은 판이에요'}</b>
      <span>${gained && bonus ? `작은 도시 보너스 +${bonus} 포함 · ` : ''}모은 포인트 ${points}</span></div>
    ${next ? '<button type="button" id="openCities">새 도시 열러 가기</button> ' : ''}`;
}
function showWin(s) {
  prices.close();
  book.close();
  const reason = { bankrupt: '다른 사람이 모두 파산', monopoly: `같은 색 땅 ${E.winGroups(s)}묶음 독점 + 그 안에 신도시`, spots: `명소 ${R.WIN_SPOTS}곳`, turns: '정해진 턴이 끝나 재산이 가장 많음' }[s.winner.reason];
  const names = s.winner.seats.map((k) => s.players[k].name).join(', ');
  $('win').innerHTML = `<div class="box"><small>${tut ? '연 습 끝' : '대 국 종 료'}</small><h2>${esc(names)}님 승리</h2><p>${esc(reason)} · ${s.round}번째 턴</p>${tut ? `<p class="tutend">튜토리얼을 마쳤어요! 이제 처음 화면에서 <b>시작하기</b>로 진짜 판을 해 보세요. 길잡이 설명 ${tut.seen.size}/${TIP_COUNT}개를 봤어요.</p><button id="toHome">처음 화면</button> ` : ''}${finishGain(s)}${found.length ? `<p class="gain found"><b>명소 컬렉션에 ${found.length}곳을 새로 모았어요</b><span>${found.map(esc).join(', ')}</span></p>` : ''}${tourOn() ? diaryHtml() : ''}<button class="primary" id="again">${tut ? '한 판 더 연습' : tourOn() ? '다시 시티투어' : '새 게임'}</button>${adsOffered() && !room ? '<button type="button" id="winCheer">무료 플레이 응원 보기</button>' : ''}</div>`;
  $('win').hidden = false;
  if (!tut && !tourOn()) globalThis.dispatchEvent?.(new Event('bichum:finish'));
  $('win').classList.toggle('withDiary', tourOn() && trip.length > 0);
  if ($('openCities')) $('openCities').onclick = () => { $('win').hidden = true; $('homeBtn').click(); };
  if (tut) $('toHome').onclick = () => { $('win').hidden = true; $('homeBtn').click(); };
  if (room) { $('again').textContent = '처음 화면'; $('again').onclick = () => { $('win').hidden = true; $('homeBtn').click(); }; }
  else $('again').onclick = async () => {
    if (!(await beforeNewGame({ room: false, solo: !tourOn() && mode === 'direct' && humans.size === 1, practice: !!tut || seededGame }))) return;
    $('win').hidden = true; newGame();
  };
  if ($('winCheer')) $('winCheer').onclick = () => { void offerCheer(); };
  actSet('<p class="muted">판이 끝났어요.</p>');
  if (!room && !tut && !seededGame && mode === 'direct' && humans.size === 1) onSoloFinished({ room: false, solo: true });
  // 평점 요청용: 혼자 하기와 온라인 방을 끝까지 마친 판만 센다(튜토리얼·검수 판·시티투어 제외, 시티투어는 tour-view 에서 센다)
  if (!tut && !seededGame && (room || (mode === 'direct' && humans.size === 1))) noteReviewFinished();
  window.__dn.finished = true;
}
function reset(seed,watch=false,restored=null) {
  clearInterstitialDue();
  savedClock = null;
  seededGame = seed != null || mode === 'tutorial';
  gameId = `${Date.now().toString(36)}-${newSeed().toString(36)}`;
  book.close();
  prices.close();
  stopTour();
  if(watch && tourOn()){
    visit=createTour({
      region:PUI.region,pack,promo:qs.get('promo')==='1',sleep,actSet,setHtml,say:talk,fast:()=>speed>=4,paused:()=>paused,
      model:(tile,level)=>city?.slots[tile]?.path(level),portrait:id=>pawnImage(id,'front'),
      diary:diaryHtml,replay:async()=>{ if (await beforeNewGame({ room: !!room, solo: true, practice: qs.get('promo')==='1' })) newGame(); },home:()=>$('homeBtn').click(),
      playLabel:()=>isOpen(pack.id)?'내가 직접 해볼래!':'이 도시 열러 가기',
      play:async()=>{
        if(!isOpen(pack.id)){$('homeBtn').click();return}
        if(!(await beforeNewGame({ room: !!room, solo: (cfg.seats.includes('human') ? cfg.seats : ['human','ai','ai','ai']).filter(k=>k==='human').length === 1 })))return;
        const seats=cfg.seats.includes('human')?cfg.seats:['human','ai','ai','ai'];
        window.__dn.start('direct',{seats});
      },
    });
    seed=visit.seed;
    seededGame=true; // 정해 둔 네 코스는 주사위와 찬스도 씨앗에서 뽑아야 명소를 빠짐없이 돈다
  }
  stage.querySelector('.workshop-play')?.oncancel?.();
  mineSeatPick = null;
  gen += 1; running = false;
  dropSale();
  if (humanResolve) finishChoice(null);
  $('win').hidden = true;
  $('dicefx').replaceChildren(); clearPop();
  stage.querySelectorAll('.payday,.deed,.moment,#tollPop').forEach(el=>el.remove());
  cheers.reset();
  ents.replaceChildren(...cornerTops.values()); $('fxl').innerHTML = ''; pieces.clear(); city?.reset(); lettering?.update(); hideDock(); caption('');
  threatSeen = new Set(); document.body.classList.remove('finale'); setPaused(false); audio.stopVoice(); // 지난 판 음성이 새 판에 이어지지 않게
  if (coachDone) coachDone();
  bannerTurn = ''; turnHold = null;
  trip = [];
  { const tb = document.querySelector('#tabs [data-pg="pgMine"]'), h2 = document.querySelector('#pgMine .sec'); const on = mode === 'auto'; if (tb) tb.textContent = on ? '여행 수첩' : '땅문서 보기'; if (h2) h2.textContent = on ? '여 행 수 첩' : '땅 문 서'; }
  const tutMode = mode === 'tutorial';
  tut = tutMode ? { seen: new Set(), quiet: false } : null;
  camZ = null; camApply(0); pulseTile = null; lastDice = null; lastDbl = '';
  // 시티투어는 AI 넷, 직접 하기는 홈 화면 설정대로 (빈자리는 빼고 앞으로 당긴다)
  const live = mode === 'direct' ? cfg.seats.map((kind, i) => ({ kind, i })).filter((x) => x.kind !== 'off')
    : tutMode ? [{ kind: 'human', i: 0 }, { kind: 'ai', i: 1 }, { kind: 'ai', i: 2 }]
    : [0, 1, 2, 3].map((i) => ({ kind: 'ai', i }));
  while (live.length < 2) live.push({ kind: 'ai', i: -1 });
  humans.clear(); found.length = 0;
  CHARS = visit ? [...cast] : resolveChars(live.map((x) => (mode !== 'auto' && x.kind === 'human' ? cfg.chars?.[x.i] : null) ?? null), live.map((x) => x.kind === 'human'));
  const seats = live.map(({ kind, i }, k) => {
    if (kind === 'human') humans.add(k);
    return { id: `p${k}`, name: kind === 'human' ? (cfg.names[i] || NAMES[k]) : (charById(CHARS[k])?.name ?? NAMES[k]), bot: kind !== 'human', char: CHARS[k], ...(kind !== 'human' ? { botLevel: visit ? 4 : tutMode ? 1 : cfg.aiLevel } : {}) };
  });
  S = E.createGame(seats, { pack: pack.id, seed: seed ?? newSeed(), turnLimit: mode === 'direct' ? cfg.turnLimit : tutMode ? TUT_TURNS : 20 });
  if (restored) {
    S = restored.state;
    gameId = restored.id;
    found.push(...restored.found);
    savedClock = {seq:S.seq, left:restored.left, draft:restored.draft};
    CHARS = S.players.map(p => p.char);
    humans.clear();
    S.players.forEach((p,i) => { if (!p.bot) humans.add(i); });
  }
  visit?.feature(S);
  if (tutMode) { S = E.stackDeck(S, TUT_CARD); S.forced = TUT_DICE.map((d) => [...d]); S.turnLimit = TUT_TURNS; } // 엔진은 15·20·30턴만 받아서 연습 판 턴 수는 따로 넣는다
  view.pos = S.players.map((p) => p.pos); view.moving.clear(); view.pawnXY = S.players.map(() => null);
  applySeason(seasonOf(S.round)); seasonIntro = !restored;
  makePawns(); layoutPawns(S, false); drawMarks(S); renderSide(S); syncAmbient(S); refreshTileLife();
  if (restored) void syncPieces(S);
  window.__dn.state = () => S; window.__dn.finished = false; window.__dn.actions = 0;
}
function newGame(seed) { leaveRoom(); reset(seed,true); loop(); }

// ---------------------------------------------------------------- 온라인 방: 판은 방장 기기의 심판이 굴리고, 이 화면은 받은 판을 차례로 연출한다
function leaveRoom() {
  clock.stop();
  prices.close();
  choices.close();
  book.close();
  if (roomUnwatch) roomUnwatch();
  roomUnwatch = null;
  stopMonitor?.(); stopMonitor = null;
  if (room) forgetRoom(room.code);
  if (room) { try { room.leave(); } catch (e) { errors.push(String(e)); } }
  room = null; roomQueue = []; roomWake = null;
}
function wakeRoom() { if (roomWake) { const w = roomWake; roomWake = null; w(); } }
function startRoom(r) {
  clearInterstitialDue();
  stopMonitor?.();
  wakeRoom();
  if (humanResolve) finishChoice(null);
  clock.stop();
  choices.close();
  bannerTurn = '';
  book.close();
  prices.close();
  stopTour();
  if (roomUnwatch) roomUnwatch();
  dropSale();
  gen += 1; running = false; humanResolve = null;
  const my = gen;
  room = r; roomQueue = []; savedClock = null;
  $('win').hidden = true;
  $('dicefx').replaceChildren(); clearPop();
  stage.querySelectorAll('.moment').forEach(el=>el.remove()); cheers.reset();
  ents.replaceChildren(...cornerTops.values()); $('fxl').innerHTML = ''; pieces.clear(); city?.reset(); lettering?.update(); hideDock(); caption('');
  threatSeen = new Set(); document.body.classList.remove('finale'); setPaused(false);
  if (coachDone) coachDone();
  const tutMode = mode === 'tutorial';
  tut = tutMode ? { seen: new Set(), quiet: false } : null;
  camZ = null; camApply(0); pulseTile = null; lastDice = null; lastDbl = '';
  S = r.state();
  CHARS = resolveChars(S.players.map((p) => p.char), S.players.map((p) => !p.bot));
  humans.clear(); found.length = 0;
  const me = r.mySeat();
  if (me !== null && me !== undefined) humans.add(me);
  view.pos = S.players.map((p) => p.pos); view.moving.clear(); view.pawnXY = S.players.map(() => null);
  applySeason(seasonOf(S.round));
  makePawns(); layoutPawns(S, false); drawMarks(S); renderSide(S); syncAmbient(S); void syncPieces(S);
  window.__dn.state = () => S; window.__dn.finished = false; window.__dn.room = r;
  syncPause();
  roomUnwatch = r.watch(() => {
    syncPause();
    const st = r.state();
    if (!st) return;
    const last = roomQueue.length ? roomQueue[roomQueue.length - 1] : S;
    if (st.seq > last.seq) {
      roomArrived.set(st.seq, performance.now());
      roomQueue.push(st);
      if (humanResolve) finishChoice(null); // 시간이 다 돼 자동으로 넘어간 경우
    }
    wakeRoom(); // 새 판이 없어도: 모두의 연출이 끝났다는 소식(턴 맞추기)일 수 있다
  });
  stopMonitor = monitorRoom(r, next => {
    if (my === gen) startRoom(next);
    else next.detach?.();
  }, () => { if (my === gen) $('homeBtn').click(); });
  void roomLoop(my);
}
let saleReplied = -1; // 이미 답한 땅 팔기 판 번호
async function roomLoop(my) {
  // Watch the room immediately, but signal readiness only once the board is visible.
  await firstPaint;
  while (my === gen && room) {
    if (paused) { await untilResumed(); continue; }
    if (roomQueue.length) {
      const next = roomQueue.shift();
      $('pauseQuestion').close();
      const prev = S; S = next;
      // 판이 많이 밀렸을 때만 그 판 연출을 빨리 넘기고, 끝나면 꼭 보통 빠르기로 돌린다
      // (예전에는 4배속으로 바꾼 채 돌려놓지 않아 "갑자기 빠르게 진행되는" 버그가 있었다)
      // 따라잡기: 이 판을 받은 지 한참 됐거나(이 기기가 느려 밀림) 다른 화면들은 이미 다음으로 넘어갔으면 빠르게 넘긴다.
      // 연출은 건너뛰어도 판의 상태는 같으므로, 느린 기기도 다른 사람과 같은 순간에 같은 판을 본다.
      const lagMs = performance.now() - (roomArrived.get(next.seq) ?? performance.now());
      roomArrived.delete(next.seq);
      const behind = lagMs > 2500 || (room.isGo(next.seq) && lagMs > 800);
      speed = roomQueue.length > 2 || behind ? 4 : baseSpeed;
      try { await playEvents(prev, next, my); } finally { speed = baseSpeed; }
      if (my !== gen) return;
      // 건너뛴 판이 있어도 말 자리·소유를 받은 판과 맞춘다
      view.pos = S.players.map((p) => p.pos); layoutPawns(S, true); drawMarks(S, pulseTile); renderSide(S); syncAmbient(S); void syncPieces(S);
      continue;
    }
    if (S.winner) { showWin(S); return; }
    // 턴 맞추기: 이 화면의 연출이 끝났다고 알리고, 가장 늦은 화면까지 끝나야 다음 차례로 간다
    room.ready(S.seq);
    if (S.pending && saleOpen(S)) {
      const me = room.mySeat(), mine = me !== null && S.pending.buyers.includes(me) && saleReplied !== S.seq;
      if (mine && room.isGo(S.seq)) {
        const seq = S.seq, bid = S.pending.kind === 'saleBid';
        const v = bid ? await askBid(me, false, my) : await askSale([me], my);
        if (my !== gen) return;
        saleReplied = seq;
        if (v !== null) room.send(bid ? { type: 'saleBid', price: v } : { type: 'saleWant', yes: v.length > 0 });
      }
      actSet(`<p class="muted">${esc(pack.tiles[S.pending.tile].name)} 매입을 기다리고 있어요…</p>`);
      if (!roomQueue.length) await new Promise((res) => { roomWake = res; });
      continue;
    }
    if (S.pending && isMine(S.pending.actor) && !room.isGo(S.seq)) {
      actSet('<p class="muted">다른 사람 화면이 끝나길 기다려요…</p>');
      await new Promise((res) => { roomWake = res; });
      continue;
    }
    if (S.pending && isMine(S.pending.actor)) {
      const a = await askHuman();
      if (my !== gen) return;
      if (a) {
        const err = room.send(a);
        if (err) { errors.push(err); continue; }
        actSet('<p class="muted">…</p>');
      }
      if (!roomQueue.length) await new Promise((res) => { roomWake = res; });
      continue;
    }
    const who = S.pending ? S.players[S.pending.actor] : null;
    const away = who && room.away().includes(S.pending.actor);
    actSet(who ? `<p class="muted">${esc(who.name)}님 ${away ? '연결 끊김 · AI가 이동만 해요' : '차례예요…'}</p>` : '');
    await new Promise((res) => { roomWake = res; });
  }
}

// ---------------------------------------------------------------- 장면 바로 보기 (발표용 지름길: 기다리는 바퀴만 건너뛰고 사고·짓는 건 규칙 엔진으로)
async function runScene(name) {
  const keepMode = mode;
  reset(7);
  const my = gen;
  await firstPaint;
  if(my!==gen)return;
  const go = async (seat, pend, action) => {
    S.turn = seat; S.pending = { ...pend, actor: seat };
    return apply(seat, action, my);
  };
  const rollTo = async (seat, from, dice) => { S.players[seat].pos = from; view.pos[seat] = from; layoutPawns(S, false); S.forced = [dice]; return go(seat, { kind: 'roll' }, { type: 'roll' }); };
  window.__dn.rollToFn = rollTo;
  const pause = (ms) => sleep(D(ms));
  actSet('<p class="muted">장면 보기 중… (메뉴에서 새 게임을 고르면 다시 시작해요)</p>');
  if(name==='workshop' && board36){
    await boardReady;
    if(my!==gen)return;
    window.__dn.sceneDone=null;
    const lot=pack.tiles.findIndex((t,i)=>i>=28 && t.kind==='land');
    const focus = { gongju: '무령왕릉', boryeong: '대천해수욕장', asan: '외암민속마을', nonsan: '관촉사', gyeryong: '사계고택', samcheok: '죽서루', busan: '해운대해수욕장', gyeongju: '불국사', cheonan: '천안호두과자', seoul: '남산서울타워', daejeon: '성심당', seosan: '해미읍성', suncheon: '송광사' }[pack.id];
    const spot=pack.tiles.findIndex((t,i)=>focus ? t.name===focus : i>=28 && t.kind==='spot');
    actSet('<div class="plan"><b>도시의 성장</b><span>주거지와 명소의 건축 과정을 살펴보세요.</span></div>');
    const replay=()=>{
      actSet('<div class="btns"><button class="primary" id="rebuild">다시 보기</button><button id="tryRoll">홀짝 도전</button></div>');
      $('rebuild').onclick=()=>runScene('workshop');
      $('tryRoll').onclick=()=>{const url=new URL(location.href);url.searchParams.delete('scene');url.searchParams.set('mode','direct');url.searchParams.set('construction','on');location.assign(url)};
    };
    const start=document.createElement('button');
    start.className='workshop-play';
    start.innerHTML='<i class="crest"></i><small>'+PUI.region+' · 도시의 성장</small><b>건축 시안 보기</b><span>한옥 · 복도식 아파트 · 신도시 · 랜드마크</span>';
    stage.appendChild(start);
    await new Promise(resolve=>{start.onclick=resolve;start.oncancel=resolve});
    start.remove();
    if(my!==gen)return;
    for(const i of [lot,spot]){
      if(my!==gen)return;
      const land=i===lot;
      if(!city?.slots[i])continue;
      S.owners[i]={owner:0,level:0};
      await syncPieces(S,{[i]:'swap'});
      if(my!==gen)return;
      camZ={tile:i,k:3.7};await moveCamera(620);
      for(let level=1;level<=3;level++){
        if(my!==gen)return;
        const stages=land?R.LEVEL_NAMES:pack.tiles[i].stageNames ?? R.SPOT_LEVEL_NAMES;
        const name=stages[level];
        actSet(`<div class="plan"><span>${land?'주거지':'명소'} · ${level}단계</span><b>${esc(pack.tiles[i].name)}</b>
          <div>${stages.slice(1).map((v,k)=>`<span class="${k+1===level?'current':k<level?'done':''}">${esc(v)}</span>`).join('')}</div></div>`);
        caption(esc(pack.tiles[i].name)+' · <em>'+esc(name)+'</em>');
        S.owners[i].level=level;
        await syncPieces(S,{[i]:'construct'});
        if(my!==gen)return;
        renderSide(S);
        await sleep(760);
      }
    }
    if(my!==gen)return;
    caption('');await zoomOut();if(my!==gen)return;
    replay();
  } else if (name === 'toll') {
    await boardReady;
    if(my!==gen)return;
    // 샘플 판도 규칙 엔진을 거쳐 정산한다. 결과는 다음 장면을 고를 때까지 유지한다.
    const tile=pack.tiles.findIndex((t,i)=>i>=5 && t.kind==='land');
    S.owners[tile]={owner:1,level:3};
    S.players[0].pos=tile-5;
    S.forced=[[2,3]];
    const result=E.act(S,0,{type:'roll'});
    if(!result.ok)return;
    S=result.state;
    const paid=S.events.find(e=>e.type==='toll');
    if(!paid)return;
    view.pos[0]=tile;
    await syncPieces(S,{[tile]:'swap'});
    if(my!==gen)return;
    layoutPawns(S,false);renderSide(S);drawMarks(S);
    actSet('<div class="btns"><button class="primary" id="tollReplay">통행료 다시 보기</button></div>');
    $('tollReplay').onclick=()=>runScene('toll');
    await tollPopup(S,paid,true);
  } else if (name === 'arrival' && board36) {
    await boardReady;
    for (const tile of pack.id==='dangjin' ? [12,13,8] : [11,13,35]) {
      if (my !== gen) return;
      await arriveFx(S, tile);
      if (my !== gen) return;
      await zoomOut();
    }
  } else if (name === 'island') {
    await boardReady;
    if(my!==gen)return;
    await rollTo(0,I_ISLAND-3,[1,2]);
    for (const dice of [[2,3],[1,1]]) {
      if(my!==gen)return;
      S.forced=[dice];
      await go(0,{kind:'island'},{type:'roll'});
    }
  } else if (name === 'payday' && board36) {
    await boardReady;
    if (my !== gen) return;
    await rollTo(0, N - 3, [1,2]);
  } else if (name === 'salary' && board36) {
    await boardReady;
    if (my !== gen) return;
    const tile = pack.tiles[12].kind==='land' ? 12 : 11;
    S.owners[tile] = { owner: 0, level: 1 };
    await syncPieces(S);
    if (my !== gen) return;
    await rollTo(0, N - 2, [1, 1]);
    if (my !== gen) return;
    if (S.pending?.kind === 'saleOffer') await go(0, S.pending, { type: 'noSale' });
    if (my !== gen) return;
    if (S.pending?.kind === 'salaryBuild') await go(0, S.pending, { type: 'salaryBuild', yes: true, tile });
  } else if (name === 'gallery' || (['steel','ami'].includes(name) && pack.id==='dangjin')) {
    await boardReady;
    if(my!==gen)return;
    // Only this review scene sets sample owners. A normal game always starts empty.
    const lots=pack.tiles.map((t,i)=>['land','spot'].includes(t.kind)?i:null).filter(i=>i!==null);
    const land=lots.find(i=>pack.tiles[i].kind==='land');
    const spot=name==='steel'?13:name==='ami'?8:lots.find(i=>pack.tiles[i].stageNames)??lots.find(i=>pack.tiles[i].kind==='spot');
    await pause(800);
    for(const i of (name==='gallery'?[land,spot]:[spot])){
      if(my!==gen)return;
      await zoomTo(i,true);
      for(let level=0; level<=3; level++){
        if(my!==gen)return;
        S.owners[i]={owner:0,level};
        caption(pack.tiles[i].name+' · '+(pack.tiles[i].stageNames ?? (i===land?['땅 구매','한옥','복도식 아파트','신도시']:['명소 구매','이름난 명소','대표 명소','랜드마크']))[level]);
        await syncPieces(S);
        if(my!==gen)return;
        renderSide(S);
        await pause(920);
      }
      if(my!==gen)return;
      if(name!=='gallery'){window.__dn.sceneDone=name;return}
      await zoomOut();
    }
    if(my!==gen)return;
    lots.forEach((i,n)=>{ S.owners[i]={owner:n%S.players.length,level:pack.tiles[i].kind==='spot'?3:1+n%3}; });
    await syncPieces(S);
    if(my!==gen)return;
    renderSide(S);
    caption(pack.name+' · 전체 보기',2600);
    for(const i of lots.filter(i=>pack.tiles[i].kind==='spot')){
      if(my!==gen)return;
      await zoomTo(i,true);
      if(my!==gen)return;
      caption(pack.tiles[i].name,1800);
      await pause(1300);
    }
    if(my!==gen)return;
    await zoomOut();
  } else if (name === 'weather') {
    await boardReady;
    for(let i=0;i<4 && my===gen;i++){
      applySeason(i);
      await sleep(5200);
    }
  } else if (name === 'build') {
    const lot = pack.tiles[12].kind==='land' ? 12 : 11;
    await boardReady;
    if(my!==gen)return;
    caption(city?'① 구매 전에는 칸이 눌려 있어요':'① 주인 없는 땅은 칸 바닥에 그림이 평면으로 찍혀 있어요');
    await zoomTo(lot); await pause(1600); await zoomOut();
    caption(city?'② 땅을 사면 칸이 올라와요':'② 땅을 사면 그 그림이 칸 앞쪽 바닥선을 축으로 일어서요');
    await rollTo(0, lot-3, [1, 2]); if (my !== gen) return;
    await go(0, { kind: 'buy', tile: lot }, { type: 'buy', option: 'land' }); if (my !== gen) return;
    const steps = ['<em>③</em> 조선시대: 한옥', '<em>④</em> 근대: 아파트', '<em>⑤</em> 현대: 신도시'];
    for (let k = 0; k < 3; k += 1) {
      caption(steps[k]); await pause(500);
      S.players[0].laps = Math.max(1, S.players[0].laps);
      await go(0, { kind: 'build', tile: lot }, { type: 'build', yes: true }); if (my !== gen) return;
      await pause(500);
    }
    caption('끝! 메뉴에서 다른 장면이나 새 게임을 골라요', 4000);
  } else if (name === 'spot') {
    const spots = pack.tiles.flatMap((t,i)=>t.kind==='spot'?[i]:[]).slice(0,3);
    for(const [j,tile] of spots.entries()){
      caption(`<em>${j+1}</em> ${esc(pack.tiles[tile].name)} 구매 · 보유 명소 ${j+1}곳`);
      await rollTo(0,tile-3,[1,2]); if(my!==gen)return;
      await go(0,{kind:'buy',tile},{type:'buy',option:'land'}); if(my!==gen)return;
    }
    await zoomTo(spots[0]);
    caption('명소를 많이 가질수록 통행료가 올라가요',5000);
  } else if (name === 'ult') {
    // 네 사람이 판의 네 변에서 차례로 필살기 모습으로 튀어나온다. 규칙과 돈은 그대로다
    await boardReady;
    if (my !== gen) return;
    S.players.forEach((p, k) => { view.pos[k] = p.pos = [4, 13, 22, 31][k]; });
    layoutPawns(S, false);
    await pause(500);
    for (let k = 0; k < NP(); k += 1) {
      if (my !== gen) return;
      caption(`<b class="ultcap">필살기</b> ${esc(charById(CHARS[k])?.name ?? NAMES[k])} · ${esc(SK.skillOf(CHARS[k])?.ult ?? '')}`, D(3200));
      await leapOut(k, CHARS[k]);
      await pause(500);
    }
  } else if (name === 'corners') {
    // Leave the start square clear for the close-up. Only the demo moves the pawns.
    await Promise.all([boardReady, ...[...cornerEls.values()].map(el => el.decode?.())]);
    if (my !== gen) return;
    S.players.forEach((p,k) => { view.pos[k] = p.pos = 3+k; });
    layoutPawns(S,false);
    for (const tile of [I_FEST,I_ISLAND,I_START,I_TRAVEL]) {
      if (my !== gen) return;
      camZ = {tile,k:4.2};
      await moveCamera(reduceMotion() ? 0 : D(580));
      if (my !== gen) return;
      caption(esc(CORNERS[tile].join(' · ')));
      await pause(1550);
      if (my !== gen) return;
      caption('');
      camZ = null;
      await moveCamera(reduceMotion() ? 0 : D(420));
    }
  } else if (name === 'corner') {
    caption(`<em>①</em> 귀퉁이 칸 축제에 도착하면 지도의 ${esc(PUI.festName)} 자리가 먼저 빛나요`);
    await rollTo(0, I_FEST-3, [1, 2]); if (my !== gen) return;
    await pause(800);
  } else if (name === 'ring9' || name === 'ring17') {
    // 검수용: 둥근 빛 하이라이트 구역(면천면 10, 합덕읍 18)에 도착
    if (name === 'ring9') await rollTo(0, 6, [2, 2]); else await rollTo(0, I_FEST-3, [2, 2]);
    if (my !== gen) return;
  } else if (name === 'four') {
    // 일반 땅에 한옥을 미리 지어 두고 네 명이 차례로 들어온다
    const tile = pack.tiles[12].kind==='land' ? 12 : 11;
    S.owners[tile] = { owner: 0, level: 1 };
    await syncPieces(S, { [tile]: 'rise' });
    caption('<em>①</em> 네 명이 한 칸에 서도 칸을 4분면으로 나눠 겹치지 않아요');
    await zoomTo(tile);
    for (const k of [0, 1, 2, 3]) {
      await rollTo(k, tile-3, [1, 2]); if (my !== gen) return;
      while (S.pending && S.pending.actor === k && S.pending.kind !== 'roll') {
        const a = S.pending.kind === 'tradeOffer' ? { type: 'noTrade' } : botAction(S, k);
        await apply(k, a, my); if (my !== gen) return;
      }
      await zoomTo(tile);
      await pause(300);
    }
    caption('<em>②</em> 건물이 선 칸에서도 네 명이 각자 자기 분면에서 건물을 비켜 서요', 6000);
  }
  window.__dn.sceneDone = name;
  mode = keepMode;
}

// ---------------------------------------------------------------- 위쪽 단추
function segOn(seg, attr, val) { seg.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset[attr] === String(val))); }
$('modeSeg').addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  mode = b.dataset.mode; segOn($('modeSeg'), 'mode', mode); newGame();
});
$('scene').addEventListener('change', (e) => {
  const v = e.target.value; e.target.value = '';
  if (v === 'new') newGame(); else if (v) runScene(v);
});

// ---------------------------------------------------------------- 잠시 멈춤 (명시적으로 확인한 뒤에만 방 전체를 멈추고 저장)
let pauseTimer, pauseUntil = 0, savedClock = null, saving = 0;
const vault = window.dongneCheckpoint;
async function savePause() {
  const token = ++saving, until = pauseUntil, current = room;
  const state = current?.state() ?? S;
  $('retrySave').hidden = true;
  if (!vault || !paused || !counts() || state?.winner || !state?.pending) return;
  const status = $('pauseSave');
  status.textContent = '계정에 저장 중이에요. 잠시만 기다려 주세요.';
  try {
    const data = current ? await current.checkpoint?.()
      : {state, id:gameId, found, left:saleForm?.stop?.left?.() ?? clock.left(), draft:saleForm?.draft?.()};
    if (token !== saving || !paused) return;
    if (!data) throw Error('no seat');
    const value = {mode:current ? 'room' : 'solo', pack:pack.id, turn:state.round, until, body:JSON.stringify(data)};
    if (vault.value?.body !== value.body) await vault.write(value);
    if (token === saving) status.textContent = '내 계정에 저장 완료 · 남은 시간 안에 다른 기기에서도 이어서 할 수 있어요';
  } catch {
    if (token !== saving) return;
    status.textContent = '계정 저장을 확인하지 못했어요. 창을 닫지 말고 다시 시도해 주세요.';
    $('retrySave').hidden = false;
  }
}
$('retrySave').onclick = () => void savePause();
function discardPause() {
  if (vault) void vault.write(null).catch(() => {});
}
function restoreSolo(data) {
  if (data?.state?.pack !== pack.id || !data.state.pending || data.state.winner ||
      !Array.isArray(data.state.players) || !Array.isArray(data.found) || !/^[a-z0-9]+-[a-z0-9]+$/.test(data.id))
    throw Error('저장된 판을 불러올 수 없어요.');
  leaveRoom();
  mode = 'direct';
  segOn($('modeSeg'), 'mode', mode);
  reset(undefined,false,data);
  discardPause();
  loop();
  gameMusic();
}
function requestPause(on) {
  if (room?.setPause) room.setPause(on);
  else { if (paused && !on && counts()) discardPause(); setPaused(on); }
}
function syncPause() {
  const info = room?.pauseInfo?.();
  if (!info && paused) discardPause();
  setPaused(!!info, info);
}
function pauseCountdown() {
  clearTimeout(pauseTimer);
  if (!paused) return;
  const ms = pauseUntil - Date.now();
  if (ms <= 0 && !room?.setPause) return requestPause(false);
  const seconds = Math.max(0, Math.ceil(ms / 1000));
  const time = Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
  $('pauseTime').textContent = seconds ? time + ' 후 자동 재개' : '다시 시작하는 중…';
  if (seconds) pauseTimer = setTimeout(pauseCountdown, ms - (seconds - 1) * 1000);
}
function setPaused(on, info) {
  if (on || !room) $('pauseQuestion').close();
  if(on){ book.close(); prices.close(); }
  if (on === paused && (!info || info.until === pauseUntil)) return;
  choices.pause(on);
  // Online time belongs to the referee, including the precise remainder after a pause.
  if (room?.setPause) {
    if (on) clock.stop();
    else if (humanResolve && !saleForm) clock.start(room.deadline());
  } else clock.pause(on);
  paused = on;
  pauseUntil = on ? (info?.until ?? Date.now() + R.PAUSE_MS) : 0;
  pauseCountdown();
  document.getAnimations().forEach((a) => { try { if (on && a.playState === 'running') a.pause(); else if (!on && a.playState === 'paused') a.play(); } catch (e) { /* 끝난 연출 */ } });
  audio.hold(on); weather.hold(on);
  const wait = !!info && room.kind !== 'host' && room.myUid !== info.uid;
  $('pauseBtn').disabled = $('pauseVeil').disabled = wait;
  const by = info && room.seats?.().find(seat => seat.uid === info.uid)?.name;
  $('pauseBy').textContent = by ? by + '님이 게임을 멈췄어요' : '';
  $('pauseVeil').querySelector('small').textContent = wait ? '멈춘 사람이나 방장이 먼저 재개할 수 있어요' : '누르면 바로 이어서 해요';
  $('pauseBtn').textContent = wait ? '재개 대기 중' : on ? '이어서 하기' : '잠시 멈춤';
  $('pauseBtn').setAttribute('aria-pressed', String(on));
  $('pauseVeil').hidden = !on;
  if (on) void savePause();
  else { saving++; $('pauseSave').textContent = ''; $('retrySave').hidden = true; }
  if (!on) { const w = resumeWaiters; resumeWaiters = []; w.forEach((r) => r()); }
}
// 판을 누른 뒤의 스페이스바와 한글 입력 중 P가 방 전체를 멈추지 않게 한다.
const pauseQuestion = $('pauseQuestion');
$('pauseBtn').onclick = () => {
  if (paused) return requestPause(false);
  if (!boarding.hidden || !home.hidden || S?.winner || pauseQuestion.open) return;
  const current = gen, seq = S?.seq;
  $('pauseTitle').textContent = room ? '모두 잠시 멈출까요?' : '잠시 멈출까요?';
  $('pauseDetail').textContent = (room ? '방 안의 모든 플레이어가 함께 멈춰요. ' : '') +
    '최대 1시간 뒤 자동으로 다시 시작해요.';
  $('pauseConfirm').onclick = () => {
    if (!pauseQuestion.open) return;
    pauseQuestion.close();
    if (current === gen && seq === S?.seq && !paused && home.hidden && !S?.winner) requestPause(true);
  };
  pauseQuestion.showModal();
};
$('pauseCancel').onclick = () => pauseQuestion.close();
$('pauseVeil').addEventListener('click', () => requestPause(false));
function gameMusic() {
  const turn=gen;
  void firstPaint.then(()=>{ if(turn===gen && home.hidden)audio.setTrack('main'); });
}
window.__dn = { restoreSolo, deedPaper, pause: requestPause, season: (i) => applySeason(i), rollTo: (a, b, c) => window.__dn.rollToFn(a, b, c), errors, runScene, newGame,
  // 홈 화면에서 고른 방식으로 새 판 시작 / 홈으로 돌아갈 때 지금 판 멈추기
  // conf: { seats, names, turnLimit, aiLevel } (홈 화면 설정)
  start: (m, conf) => {
    if (conf) { const { speed: _old, ...rest } = conf; Object.assign(cfg, rest); } // 예전에 저장된 배속 값은 쓰지 않는다
    mode = m === 'direct' || m === 'tutorial' ? m : 'auto'; segOn($('modeSeg'), 'mode', mode); newGame(); gameMusic();
  },
  startRoom: (r) => { mode = 'direct'; startRoom(r); gameMusic(); },
  stop: () => { stopTour();stage.querySelector('.workshop-play')?.oncancel?.();setPaused(false); gen += 1; running = false; humanResolve = null; if (coachDone) coachDone(); hideDock(); audio.stopVoice(); leaveRoom(); }, setSpeed, zoomTo, zoomOut, leapOut, view, TILES,
  // 검수용: 살 수 있는 칸을 모두 주인 있는 상태로 만들어 그림이 서는지 본다 (게임 규칙과 저장값은 건드리지 않음)
  ownAll: async (lvl = 1, every = 1) => { gen += 1; pack.tiles.forEach((t, i) => { if ((t.kind === 'land' || t.kind === 'spot') && i % every === 0) S.owners[i] = { owner: i % 4, level: t.kind === 'land' ? lvl : 0 }; }); await syncPieces(S); layoutPawns(S, false); paintNames(S); syncAmbient(S); } };
makeCorners();
layoutNames();
if(!lettering)setTimeout(layoutNames, 600);
/** 판을 펼치는 동안 한 번씩 그려 볼 연출들 (rehearsal.js). 소리는 내지 않고, 저마다 치우는 함수를 돌려준다 */
function rehearsals() {
  const lot = pack.tiles.findIndex((t, i) => t.kind === 'land' && city?.slots[i]?.cap), slot = city?.slots[lot];
  if (!slot) return [];
  const seats = [0, 1].map(k => ({ id: 'r' + k, name: NAMES[k], bot: true, char: CHARS[k] }));
  const s = E.createGame(seats, { pack: pack.id, seed: 1, turnLimit: 20 });
  s.owners[lot] = { owner: 0, level: 1 };
  const plan = { tile: lot, seat: 0, level: 1, how: 'buy', seq: 1 }, box = stage.getBoundingClientRect(), ds = Math.round(Math.min(136, Math.max(60, box.width * .17)));
  const site = at => () => { // 망치와 먼지, 다 지은 뒤의 반짝임
    void construct({ slot, prior: slot.cap, img: slot.cap, level: 1, host: ents, first: true, cues: { fx() {} }, at }).catch(() => {});
    return () => ents.querySelectorAll('.construction,.construction-tool').forEach(el => drop(el));
  };
  const board = async () => { // 글자까지 구운 판 (labels.js)
    fitBoard(); lettering?.update();
    await until(() => world.classList.contains('flat'), 800);
  };
  const season = () => {
    const el = $('seasonCard'), i = Math.max(0, seasonNow);
    el.dataset.k = SEASONS[i].key; el.innerHTML = seasonHtml(1, i); el.hidden = false;
    return () => { el.hidden = true; };
  };
  const dice = () => { // 구르는 주사위와 결과. 땅문서에 가리지 않게 왼쪽에 둔다
    const layer = $('dicefx'), left = ds - box.width / 2;
    layer.innerHTML = diceStage(box, ds, [left, left + ds * 1.44], lite());
    layer.querySelectorAll('.cube').forEach((el, k) => { el.style.transform = `rotateX(${k ? 130 : -36}deg) rotateY(${k ? 215 : 40}deg)`; });
    layer.firstChild.insertAdjacentHTML('beforeend', '<div class="dsum" style="left:20%;top:70%"><b>8</b><small>칸</small></div><div class="dban" style="left:25%;top:20%"><b>더블!</b><span>한 번 더</span></div>');
    prepareDouble(); burstDouble(layer.firstChild, ds * 6, 4000);
    return () => layer.replaceChildren();
  };
  const panel = () => { // 옆 안내판의 돈과 순위와 땅, 오르내리는 숫자
    if (!S) return;
    const next = { ...S, players: S.players.map(p => ({ ...p, cash: p.cash + 10000 })), owners: S.owners.map((o, i) => (i === lot ? { owner: Math.max(0, meSeat()), level: 1 } : o)) };
    setHtml($('players'), playersHtml(next)); setHtml($('chips'), chipsHtml(next)); setHtml($('turn'), turnHtml(next, [3, 5]));
    if (!tourOn()) { setHtml($('mine'), mineHtml(next)); setHtml(stats, summary(next, 0, true)); }
    delta(0, 10000);
    return () => { document.querySelectorAll('.delta').forEach(el => el.remove()); renderSide(S); };
  };
  const deed = () => {
    const paper = deedPaper(pack.tiles[lot].name, NAMES[0], charById(CHARS[0])?.name, 10, 1);
    paper.querySelector('.seal').style.opacity = 1;
    stage.append(paper);
    return () => paper.remove();
  };
  const closer = async () => { // 칸으로 다가간 화면
    camZ = lotView(lot); camApply(0);
    await until(() => world.classList.contains('near'), 900);
  };
  const card = () => { // 소개 카드와 말풍선, 산 칸의 금빛 테두리와 불꽃
    dock.innerHTML = FX.bubbleHtml(CHARS[0], NAMES[0], pack.tiles[lot].name, colorOf(0))
      + FX.cardHtml(FX.cardInfo(pack, s, lot), { banner: pack.tiles[lot].name, gold: true, closable: false });
    const lay = burst(s, plan);
    return () => { lay.remove(); lay._ring.remove(); hideDock(); };
  };
  const postcard = () => { // 명소 엽서의 큰 그림과 글자
    const tile = pack.tiles.findIndex((t, i) => t.kind === 'spot' && city.slots[i]?.cap), spot = pack.tiles[tile];
    if (!spot) return;
    const { el } = openMoment(stage, landmarkCard({ art: city.slots[tile].cap.src, name: spot.name, stage: spot.stageNames?.[0] ?? '', who: NAMES[0], story: spot.intro, level: 0, toll: won(10000), deal: true }), { still: true, label: spot.name, color: colorOf(0) });
    return () => el.remove();
  };
  const zone = () => { // 땅 주인이 바뀔 때 지도에 긋는 선과, 옛 색을 덮어 두는 조각
    const sheet = document.createElement('canvas'), pen = sheet.getContext('2d'), path = Object.values(mapZones())[0];
    if (!pen || !path) return;
    sheet.width = sheet.height = 512; sheet.style.cssText = 'position:absolute;inset:0';
    const line = new Path2D(path), [, x, y] = path.match(/(-?[\d.]+),(-?[\d.]+)/);
    pen.translate(256 - x, 256 - y);
    pen.fill(line, 'evenodd');
    pen.globalCompositeOperation = 'source-in'; pen.fillRect(0, 0, 2048, 2048);
    pen.globalCompositeOperation = 'source-over';
    pen.lineWidth = 5; pen.lineJoin = 'round'; pen.setLineDash([14, 8]); pen.stroke(line);
    world.append(sheet);
    return () => drop(sheet);
  };
  const choice = () => { // 선택 창과 눌린 단추
    if (!S?.pending || !isMine(S.pending.actor)) return;
    choices.open({ action: 'roll', hero: CHARS[0], color: colorOf(0), label: NAMES[0], cash: won(10000), html: humanButtons(S, false), paused: false });
    $('act').querySelector('.aim-roll')?.classList.add('pressed');
    return () => choices.close();
  };
  return [[board, season, choice], [dice, panel, deed], [closer, card, site(620), zone], [site(1150), postcard]];
}
// Never present a bare stage between the atlas and a game. Prepare the corners
// and the DOM fallback too. The tablet renderer already awaits its own textures.
const firstPaint = (async()=>{
  const images=world.querySelectorAll(':scope > .base img,:scope > .room img,#bshadow,#corners img');
  await Promise.all([boardReady,...Array.from(images,im=>im.decode().catch(()=>{}))]);
  if(tablet && speed<4){
    world.classList.add('rehearsing');
    lettering?.hurry(true);
    await rehearse(rehearsals(),[home,boarding]);
    if(camZ){camZ=null;camApply(0)}
    lettering?.hurry(false);
    world.classList.remove('rehearsing');
  }
  world.classList.add('ready');
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
  clearTimeout(retryTimer);
  home.hidden=true;
  home.inert=$('top').inert=$('main').inert=false;
  boarding.hidden=true;
})();
segOn($('modeSeg'), 'mode', mode);
const scene = playBuild ? null : qs.get('scene');
if (scene) runScene(scene); else if (!playBuild && (qs.has('mode') || qs.get('promo')==='1' || qs.has('seed') || qs.has('play'))) newGame(qs.has('seed') ? Number(qs.get('seed')) : undefined);
if (qs.has('season')) applySeason(Number(qs.get('season')) % 4); // 검수용: 계절 바로 보기
}
