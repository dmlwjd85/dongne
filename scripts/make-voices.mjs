// 더빙 음성 만들기 (일레븐랩스)
// 쓰는 법:
//   1) src/voice/lines.json 의 voices.*.id 에 일레븐랩스 목소리 ID를 적는다 (안내원 1 + 캐릭터 6).
//   2) ELEVENLABS_API_KEY=키 node scripts/make-voices.mjs            → 없는 파일만 만든다
//      ELEVENLABS_API_KEY=키 node scripts/make-voices.mjs --force    → 모두 다시 만든다
//      ELEVENLABS_API_KEY=키 node scripts/make-voices.mjs arrive-15 sejong-landmark  → 고른 것만
// 결과: public/voice/<이름>.mp3. 다시 빌드하면 게임이 알아서 틀어 준다. 키는 파일에 적지 말 것.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';

const KEY = process.env.ELEVENLABS_API_KEY;
if (!KEY) console.warn('ELEVENLABS_API_KEY 가 없어요. 클라우드 환경의 네트워크 비밀값이 키를 붙여 준다고 보고 그대로 보냅니다.');
const L = JSON.parse(readFileSync(new URL('../src/voice/lines.json', import.meta.url), 'utf8'));
const args = process.argv.slice(2);
const force = args.includes('--force');
const only = args.filter((a) => !a.startsWith('--'));
const model = process.env.ELEVEN_MODEL ?? L.model ?? 'eleven_v3';
const useTags = model === 'eleven_v3';

const jobs = [
  ...Object.entries(L.guide).map(([key, l]) => ({ key, who: 'guide', ...l })),
  ...Object.entries(L.chars).flatMap(([who, g]) => Object.entries(g).map(([grade, l]) => ({ key: `${who}-${grade}`, who, ...l }))),
  // 시티투어 캐릭터 한마디 (talk-<캐릭터>-<번호>)
  ...Object.entries(L.talk ?? {}).flatMap(([who, list]) => list.map((l, i) => ({ key: `talk-${who}-${i + 1}`, who, ...l }))),
].filter((j) => !only.length || only.includes(j.key));

mkdirSync('public/voice', { recursive: true });
let made = 0;
for (const j of jobs) {
  const out = `public/voice/${j.key}.mp3`;
  if (!force && existsSync(out)) continue;
  const voice = process.env[`ELEVEN_VOICE_${j.who.toUpperCase()}`] || L.voices[j.who]?.id;
  if (!voice) {
    console.warn(`건너뜀 ${j.key}: ${j.who} 목소리 ID가 없어요 (lines.json voices.${j.who}.id)`);
    continue;
  }
  const text = useTags && j.tag ? `${j.tag} ${j.text}` : j.text;
  const res = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${voice}?output_format=mp3_44100_128`, {
    method: 'POST',
    headers: { ...(KEY ? { 'xi-api-key': KEY } : {}), 'content-type': 'application/json', accept: 'audio/mpeg' },
    body: JSON.stringify({ text, model_id: model }),
  });
  if (!res.ok) {
    console.error(`실패 ${j.key}: ${res.status} ${(await res.text()).slice(0, 200)}`);
    continue;
  }
  writeFileSync(out, Buffer.from(await res.arrayBuffer()));
  made++;
  console.log(`만듦 ${out}  "${j.text}"`);
}
console.log(`끝: ${made}개 만듦 (전체 ${jobs.length}개)`);
