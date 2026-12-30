// 처음 나오는 연출은 그림을 풀고 글자를 뜨고 그래픽 칩이 그리는 법을 익히느라 한순간 멈춘다.
// 약한 태블릿에서는 첫 주사위, 첫 땅문서, 첫 건축이 그랬다. 그래서 판을 펼치는 동안 덮개 아래에서 한 번씩 그려 둔다.

const frame=()=>new Promise(requestAnimationFrame);
/** done()이 참이 될 때까지 장면마다 확인한다. ms가 지나면 그냥 간다 */
export async function until(done,ms) {
  const end=performance.now()+ms;
  while(!done() && performance.now()<end)await frame();
}

// 미리 그려 보지 못해도 게임은 열려야 한다
const skip=error=>console.warn('미리 그려 보기를 건너뜁니다',error);
/**
 * steps: 함께 올려 볼 연출의 묶음들. 연출 하나는 화면에 올리고 치우는 함수를 돌려주는 함수다. limit ms가 넘으면 남은 묶음은 건너뛴다.
 * covers: 그동안 화면을 가리는 것들. 완전히 불투명하면 브라우저가 그 아래를 그리지 않고 건너뛰므로 눈에 띄지 않을 만큼만 비치게 한다
 */
export async function rehearse(steps,covers,limit=2000) {
  const end=performance.now()+limit;
  covers.forEach(el=>{el.style.opacity='.999'});
  for(const scenes of steps){
    if(performance.now()>end)break;
    const undo=[];
    for(const scene of scenes){
      try{undo.push(await scene())}
      catch(error){skip(error)}
    }
    await frame();await frame();
    for(const clear of undo){try{clear?.()}catch(error){skip(error)}}
  }
  covers.forEach(el=>{el.style.opacity=''});
}
