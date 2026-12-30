import './choices.css';

const titles = {
  roll: '내 차례', skill: '필살기 선택', skillToll: '통행료와 필살기',
  march: '만세 행진', chancePick: '찬스 카드 선택', island: '무인도 탈출',
  buy: '땅 구매', spot: '명소 구매', build: '건물 업그레이드', grow: '명소 키우기', salaryBuild: '월급날 증축',
  payday: '월급날', saleOffer: '출발선 땅 팔기', saleAsk: '땅이 나왔어요!', saleBid: '값 써내기',
  tradeOffer: '흥정하기', tradeOwner: '내 땅 팔기', tradeBuyer: '판매가 확인',
  pickSpot: '명소 선택', travel: '여행지 선택', festival: '축제 열기', raise: '땅 팔기',
};

// Keep the one live set of action controls and its pointer/keyboard listeners.
// Folding hides the form without rebuilding it or committing a game action.
export function setupChoices(cancelAim) {
  const $ = id => document.getElementById(id);
  const layer = $('choiceLayer'), panel = $('choiceDialog'), act = $('act');
  const back = $('choiceBack'), home = act.parentNode;
  const active = () => act.parentNode === panel;
  const visible = () => active() && !layer.hidden && !panel.hidden;
  let map = null;
  const onMap = () => !!map && active() && !layer.hidden && panel.hidden;
  function setMap(next) {
    map = next;
    $('choiceHide').textContent = map ? '지도에서 선택' : '판 보기';
  }
  function fold(on) {
    cancelAim();
    panel.hidden = on;
    back.hidden = !on || !!map;
    if (map && on) return map.show(() => fold(false));
    map?.hide();
    (on ? back : panel).focus({preventScroll:true});
  }
  $('choiceHide').onclick = () => fold(true);
  back.onclick = () => fold(false);
  window.addEventListener('keydown', e => {
    if (e.key !== 'Escape' || e.repeat || e.defaultPrevented || layer.hidden ||
        !$('home').hidden || document.body.classList.contains('sidefull') ||
        document.querySelector('dialog[open]') || document.fullscreenElement ||
        window.DongnePlaygroundScreen?.state === 'on') return;
    e.preventDefault();
    fold(!panel.hidden);
  });
  return {
    visible, onMap,
    // A skill review is a separate screen. Folding it must never expose a
    // second set of targets while the original action awaits confirmation.
    review() {
      const picker = map, fromMap = onMap();
      if (fromMap) fold(false);
      setMap(null);
      return () => {
        setMap(picker);
        if (fromMap) fold(true);
      };
    },
    open({action, hero, color, label, cash, html, paused, makeMap}) {
      map?.hide();
      cancelAim();
      const title = titles[action] || '행동 선택';
      $('choiceWho').textContent = action === 'buy' ? label : label + ' · ' + cash;
      $('choiceTitle').textContent = title;
      $('choiceHero').src = 'img/' + hero + '-cheer-body.webp';
      panel.style.setProperty('--seat', color);
      panel.dataset.action = action;
      $('choiceResume').textContent = (action === 'roll' ? '주사위 굴리기' : title) + ' 계속하기';
      act.innerHTML = html;
      if (!active()) panel.appendChild(act);
      act.scrollTop = 0;
      layer.hidden = paused;
      panel.hidden = false;
      back.hidden = true;
      setMap(makeMap?.(act) ?? null);
      if (map) return fold(true);
      if (!paused && !document.querySelector('dialog[open]') && !document.body.classList.contains('sidefull'))
        panel.focus({preventScroll:true});
    },
    pause(on) {
      if (on) cancelAim();
      layer.hidden = on || !active();
    },
    close() {
      map?.hide();
      map = null;
      if (!active()) return;
      cancelAim();
      layer.hidden = true;
      act.replaceChildren();
      home.appendChild(act);
    },
  };
}
