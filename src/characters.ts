/**
 * 말 캐릭터 9명. 모든 지역팩이 같이 쓴다.
 * 한 판에서 한 캐릭터는 한 사람만 고를 수 있고, AI는 남은 캐릭터 중에서 고른다.
 */
export interface Character {
  id: string;
  name: string;
  /** 판 위에서 구분하는 대표색 */
  color: string;
  /** 말 위에 쓰는 짧은 이름 */
  short: string;
}

export const CHARACTERS: readonly Character[] = [
  { id: 'sejong', name: '세종대왕', short: '세종', color: '#c8322b' },
  { id: 'sunsin', name: '이순신', short: '순신', color: '#2f5fa8' },
  { id: 'yeongsil', name: '장영실', short: '영실', color: '#e08a1e' },
  { id: 'heojun', name: '허준', short: '허준', color: '#2e8b57' },
  { id: 'jeongho', name: '김정호', short: '정호', color: '#7a4fb0' },
  { id: 'kimgu', name: '김구', short: '김구', color: '#3b3b3b' },
  { id: 'gwansun', name: '유관순', short: '관순', color: '#1f9fb5' },
  { id: 'saimdang', name: '신사임당', short: '사임', color: '#e0709a' },
  { id: 'seondeok', name: '선덕여왕', short: '선덕', color: '#b8941f' },
];

export function charById(id: string | undefined | null): Character | undefined {
  return CHARACTERS.find((c) => c.id === id);
}

export function isCharId(id: unknown): id is string {
  return typeof id === 'string' && CHARACTERS.some((c) => c.id === id);
}

export interface CharSeat {
  bot: boolean;
  char?: string;
  name?: string;
}

/**
 * 자리마다 캐릭터를 겹치지 않게 정한다.
 * 1) 사람이 고른 캐릭터를 앞자리부터 지킨다(겹치면 먼저 고른 자리가 가진다)
 * 2) AI가 이미 가진 캐릭터는 사람과 안 겹치면 그대로 둔다
 * 3) 캐릭터가 없는 자리는 남은 캐릭터를 차례대로 받는다
 * 원래 배열은 바꾸지 않고 새 배열을 돌려준다.
 */
export function assignChars<T extends CharSeat>(seats: readonly T[]): T[] {
  const out = seats.map((s) => ({ ...s, char: isCharId(s.char) ? s.char : undefined }));
  const used = new Set<string>();
  for (const pass of [false, true]) {
    for (const s of out) {
      if (s.bot !== pass || !s.char) continue;
      if (used.has(s.char)) s.char = undefined;
      else used.add(s.char);
    }
  }
  for (const s of out) {
    if (s.char) continue;
    const free = CHARACTERS.find((c) => !used.has(c.id));
    if (!free) break;
    s.char = free.id;
    used.add(free.id);
  }
  // AI 자리는 맡은 캐릭터 이름을 그대로 게임 이름으로 쓴다 (2026-12-11 요청)
  for (const s of out) if (s.bot && s.name !== undefined) s.name = charById(s.char)?.name ?? s.name;
  return out;
}

/** seat번 자리가 id 캐릭터를 고를 수 있나 (다른 사람이 이미 골랐으면 안 됨, AI가 가진 건 빼앗을 수 있음) */
export function canPick(seats: readonly CharSeat[], seat: number, id: string): boolean {
  if (!isCharId(id)) return false;
  return !seats.some((s, i) => i !== seat && !s.bot && s.char === id);
}

/** seat번 자리에 id를 주고 나머지를 다시 정리한다. 못 고르면 null */
export function pickChar<T extends CharSeat>(seats: readonly T[], seat: number, id: string): T[] | null {
  if (!seats[seat] || !canPick(seats, seat, id)) return null;
  const next = seats.map((s, i) => (i === seat ? { ...s, char: id } : s.char === id ? { ...s, char: undefined } : s));
  return assignChars(next);
}
