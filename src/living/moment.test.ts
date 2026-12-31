import { describe, expect, it } from 'vitest';
import { GROW_STEPS, landmarkCard, landmarkStage, nth, onceEach, storyFor } from './moment';
import { GROWN_MS, MOMENT_MS } from './turn-pace';
import { readFileSync } from 'node:fs';

const intro = '기차역 바로 앞이 바다예요.';

describe('명소의 순간', () => {
  it('살 때는 구매 창에서 읽은 소개 글 말고 다른 이야기를 들려준다', () => {
    expect(storyFor([{ t: intro }, { t: '모래시계가 있어요.' }], intro, 0)).toBe('모래시계가 있어요.');
    expect(storyFor(undefined, intro, 0)).toBe(intro);
    expect(storyFor(undefined, undefined, 2)).toBe('');
    expect(storyFor(undefined, undefined, 3)).toBe('');
  });
  it('키울 때마다 이야기가 바뀌고, 랜드마크에서는 가장 짧은 이야기를 한다', () => {
    const stories = [{ t: '둘째 이야기예요. 조금 길어요. 아주 조금 더 길어요.' }];
    expect(storyFor(stories, intro, 1)).not.toBe(storyFor(stories, intro, 0));
    expect(storyFor(stories, intro, 2)).not.toBe(storyFor(stories, intro, 1));
    expect(storyFor(stories, intro, 3)).toBe(intro);
  });
  it('같은 사람이 같은 대사를 한 판에 한 번만 한다', () => {
    const once = onceEach();
    expect([once.first(0, 'sejong-spot'), once.first(0, 'sejong-spot'), once.first(1, 'sejong-spot')]).toEqual([true, false, true]);
    once.reset();
    expect(once.first(0, 'sejong-spot')).toBe(true);
  });
  it('몇 번째인지 우리말로 센다', () => {
    expect([1, 2, 9, 12, 13].map(nth)).toEqual(['첫 번째', '두 번째', '아홉 번째', '열두 번째', '13번째']);
  });
  it('엽서에는 계약 도장이나 단계 도장 하나만 찍고, 사람 이름은 글자로만 넣는다', () => {
    const info = { art: 'a.webp', name: '정동진', stage: '바닷가 모래시계', who: '<b>나쁜 이름</b>', story: intro, level: 0, toll: '<b>8만 원</b>', region: '강릉' };
    const bought = landmarkCard({ ...info, deal: true }), grown = landmarkCard({ ...info, level: 1, mark: '이름난 명소!' });
    expect(bought).toContain('계약 완료');
    expect(bought).not.toContain('mo-mark');
    expect(grown).toContain('이름난 명소!');
    expect(grown).not.toContain('mo-seal');
    for (const html of [bought, grown, landmarkStage(info)]) expect(html).not.toContain('<b>나쁜 이름</b>');
  });
  it('읽을 시간은 주되 예전 연출(토지 문서 2.4초 + 카드 2.5초)보다 오래 붙잡지 않는다', () => {
    for (const ms of Object.values(MOMENT_MS)) { expect(ms).toBeGreaterThanOrEqual(2200); expect(ms).toBeLessThanOrEqual(3500); }
    expect(MOMENT_MS.buy).toBeLessThan(4900);
    expect(MOMENT_MS.grand).toBeGreaterThan(MOMENT_MS.grow);
    expect(GROWN_MS).toBeGreaterThan(1858); // 새 모습이 내려앉은 뒤 (construction.js)
  });
  it('무대에서 다 자란 뒤에도 랜드마크를 볼 시간이 1.5초 넘게 남는다', () => {
    expect([...GROW_STEPS].sort((a, b) => a - b)).toEqual([...GROW_STEPS]);
    expect(MOMENT_MS.grand - (GROW_STEPS[2] + 560)).toBeGreaterThan(1500);
  });
  it('app.js의 다른 함수와 이름이 겹치지 않는다 (겹치면 묶을 때 오류 없이 다른 함수가 불린다)', () => {
    const app = readFileSync('src/living/app.js', 'utf8');
    const names = /import \{([^}]+)\} from '\.\/moment'/.exec(app)![1].split(',').map(s => s.trim());
    for (const name of names) expect(app).not.toMatch(new RegExp(`(function|const|let|var)\\s+${name}\\b`));
  });
});
