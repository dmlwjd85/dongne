// 가운데 지도와 판의 바탕을 그리는 일을 일꾼(map-painter.worker.js)에게 맡긴다.
//
// 지도를 상자에 담아 색을 입히고 명소를 세우는 일은 약한 태블릿에서 1초쯤 걸린다. 화면 쪽에서 하면 계절이 바뀔 때,
// 칸으로 다가갔을 때 그만큼 멈춘다. 일꾼이 그려 주면 화면 쪽은 다 된 그림을 옮기기만 한다.
// 일꾼을 못 쓰거나 답이 없으면 null을 돌려주고, 그때부터 city.js가 예전처럼 직접 그린다.
// 램 4GB 기기: 일꾼과 일꾼이 풀어 둔 그림이 80MB쯤이다. 한동안 부르지 않으면 돌려보내고, 다음에 다시 부른다.
/** lean: 메모리가 적은 기기인가 */
export function mapPainter(scene,lean=false) {
  if(typeof Worker==='undefined' || typeof OffscreenCanvas==='undefined' || typeof createImageBitmap==='undefined')return null;
  let worker=null, next=0, alive=true, state=null, paths, nap=0;
  const asked=new Map();
  function give(){
    if(!alive)return;
    alive=false;
    worker?.terminate();
    for(const reply of asked.values())reply(null);
    asked.clear();
  }
  function hire(){
    clearTimeout(nap);
    if(worker)return;
    worker=new Worker(new URL('./map-painter.worker.js',import.meta.url),{type:'module'});
    worker.onerror=give;
    worker.onmessage=({data})=>{
      const reply=asked.get(data.id);
      asked.delete(data.id);
      if(data.error){console.warn('지도 일꾼',data.error);give()}
      reply?.(data.error ? null : data);
      if(lean && alive && !asked.size){
        clearTimeout(nap);
        nap=setTimeout(()=>{worker?.terminate();worker=null},4000);
      }
    };
    worker.postMessage({scene});
    if(state)worker.postMessage({state,paths});
  }
  try{hire()}catch{return null}
  function ask(order){
    if(!alive)return Promise.resolve(null);
    try{hire()}catch{give();return Promise.resolve(null)}
    return new Promise(resolve=>{
      const id=++next,late=setTimeout(give,20000);
      asked.set(id,done=>{clearTimeout(late);resolve(done)});
      worker.postMessage({id,...order});
    });
  }
  return {
    get alive(){return alive},
    /** 지금 계절과 주인 없는 구역 */
    tell(season,open){
      if(!alive)return;
      const fresh=open.paths!==paths;
      paths=open.paths;state={season,keys:open.keys};
      worker?.postMessage({state,...(fresh ? {paths} : {})}); // 쉬러 간 일꾼에게는 다시 부를 때 함께 넘긴다
    },
    /** 판 전체. ahead에 다음 계절을 주면 급한 일이 없을 때 미리 그린다 → 조각들 [{l,t,r,b,image}] */
    board:ahead=>ask({job:ahead===undefined ? 'board' : 'ahead',season:ahead,area:{l:0,t:0,r:2048,b:2048}}).then(done=>done && done.parts),
    /** 바뀐 네모만 → 조각들 */
    patch:area=>ask({job:'patch',area}).then(done=>done && done.parts),
    /** 다가간 화면에 덧그릴 자세한 지도 → {frame:{l,t,r,b}, image}. area를 주면 그 네모만. 그릴 만하지 않으면 {} */
    view:(view,area)=>ask({job:'view',view,area}),
  };
}
