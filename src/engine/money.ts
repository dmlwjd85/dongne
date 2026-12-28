import { MAN, SALARY_CATCHUP } from './rules';

/**
 * 게임에 나오는 모든 돈(통행료·짓는 값·반값 증축비·매각가·세금·흥정값)은 만 원 단위 정수로 맞춘다.
 * 0.5만 원은 올린다(예: 2.5만 → 3만). 돈 계산에서 소수가 나오면 반드시 이 함수를 거친다.
 */
export function roundMan(n: number): number {
  return Math.floor(n / MAN + 0.5 + 1e-9) * MAN;
}

/** 글 속의 'N만 원'을 그 도시의 물가로 바꾼다. 계산도 같은 배수로 커지므로 예시의 앞뒤가 그대로 맞는다. */
export function inflate(text: string, times = 1): string {
  return times === 1 ? text : text.replace(/(\d+)만 원/g, (_, n) => `${roundMan(Number(n) * MAN * times) / MAN}만 원`);
}

/** 월급에 곱하는 배수. 물가를 다 따라가지는 못한다 */
export const wageTimes = (inflation = 1): number => 1 + (inflation - 1) * SALARY_CATCHUP;

/** 만 원 단위 정수인가 (시험용) */
export function isWholeMan(n: number): boolean {
  return Number.isInteger(n) && n % MAN === 0;
}
