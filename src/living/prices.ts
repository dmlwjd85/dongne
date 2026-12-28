import { baseToll, buildCost, levelName, packOf, tileValue, toll, won } from '../engine/engine';
import type { GameState } from '../engine/types';
import { SEOUL_TOLL_PREMIUM } from '../engine/rules';
import { esc } from '../ui/text';
import './prices.css';

type Quad = { q: [number, number][] };
export function tileAt(tiles: Quad[], x: number, y: number) {
  return tiles.findIndex(({q}) => q.every(([ax,ay], j) => {
    const [bx,by] = q[(j+1) % q.length];
    return (bx-ax)*(y-ay) >= (by-ay)*(x-ax);
  }));
}

export function priceRows(s: GameState, query: string, sort: string) {
  const pack = packOf(s);
  const clean = (v: string) => v.replace(/\s/g,'').toLowerCase();
  const rows = pack.tiles.flatMap((t,i) => {
    if (!t.price || !clean(t.name).includes(clean(query))) return [];
    const own = s.owners[i];
    const group = t.group !== undefined ? pack.groups[t.group] : null;
    const status = own ? s.players[own.owner].name+' · '+levelName(s,i,own.level)
      : '미소유 · '+(group?.name ?? '명소');
    const fee = own ? toll(s,i) : baseToll(s,i);
    const row = pack.market[t.name];
    const market = row ? `<p>${row.landFactor ? '대지 거래 환산' : '아파트 실거래'} · ${row.sales.toLocaleString('ko-KR')}건 · ㎡당 중앙값 ${row.median.toLocaleString('ko-KR')}만 원</p>` : '';
    const levels = ([0,1,2,3] as const).map(l =>
      `<div ${own?.level === l ? 'class="current"' : ''}><span>${esc(levelName(s,i,l))}</span><span>${won(buildCost(s,i,l))}</span><span>${won(baseToll(s,i,l))}</span></div>`).join('');
    return [{ i, price:t.price, fee, html:`<details data-lot="${i}">
      <summary><span class="price-place"><i style="--lot:${group?.color ?? '#eec67d'}">${i}</i>
        <span><strong>${esc(t.name)}</strong><small>${esc(status)}</small></span></span>
        <b>${won(t.price)}</b><span>${won(fee)}<small>${own ? '현재' : '기본'}</small></span></summary>
      <section>${own ? `<p>소유자 ${esc(s.players[own.owner].name)} · 평가액 ${won(tileValue(s,i))}</p>` : ''}
        <div class="price-steps"><div><span>단계</span><span>매입·증축비</span><span>기본 통행료</span></div>${levels}</div>
        <p>${group ? '첫 줄은 땅값, 그 아래는 한 단계씩 올리는 비용이에요.' : '명소 한 곳 기준이에요. 가진 명소 수만큼 통행료가 늘어요.'}</p>
        ${t.basePrice ? `<p>매입 할증액의 ${SEOUL_TOLL_PREMIUM*100}%를 통행료 기준가에 더해요.</p>` : ''}${market}
      </section></details>` }];
  });
  if (sort === 'price') rows.sort((a,b) => b.price-a.price);
  if (sort === 'fee') rows.sort((a,b) => b.fee-a.fee);
  return rows;
}

export function setupPrices(state: () => GameState | null, tiles: Quad[], blocked: () => boolean) {
  const dialog = document.createElement('dialog');
  dialog.id = 'priceBook';
  dialog.setAttribute('aria-labelledby','priceTitle');
  dialog.innerHTML = `<header><h2 id="priceTitle">땅값 조회</h2><span data-choice-time role="timer" hidden></span>
    <button type="button" autofocus>닫기</button></header>
    <div class="price-tools"><input type="search" aria-label="땅·명소 검색" placeholder="땅·명소 이름 검색">
      <select aria-label="정렬 기준"><option value="index">판 순서</option><option value="price">비싼 땅부터</option>
      <option value="fee">높은 통행료부터</option></select></div>
    <div class="price-head"><span>장소 · 소유자</span><span>매입 정가</span><span>통행료</span></div>
    <div class="price-list"></div><footer>장소를 누르면 단계별 비용을 볼 수 있어요. 통행료는 쿠폰 적용 전 금액이에요.</footer>`;
  document.body.append(dialog);
  const query = dialog.querySelector('input')!;
  const sort = dialog.querySelector('select')!;
  const list = dialog.querySelector<HTMLElement>('.price-list')!;
  let seq = -1;
  function render(preserve = false) {
    const s = state();
    if (!s) return;
    seq = s.seq;
    const opened = preserve ? [...list.querySelectorAll('details[open]')].map(el=>el.getAttribute('data-lot')) : [];
    const top = preserve ? list.scrollTop : 0;
    const rows = priceRows(s,query.value,sort.value);
    dialog.querySelector('h2')!.textContent = packOf(s).name+' 땅값 조회';
    list.innerHTML = rows.map(r=>r.html).join('') || '<p>일치하는 장소가 없어요.</p>';
    for (const id of opened) list.querySelector('details[data-lot="'+id+'"]')?.setAttribute('open','');
    list.scrollTop = top;
  }
  function open(i?: number) {
    const s = state();
    if (!s || blocked() || dialog.open || (i !== undefined && !packOf(s).tiles[i]?.price)) return;
    query.value = '';
    sort.value = 'index';
    render();
    dialog.showModal();
    if (i !== undefined) {
      const detail = list.querySelector<HTMLDetailsElement>('details[data-lot="'+i+'"]')!;
      detail.open = true;
      detail.scrollIntoView({block:'start'});
    }
  }
  query.oninput = () => render();
  sort.onchange = () => render();
  document.getElementById('pricesBtn')!.onclick = () => open();
  dialog.querySelector('button')!.onclick = () => dialog.close();
  dialog.addEventListener('click',e => {
    if (e.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (e.clientX < r.left || e.clientY < r.top || e.clientX >= r.right || e.clientY >= r.bottom) dialog.close();
  });
  const world = document.getElementById('world')!;
  document.getElementById('stage')!.addEventListener('click', e => {
    if (e.defaultPrevented || !(e.target instanceof Element) ||
        e.target.closest('button,input,dialog,#chips,.pawn,#dock,#coach,#dicefx,#cap,#chancePop,#seasonCard,#tollPop,.deed,.payday')) return;
    const rect = world.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const i = tileAt(tiles,(e.clientX-rect.left)*world.offsetWidth/rect.width,(e.clientY-rect.top)*world.offsetHeight/rect.height);
    if (i >= 0) open(i);
  });
  return {
    update(s: GameState) { if (dialog.open && s.seq !== seq) render(true); },
    close() { if (dialog.open) dialog.close(); },
  };
}
