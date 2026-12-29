/* 게임 시작 지역. 비춤에서는 현재 프로필에, 단독 실행에서는 기기에 저장한다. */
import { bindFullscreen } from './fullscreen';
import { REGIONS, built, findTowns, placeOf, townOf, type RegionId, type Town } from './places';
import { POINT_RULES, bonusOf, chooseHome, freeCityFor, moveAfter, wallet } from './points';

const LATER = 'dongne-hometown-later';
function laterStore(hasProgress: boolean) {
  return 'bichumReady' in window || hasProgress ? localStorage : sessionStorage;
}
/** 처음 화면에서 먼저 물어볼까? 이미 도시를 연 사람은 한 번만, 새로 온 사람은 고를 때까지 켤 때마다 묻는다 */
export function shouldAskHome(): boolean {
  const w = wallet();
  try { return w.home === null && !laterStore(!!w.open.length).getItem(LATER); } catch { return w.home === null; }
}
const later = () => {
  try { laterStore(!!wallet().open.length).setItem(LATER, '1'); } catch { /* 사생활 보호 모드 */ }
};
/** 받침에 맞춰 붙인다: 서울은, 충주는 */
const eun = (name: string) => name + (/[가-힣]$/.test(name) && (name.charCodeAt(name.length - 1) - 0xac00) % 28 ? '은' : '는');

/** 창을 띄우고, 고르면 무료로 열린 도시의 id 를 돌려준다. 고르지 않고 닫으면 null */
export function askHome(): Promise<string | null> {
  const before = wallet();
  const box = document.createElement('dialog');
  box.className = 'city-find hometown';
  box.setAttribute('aria-labelledby', 'homeAsk');
  let result: string | null = null;
  const done = new Promise<string | null>((resolve) => {
    box.onclose = () => {
      if (wallet().home === null) later();
      box.remove();
      resolve(result);
    };
  });

  const wait = moveAfter(before, Date.now());
  const list = (query = '', region: RegionId | '' = '') => {
    box.innerHTML = `<header><div><h2 id="homeAsk">시작 지역을 고르세요</h2><p>${before.home
      ? `지금 시작 지역은 ${townOf(before.home)!.name}이에요.`
      : 'bichumReady' in window
      ? (window as Window & { bichumGuest?: boolean }).bichumGuest
        ? '한 지역을 무료로 열어요. 체험 기록은 이 탭에 임시 저장돼요.'
        : '한 지역을 무료로 열어요. 시작 지역과 진행 기록은 내 비춤 프로필에 저장돼요.'
      : '그 도시는 무료로 열려요. 이 기기에만 적어 두고 친구에게는 보이지 않아요.'}</p></div>
      <input type="search" placeholder="이름이나 첫소리 (예: 수원, ㅅㅇ)" aria-label="시작 지역 이름" autocomplete="off"></header>
      <nav aria-label="권역">${REGIONS.map((r) => `<button data-region="${r.id}">${r.name}</button>`).join('')}</nav>
      <div class="found"></div><footer><button type="button" data-fullscreen hidden></button><button class="shut">${before.home ? '그대로 둘게요' : '나중에 고를게요'}</button></footer>`;
    bindFullscreen(box.querySelector<HTMLButtonElement>('[data-fullscreen]')!);
    const input = box.querySelector('input')!, found = box.querySelector<HTMLElement>('.found')!;
    const draw = () => {
      const hits = findTowns(input.value).filter((t) => !region || input.value.trim() || t.region === region);
      found.innerHTML = REGIONS.map((r) => {
        const here = hits.filter((t) => t.region === r.id);
        return here.length ? `<h3>${r.name}</h3><div>${here.map((t) =>
          `<button data-v="${t.id}" class="${t.id === before.home ? 'open' : ''}" ${t.id === before.home ? 'disabled' : ''}>${t.name}</button>`).join('')}</div>` : '';
      }).join('') || '<p>그런 곳을 찾지 못했어요. 구나 동 대신 시나 군 이름으로 찾아 보세요.</p>';
      box.querySelectorAll<HTMLElement>('[data-region]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.region === region && !input.value.trim())));
      found.scrollTop = 0;
    };
    input.value = query;
    input.oninput = draw;
    input.onkeydown = (e) => {
      const first = found.querySelector<HTMLElement>('[data-v]:enabled');
      if (e.key === 'Enter' && input.value.trim() && first) first.click();
    };
    box.querySelector<HTMLElement>('nav')!.onclick = (e) => {
      const id = (e.target as Element).closest<HTMLElement>('[data-region]')?.dataset.region as RegionId | undefined;
      if (!id) return;
      region = region === id ? '' : id;
      input.value = '';
      draw();
    };
    found.onclick = (e) => {
      const id = (e.target as Element).closest<HTMLElement>('[data-v]')?.dataset.v;
      if (id) confirm(townOf(id)!, () => list(input.value, region));
    };
    box.querySelector<HTMLElement>('.shut')!.onclick = () => box.close();
    draw();
  };

  const confirm = (t: Town, back: () => void) => {
    const id = freeCityFor(t.id), city = placeOf(id)!.name;
    const had = before.open.includes(id), closing = before.free && before.free !== id ? placeOf(before.free)?.name : '';
    box.innerHTML = `<div class="sure"><img src="${import.meta.env.BASE_URL}img/destinations/${id}.webp" alt="">
      <h2 id="homeAsk">${eun(t.name)} 어때요?</h2>
      <p>${built(t.id) ? (had ? `${city}편은 이미 열려 있어요.` : `<b>${city}편</b>을 무료로 열어 드려요.`)
      : `${eun(t.name)} 아직 게임판이 없어서 ${had ? `가까운 <b>${city}편</b>을 그대로 쓰면 돼요.` : `가까운 <b>${city}편</b>을 먼저 무료로 열어 드려요.`}${
        placeOf(t.id) ? ` ${t.name}편이 나오면 저절로 열려요.` : ''}`}</p>
      <p>여기서 멀리 있는 도시일수록 싸게 열 수 있어요.${bonusOf(t.id) ? ` 인구가 적은 곳이라 완주할 때마다 <b>${bonusOf(t.id)}포인트</b>를 더 받아요.` : ''}</p>
      ${before.home ? `<p>${closing ? `무료로 열려 있던 ${closing}편은 닫혀요. ` : ''}포인트로 연 도시는 그대로예요. 바꾸고 나면 ${POINT_RULES.moveDays}일 동안은 다시 바꿀 수 없어요.</p>` : ''}
      <button class="primary" data-yes>${t.name} 선택하기</button><button data-no>다시 고르기</button></div>`;
    box.querySelector<HTMLElement>('[data-yes]')!.onclick = () => { result = chooseHome(t.id); box.close(); };
    box.querySelector<HTMLElement>('[data-no]')!.onclick = back;
    box.querySelector<HTMLElement>('[data-yes]')!.focus();
  };

  if (wait) {
    const day = new Date(wait);
    box.innerHTML = `<div class="sure"><h2 id="homeAsk">시작 지역은 ${townOf(before.home!)!.name}이에요</h2>
      <p>얼마 전에 바꿔서 ${day.getMonth() + 1}월 ${day.getDate()}일부터 다시 바꿀 수 있어요.</p><button class="primary shut">알겠어요</button></div>`;
    box.querySelector<HTMLElement>('.shut')!.onclick = () => box.close();
  } else list();
  document.body.append(box);
  box.showModal();
  return done;
}
