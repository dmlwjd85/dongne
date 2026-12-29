// 안내원 녹음에 쓸 글 뽑기. 글을 새로 쓰거나 고친 뒤에 돌린다. 자세한 순서는 docs/음성-음악.md
//   node scripts/guide-lines.mjs lines.json     → 녹음이 없는 글만 {지문: {text, say}} 로 적는다
//   node scripts/guide-lines.mjs all.json --all → 있는 것까지 모두
//   node scripts/guide-lines.mjs --prune        → 어느 판에서도 쓰지 않는 녹음을 지운다
import { mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { createServer } from 'vite';

const DIR = 'public/voice/g', args = process.argv.slice(2), out = args.find((a) => !a.startsWith('--'));
const vite = await createServer({ server: { middlewareMode: true }, appType: 'custom', logLevel: 'error' });
const { guideTexts } = await vite.ssrLoadModule('/src/voice/guide-list.ts');
const all = guideTexts();
await vite.close();

// 글자 그대로 읽히면 틀리는 이름. 소리 나는 대로 적는다
const READ = {
  '365세이프타운': '삼육오 세이프타운', 'SK하이닉스': '에스케이 하이닉스', '김천(구미)역': '김천구미역', '12폭포': '십이폭포',
  '봉명2·송정동': '봉명이, 송정동', '불로·봉무동': '불로, 봉무동', '운천·신봉동': '운천, 신봉동', '율량·사천동': '율량, 사천동',
  '아트벙커B39': '아트벙커 비삼구', '안성3·1운동기념관': '안성 삼일운동기념관', '의왕ICD': '의왕 아이시디', '83타워': '팔삼타워',
  '창선·삼천포대교': '창선 삼천포대교', '간월암': '가눠람',
};
const say = (text) => {
  for (const [from, to] of Object.entries(READ)) text = text.replaceAll(from, to);
  return text.replace(/(\d)동/g, (_, n) => '영일이삼사오육칠팔구'[n] + '동');
};

mkdirSync(DIR, { recursive: true });
const have = new Set(readdirSync(DIR).filter((f) => f.endsWith('.mp3')).map((f) => f.slice(0, -4)));
const lines = [...all].filter(([mark]) => args.includes('--all') || !have.has(mark)).map(([mark, text]) => [mark, { text, say: say(text) }]);
const odd = lines.filter(([, l]) => /[^가-힣\s.,!?~]/.test(l.say));
const stale = [...have].filter((mark) => !all.has(mark));
console.log(`안내 글 ${all.size}줄, 녹음 ${have.size}개, 녹음할 글 ${lines.length}줄, 쓰지 않는 녹음 ${stale.length}개`);
if (odd.length) console.log(`숫자나 영문이 남은 줄 ${odd.length}개. READ에 읽는 법을 더하세요:\n${odd.map(([, l]) => '  ' + l.say).join('\n')}`);
if (out) writeFileSync(out, JSON.stringify(Object.fromEntries(lines), null, 1) + '\n');
if (args.includes('--prune')) for (const mark of stale) rmSync(`${DIR}/${mark}.mp3`);
