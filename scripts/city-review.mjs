// Run against a built Vite preview. The sheets still need a visual review.
import { execFileSync } from 'node:child_process';
import { cityIds } from './city-packs.mjs';

const [id, url='http://localhost:4181/dongne/'] = process.argv.slice(2);
if (!cityIds.includes(id)) {
  console.error('npm run city:review -- <지역팩 ID> [미리보기 주소]\n선택 가능 지역', cityIds.join(', '));
  process.exit(1);
}
const root = new URL(url);
if (!root.pathname.endsWith('/')) root.pathname += '/';
root.search = root.hash = '';
const checks=['atlas','wallet','album','landmark','tablet','deed','fast','tile-life'];
if(id==='gyeongju')checks.push('printed');
for (const check of checks) {
  const local = ['landmark','tablet','printed'].includes(check);
  console.log('\n▶',check,local?id:'전체 지역');
  execFileSync(process.execPath,['scripts/'+check+'-check.mjs',root.href,...(local?[id]:[])],
    {stdio:'inherit'});
}
console.log('그림 검수 폴더  test-results/landmarks/  ·  대상',id);
