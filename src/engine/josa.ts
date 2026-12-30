// 이름 뒤에 붙는 조사. 받침이 있으면 을·이·은·과·으로, 없으면 를·가·는·와·로.
// 숫자와 알파벳으로 끝나는 이름도 읽는 소리로 고른다 (4호선 '3'은 삼, 'LG'는 지).
const DIGIT = '영일이삼사오육칠팔구';
const LETTER: Record<string, string> = { l: '엘', m: '엠', n: '엔', r: '알' };

/** 끝소리의 받침 번호. 없으면 0, ㄹ이면 8 */
export function finalSound(text: string): number {
  const last = text.replace(/\([^)]*\)$/, '').replace(/[^0-9A-Za-z가-힣]+$/, '').at(-1) ?? '';
  const say = /[0-9]/.test(last) ? DIGIT[Number(last)] : /[A-Za-z]/.test(last) ? LETTER[last.toLowerCase()] ?? '이' : last;
  return say ? (say.charCodeAt(0) - 0xac00) % 28 : 0;
}
const pick = (word: string, closed: string, open: string) => word + (finalSound(word) ? closed : open);
/** 을/를 */
export const eul = (word: string) => pick(word, '을', '를');
/** 이/가 */
export const iga = (word: string) => pick(word, '이', '가');
/** 으로/로. ㄹ 받침 뒤에는 로 (서울로) */
export const uro = (word: string) => word + (finalSound(word) && finalSound(word) !== 8 ? '으로' : '로');
