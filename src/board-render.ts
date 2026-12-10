import { PACKS } from './packs';
import { BOARD_ART_CSS, renderBoardArt } from './ui/board-art';

const id = new URLSearchParams(location.search).get('pack') ?? 'dangjin';
const style = document.createElement('style');
style.textContent = BOARD_ART_CSS;
document.head.append(style);
document.getElementById('stage')!.innerHTML = renderBoardArt(PACKS[id], import.meta.env.BASE_URL);
(window as unknown as { boardReady: Promise<unknown> }).boardReady = document.fonts.ready.then(() =>
  Promise.all(
    ['frame', 'map'].map(
      (k) =>
        new Promise((ok) => {
          const src = (PACKS[id].art as Record<string, string> | undefined)?.[k];
          if (!src) return ok(null);
          const im = new Image();
          im.onload = im.onerror = ok;
          im.src = import.meta.env.BASE_URL + src;
        }),
    ),
  ),
);
