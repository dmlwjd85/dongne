import { won } from '../engine/engine';
import { MAN } from '../engine/rules';
import type { GameState, Pending } from '../engine/types';
import { esc } from './text';

export function sellerChoices(s: GameState, offer: Extract<Pending, {kind: 'tradeOwner'}>, place: string,
  ui: 'classic' | 'living', timed = true) {
  const buyer = s.players[offer.buyer];
  const min = offer.price / MAN + 1, max = Math.floor(buyer.cash / MAN);
  const attr = (reply: 'accept' | 'counter' | 'reject') => ui === 'living'
    ? `data-a='${JSON.stringify({type:'answer',reply})}'`
    : reply === 'counter' ? 'data-act="counter"' :
      `data-act="answer" data-reply="${reply}" ${reply === 'reject' ? 'data-auto="1"' : ''}`;
  return `<p><b>${esc(buyer.name)}</b>님의 구매 제안 · <b>${esc(place)} ${won(offer.price)}</b></p>
    <div class="btns"><button type="button" ${attr('accept')}>${won(offer.price)}에 팔기</button>
    <button type="button" class="ghost" ${attr('reject')}>거절하기</button></div>
    ${min > max ? '' : `<details class="counter-offer">
      <summary>더 받고 싶어요 · 내 판매가 입력</summary>
      <p>내가 받고 싶은 금액을 한 번만 보낼 수 있어요. 상대가 동의해야 팔려요.</p>
      <label class="money">내 판매가 <input id="counterPrice" type="number" inputmode="numeric" required min="${min}" max="${max}" step="1" autocomplete="off"> 만 원</label>
      <small>입력 가능 금액 · ${min === max ? min : min+'~'+max}만 원</small>
      <div class="btns"><button type="button" class="primary" data-counter-send disabled ${attr('counter')}>판매가를 입력해 주세요</button></div>
    </details>`}
    ${timed ? '<p class="muted">시간 안에 답하지 않으면 거절돼요.</p>' : ''}`;
}

/** A draft is never sent by opening the form, pressing Enter or letting the clock expire. */
export function bindCounter(host: HTMLElement) {
  host.addEventListener('input', e => {
    const input = e.target;
    if (!(input instanceof HTMLInputElement) || input.id !== 'counterPrice') return;
    const send = host.querySelector<HTMLButtonElement>('[data-counter-send]');
    if (!send) return;
    send.disabled = !input.validity.valid;
    send.textContent = send.disabled ? '판매가를 입력해 주세요' : `${won(input.valueAsNumber * MAN)}에 팔겠다고 보내기`;
  });
}
