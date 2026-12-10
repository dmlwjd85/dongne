export const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c] as string);

/** 말 색 (기획안 판 초안: 빨강·파랑·초록·노랑) */
export const PLAYER_COLORS = ['#e2483d', '#2f6fde', '#2f9e55', '#f0b400'];
export const PLAYER_COLOR_NAMES = ['빨강', '파랑', '초록', '노랑'];
