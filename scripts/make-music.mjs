// 배경음악 만들기 (제미나이 API · Lyria)
// 쓰는 법: GEMINI_API_KEY=키 node scripts/make-music.mjs [main|home] [--model lyria-3.5]
// 결과: public/bgm/<이름>.mp3. 문구는 docs/음성-음악.md 와 같다. 키는 파일에 적지 말 것.
// 반복할 때 이음매가 튀면 ffmpeg로 앞뒤를 잘라 다듬는다.
import { mkdirSync, writeFileSync } from 'node:fs';

const KEY = process.env.GEMINI_API_KEY;
if (!KEY) console.warn('GEMINI_API_KEY 가 없어요. 클라우드 환경의 네트워크 비밀값이 키를 붙여 준다고 보고 그대로 보냅니다.');
const args = process.argv.slice(2);
const mi = args.indexOf('--model');
const model = mi >= 0 ? args[mi + 1] : 'lyria-3.5';
const which = args.filter((a, i) => !a.startsWith('--') && args[i - 1] !== '--model');
const PROMPTS = {
  main: `Bright, cheerful instrumental for a family board game set in a Korean seaside town tour.
Korean fusion: gayageum plucks, daegeum flute melody, light janggu percussion, warm acoustic guitar and soft piano.
Upbeat but relaxed, 110 BPM, major key, sunny city-tour mood. Instrumental only, no vocals.
Keep the mid range light so a narrator's voice stays clear. About 2 minutes.
Seamless loop: the ending must flow naturally back into the beginning, no fade-in or fade-out.`,
  home: `Calm, elegant instrumental for the title screen of a Korean board game at night.
Gayageum and haegeum over soft strings and a gentle piano, lantern-lit evening market, warm and refined,
80 BPM. Instrumental only, no vocals. About 1 minute 30 seconds. Seamless loop with no fade.`,
};
mkdirSync('public/bgm', { recursive: true });
for (const name of which.length ? which : ['main', 'home']) {
  const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
    method: 'POST',
    headers: { ...(KEY ? { 'x-goog-api-key': KEY } : {}), 'content-type': 'application/json' },
    body: JSON.stringify({ contents: [{ parts: [{ text: PROMPTS[name] }] }], generationConfig: { responseModalities: ['AUDIO', 'TEXT'] } }),
  });
  if (!res.ok) {
    console.error(`실패 ${name}: ${res.status} ${(await res.text()).slice(0, 300)}`);
    continue;
  }
  const j = await res.json();
  const part = (j.candidates?.[0]?.content?.parts ?? []).find((p) => p.inlineData?.data);
  if (!part) {
    console.error(`실패 ${name}: 응답에 소리가 없어요`, JSON.stringify(j).slice(0, 300));
    continue;
  }
  const out = `public/bgm/${name}.mp3`;
  writeFileSync(out, Buffer.from(part.inlineData.data, 'base64'));
  console.log(`만듦 ${out} (${part.inlineData.mimeType ?? 'audio'})`);
}
