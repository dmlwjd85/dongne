import { PACK_UI, packId } from './packsel';
import { PITCH, pitchHtml } from './pitch';
import { browseLandmarks } from './landmarks';
import { PLACES, REGIONS, built, findPlaces, placeOf, placesIn, type Place, type RegionId } from './places';
import { POINT_RULES, cityState, costOf, unlock, wallet, type CityState } from './points';
import { WHOLE, frameOf, placeTags, project } from './atlas-layout';

/* 전국 여행 지도: 권역을 누르면 그 자리로 확대되고, 도시를 누르면 옆 카드가 바뀐다.
 * 고르기만 할 때는 화면을 다시 불러오지 않는다. 떠나기를 눌러야 그 도시의 판을 불러온다. */
const url = import.meta.env.BASE_URL;
const LOCK = '<svg class="lock" viewBox="0 0 16 16" aria-hidden="true"><path d="M4.6 7V5.2a3.4 3.4 0 0 1 6.8 0V7"/><rect x="2.8" y="7" width="10.4" height="7.4" rx="1.4"/></svg>';
const COIN = '<i class="coin" aria-hidden="true">P</i>';
const SAY: Record<CityState, string> = {
  open: '열린 도시', pick: '처음 도시로 고를 수 있어요', ready: '지금 열 수 있어요', locked: '포인트를 더 모으면 열려요', soon: '준비 중',
};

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
    <p class="first-pick" hidden><b>처음 열 도시를 하나 골라 주세요.</b> ${POINT_RULES.firstMax}포인트 이하인 시는 무료예요. 더 큰 고장은 이겨서 모은 포인트로 열어요.</p>
    <div class="chart" role="group" aria-label="여행지 선택">
      <div class="ground"><img class="korea" src="${url}img/korea.webp" alt="" fetchpriority="high" draggable="false"></div>
      <svg viewBox="0 0 100 100" aria-hidden="true"></svg>
      <div class="tags"></div>
      <button class="whole" hidden>‹ 전국</button><button class="find">도시 찾기</button>
      <ul class="legend" aria-label="점 색 안내"><li class="open">연 도시</li><li class="ready">지금 열 수 있음</li><li class="locked">잠긴 도시</li><li class="soon">준비 중</li></ul>
    </div></div>
    <aside class="journey"></aside>`;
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
    if (view) {
      const boxes = pins.map(({ p, state, at: [x, y] }) => {
        const text = [...p.name].reduce((n, ch) => n + (/[가-힣]/.test(ch) ? 1 : 0.4), 0);
        return { x: x * size / 100, y: y * size / 100, h, w: Math.max(44, text * fs + fs * 0.9 + (state === 'soon' ? 0 : fs * 1.1)) };
      });
      const spots = placeTags(boxes, { left: 3, top: Math.max(44, fs * 2.4) + 4, right: size - 3, bottom: size - 3 });
      tags.innerHTML = pins.map(({ p, state }, i) => `<button data-v="${p.id}" class="${state}" aria-pressed="${p === picked}"
        aria-label="${p.name}, ${SAY[state]}" style="left:${spots[i][0]}px;top:${spots[i][1]}px;width:${boxes[i].w}px;height:${h}px">${
        state === 'locked' ? LOCK : state === 'soon' ? '' : state === 'open' ? '<i class="tick" aria-hidden="true">✓</i>' : COIN}<b>${p.name}</b></button>`).join('');
      lines = pins.map(({ p, state, at }, i) =>
        `<path class="${state}${p === picked ? ' chosen' : ''}" d="M${spots[i].map((v) => v / size * 100).join(' ')} L${at.join(' ')}"/>`).join('');
    } else {
      tags.innerHTML = REGIONS.map((r) => {
        const all = placesIn(r.id), open = all.filter((p) => cityState(p.id) === 'open').length;
        const fresh = all.filter((p) => ['pick', 'ready'].includes(cityState(p.id))).length;
        const here = all.includes(picked);
        return `<button data-region="${r.id}" class="region${here ? ' here' : ''}" style="left:${r.x}%;top:${r.y}%"
          aria-label="${r.name}, 도시 ${all.length}곳 가운데 ${open}곳 열림${fresh ? `, 지금 열 수 있는 도시 ${fresh}곳` : ''}"><b>${r.name}</b><small>${open} / ${all.length}</small>${fresh ? `<i class="fresh" aria-hidden="true">${fresh}</i>` : ''}</button>`;
      }).join('');
    }
    svg.innerHTML = lines + pins.map(({ p, state, at: [x, y] }) =>
      `<circle class="${state}${p === picked ? ' chosen' : ''}" cx="${x}" cy="${y}" r="${(p === picked ? 1.3 : state === 'soon' ? 0.62 : 0.95) * (view ? 1.25 : 1)}"/>`).join('');
  }

  function card() {
    const { id, name } = picked;
    const state = cityState(id), cost = costOf(id), { points } = wallet();
    const ready = built(id);
    const short = Math.max(0, cost - points);
    journey.setAttribute('aria-label', name + ' 소개');
    const people = `인구 약 ${Math.max(1, Math.round(picked.population / 10000))}만 명`;
    const tooBig = wallet().first === null && state === 'locked'; // 처음 도시를 고르는 중인데 고를 수 없는 고장
    const status = state === 'locked'
      ? `<div class="fare"><span>${LOCK}포인트 <b>${points}</b> / ${cost}<small>${people}</small></span><i style="--pct:${Math.min(100, 100 * points / cost)}%"></i>${
        tooBig ? `<p>사람이 많은 큰 고장은 처음에 고를 수 없어요. ${POINT_RULES.firstMax}포인트 이하인 시에서 시작해 포인트를 모아 열어 보세요.</p>` : ''}</div>`
      : `<div class="fare ${state}"><span>${state === 'open' ? '✓ 열린 도시' : state === 'pick' ? `처음 하나는 무료<small>원래 ${cost}포인트 · ${people}</small>` : state === 'ready' ? COIN + `<em><b>${cost}</b>포인트면 열려요</em><small>${people}</small>` : `준비 중인 도시<small>${people}</small>`}</span></div>`;
    const label = state === 'pick' ? '처음 도시로 고르기'
      : state === 'ready' ? '도시 열기'
      : tooBig ? '처음에는 고를 수 없어요'
      : state === 'locked' ? `${short}포인트 더 모으기`
      : state === 'open' ? (id === packId ? action : name + '편으로 떠나기') : '';
    const hide = !label || locked;
    journey.innerHTML = (ready ? pitchHtml(PACK_UI[id].region, PITCH[id])
      : `<span class="pk">곧 만나요</span><h2>${name}</h2><p class="ph">대표 명소 · ${picked.spot}</p><p class="pb">아직 게임판을 준비하고 있어요. 판이 나오면 ${cost}포인트로 열 수 있어요.</p>`)
      + status + `<div class="trip-actions">${ready ? '<button class="browse">명소 구경</button><button class="view-board">게임판 보기</button>' : ''}
      <button class="depart primary" ${hide ? 'hidden' : ''} ${state === 'locked' ? 'disabled' : ''}>${label}</button></div>`;
    if (ready) {
      $('.browse').onclick = () => browseLandmarks(id);
      $('.view-board').onclick = () => preview(id);
    }
    $('.depart').onclick = () => {
      if (state === 'open') return id === packId ? go() : select(id);
      if (state === 'pick' || state === 'ready') void openUp(picked, state);
    };
  }

  /** 도시 열기. 되돌릴 수 없으니 한 번 더 묻는다 */
  async function openUp(p: Place, state: 'pick' | 'ready') {
    const pic = `<img src="${url}img/destinations/${p.id}.webp" alt="">`;
    const { points } = wallet(), cost = costOf(p.id);
    const yes = await ask(state === 'pick'
      ? `${pic}<h2>${p.name}편을 처음 도시로 할까요?</h2><p>무료로 여는 도시는 하나뿐이고, 고른 뒤에는 바꿀 수 없어요.</p>`
      : `${pic}<h2>${p.name}편을 열까요?</h2><p><b>${cost}</b>포인트를 쓰고 <b>${points - cost}</b>포인트가 남아요.</p>`,
    [['yes', state === 'pick' ? '이 도시로 할래요' : '열기'], ['', '더 둘러보기']]);
    if (yes !== 'yes' || !unlock(p.id)) return refresh();
    refresh();
    changed();
    const next = await ask(`${pic}<h2>${p.name}편이 열렸어요!</h2><p>이제 언제든 여행할 수 있어요.</p>`,
      [['go', p.id === packId ? '좋아요' : '바로 떠나기'], ...(p.id === packId ? [] : [['', '지도 더 보기'] as [string, string]])]);
    if (next === 'go' && p.id !== packId) select(p.id);
  }

  function refresh() {
    const w = wallet();
    $('.purse').innerHTML = `${COIN}<b>${w.points}</b> 포인트`;
    $('.first-pick').hidden = w.first !== null || !PLACES.some((p) => cityState(p.id) === 'pick');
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
  return (lock: boolean, start: string) => {
    locked = lock;
    action = start;
    chart.inert = lock;
    chart.setAttribute('aria-disabled', String(lock));
    refresh();
  };
}

/** 도시 찾기: 권역별 전체 목록과 이름·첫소리 검색 */
function find(choose: (id: string, zoom: boolean) => void) {
  const box = document.createElement('dialog');
  box.className = 'city-find';
  box.setAttribute('aria-label', '도시 찾기');
  box.innerHTML = `<header><input type="search" placeholder="도시 이름이나 첫소리 (예: 수원, ㅅㅇ)" aria-label="도시 이름" autocomplete="off"><button class="shut">닫기 ×</button></header><div class="found"></div>`;
  const input = box.querySelector('input')!, found = box.querySelector<HTMLElement>('.found')!;
  const show = () => {
    const hits = findPlaces(input.value);
    const mine = input.value.trim() ? [] : hits.filter((p) => cityState(p.id) === 'open');
    const group = (title: string, list: Place[]) => list.length ? `<h3>${title}</h3><div>${list.map((p) => {
      const state = cityState(p.id);
      const price = ['pick','ready','locked'].includes(state) ? costOf(p.id) : 0;
      return `<button data-v="${p.id}" class="${state}" aria-label="${p.name}, ${SAY[state]}${price ? `, ${price}포인트` : ''}">${state === 'locked' ? LOCK : state === 'open' ? '✓ ' : ['pick','ready'].includes(state) ? COIN : ''}${p.name}${price ? `<small>${price}</small>` : ''}</button>`;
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
  const native = import.meta.env.MODE==='play' ? (window as Window & {DongneScreen?:ScreenPort}).DongneScreen : undefined;
  let immersive = false;
  const buttons = document.querySelectorAll<HTMLButtonElement>('[data-fullscreen]');
  const update = () => {
    for (const button of buttons) {
      const on = native ? immersive : !!document.fullscreenElement;
      button.hidden = !native && !document.fullscreenEnabled;
      button.setAttribute('aria-pressed',String(on));
      button.textContent = on ? '전체화면 해제' : '전체화면';
    }
  };
  for (const button of buttons) button.onclick = async () => {
    try {
      if (native) return native.postMessage('toggle');
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen({navigationUI:'hide'});
    } catch {
      button.textContent = '전체화면 불가';
      setTimeout(update,1800);
    }
  };
  if(native){
    native.onmessage = e => { immersive = e.data==='on'; update(); };
    native.postMessage('sync');
  } else document.addEventListener('fullscreenchange',update);
  update();
}
