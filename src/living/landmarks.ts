import { SPOT_LEVEL_NAMES } from '../engine/rules';
import { PACKS } from '../packs';
import { packId, packUi } from './packsel';
import { PITCH } from './pitch';
import './landmarks.css';

const models = import.meta.glob<Record<string, string>>('../packs/*/models.json', { eager: true, import: 'default' });

// Load only the selected model when the album opens. No tour or game state changes.
export function browseLandmarks() {
  const icons = models['../packs/' + packId + '/models.json'];
  const stops = PACKS[packId].tiles.filter(t => t.kind === 'spot' && icons[t.name]);
  const start = Math.max(0, stops.findIndex(t => t.name === PITCH[packId].picks[0][0]));
  const sites = [...stops.slice(start), ...stops.slice(0, start)];
  let index = 0;
  let level = 3;
  const dialog = document.createElement('dialog');
  dialog.className = 'landmarks';
  dialog.setAttribute('aria-label', packUi.region + ' 명소 구경');
  dialog.innerHTML = `
    <header><b>${packUi.region} 명소 구경</b><button class="dismiss" aria-label="닫기">닫기 ×</button></header>
    <section>
      <div class="miniature"><img alt=""></div>
      <div class="story" aria-live="polite">
        <small></small><h2></h2><p></p>
        <div class="tiers" role="group" aria-label="성장 단계"></div>
      </div>
    </section>
    <nav aria-label="명소 이동"><button>‹ 이전</button><select aria-label="명소 선택"></select><button>다음 ›</button></nav>`;
  const list = dialog.querySelector('select')!;
  sites.forEach(t => list.add(new Option(t.name)));
  const image = dialog.querySelector('img')!;
  const stages = Array.from({length: 4}, (_, i) => {
    const button = document.createElement('button');
    button.onclick = () => { level = i; show(); };
    dialog.querySelector('.tiers')!.append(button);
    return button;
  });
  function show() {
    const site = sites[index];
    const names = site.stageNames ?? SPOT_LEVEL_NAMES;
    list.selectedIndex = index;
    dialog.querySelector('small')!.textContent = String(index + 1).padStart(2,'0') + '  /  ' + sites.length;
    dialog.querySelector('h2')!.textContent = site.name;
    dialog.querySelector('p')!.textContent = site.intro ?? '';
    image.alt = site.name + ' · ' + names[level];
    image.src = import.meta.env.BASE_URL + 'img/city/' + packId + '/' + icons[site.name] + '-' + level + '.webp';
    stages.forEach((button,i) => {
      button.textContent = names[i];
      button.setAttribute('aria-pressed', String(i === level));
    });
  }
  function go(i: number) {
    index = (i + sites.length) % sites.length;
    show();
  }
  list.onchange = () => go(list.selectedIndex);
  const [prev,next] = dialog.querySelectorAll<HTMLButtonElement>('nav button');
  prev.onclick = () => go(index - 1);
  next.onclick = () => go(index + 1);
  dialog.onkeydown = e => {
    if (e.target === list) return;
    if (e.key === 'ArrowLeft') go(index - 1);
    if (e.key === 'ArrowRight') go(index + 1);
  };
  dialog.querySelector<HTMLButtonElement>('.dismiss')!.onclick = () => dialog.close();
  dialog.onclose = () => dialog.remove();
  document.body.append(dialog);
  show();
  dialog.showModal();
}
