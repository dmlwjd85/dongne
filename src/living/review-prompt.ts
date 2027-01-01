/* 인앱 평점 요청 조건 계산. 새 저장 키 dongne.review.v1 에만 쓴다.
 * 혼자 하기·시티투어·온라인 방을 끝까지 마친 판을 누적으로 세고,
 * 처음에는 3판, 그 뒤에는 마지막 요청 뒤 30일과 추가 5판을 모두 채웠을 때 요청할 차례가 된다.
 * 기기당 최대 3번 요청하며, 요청 결과는 알 수 없으므로 호출했으면 '요청함'으로 기록한다. */

export const REVIEW_KEY = 'dongne.review.v1';
export const REVIEW_FIRST_GAMES = 3; // 처음 요청: 누적 3판
export const REVIEW_MORE_GAMES = 5; // 다음 요청: 마지막 요청 뒤 추가 5판
export const REVIEW_GAP_MS = 30 * 24 * 60 * 60 * 1000; // 다음 요청: 마지막 요청 뒤 최소 30일
export const REVIEW_MAX = 3; // 기기당 최대 3번

export type ReviewState = {
  finished: number; // 끝까지 마친 판 수(누적)
  requests: number; // 요청한 횟수
  lastAt: number; // 마지막 요청 시각
  lastFinished: number; // 마지막 요청 때의 누적 판 수
  pending: boolean; // 요청할 차례인데 아직 요청하지 못함(결과 화면이 열려 있거나 광고 차례라 미룸)
  hold: boolean; // 전면 광고 차례라 그다음 판이 끝날 때까지 미룸
};

export function emptyReview(): ReviewState {
  return { finished: 0, requests: 0, lastAt: 0, lastFinished: 0, pending: false, hold: false };
}

const num = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) && v >= 0 ? Math.floor(v) : 0);

export function normalizeReview(raw: unknown): ReviewState {
  if (!raw || typeof raw !== 'object') return emptyReview();
  const r = raw as Partial<Record<keyof ReviewState, unknown>>;
  return {
    finished: num(r.finished),
    requests: Math.min(num(r.requests), REVIEW_MAX),
    lastAt: num(r.lastAt),
    lastFinished: num(r.lastFinished),
    pending: r.pending === true,
    hold: r.hold === true,
  };
}

function storage(): Storage | null {
  try {
    return globalThis.localStorage ?? null;
  } catch {
    return null;
  }
}

let memory: ReviewState | null = null; // 저장하지 못할 때는 이번 실행에서만 기억한다

export function loadReview(): ReviewState {
  if (memory) return { ...memory };
  try {
    const text = storage()?.getItem(REVIEW_KEY);
    return normalizeReview(text ? JSON.parse(text) : null);
  } catch {
    return emptyReview();
  }
}

export function saveReview(state: ReviewState): void {
  try {
    const target = storage();
    if (!target) throw new Error('no storage');
    target.setItem(REVIEW_KEY, JSON.stringify(state));
    memory = null;
  } catch {
    memory = { ...state }; // 저장 못 해도 게임은 계속한다
  }
}

/** 지금 요청할 조건(판 수·기간·횟수)을 채웠는지 */
export function reviewDue(state: ReviewState, now: number): boolean {
  const s = normalizeReview(state);
  if (s.requests >= REVIEW_MAX) return false;
  if (s.requests === 0) return s.finished >= REVIEW_FIRST_GAMES;
  if (now - s.lastAt < REVIEW_GAP_MS) return false;
  return s.finished - s.lastFinished >= REVIEW_MORE_GAMES;
}

/** 판을 끝까지 마쳤을 때. adTurn 이면 이번 판 뒤에 전면 광고가 나올 차례라 그다음 판 종료 뒤로 미룬다 */
export function noteReviewGame(state: ReviewState, adTurn: boolean, now: number): ReviewState {
  const s = normalizeReview(state);
  s.finished += 1;
  s.hold = adTurn;
  if (reviewDue(s, now)) s.pending = true;
  return s;
}

/** 지금 요청해도 되는지 (결과 화면이 닫혔고 게임 중이 아닐 때 부른다) */
export function reviewReady(state: ReviewState, now: number): boolean {
  const s = normalizeReview(state);
  return s.pending && !s.hold && reviewDue(s, now);
}

/** 요청을 보냈을 때. 창이 실제로 떴는지와 상관없이 요청한 것으로 센다 */
export function noteReviewRequested(state: ReviewState, now: number): ReviewState {
  const s = normalizeReview(state);
  return { ...s, requests: Math.min(s.requests + 1, REVIEW_MAX), lastAt: now, lastFinished: s.finished, pending: false, hold: false };
}
