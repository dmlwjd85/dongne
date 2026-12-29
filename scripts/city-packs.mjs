// Inspect the source folders independently of the in-game menu. A missing menu
// entry must fail the review instead of excluding that destination from it.
import { readdirSync, existsSync, readFileSync } from 'node:fs';

const root = new URL('../src/packs/', import.meta.url);
export const cityIds = readdirSync(root, { withFileTypes: true })
  .filter(entry => entry.isDirectory() && existsSync(new URL(entry.name + '/index.ts', root)))
  .map(entry => entry.name).sort();

export function modelsFor(id) {
  if (!cityIds.includes(id)) throw Error('등록되지 않은 지역팩 ' + id);
  return JSON.parse(readFileSync(new URL(id + '/models.json', root), 'utf8'));
}

/** 명소마다 네 단계 이름. 처음 열여섯 도시는 stages.json에, 전국편은 city.json에 있다. */
export function stagesFor(id) {
  const file = name => new URL(id + '/' + name, root);
  if (existsSync(file('stages.json'))) return JSON.parse(readFileSync(file('stages.json'), 'utf8'));
  return Object.fromEntries(JSON.parse(readFileSync(file('city.json'), 'utf8')).tiles.filter(t => t.kind === 'spot').map(t => [t.name, t.stages]));
}

/** 도시 개방과 상관없는 검사에서 모든 판을 열어 둔다. page.goto 앞에 부른다. */
export async function openAllCities(page) {
  await page.addInitScript(ids => {
    localStorage['dongne-wallet'] ??= JSON.stringify({ points: 0, home: 'dangjin', open: ids, games: [] });
  }, cityIds);
}
