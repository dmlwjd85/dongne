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
