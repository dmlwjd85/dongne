/* 수업 모드: 보호자 확인 뒤 켜면 그날 하루 모든 광고를 끈다. 새 저장 키 dongne.ads.class.v1 에만 쓴다. */
export const CLASS_KEY = 'dongne.ads.class.v1';

export function dayKey(now: number): string {
  const d = new Date(now);
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

function storage(): Storage | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

export function classModeOn(now = Date.now()): boolean {
  try {
    return storage()?.getItem(CLASS_KEY) === dayKey(now);
  } catch {
    return false;
  }
}

export function setClassMode(on: boolean, now = Date.now()): boolean {
  try {
    if (on) storage()?.setItem(CLASS_KEY, dayKey(now));
    else storage()?.removeItem(CLASS_KEY);
  } catch {
    /* 저장 못 하면 그대로 둔다 */
  }
  return classModeOn(now);
}

/** 비춤 수업 연결로 열린 화면인지 */
export function bichumLinked(): boolean {
  try {
    return typeof window !== 'undefined' && 'bichumReady' in window;
  } catch {
    return false;
  }
}

/** 선택형 보상 광고 단추까지 숨겨야 하는지 */
export function optionalAdsOff(): boolean {
  return classModeOn() || bichumLinked();
}

/** 보호자 확인: 곱셈 문제 */
export function makeGate(random = Math.random): { question: string; answer: number } {
  const a = 3 + Math.floor(random() * 7);
  const b = 4 + Math.floor(random() * 6);
  return { question: `${a} × ${b} = ?`, answer: a * b };
}

export function checkGate(gate: { answer: number }, input: string): boolean {
  return /^\d+$/.test(input.trim()) && Number(input.trim()) === gate.answer;
}
