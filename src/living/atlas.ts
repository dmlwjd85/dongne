import { PACK_UI, packId } from './packsel';
import { PITCH, pitchHtml } from './pitch';
import { browseLandmarks } from './landmarks';
import { PLACES, REGIONS, TOWN_LIST, built, findPlaces, placeOf, placesIn, townOf, type Place, type RegionId } from './places';
import { POINT_RULES, awayKm, cityState, costOf, offOf, priceOf, unlock, wallet, type CityState } from './points';
import { SPOT_TOTAL, collection, countOf, showCollection } from './collection';
import { askHome } from './hometown';
import { WHOLE, frameOf, placeTags, project, ringOf } from './atlas-layout';

/* 전국 여행 지도: 권역을 누르면 그 자리로 확대되고, 도시를 누르면 옆 카드가 바뀐다.
 * 고르기만 할 때는 화면을 다시 불러오지 않는다. 떠나기를 눌러야 그 도시의 판을 불러온다. */
const url = import.meta.env.BASE_URL;
const LOCK = '<svg class="lock" viewBox="0 0 16 16" aria-hidden="true"><path d="M4.6 7V5.2a3.4 3.4 0 0 1 6.8 0V7"/><rect x="2.8" y="7" width="10.4" height="7.4" rx="1.4"/></svg>';
const COIN = '<i class="coin" aria-hidden="true">P</i>';
const SAY: Record<CityState, string> = {
  open: '열린 도시', ready: '지금 열 수 있어요', locked: '포인트를 더 모으면 열려요', soon: '준비 중',
};

/** 지도 위 자리와 실제 자리를 함께 아는 도시들 */
const CITIES = TOWN_LIST.filter((t) => placeOf(t.id));
/** 사는 곳에 세우는 집 모양 표시 */
const house = ([x, y]: [number, number]): string =>
  `<polygon class="house" points="${[[0, -2.3], [2, -0.5], [1.4, -0.5], [1.4, 1.4], [-1.4, 1.4], [-1.4, -0.5], [-2, -0.5]].map(([a, b]) => `${x + a},${y + b}`).join(' ')}"/>`;

function preview(id: string) {
  const { region, img } = PACK_UI[id];
  const box = document.createElement('dialog');
  box.className = 'atlas-preview';
  box.setAttribute('aria-label', region+'편 게임판');
  const name = ['dangjin','chungnam'].includes(id) ? 'base' : 'home';
  box.innerHTML = `<img alt="${region}편 게임판" src="${url}${img}${name}.webp"><button>닫기 ×</button>`;
  document.body.append(box);
  box.onclick = () => box.close();
  box.onclose = () => box.remove();
  box.showModal();
}

/** 물어보는 작은 창. 고른 단추의 값을 돌려준다(닫으면 빈 글자) */
function ask(html: string, buttons: [value: string, label: string][]): Promise<string> {
  const box = document.createElement('dialog');
  box.className = 'ticket';
  box.innerHTML = html + `<form method="dialog">${buttons.map(([v, l], i) =>
    `<button value="${v}" class="${i ? '' : 'primary'}">${l}</button>`).join('')}</form>`;
  document.body.append(box);
  return new Promise((resolve) => {
    box.onclose = () => { box.remove(); resolve(box.returnValue); };
    box.showModal();
  });
}

export interface AtlasHooks {
  /** 열린 다른 도시로 떠난다(그 판을 불러온다) */
  select: (id: string) => void;
  /** 지금 도시에서 바로 시작한다 */
  go: () => void;
  /** 도시를 새로 열었다 */
  changed: () => void;
}

export function setupAtlas({ select, go, changed }: AtlasHooks) {
  const atlas = document.querySelector<HTMLElement>('#atlas')!;
  atlas.innerHTML = `<div class="travel">
    <div class="cartouche"><strong>전국 여행 지도</strong><span class="purse" role="status"></span></div>
    <div class="chart" role="group" aria-label="여행지 선택">
      <div class="ground"><img class="korea" src="${url}img/korea.webp" alt="" fetchpriority="high" draggable="false"></div>
      <svg viewBox="0 0 100 100" aria-hidden="true"></svg>
      <div class="tags"></div>
      <button class="whole" hidden>‹ 전국</button><button class="find">도시 찾기</button>
      <ul class="legend" aria-label="점 색 안내"><li class="open">연 도시</li><li class="ready">지금 열 수 있음</li><li class="locked">잠긴 도시</li><li class="soon">준비 중</li><li class="far">멀수록 싸져요</li></ul>
    </div></div>
    <div class="side"><div class="mine"><button class="my-home"></button><button class="my-spots"></button></div><aside class="journey"></aside></div>`;
  const $ = <T extends HTMLElement>(s: string) => atlas.querySelector<T>(s)!;
  const chart = $('.chart'), ground = $('.ground'), tags = $('.tags'), journey = $('.journey');
  const svg = atlas.querySelector('.chart svg')!;
  let view: RegionId | null = null;
  let picked: Place = placeOf(packId) ?? PLACES[0];
  let locked = false, action = '';

  function draw() {
    const size = chart.clientWidth;
    if (!size) return; // 홈이 닫혀 있으면 다시 열릴 때 그린다
    const fs = Math.max(13, size * 0.024), h = Math.max(38, fs * 2.1);
    chart.style.setProperty('--fs', fs + 'px');
    const list = view ? placesIn(view) : PLACES;
    const frame = view ? frameOf(list) : WHOLE;
    chart.classList.toggle('zoomed', !!view);
    ground.style.transform = `translate(${50 - frame.x * frame.k}%,${50 - frame.y * frame.k}%) scale(${frame.k})`;
    $('.whole').hidden = !view;
    $('.whole').textContent = view ? '‹ 전국 · ' + REGIONS.find((r) => r.id === view)!.name : '';
    $('.legend').hidden = !!view;
    const pins = list.map((p) => ({ p, state: cityState(p.id), at: project(frame, p.x, p.y) }));
    let lines = '';
    const w = wallet(), home = w.home ? townOf(w.home) : undefined;
    if (view) {
      const boxes = pins.map(({ p, state, at: [x, y] }) => {
        const text = [...p.name].reduce((n, ch) => n + (/[가-힣]/.test(ch) ? 1 : 0.4), 0);
        return { x: x * size / 100, y: y * size / 100, h, w: Math.max(44, text * fs + fs * 0.9 + (state === 'soon' ? 0 : fs * 1.1)) };
      });
      const spots = placeTags(boxes, { left: 3, top: Math.max(44, fs * 2.4) + 4, right: size - 3, bottom: size - 3 });
      const off = (id: string) => (priceOf(w, id) < costOf(id) ? `<i class="off" aria-label="먼 도시 할인">-${offOf(w, id) * 100}%</i>` : '');
      tags.innerHTML = pins.map(({ p, state }, i) => `<button data-v="${p.id}" class="${state}" aria-pressed="${p === picked}"
        aria-label="${p.name}, ${SAY[state]}" style="left:${spots[i][0]}px;top:${spots[i][1]}px;width:${boxes[i].w}px;height:${h}px">${
        state === 'locked' ? LOCK : state === 'soon' ? '' : state === 'open' ? '<i class="tick" aria-hidden="true">✓</i>' : COIN}<b>${p.name}</b>${state === 'locked' || state === 'ready' ? off(p.id) : ''}</button>`).join('');
      lines = pins.map(({ p, state, at }, i) =>
        `<path class="${state}${p === picked ? ' chosen' : ''}" d="M${spots[i].map((v) => v / size * 100).join(' ')} L${at.join(' ')}"/>`).join('');
    } else {
      tags.innerHTML = REGIONS.map((r) => {
        const all = placesIn(r.id), open = all.filter((p) => cityState(p.id) === 'open').length;
        const fresh = all.filter((p) => cityState(p.id) === 'ready').length;
        const here = all.includes(picked);
        return `<button data-region="${r.id}" class="region${here ? ' here' : ''}" style="left:${r.x}%;top:${r.y}%"
          aria-label="${r.name}, 도시 ${all.length}곳 가운데 ${open}곳 열림${fresh ? `, 지금 열 수 있는 도시 ${fresh}곳` : ''}"><b>${r.name}</b><small>${open} / ${all.length}</small>${fresh ? `<i class="fresh" aria-hidden="true">${fresh}</i>` : ''}</button>`;
      }).join('');
    }
    svg.innerHTML = lines + pins.map(({ p, state, at: [x, y] }) =>
      `<circle class="${state}${p === picked ? ' chosen' : ''}" cx="${x}" cy="${y}" r="${(p === picked ? 1.3 : state === 'soon' ? 0.62 : 0.95) * (view ? 1.25 : 1)}"/>`).join('') + (home && (!view || home.region === view) ? house(project(frame, home.x, home.y)) : '');
    // 사는 곳에서 100km 멀어질 때마다 선을 그어, 어디부터 싸지는지 보여 준다
    if (!home) return;
    const taken = [...tags.children].map((el) => el as HTMLElement).map((el) => [parseFloat(el.style.left), parseFloat(el.style.top)].map((v) => (view ? v / size * 100 : v)));
    const tiny = size < 320; // 작은 지도에서는 할인만 적어 이름표를 가리지 않는다
    const half = Math.max(11, fs * 0.74) * (tiny ? 2.2 : 4.4) / size * 100; // 글자가 지도 밖으로 잘리지 않을 너비
    const inside = ([x, y]: number[]) => x > half && x < 100 - half && y > 11 && y < 96 && !(!view && x > 68 - half && y > 68);
    let rings = '';
    for (const [km, off] of POINT_RULES.farOff) {
      const line = ringOf(home.lon, home.lat, km, CITIES).map(([x, y]) => project(frame, x, y));
      rings += `<path class="ring" d="M${line.map((p) => p.map((v) => v.toFixed(2)).join(' ')).join('L')}Z"/>`;
      const room = (p: number[]) => Math.min(...taken.map(([x, y]) => Math.hypot((p[0] - x) * 0.7, p[1] - y)));
      const best = line.filter(inside).sort((a, b) => room(b) - room(a))[0];
      if (!best) continue;
      taken.push(best);
      tags.insertAdjacentHTML('beforeend', `<span class="cut" style="left:${best[0]}%;top:${best[1]}%">${tiny ? '' : km + 'km '}<b>-${off * 100}%</b></span>`);
    }
    svg.insertAdjacentHTML('afterbegin', rings);
  }

  function card() {
    const { id, name } = picked;
    const w = wallet(), { points } = w;
    const state = cityState(id), cost = priceOf(w, id), off = offOf(w, id);
    const ready = built(id);
    journey.setAttribute('aria-label', name + ' 소개');
    const people = `인구 약 ${Math.max(1, Math.round(picked.population / 10000))}만 명`;
    const km = awayKm(w, id), from = w.home ? townOf(w.home)!.name : '';
    const sale = off && cost < costOf(id) ? `<small class="sale">멀어서 ${off * 100}% 할인</small>` : '';
    const away = km === null || id === w.home || state === 'open' ? '' : `<p class="away">${from}에서 약 <b>${Math.round(km)}km</b>${off ? '' : ` · ${POINT_RULES.farOff[0][0]}km부터 싸져요`}</p>`;
    const price = `${sale ? `<s>${costOf(id)}</s> ` : ''}<b>${cost}</b>`;
    const status = state === 'locked'
      ? `<div class="fare"><span>${LOCK}포인트 ${points} / ${price}${sale}<small>${people}</small></span><i style="--pct:${Math.min(100, 100 * points / cost)}%"></i></div>`
      : `<div class="fare ${state}"><span>${state === 'open' ? (id === w.free ? '✓ 사는 도시라서 무료' : '✓ 열린 도시') : state === 'ready' ? COIN + `<em>${price}포인트면 열려요</em>${sale}<small>${people}</small>` : `준비 중인 도시${sale}<small>${people}</small>`}</span></div>`;
    const all = placesIn(picked.region), region = REGIONS.find((r) => r.id === picked.region)!.name;
    const goal = `<p class="goal"><b>${region} ${all.filter((p) => w.open.includes(p.id)).length} / ${all.length}</b> 다 모으면 새 인물이 와요 (예정)</p>`;
    const label = state === 'ready' ? '도시 열기'
      : state === 'locked' ? `${cost - points}포인트 더 모으기`
      : state === 'open' ? (id === packId ? action : name + '편으로 떠나기') : '';
    const hide = !label || locked;
    journey.innerHTML = (ready ? pitchHtml(PACK_UI[id].region, PITCH[id])
      : `<span class="pk">곧 만나요</span><h2>${name}</h2><p class="ph">대표 명소 · ${picked.spot}</p><p class="pb">아직 게임판을 준비하고 있어요. ${
        id === w.home ? '사는 도시라서 판이 나오면 저절로 열려요.' : `판이 나오면 ${cost}포인트로 열 수 있어요.`}</p>`)
      + status + away + goal + `<div class="trip-actions">${ready ? '<button class="browse">명소 구경</button><button class="view-board">게임판 보기</button>' : ''}
      <button class="depart primary" ${hide ? 'hidden' : ''} ${state === 'locked' ? 'disabled' : ''}>${label}</button></div>`;
    if (ready) {
      $('.browse').onclick = () => browseLandmarks(id);
      $('.view-board').onclick = () => preview(id);
    }
    $('.depart').onclick = () => {
      if (state === 'open') return id === packId ? go() : select(id);
      if (state === 'ready') void openUp(picked);
    };
  }

  /** 도시 열기. 되돌릴 수 없으니 한 번 더 묻는다 */
  async function openUp(p: Place) {
    const w = wallet(), cost = priceOf(w, p.id);
    const yes = await ask(`<img src="${url}img/destinations/${p.id}.webp" alt=""><h2>${p.name}편을 열까요?</h2><p><b>${cost}</b>포인트를 쓰고 <b>${w.points - cost}</b>포인트가 남아요.</p>`,
      [['yes', '열기'], ['', '더 둘러보기']]);
    if (yes !== 'yes' || !unlock(p.id)) return refresh();
    await opened(p.id);
  }
  /** 새로 열린 도시를 보여 주고 바로 떠날지 묻는다 */
  async function opened(id: string) {
    choose(id, true);
    changed();
    const next = await ask(`<img src="${url}img/destinations/${id}.webp" alt=""><h2>${placeOf(id)!.name}편이 열렸어요!</h2><p>이제 언제든 여행할 수 있어요.</p>`,
      [['go', id === packId ? '좋아요' : '바로 떠나기'], ...(id === packId ? [] : [['', '지도 더 보기'] as [string, string]])]);
    if (next === 'go' && id !== packId) select(id);
  }
  /** 사는 도시 고르기 */
  async function pickHome() {
    const had = wallet().open;
    const id = await askHome();
    if (!id) return;
    if (had.includes(id)) { choose(id, true); changed(); } else await opened(id);
  }

  function refresh() {
    const w = wallet();
    $('.purse').innerHTML = `${COIN}<b>${w.points}</b> 포인트`;
    $('.my-home').innerHTML = `<small>사는 도시</small><b>${w.home ? townOf(w.home)!.name : '고르기'}</b>`;
    $<HTMLButtonElement>('.my-home').disabled = locked;
    $('.my-spots').innerHTML = `<small>모은 명소</small><b>${countOf(collection())} / ${SPOT_TOTAL}</b>`;
    draw();
    card();
  }
  function choose(id: string, zoom = false) {
    const p = placeOf(id);
    if (!p) return;
    picked = p;
    if (zoom) view = p.region;
    refresh();
  }

  $('.my-home').onclick = () => void pickHome();
  $('.my-spots').onclick = () => showCollection(picked.id);
  chart.onclick = (event) => {
    if (chart.inert) return;
    const el = event.target as Element;
    if (el.closest('.find')) return void find(choose);
    if (el.closest('.whole')) { view = null; draw(); return; }
    const button = el.closest<HTMLElement>('[data-v],[data-region]');
    if (button?.dataset.v) {
      choose(button.dataset.v);
      tags.querySelector<HTMLElement>(`[data-v="${picked.id}"]`)?.focus({ preventScroll: true });
      return;
    }
    if (button) view = button.dataset.region as RegionId;
    else if (!view) { // 이름표가 아닌 땅을 눌러도 가장 가까운 도시의 권역으로 들어간다
      const box = chart.getBoundingClientRect();
      const x = (event.clientX - box.left) / box.width * 100, y = (event.clientY - box.top) / box.height * 100;
      const near = PLACES.map((p) => ({ p, d: Math.hypot(p.x - x, p.y - y) })).sort((a, b) => a.d - b.d)[0];
      if (near.d > 9) return;
      view = near.p.region;
    } else return;
    draw();
    $('.whole').focus({ preventScroll: true });
  };
  new ResizeObserver(draw).observe(chart);
  refresh();
  const update = (lock: boolean, start: string) => {
    locked = lock;
    action = start;
    chart.inert = lock;
    chart.setAttribute('aria-disabled', String(lock));
    refresh();
  };
  return { update, pickHome };
}

/** 도시 찾기: 권역별 전체 목록과 이름·첫소리 검색 */
function find(choose: (id: string, zoom: boolean) => void) {
  const box = document.createElement('dialog');
  box.className = 'city-find';
  box.setAttribute('aria-label', '도시 찾기');
  box.innerHTML = `<header><input type="search" placeholder="도시 이름이나 첫소리 (예: 수원, ㅅㅇ)" aria-label="도시 이름" autocomplete="off"><button class="shut">닫기 ×</button></header><div class="found"></div>`;
  const input = box.querySelector('input')!, found = box.querySelector<HTMLElement>('.found')!;
  const w = wallet();
  const show = () => {
    const hits = findPlaces(input.value);
    const mine = input.value.trim() ? [] : hits.filter((p) => cityState(p.id) === 'open');
    const group = (title: string, list: Place[]) => list.length ? `<h3>${title}</h3><div>${list.map((p) => {
      const state = cityState(p.id);
      const price = state === 'ready' || state === 'locked' ? priceOf(w, p.id) : 0, sale = price < costOf(p.id);
      return `<button data-v="${p.id}" class="${state}" aria-label="${p.name}, ${SAY[state]}${price ? `, ${price}포인트` : ''}">${state === 'locked' ? LOCK : state === 'open' ? '✓ ' : state === 'ready' ? COIN : ''}${p.name}${price ? `<small>${sale ? `<s>${costOf(p.id)}</s> ` : ''}${price}</small>` : ''}</button>`;
    }).join('')}</div>` : '';
    found.innerHTML = group('내가 연 도시', mine) + REGIONS.map((r) => group(r.name, hits.filter((p) => p.region === r.id))).join('')
      || '<p>그런 도시를 찾지 못했어요.</p>';
  };
  input.oninput = show;
  input.onkeydown = (e) => {
    const first = found.querySelector<HTMLElement>('[data-v]');
    if (e.key === 'Enter' && input.value.trim() && first) first.click();
  };
  found.onclick = (e) => {
    const id = (e.target as Element).closest<HTMLElement>('[data-v]')?.dataset.v;
    if (!id) return;
    box.close();
    choose(id, true);
  };
  box.querySelector<HTMLElement>('.shut')!.onclick = () => box.close();
  box.onclick = (e) => { if (e.target === box) box.close(); };
  box.onclose = () => box.remove();
  show();
  document.body.append(box);
  box.showModal();
}

export function setupFullscreen() {
  type ScreenPort = {postMessage(op:string):void; onmessage:(e:MessageEvent<string>)=>void};
  const host = window as Window & {DongneScreen?: ScreenPort; DongnePlaygroundScreen?: ScreenPort};
  const playground = host.DongnePlaygroundScreen;
  const port = import.meta.env.MODE === 'play' ? host.DongneScreen : playground;
  let immersive = false;
  const buttons = document.querySelectorAll<HTMLButtonElement>('[data-fullscreen]');
  const update = () => {
    for (const button of buttons) {
      const on = port ? immersive : !!document.fullscreenElement;
      button.hidden = !port && !document.fullscreenEnabled;
      button.setAttribute('aria-pressed',String(on));
      button.textContent = on ? '전체화면 해제' : '전체화면';
    }
  };
  for (const button of buttons) button.onclick = async () => {
    try {
      if (port) return port.postMessage('toggle');
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen({navigationUI:'hide'});
    } catch {
      button.textContent = '전체화면 불가';
      setTimeout(update,1800);
    }
  };
  if (port) {
    port.onmessage = e => {
      if (e.data === 'failed') {
        for (const button of buttons) button.textContent = '전체화면 불가';
        setTimeout(update,1800);
        return;
      }
      immersive = e.data === 'on';
      update();
    };
    port.postMessage('sync');
  } else document.addEventListener('fullscreenchange',update);
  update();
  return () => { if (!immersive) playground?.postMessage('start'); };
}
