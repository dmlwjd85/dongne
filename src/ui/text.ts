import { charById } from '../characters';
export const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c] as string);

/** 말 색 (기획안 판 초안: 빨강·파랑·초록·노랑) */
export const PLAYER_COLORS = ['#e2483d', '#2f6fde', '#2f9e55', '#f0b400'];
/** 자리 색: 캐릭터를 골랐으면 캐릭터 대표색, 아니면 기본 말 색 */
export function seatColor(char: string | undefined, i: number): string {
  return charById(char)?.color ?? PLAYER_COLORS[i % PLAYER_COLORS.length];
}
export const PLAYER_COLOR_NAMES = ['빨강', '파랑', '초록', '노랑'];

export { eul, iga, uro } from '../engine/josa';
