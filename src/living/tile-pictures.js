// 칸 그림을 화면과 따로 도는 일꾼(tile-picture.worker.js)이 받아서 풀어 둔다.
// 624×768 그림 한 장을 푸는 데 약한 태블릿은 0.1초쯤 걸린다. 화면을 그리는 쪽에서 풀면 그동안 말과 주사위가 멈춘다.
// 일꾼을 못 쓰는 기기에서는 하던 대로 원래 <img>를 바로 쓴다.
import {lowMemory} from '../gfx';
let worker, next=0;
const asked=new Map();
function hire() {
  if(worker!==undefined)return worker;
  worker=null;
  if(typeof Worker==='undefined' || typeof OffscreenCanvas==='undefined' || typeof createImageBitmap==='undefined')return null;
  try{
    worker=new Worker(new URL('./tile-picture.worker.js',import.meta.url),{type:'module'});
    worker.onmessage=({data})=>{const reply=asked.get(data.id);asked.delete(data.id);reply?.(data)};
    // 일꾼을 부르지 못하면 기다리던 것도 모두 원래 그림으로 넘긴다
    worker.onerror=()=>{worker=null;for(const reply of asked.values())reply({});asked.clear()};
  }catch{worker=null}
  return worker;
}

/** 일꾼에게 맡긴다. 끝나면 {image, …}. 일꾼이 없거나, 못 하거나, 8초가 넘으면 {} */
export function ask(order) {
  const helper=hire();
  if(!helper)return Promise.resolve({});
  return new Promise(resolve=>{
    const id=++next,late=setTimeout(()=>{asked.set(id,({image})=>image?.close?.());resolve({})},8000);
    asked.set(id,reply=>{clearTimeout(late);resolve(reply)});
    helper.postMessage({id,...order});
  });
}

/** 풀어 둔 그림을 keep장까지 들고 있는 선반. 주소는 img.src 그대로 쓴다 */
export function shelf(order,keep) {
  const done=new Map(), waiting=new Map();
  return {
    /** 풀어서 올려 둔다. 끝나면 {image, contour}, 못 하면 null */
    fetch(src) {
      const have=done.get(src);
      if(have)return Promise.resolve(have);
      if(waiting.has(src))return waiting.get(src);
      const job=ask({url:new URL(src,document.baseURI).href,...order}).then(({image,contour})=>{
        waiting.delete(src);
        if(!image)return null;
        const made={image,contour};
        done.set(src,made);
        // 오래 쓰지 않은 것부터 버린다. 판에 이미 그려진 모습은 그대로이고, 다시 그릴 때만 원래 그림을 쓴다
        for(const [key,old] of done){
          if(done.size<=keep)break;
          done.delete(key);
          old.image.close?.();
        }
        return made;
      });
      waiting.set(src,job);
      return job;
    },
    /** 이미 풀어 둔 것. 없으면 undefined */
    get(src) {
      const have=done.get(src);
      if(have){done.delete(src);done.set(src,have)}
      return have;
    },
  };
}

// 판에 굽는 크기. 원래 그림은 판 위에서 가로 200칸쯤으로 줄어드니 반으로 줄인 것이면 된다.
// 한 장이 0.5MB이고, 한 판에 나오는 그림은 40장 안팎이다.
const small=shelf({width:312,height:384,outline:true},lowMemory ? 44 : 72);
export const shrink=src=>small.fetch(src), shrunk=src=>small.get(src);
// 원래 크기. 다가간 화면에서 건물을 올리는 동안에만 쓴다 (한 장 1.8MB)
const whole=shelf({},lowMemory ? 5 : 8);
export const unpack=src=>whole.fetch(src), unpacked=src=>whole.get(src);
