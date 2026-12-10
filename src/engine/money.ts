import { MAN } from './rules';

/**
 * 게임에 나오는 모든 돈(통행료·짓는 값·반값 증축비·매각가·세금·흥정값)은 만 원 단위 정수로 맞춘다.
 * 0.5만 원은 올린다(예: 2.5만 → 3만). 돈 계산에서 소수가 나오면 반드시 이 함수를 거친다.
 */
export function roundMan(n: number): number {
  return Math.floor(n / MAN + 0.5 + 1e-9) * MAN;
}

/** 만 원 단위 정수인가 (시험용) */
export function isWholeMan(n: number): boolean {
  return Number.isInteger(n) && n % MAN === 0;
}
