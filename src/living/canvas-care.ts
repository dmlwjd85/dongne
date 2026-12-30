// 그래픽 메모리가 모자라거나 화면이 꺼졌다 켜지면 기기가 그래픽 장치를 끊었다 다시 잇는다.
// 그때 캔버스는 화면에 붙은 것도, 뒤에 만들어 둔 밑그림도 모두 빈 채로 돌아온다. <img>만 브라우저가 알아서 되살린다.
// 2026-12-30 교실 태블릿에서 책상과 가운데 지도가 까맣게 빠진 까닭이다. 비어 버린 밑그림을 그대로 다시 썼다.

/** 다 쓴 캔버스를 떼어 내고 그래픽 메모리를 바로 돌려준다. 그냥 버리면 브라우저가 치울 때까지 한참 남는다 */
export function drop(canvas?: HTMLCanvasElement | null) {
  if(!canvas)return;
  canvas.remove?.();
  canvas.width=canvas.height=0;
}

let losses=0;
/** 이 화면에서 그래픽 장치가 끊긴 횟수 (?fps=1 표시와 덜 그리기 판단에 쓴다) */
export const lossCount=()=>losses;

/**
 * 끊김을 지켜본다. 돌려받은 함수에 캔버스를 넘기면 그 캔버스를 지켜보고 그대로 돌려준다.
 * 캔버스마다 돌아오는 때가 조금씩 달라서, 마지막 것이 돌아오고 잠깐 뒤에 heal을 한 번만 부른다.
 * heal이 false를 돌려주면(아직 그릴 수 없으면) 조금 뒤에 다시 부른다. 신호는 크롬 99판부터 온다.
 */
export function watchLoss(heal: () => boolean | void,{wait=90,retry=400,tries=12}={}) {
  let timer: ReturnType<typeof setTimeout> | undefined,gone=false,left=0;
  function settle(ms: number) {
    clearTimeout(timer);
    timer=setTimeout(()=>{
      if(heal()===false && left-->0)settle(retry);
      else gone=false;
    },ms);
  }
  const lost=()=>{
    if(gone)return;
    gone=true;
    losses+=1;
  };
  const back=()=>{left=tries;settle(wait)};
  return <T extends HTMLCanvasElement>(canvas: T): T=>{
    canvas.addEventListener('contextlost',lost);
    canvas.addEventListener('contextrestored',back);
    return canvas;
  };
}
