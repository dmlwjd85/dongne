/**
 * 상점 화면 (스토어 앱에서만). 홈 화면 아래에 "상점" 단추를 넣고, 누르면 상품 목록을 보여 준다.
 * 값은 스토어가 알려 준 그대로 보여 주고, 사기를 누르면 스토어의 결제 창이 뜬다.
 */
import './shop.css';
import { buy, onOwnedChange, restore, shopItems, type ShopItem } from './purchases';

const esc = (t: string): string => t.replace(/[&<>"']/g, (m) => `&#${m.charCodeAt(0)};`);

let dlg: HTMLDialogElement | null = null;
let items: ShopItem[] | null = null; // null = 불러오는 중
let msg = '';
let busy = false;

function render(): void {
  if (!dlg) return;
  const list =
    items === null
      ? '<p class="shint">불러오는 중…</p>'
      : items.length === 0
        ? '<p class="shint">아직 준비 중이에요. 곧 만나요!</p>'
        : `<ul class="slist">${items
            .map(
              (it) =>
                `<li><div><b>${esc(it.name)}</b><small>${esc(it.note)}</small></div>${
                  it.owned ? '<span class="sown">가지고 있어요</span>' : `<button type="button" class="primary" data-buy="${esc(it.id)}" ${busy ? 'disabled' : ''}>${esc(it.price)}</button>`
                }</li>`,
            )
            .join('')}</ul>`;
  dlg.innerHTML = `<h2>상 점</h2>${list}${msg ? `<p class="smsg" role="status">${esc(msg)}</p>` : ''}
    <p class="shint">결제는 이 기기의 스토어 계정으로 해요. 실제 돈이 나가니 어린이는 보호자와 함께 해 주세요.</p>
    <div class="sbtns"><button type="button" data-do="restore" ${busy ? 'disabled' : ''}>구매 복원</button><button type="button" class="ghost" data-do="close">닫기</button></div>`;
}

async function reload(): Promise<void> {
  items = await shopItems();
  render();
}

async function onClick(e: Event): Promise<void> {
  const t = (e.target as HTMLElement).closest<HTMLElement>('[data-buy],[data-do]');
  if (!t || busy || !dlg) return;
  if (t.dataset.do === 'close') return dlg.close();
  busy = true;
  msg = '';
  render();
  if (t.dataset.do === 'restore') {
    await restore();
    msg = '이 계정으로 산 것을 다시 확인했어요.';
  } else if (t.dataset.buy) {
    const r = await buy(t.dataset.buy);
    msg = { ok: '고마워요! 바로 적용됐어요.', cancel: '', pending: '결제가 끝나면 적용돼요.', fail: '결제가 되지 않았어요. 잠시 뒤 다시 해 주세요.' }[r];
  }
  busy = false;
  await reload();
}

/** 홈 화면에 상점 단추를 넣는다 */
export function mountShop(): void {
  const bar = document.querySelector('#home .happs');
  if (!bar || dlg) return;
  const btn = document.createElement('button');
  btn.id = 'hShop';
  btn.className = 'happ';
  btn.textContent = '상점';
  bar.prepend(btn);
  dlg = document.createElement('dialog');
  dlg.id = 'shop';
  dlg.setAttribute('aria-label', '상점');
  document.body.append(dlg);
  dlg.addEventListener('click', (e) => void onClick(e));
  btn.addEventListener('click', () => {
    msg = '';
    items = null;
    render();
    dlg?.showModal();
    void reload();
  });
  onOwnedChange(() => {
    if (dlg?.open && !busy) void reload();
  });
}
