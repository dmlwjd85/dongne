/**
 * 앱으로 설치(홈 화면에 추가)와 새 버전 업데이트.
 * - 서비스 워커(sw.js)는 빌드할 때 vite.config.ts가 버전 번호를 넣어 만든다.
 * - 새로 접속하면 새 버전으로 바로 열린다. 옛 그림은 화면이 열리기 전에 비운다(fresh.js).
 * - 켜 둔 화면에는 새 버전이 받아지면 홈 화면에 "업데이트" 버튼이 뜨고, 누르면 새 버전으로 다시 불러온다.
 * - 설치할 수 있는 브라우저면 "앱으로 설치" 버튼, 아이폰·아이패드는 "홈 화면에 추가" 안내를 보여 준다.
 */
export type UpdateState = 'none' | 'checking' | 'latest' | 'ready';

interface InstallPromptEvent extends Event {
  prompt(): Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

export const BUILD = typeof __BUILD__ === 'string' ? __BUILD__ : 'dev';

class Pwa {
  update: UpdateState = 'none';
  private userWantsUpdate = false;
  private reloading = false;
  private deferred: InstallPromptEvent | null = null;
  private reg: ServiceWorkerRegistration | null = null;
  private listeners = new Set<() => void>();

  get installed(): boolean {
    return typeof matchMedia === 'function' && (matchMedia('(display-mode: standalone)').matches || (navigator as { standalone?: boolean }).standalone === true);
  }
  get canInstall(): boolean {
    return !this.installed && this.deferred !== null;
  }
  /** 아이폰·아이패드 사파리: 설치 버튼 대신 공유 → 홈 화면에 추가 */
  get iosHint(): boolean {
    if (this.installed || this.deferred) return false;
    const ua = navigator.userAgent;
    return /iPhone|iPad|iPod/.test(ua) || (ua.includes('Macintosh') && navigator.maxTouchPoints > 1);
  }

  onChange(fn: () => void): void {
    this.listeners.add(fn);
  }
  private emit(): void {
    this.listeners.forEach((fn) => fn());
  }

  start(base: string): void {
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      this.deferred = e as InstallPromptEvent;
      this.emit();
    });
    window.addEventListener('appinstalled', () => {
      this.deferred = null;
      this.emit();
    });
    if (!('serviceWorker' in navigator) || !import.meta.env.PROD) return;
    // 처음 들어온 기기도 첫 서비스 워커가 화면을 맡는 순간 controllerchange가 난다.
    // 그래서 "업데이트 버튼"을 눌렀을 때만 새로고침한다. 새로 접속한 화면은 fresh.js가 이미 새 버전으로 맞춰 둔다.
    navigator.serviceWorker.addEventListener('controllerchange', () => {
      if (!this.userWantsUpdate || this.reloading) return;
      this.reloading = true;
      location.reload();
    });
    navigator.serviceWorker
      .register(`${base}sw.js`, { scope: base, updateViaCache: 'none' })
      .then((reg) => {
        this.reg = reg;
        if (reg.waiting && navigator.serviceWorker.controller) this.setUpdate('ready');
        reg.addEventListener('updatefound', () => {
          const sw = reg.installing;
          sw?.addEventListener('statechange', () => {
            if (sw.state === 'installed' && navigator.serviceWorker.controller) this.setUpdate('ready');
          });
        });
        // 화면을 오래 켜 둔 기기(교실 TV)도 새 버전을 알 수 있게 30분마다 확인
        setInterval(() => reg.update().catch(() => {}), 30 * 60 * 1000);
      })
      .catch(() => {});
  }

  private setUpdate(s: UpdateState): void {
    this.update = s;
    this.emit();
  }

  async install(): Promise<void> {
    const d = this.deferred;
    if (!d) return;
    await d.prompt();
    await d.userChoice.catch(() => null);
    this.deferred = null;
    this.emit();
  }

  /** 업데이트 버튼: 받아 둔 새 버전이 있으면 바로 바꾸고, 없으면 서버에 새 버전이 있는지 확인한다 */
  async applyOrCheck(): Promise<void> {
    const reg = this.reg;
    if (!reg) {
      location.reload();
      return;
    }
    if (reg.waiting) {
      this.userWantsUpdate = true;
      reg.waiting.postMessage('skipWaiting');
      return;
    }
    this.setUpdate('checking');
    try {
      await reg.update();
    } catch {
      /* 인터넷이 끊김 */
    }
    await new Promise((r) => setTimeout(r, 1500));
    if (reg.waiting || reg.installing) this.setUpdate('ready');
    else this.setUpdate('latest');
  }
}

export const pwa = new Pwa();
