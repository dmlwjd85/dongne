// 배포가 새로 되면 옛 화면이 찾던 조각 파일(firebase-xxxx.js 등)이 서버에서 사라집니다.
// 게임 화면을 열어 둔 채로 있던 기기(TV·설치한 앱)에서는 그때부터 방 만들기·입장이 먹통이 됩니다.
// 조각 파일을 못 받으면 화면을 한 번 새로 불러 새 버전으로 바꿉니다. (30초 안에는 다시 하지 않아 무한 반복을 막습니다)
const KEY = 'dongne-stale-reload-at';
const WINDOW_MS = 30_000;

export function isChunkLoadError(err: unknown): boolean {
  const text = String((err as { message?: string } | null)?.message ?? err ?? '');
  return /dynamically imported module|Importing a module script failed|Unable to preload|Loading chunk|Failed to fetch dynamically/i.test(text);
}

export function reloadOnceForNewVersion(): boolean {
  try {
    const last = Number(sessionStorage.getItem(KEY) || 0);
    if (Date.now() - last < WINDOW_MS) return false;
    sessionStorage.setItem(KEY, String(Date.now()));
  } catch {
    return false;
  }
  location.reload();
  return true;
}

/** 동적 불러오기 한 번. 새 버전으로 바뀐 뒤라 실패하면 화면을 새로 불러온다. */
export async function freshImport<T>(load: () => Promise<T>): Promise<T> {
  try {
    return await load();
  } catch (err) {
    if (isChunkLoadError(err) && reloadOnceForNewVersion()) await new Promise<never>(() => {});
    throw err;
  }
}

export function installStaleGuard(): void {
  window.addEventListener('vite:preloadError', (event) => {
    event.preventDefault();
    reloadOnceForNewVersion();
  });
  window.addEventListener('unhandledrejection', (event) => {
    if (isChunkLoadError(event.reason)) reloadOnceForNewVersion();
  });
}
