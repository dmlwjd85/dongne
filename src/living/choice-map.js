import {packOf, travelFee, tollAfterCoupon, won} from '../engine/engine';
import {skillOf, GWANSUN_DISCOUNT, SEJONG_DISCOUNT, YEONGSIL_RATE} from '../engine/skills';
import {SALARY_BUILD_DISCOUNT} from '../engine/rules';

const discount = rate => Math.round((1-rate)*100) + '% 할인';
import {mapOverlay} from './map-overlay.js';

// Index the controls already offered by the game. The list remains the only
// draft: switching views cannot buy a lot, spend a skill or restart a clock.
function indexChoices(host, player, count) {
  const options = new Map();
  let skip;
  for (const button of host.querySelectorAll('button:enabled')) {
    const {tog, cost, a, closeUlt, saleTile, saleBack} = button.dataset;
    if (saleBack != null || closeUlt != null) skip = button;
    if (saleTile != null) options.set(+saleTile,{button});
    if (tog != null) {
      if (+cost <= player.cash) options.set(+tog,{button,cost:+cost});
      continue;
    }
    if (!a) continue;
    const {type, tile, tiles, sum, yes} = JSON.parse(a);
    if (type === 'skill') {
      if (sum != null) options.set((player.pos + sum) % count,{button,sum});
      else if (tiles?.length === 1) options.set(tiles[0],{button});
    } else if (type === 'roll' || type === 'march' || yes === false || tile === null) skip = button;
    else if (type !== 'sale' && Number.isInteger(tile)) options.set(tile,{button});
  }
  return {options, skip};
}

export function choiceMap({state,action,host,world,tiles,regions,zones,fit,activate}) {
  if (!['travel','pickSpot','saleOffer','festival','payday','salaryBuild','skill','march'].includes(action)) return null;
  const pending = state.pending, seat = pending.actor, player = state.players[seat], pack = packOf(state);
  const {options, skip} = indexChoices(host,player,tiles.length);
  const pickSpot = action === 'pickSpot', selling = action === 'saleOffer';
  if (!options.size || (!skip && !pickSpot)) return null;
  const travel = action === 'travel', skill = action === 'skill', march = action === 'march';
  const festival = action === 'festival';
  const multi = host.querySelector('[data-multi]');
  const max = Number(multi?.dataset.max);
  const submit = host.querySelector('[data-multi-go]');
  const sale = host.querySelector('[data-sale-open]');
  const $ = id => document.getElementById(id);
  const bar = $('travelBar'), hint = $('travelHint'), cost = $('travelCost');
  const list = $('travelList'), cancel = $('travelRoll'), confirm = $('mapConfirm'), sell = $('mapSell');
  const fee = travel ? travelFee(state,seat) : 0;
  const title = travel ? (pending.double ? '더블! ' : '') + '여행할 곳을 누르세요'
    : selling ? '팔 땅이나 명소를 누르세요'
    : pickSpot ? '명소 순례 · 갈 명소를 누르세요'
    : festival ? '축제를 열 곳을 누르세요'
    : march ? '만세 행진 · 살 곳을 고르세요'
    : skill ? skillOf(player.char).ult + ' · ' + (multi ? '최대 '+max+'곳' : '한 곳 선택')
    : '월급날 · 키울 곳을 누르세요';
  const help = travel ? '여행비 ' + (fee ? won(fee) : '무료')
    : selling ? '고른 뒤 가격을 정하고 내놓아요'
    : pickSpot ? '출발을 지나면 월급을 받아요'
    : festival ? '내 땅이나 명소 한 곳의 기본 통행료 2배'
    : march ? '지나온 빈 땅·명소 ' + discount(GWANSUN_DISCOUNT)
    : skill ? ({
      sejong:'빈 땅·명소 ' + discount(SEJONG_DISCOUNT), yeongsil:'내 땅·명소 증축비 ' + discount(YEONGSIL_RATE),
      saimdang:'명소를 랜드마크로 완성', jeongho:'주사위 대신 원하는 칸으로 이동',
      seondeok:'2~12칸 이동 · 빈 땅·명소 반값'
    })[player.char] : '증축비 ' + discount(SALARY_BUILD_DISCOUNT);
  const chosen = new Set(), blocked = new Set();
  let total = 0;
  const overlay = mapOverlay({world,tiles,regions,zones:zones(),options,travel,hover,select});

  function hover(i) {
    const selected = chosen.size;
    const active = !multi && selected ? chosen.values().next().value : i;
    const option = options.get(active);
    hint.textContent = title;
    cost.textContent = help;
    if (multi && selected) {
      hint.textContent = [...chosen].map(k=>pack.tiles[k].name).join(' · ');
      cost.textContent = selected + '곳 · ' + won(total) + ' · 남는 돈 ' + won(player.cash-total);
    }
    if (!option) return;
    const name = pack.tiles[active].name;
    if (travel) {
      hint.textContent = name + ' · 눌러서 여행';
      const owner = state.owners[active]?.owner;
      const toll = owner != null && owner !== seat ? tollAfterCoupon(state,seat,active) : 0;
      cost.textContent = help + (toll ? ' · 통행료 ' + won(toll) : owner === seat ? ' · 내 땅' : '');
    } else if (blocked.has(active)) {
      hint.textContent = name;
      cost.textContent = selected >= max ? '다른 곳을 먼저 해제하세요' : '현금이 ' + won(total+option.cost-player.cash) + ' 부족해요';
    } else if (!multi || !chosen.has(active)) {
      hint.textContent = (option.sum ? option.sum + '칸 · ' : '') + name;
      const small = option.button.querySelector('small');
      const detail = Array.from(small?.childNodes ?? [], n=>n.textContent).filter(s=>s && s!==name).join(' · ');
      cost.textContent = detail + (multi && selected ? ' · 잔액 ' + won(player.cash-total) : '');
    }
  }
  function refresh() {
    if (multi) {
      chosen.clear();
      blocked.clear();
      total = 0;
      for (const [i,opt] of options) if (opt.button.classList.contains('on')) {
        chosen.add(i);
        total += opt.cost;
      }
      for (const [i,opt] of options) {
        if (!chosen.has(i) && (chosen.size >= max || total + opt.cost > player.cash)) blocked.add(i);
      }
    }
    overlay.update(chosen,blocked);
    confirm.disabled = !chosen.size;
    confirm.textContent = multi ? (march ? '매입' : '선택 확인') + (chosen.size ? ' '+chosen.size+'곳' : '')
      : pickSpot ? '명소로 이동' : festival ? '축제 열기' : '증축하기';
    hover();
  }
  function select(i) {
    if (blocked.has(i)) return hover(i);
    const {button} = options.get(i);
    // A sale tap opens pricing only. The final listing button is never a target.
    if (travel || selling || (skill && !multi)) return activate(button);
    if (multi) activate(button);
    else {
      const remove = chosen.has(i);
      chosen.clear();
      if (!remove) chosen.add(i);
    }
    refresh();
  }
  return {
    show(showList) {
      bar.dataset.action = action;
      bar.setAttribute('aria-label',title);
      list.onclick = showList;
      cancel.hidden = !skip;
      cancel.textContent = travel ? (pending.now ? '여기 머물기' : pending.double ? '한 번 더 굴리기' : '주사위 굴리기')
        : selling ? '월급날로' : skip?.textContent ?? '';
      cancel.onclick = skip ? () => activate(skip) : null;
      sell.hidden = !sale;
      if (sale) sell.onclick = () => activate(sale);
      confirm.hidden = travel || selling || (skill && !multi);
      confirm.onclick = () => {
        if (!chosen.size || confirm.disabled) return;
        activate(submit ?? options.get(chosen.values().next().value).button);
      };
      refresh();
      overlay.show();
      bar.hidden = false;
      fit();
      list.focus({preventScroll:true});
    },
    hide() {
      overlay.hide();
      confirm.onclick = cancel.onclick = sell.onclick = list.onclick = null;
      if (!bar.hidden) { bar.hidden = true; fit(); }
    }
  };
}
