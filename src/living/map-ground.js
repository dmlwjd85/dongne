// 판의 바탕: 테두리 그림, 상자에 담긴 가운데 지도, 칸 바닥. 화면 쪽(city.js)과 일꾼(map-painter.worker.js)이 함께 쓴다.
// scene: 도시마다 정해져 있는 자료 (city.js의 sceneOf). load: 주소의 그림을 풀어 주는 함수, make(너비,높이): 빈 종이
import {paintBox,tint,toned,touches,overlaps,spanOf} from './box-map.js';
import {northRail} from './dangjin36.js';
import {drop} from './canvas-care';

const width=im=>im.naturalWidth ?? im.width, height=im=>im.naturalHeight ?? im.height;
// 두 배로 촘촘한 지도 조각. 네 귀퉁이 밖은 상자 바닥에 들지 않아 파일이 없다
const MAPTILES=new Set(['01','02','03','10','11','12','13','20','21','22','23','31','32','33']);
// 상자 바닥에 깔 지도의 자리
const FLOOR={x:330,y:300,w:1412,h:1360};

/**
 * lean: 색 입힌 큰 지도를 만들어 두지 않고 그리면서 입힌다 (태블릿의 그래픽 메모리를 아낀다).
 * keep: 두 배 지도 조각을 들고 있을 장수
 */
export function mapGround(scene,{base,load,make,lean=false,keep=Infinity}) {
  const {box,regions,wood,beds,rail,tiles,root}=scene;
  let season,open={paths:{},keys:new Set()};
  const zonesIn=area=>[...open.keys].filter(k=>!area || overlaps(spanOf(open.paths[k]),area)).map(k=>open.paths[k]).join(' ');
  // 상자 바닥에서 솟는 명소 그림. 없거나 늦으면 그 명소만 바닥에 납작하게 남는다
  const reliefs=new Map(),sharp=new Map(); // sharp: 두 배로 촘촘한 지도 조각
  let peaks=null;
  const shapes=()=>box ? Promise.all(Object.entries(regions).filter(([,r])=>r.lift>0)
    .map(([key,r])=>load(r.img).then(image=>reliefs.set(key,image)).catch(()=>{}))) : null;
  const ready=()=>box ? Promise.all([load(root+'ridge.webp').then(im=>{peaks=im}).catch(()=>{}),shapes()]) : null;
  // 뒷벽 앞으로 솟은 산(ridge.webp)과 두 배로 촘촘한 지도(map/)는 원래 색 한 벌만 있다. 계절과 빈 땅의 색은 쓸 때 입힌다.
  // 태블릿은 그래픽 메모리가 빠듯하다. 다가갈 때 쓰는 큰 지도 조각은 색 입힌 것을 만들어 두지 않고 그리면서 입힌다.
  // 판 전체에 쓰는 바닥 지도와 산은 자주 다시 그리므로 작은 것으로 한 벌만 둔다 (그때마다 입히면 그래픽 장치가 바쁘다)
  const dyed=new Map();
  function dye(id,image,tone){
    if(!tone)return image;
    const key=id+'/'+tone;
    if(!dyed.has(key)){
      if(dyed.size>9){
        const [old,canvas]=dyed.entries().next().value;
        dyed.delete(old);drop(canvas);
      }
      dyed.set(key,toned(image,tone,make));
    }
    return dyed.get(key);
  }
  const ridge=(c,dull)=>c.drawImage(dye('ridge',lean ? small() : peaks,dull?'gray':season),600,160,1140,380);
  const sharpRidge=(c,dull)=>{
    if(!(lean && tint(c,dull?'gray':season,c=>c.drawImage(peaks,600,160,1140,380))))ridge(c,dull);
  };
  // 판 전체에서는 산의 도트 두 개가 화면 화소 하나보다 작다. 절반 크기면 넉넉하다
  let low=null;
  function small(){
    if(low)return low;
    low=make(1140,380);
    const c=low.getContext('2d',{willReadFrequently:true}); // 일반 메모리에 두어 그래픽 장치가 끊겨도 남는다
    c.imageSmoothingQuality='high';
    c.drawImage(peaks,0,0,1140,380);
    return low;
  }
  const lay=area=>c=>tiles.forEach((t,i)=>{
    if(base[i] && width(base[i]) && (!area || overlaps({l:t.x,t:t.y,r:t.x+t.w,b:t.y+t.h},area)))c.drawImage(base[i],t.x,t.y,t.w,t.h);
  });
  // 필요한 만큼만 한 장으로 이어 색을 입혀 둔다
  const sheets=new Map();
  function sheet(tone){
    const key=tone ?? '';
    if(sheets.has(key))return sheets.get(key);
    const flat=make(FLOOR.w,FLOOR.h),c=flat.getContext('2d');
    c.translate(-FLOOR.x,-FLOOR.y);
    lay()(c);
    const made=toned(flat,tone,make);
    if(made!==flat)drop(flat);
    if(base.every(im=>im && width(im)))sheets.set(key,made); // 못 받은 조각은 다음에 다시 그릴 때 채운다
    return made;
  }
  const floorMap=tone=>c=>c.drawImage(sheet(tone),FLOOR.x,FLOOR.y);
  const cutouts=new Map(); // 솟은 명소 조각은 한 번 오려 두고 다시 쓴다. 계절이 바뀌면 새로 오린다
  const discard=pieces=>{for(const {canvas,side} of pieces.values()){drop(canvas);drop(side)}pieces.clear()};
  // 만들어 둔 조각을 모두 버린다. 다음에 그릴 때 원본에서 새로 만든다
  function forget(only){
    discard(cutouts);
    for(const canvas of dyed.values())drop(canvas);
    dyed.clear();
    for(const [key,canvas] of sheets)if(key!==only){drop(canvas);sheets.delete(key)}
  }
  /** 다시 만들 수 있는 것을 모두 놓아준다. 두 배 지도 조각과 이어 붙인 바닥, 오려 낸 명소가 60MB를 넘는다 */
  function rest(){
    forget();
    drop(low);low=null;
    for(const job of sharp.values())void job.then(im=>im?.close?.());
    sharp.clear();
  }
  /** 상자에 담긴 지도만 */
  function sunken(c,area){
    if(!box)return;
    paintBox(c,{geometry:box,regions,images:reliefs,cutouts,area,make,
      colour:floorMap(season),gray:floorMap('gray'),zones:zonesIn(area),grayKeys:open.keys,skin:wood,ridge:peaks && ridge});
  }
  // Paint only the ivory bed. Baked wooden blocks must not peek out during a lift.
  // area: 다시 칠할 네모. 없으면 모든 칸
  function bed(ctx,area){
    if(rail)northRail(ctx,rail.chance,rail.illustrated);
    for(const {c,u,v,wide} of beds){
      if(area && Math.max(area.l-c[0],c[0]-area.r,area.t-c[1],c[1]-area.b)>190)continue;
      ctx.save();
      ctx.transform(u[0],u[1],v[0],v[1],...c);
      const fill=ctx.createLinearGradient(0,-.64,0,.84);
      fill.addColorStop(0,'#efdcba');
      fill.addColorStop(.48,'#faeacb');
      fill.addColorStop(1,'#dfc39d');
      ctx.fillStyle=fill;
      ctx.beginPath();
      if(wide)ctx.roundRect(-.55,-.55,1.1,1.15,.09);
      else ctx.roundRect(-.65,-.62,1.3,1.46,.14);
      ctx.fill();
      ctx.restore();
    }
  }
  /** 테두리, 상자에 담긴 지도, 칸 바닥을 모두. area를 주면 그 네모에 걸리는 것만 그린다 (네모 안의 모습은 전부 그린 것과 같다) */
  function ground(c,area){
    lay(area)(c);
    if(!area || !box || touches(area,box.map.concat(box.rim)))sunken(c,area);
    bed(c,area);
  }

  // 판 전체를 구운 그림에서는 지도의 도트가 뭉개진다. 다가가서 멈춘 동안에만 보이는 만큼을 화면 화소에 맞춰 다시 찍는다.
  /** 다가간 화면(판 좌표 네모 view, 한 눈금 화소 수 view.k)에서 지도가 차지하는 네모. area를 주면 그 안에 드는 만큼. 그릴 만하지 않으면 null */
  function frame(view,area){
    if(!box)return null;
    const xs=box.rim.map(p=>p[0]),ys=box.rim.map(p=>p[1]);
    const l=Math.floor(Math.max(view.l,Math.min(...xs)-6)),r=Math.ceil(Math.min(view.r,Math.max(...xs)+6));
    const t=Math.floor(Math.max(view.t,Math.min(...ys)-6)),b=Math.ceil(Math.min(view.b,Math.max(...ys)+6));
    if(!(r-l>60 && b-t>60))return null;
    const k=Math.min(view.k,2200/Math.max(r-l,b-t));
    if(k<1.1)return null;
    if(!area)return {l,t,r,b,k};
    const part={l:Math.max(l,area.l),t:Math.max(t,area.t),r:Math.min(r,area.r),b:Math.min(b,area.b),k};
    return part.r>part.l && part.b>part.t ? part : null;
  }
  function sharpMap(id){
    const have=sharp.get(id) ?? load(root+'map/'+id+'.webp').catch(()=>null);
    sharp.delete(id);sharp.set(id,have);
    for(const [old,job] of sharp){
      if(sharp.size<=keep)break;
      sharp.delete(old);
      job.then(im=>im?.close?.());
    }
    return have;
  }
  /** frame()이 준 네모를 종이에 그린다. rest: 조각마다 쉬었다 가는 함수. 그사이 필요 없어졌으면 false를 돌려준다 */
  async function closeUp({l,t,r,b,k},rest=async()=>true){
    let colour=floorMap(season),dull=floorMap('gray');
    const {sink}=box,back=(x,y)=>[(x-sink.x)/sink.k,(y-sink.y)/sink.k],[x0,y0]=back(l,t),[x1,y1]=back(r,b),need=[];
    for(let row=Math.max(0,Math.floor(y0/512));row<=Math.min(3,Math.floor(y1/512));row++)
      for(let col=Math.max(0,Math.floor(x0/512));col<=Math.min(3,Math.floor(x1/512));col++)
        if(MAPTILES.has(''+row+col))need.push(''+row+col);
    const found=new Map(await Promise.all(need.map(async id=>[id,await sharpMap(id)])));
    if(!await rest())return null;
    if(need.length && need.every(id=>found.get(id))){
      const place=(c,id,im)=>c.drawImage(im,Math.max(0,id[1]*512-1),Math.max(0,id[0]*512-1),width(found.get(id))/2,height(found.get(id))/2);
      const put=tone=>c=>{
        if(!(lean && tint(c,tone,c=>need.forEach(id=>place(c,id,found.get(id))))))need.forEach(id=>place(c,id,dye('map'+id,found.get(id),tone)));
      };
      // 한 조각씩 쉬어 가며 색을 입혀 다가간 뒤의 연출이 걸리지 않게 한다
      for(const tone of lean ? [] : [season,open.keys.size ? 'gray' : null])for(const id of tone ? need : []){
        dye('map'+id,found.get(id),tone);
        if(!await rest())return null;
      }
      colour=put(season);dull=put('gray');
    }
    const canvas=make(Math.round((r-l)*k),Math.round((b-t)*k)),c=canvas.getContext('2d');
    if(!c)return null;
    c.scale(canvas.width/(r-l),canvas.height/(b-t));
    c.translate(-l,-t);
    const seen=new Map([...reliefs].filter(([key])=>{
      const [x,y,w,h]=regions[key].box;
      return x<r && x+w>l && y<b+40 && y+h>t-40;
    }));
    const near=new Map(),area={l,t,r,b};
    paintBox(c,{geometry:box,regions,images:seen,cutouts:near,fine:Math.min(4,Math.max(2,Math.round(k))),soft:k*sink.k<2,area,make,
      colour,gray:dull,zones:zonesIn(area),grayKeys:open.keys,skin:wood,ridge:peaks && sharpRidge});
    discard(near);
    return canvas;
  }
  return {shapes,ready,ground,sunken,bed,frame,closeUp,forget,rest,reliefs,
    /** 계절의 색. 없으면 원래 색 */
    season(key){
      if(key===season)return;
      forget('gray'); // 빈 땅의 색은 계절과 상관없다
      season=key;
    },
    /** 아직 주인 없는 구역 {paths: 번호 → 구역선, keys: 번호}. 처음에는 모두 흑백이다 */
    open(zones){open=zones}};
}
