// 가운데 지도와 판의 바탕을 화면과 따로 그리는 일꾼. 쓰는 법은 map-painter.js
import {mapGround} from './map-ground.js';

// 그래픽 칩을 쓰지 않는 종이. 칩은 화면을 겹치기에도 바쁘다
const make=(width,height)=>{
  const canvas=new OffscreenCanvas(width,height);
  canvas.getContext('2d',{willReadFrequently:true});
  return canvas;
};
async function load(url) {
  const res=await fetch(url);
  if(!res.ok)throw Error(res.status+' '+url);
  return createImageBitmap(await res.blob());
}
let painter, opened, busy=false, newest=0;
let state={season:undefined,keys:new Set()}, paths={};
const waiting=[];

// 바탕 그림은 판을 그릴 때만 풀어 두고, 한동안 부르는 일이 없으면 큰 종이를 모두 놓아준다
const base=[];
let scene, quiet=0;
async function open(data) {
  scene=data;
  painter=mapGround(scene,{base,load,make,lean:true,keep:6});
  await painter.ready();
}
async function unpackBase() {
  if(base.length)return;
  base.push(...await Promise.all(scene.tiles.map(t=>load(t.url))));
}
function relax() {
  painter.rest();
  for(const image of base.splice(0))image.close();
}
/** 네모를 256칸씩 나눠 뜬다. 작은 조각으로 넘겨야 고친 자리에 걸치는 것만 그래픽 칩에 올라간다 */
async function cut(canvas,{l,t}) {
  const parts=[];
  for(let y=0;y<canvas.height;y+=256)for(let x=0;x<canvas.width;x+=256){
    const w=Math.min(256,canvas.width-x),h=Math.min(256,canvas.height-y);
    parts.push({l:l+x,t:t+y,r:l+x+w,b:t+y+h,image:await createImageBitmap(canvas,x,y,w,h)});
  }
  return parts;
}
async function paint({job,id,area,season,view}) {
  await opened;
  // 차례를 기다리는 사이 땅 주인이 바뀌었을 수 있다. 늘 지금 것으로 그린다
  painter.season(season===undefined ? state.season : season || undefined);
  painter.open({paths,keys:state.keys});
  if(job==='view'){
    const frame=id===newest && painter.frame(view,area),canvas=frame && await painter.closeUp(frame,async()=>id===newest);
    return canvas ? {frame,image:canvas.transferToImageBitmap()} : {};
  }
  await unpackBase();
  const {l,t,r,b}=area,canvas=make(r-l,b-t),c=canvas.getContext('2d');
  c.translate(-l,-t);
  painter.ground(c,r-l<2048 ? area : undefined);
  return {parts:await cut(canvas,area)};
}
const RANK={patch:0,view:1,board:2,ahead:3};
async function run() {
  if(busy)return;
  clearTimeout(quiet);
  busy=true;
  while(waiting.length){
    waiting.sort((a,b)=>RANK[a.job]-RANK[b.job] || a.id-b.id);
    const order=waiting.shift();
    try{
      const done=await paint(order);
      self.postMessage({id:order.id,...done},[done.image,...(done.parts ?? []).map(p=>p.image)].filter(Boolean));
    }catch(error){self.postMessage({id:order.id,error:String(error)})}
  }
  busy=false;
  quiet=setTimeout(relax,6000);
}
self.onmessage=({data})=>{
  if(data.scene){opened=open(data.scene);opened.catch(()=>{});return}
  if(data.paths)paths=data.paths;
  if(data.state)state=data.state;
  if(!data.job)return;
  if(data.job==='view')newest=data.id;
  waiting.push(data);
  void run();
};
