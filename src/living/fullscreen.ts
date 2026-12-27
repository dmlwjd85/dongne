type ScreenPort = {postMessage(op: string): void; onmessage: (event: MessageEvent<string>) => void};
let port: ScreenPort | undefined;
let immersive = false;
let retry: number | undefined;

function paint(button: HTMLButtonElement) {
  const on = port ? immersive : !!document.fullscreenElement;
  button.hidden = !port && !document.fullscreenEnabled;
  button.setAttribute('aria-pressed', String(on));
  button.textContent = on ? '전체화면 해제' : '전체화면';
  button.title = on ? '창 모드로 돌아가기' : '주소창을 숨기고 화면 가득 보기';
}

function update() {
  clearTimeout(retry);
  document.querySelectorAll<HTMLButtonElement>('[data-fullscreen]').forEach(paint);
}

function failed() {
  clearTimeout(retry);
  document.querySelectorAll('[data-fullscreen]').forEach(button => { button.textContent = '전체화면 불가'; });
  retry = window.setTimeout(update, 1800);
}

async function toggle() {
  try {
    if (port) return port.postMessage('toggle');
    if (document.fullscreenElement) await document.exitFullscreen();
    else await document.documentElement.requestFullscreen({navigationUI: 'hide'});
  } catch { failed(); }
}

// The hometown dialog opens after setup and is recreated when backing out of a choice.
export function bindFullscreen(button: HTMLButtonElement) {
  button.onclick = toggle;
  paint(button);
}

export function setupFullscreen() {
  const host = window as Window & {DongneScreen?: ScreenPort; DongnePlaygroundScreen?: ScreenPort};
  const playground = host.DongnePlaygroundScreen;
  port = import.meta.env.MODE === 'play' ? host.DongneScreen : playground;
  if (port) {
    port.onmessage = e => {
      if (e.data === 'failed') return failed();
      immersive = e.data === 'on';
      update();
    };
    port.postMessage('sync');
  } else document.addEventListener('fullscreenchange', update);
  document.querySelectorAll<HTMLButtonElement>('[data-fullscreen]').forEach(bindFullscreen);
  return () => { if (!immersive) playground?.postMessage('start'); };
}
