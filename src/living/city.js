import {modelCache} from './tablet.js';
import {northRail,hasCityMap} from './dangjin36.js';
import {boxGeometry,paintBox,tint,tints,toned,touches} from './box-map.js';
import {drop,lossCount,watchLoss} from './canvas-care';
import {citySkin} from './city-skin.js';
// The engine owns prices, ownership and levels. Region data only selects artwork.
const manifests = import.meta.glob('../packs/*/models.json', { eager: true, import: 'default' });
const params = new URLSearchParams(location.search);
const tablet=window.GFX?.tablet;
// Fast mode uses the same compositor-only motion as the tablet, including on desktop.
const fast=!!window.GFX?.fastRes;
const assets = 'img/city/';
export const preview = params.get('render') !== 'classic';

export function pawnImage(id, pose) {
  const useRender = preview && id === 'sejong' && ['front','front34','back','back34'].includes(pose);
  return (useRender ? assets : 'img/') + id + '-' + pose + '.webp';
}

const cache = new Map();
function load(url) {
  if (!cache.has(url)) {
    const img = new Image();
    img.src = url;
    cache.set(url, img.decode().then(() => img));
  }
  return cache.get(url);
}

// Project the same top face used for the 3D bake onto this tile's four measured corners.
// Keep the vertical axis upright. All card images share a 13 x 16 world-unit frame.
function placement(t) {
  const a = t.wide ? new DOMMatrix([...t.u,...t.v,...t.c]) : new DOMMatrix([t.u[0]*1.17, t.u[1]*1.17, t.v[0]*1.14, t.v[1]*1.14, ...t.c]);
  return a.multiply(new DOMMatrix([9.25,1.94,-1.74,7.55,0,0]).inverse()).translate(-6.5,-9.528);
}

export function cityArt(pack, tiles) {
  const models = manifests['../packs/'+pack.id+'/models.json'];
  const rail=tiles.length===36;
  const illustrated=hasCityMap(pack.id);
  const skin=citySkin(pack.id);
  if ((!preview && !rail) || !models) return null;
  const slots = pack.tiles.map((tile,i) => {
    if(!preview && !illustrated && (i<10 || i>17))return null;
    const key = tile.kind === 'land' ? 'land' :
      tile.kind === 'spot' && models[tile.name] ? pack.id+'/'+models[tile.name] : null;
    if (!key) return null;
    const m = placement(tiles[i]);
    const northHome=rail && key==='land' && i>=10 && i<=17;
    const art=key==='land' && skin?.land ? skin.land(tile) : null;
    return {m, key, tile:tiles[i], lights:art ? skin.lights?.[tile.group] : undefined, path: level => assets + (art ?? (northHome && level>0?'land-north':key)) + '-' + level + '.webp'};
  });
  // 찬스와 세금 칸은 자라지 않는 디오라마 한 장이다
  const actions=new Map();
  tiles.forEach((t,i)=>{
    const {kind}=pack.tiles[i];
    if(t.wide && ['tax','chance'].includes(kind))actions.set(i,{tile:t,m:placement(t),src:assets+(skin?.action ?? '')+kind+'.webp'});
  });
  function node(i, level, x, y) {
    const {m,path} = slots[i];
    return sprite(m, path(level), x, y);
  }
  const actionFace=i=>sprite(actions.get(i).m,actions.get(i).src,0,0);
  function sprite(m, src, x, y) {
    const img = new Image();
    img.src = src;
    img.alt = '';
    img.className = 'city-model';
    img.style.cssText = 'position:absolute;left:0;top:0;width:364px;height:448px;transform-origin:0 0;transform:'+
      new DOMMatrix([m.a,m.b,m.c,m.d,m.e-x,m.f-y]).scale(1/28).toString();
    return img;
  }
  // A cap is either pressed or owned. Never bake it into the board.
  const layer=document.createElement('div');
  layer.className='city-caps';
  const ready=Promise.all(slots.map(async(slot,i)=>{
    const action=actions.get(i);
    if(action){
      const face=actionFace(i);
      await face.decode().then(()=>{action.img=face},()=>{});
      return;
    }
    if(!slot)return;
    const cap=node(i,-1,0,0);
    cap.dataset.cap=i;
    slot.cap=cap;
    await cap.decode().catch(()=>{slot.missing=true});
  }));
  // Static and raised faces share the same depth order. Keep this group with
  // the pieces on DOM boards. The tablet cache reads the same faces once.
  const faces=document.createElement('div');
  faces.className='city-caps';
  tiles.forEach((t,i)=>{
    const img=slots[i]?.cap ?? (actions.has(i) ? actionFace(i) : null);
    if(!img)return;
    img.style.zIndex=String(Math.round(Math.min(...t.q.map(p=>p[1])))-2);
    if(actions.has(i))actions.get(i).face=img;
    faces.append(img);
  });
  layer.append(faces);
  function reset(){
    document.getElementById('ents')?.prepend(faces);
    for(const slot of slots)if(slot)slot.cap.hidden=false;
    this.models?.reset();
  }
  const chance=tiles.find((_,i)=>i>9 && i<18 && pack.tiles[i].kind==='chance');
  // 36칸 판은 가운데 지도를 상자 바닥으로 내린다. 지도 좌표도 같은 값으로 옮긴다 (app.js sinkRegions)
  const box=rail ? boxGeometry(tiles,illustrated) : null;
  return {slots,ready,node,rail,chance,layer,reset,illustrated,tiles,actions,actionFace,faces,box,skin};
}

// Same cubic-bezier as the CSS camera (CAM_CURVE in app.js: .37,0,.63,1). One timeline drives both the GPU and the text layer.
function easing(t) {
  const curve = (v,a,b) => 3*v*(1-v)*((1-v)*a+v*b)+v*v*v;
  let lo=0, hi=1;
  for(let i=0;i<14;i++){
    const mid=(lo+hi)/2;
    if(curve(mid,.37,.63)<t) lo=mid; else hi=mid;
  }
  return curve((lo+hi)/2,0,1);
}

export function cityBoard(world, stage, art, root, boxes) {
  const base = document.createElement('canvas');
  base.className='board-bed';
  base.width=base.height=2048;
  const ctx=base.getContext('2d');
  document.getElementById('grayl').after(art.layer);
  const baseImgs=[...world.querySelectorAll(':scope > .base img')];
  let mask='', open={zones:'',keys:new Set()};
  // 상자 바닥에서 솟는 명소 그림. 없거나 늦으면 그 명소만 바닥에 납작하게 남는다
  const reliefs=new Map();
  const reliefReady=()=>art.box ? Promise.all(Object.entries(art.regions ?? {}).filter(([,r])=>r.lift>0)
    .map(([key,r])=>load(r.img).then(image=>reliefs.set(key,image)).catch(()=>{}))) : null;
  // 뒷벽 앞으로 솟은 산(ridge.webp)과 두 배로 촘촘한 지도(map/)는 원래 색 한 벌만 있다. 계절과 빈 땅의 색은 쓸 때 입힌다.
  // 태블릿은 그래픽 메모리가 빠듯하다. 다가갈 때 쓰는 큰 지도 조각은 색 입힌 것을 만들어 두지 않고 그리면서 입힌다.
  // 판 전체에 쓰는 바닥 지도와 산은 자주 다시 그리므로 작은 것으로 한 벌만 둔다 (그때마다 입히면 그래픽 장치가 바쁘다)
  const lean=!!tablet && tints();
  let peaks=null, season;
  const peakReady=()=>load(root+'ridge.webp').then(im=>{peaks=im}).catch(()=>{});
  const dyed=new Map();
  function dye(id,image,tone){
    if(!tone)return image;
    const key=id+'/'+tone;
    if(!dyed.has(key)){
      if(dyed.size>9){
        const [old,canvas]=dyed.entries().next().value;
        dyed.delete(old);drop(canvas);
      }
      dyed.set(key,toned(image,tone));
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
    low=Object.assign(document.createElement('canvas'),{width:1140,height:380});
    const c=low.getContext('2d',{willReadFrequently:true}); // 일반 메모리에 두어 그래픽 장치가 끊겨도 남는다
    c.imageSmoothingQuality='high';
    c.drawImage(peaks,0,0,1140,380);
    return low;
  }
  const lay=images=>c=>boxes.forEach((t,i)=>{if(images[i]?.naturalWidth)c.drawImage(images[i],t.x,t.y,t.w,t.h)});
  // 상자 바닥에 깔 지도: 필요한 만큼만 한 장으로 이어 색을 입혀 둔다
  const FLOOR={x:330,y:300,w:1412,h:1360},sheets=new Map();
  function sheet(tone){
    const key=tone ?? '';
    if(sheets.has(key))return sheets.get(key);
    const flat=Object.assign(document.createElement('canvas'),{width:FLOOR.w,height:FLOOR.h}),c=flat.getContext('2d');
    c.translate(-FLOOR.x,-FLOOR.y);
    lay(baseImgs)(c);
    const made=toned(flat,tone);
    if(made!==flat)drop(flat);
    if(baseImgs.every(im=>im.naturalWidth))sheets.set(key,made); // 못 받은 조각은 다음에 다시 그릴 때 채운다
    return made;
  }
  const floorMap=tone=>c=>c.drawImage(sheet(tone),FLOOR.x,FLOOR.y);
  const cutouts=new Map(); // 솟은 명소 조각은 한 번 오려 두고 다시 쓴다. 계절이 바뀌면 새로 오린다
  const discard=pieces=>{for(const {canvas,side} of pieces.values()){drop(canvas);drop(side)}pieces.clear()};
  // 만들어 둔 조각을 모두 버린다. 다음에 그릴 때 <img> 원본에서 새로 만든다
  function forget(keep){
    discard(cutouts);
    for(const canvas of dyed.values())drop(canvas);
    dyed.clear();
    for(const [key,canvas] of sheets)if(key!==keep){drop(canvas);sheets.delete(key)}
  }
  function sunken(c=ctx){
    if(!art.box)return;
    paintBox(c,{geometry:art.box,regions:art.regions,images:reliefs,cutouts,
      colour:floorMap(season),gray:floorMap('gray'),zones:open.zones,grayKeys:open.keys,skin:art.skin?.box,ridge:peaks && ridge});
  }
  // 판 전체를 구운 그림에서는 지도의 도트가 뭉개진다. 다가가서 멈춘 동안에만 보이는 만큼을 화면 화소에 맞춰 다시 찍는다.
  // view: 판 좌표의 화면 네모 {l,t,r,b}와 한 눈금의 화소 수 k. 없으면(움직이기 전에) 치운다
  let crisp=null,crispView=null,crispWait=0;
  function detail(view){
    clearTimeout(crispWait);
    drop(crisp);
    crisp=null;crispView=view ?? null;
    // 그래픽 장치가 거듭 끊기는 기기에서는 덧그리지 않는다. 판을 구운 그림만으로도 게임은 그대로다
    if(view && art.box && !fast && lossCount()<2)crispWait=setTimeout(crispen,60);
  }
  const sharp=new Map(); // 두 배 지도 조각. 네 귀퉁이 밖은 상자 바닥에 들지 않아 파일이 없다
  const MAPTILES=new Set(['01','02','03','10','11','12','13','20','21','22','23','31','32','33']);
  async function crispen(){
    const view=crispView,xs=art.box.rim.map(p=>p[0]),ys=art.box.rim.map(p=>p[1]);
    const l=Math.floor(Math.max(view.l,Math.min(...xs)-6)),r=Math.ceil(Math.min(view.r,Math.max(...xs)+6));
    const t=Math.floor(Math.max(view.t,Math.min(...ys)-6)),b=Math.ceil(Math.min(view.b,Math.max(...ys)+6));
    if(!(r-l>60 && b-t>60))return;
    const k=Math.min(view.k,2200/Math.max(r-l,b-t));
    if(k<1.1)return;
    let colour=floorMap(season),dull=floorMap('gray');
    const {sink}=art.box,back=(x,y)=>[(x-sink.x)/sink.k,(y-sink.y)/sink.k],[x0,y0]=back(l,t),[x1,y1]=back(r,b),need=[];
    for(let row=Math.max(0,Math.floor(y0/512));row<=Math.min(3,Math.floor(y1/512));row++)
      for(let col=Math.max(0,Math.floor(x0/512));col<=Math.min(3,Math.floor(x1/512));col++)
        if(MAPTILES.has(''+row+col))need.push(''+row+col);
    await Promise.all(need.map(id=>sharp.has(id) ? 0 : load(root+'map/'+id+'.webp').then(im=>sharp.set(id,im),()=>{})));
    if(view!==crispView)return;
    if(need.length && need.every(id=>sharp.get(id))){
      const place=(c,id,im)=>{
        const {naturalWidth:w,naturalHeight:h}=sharp.get(id);
        c.drawImage(im,Math.max(0,id[1]*512-1),Math.max(0,id[0]*512-1),w/2,h/2);
      };
      const put=tone=>c=>{
        if(!(lean && tint(c,tone,c=>need.forEach(id=>place(c,id,sharp.get(id))))))need.forEach(id=>place(c,id,dye('map'+id,sharp.get(id),tone)));
      };
      // 한 조각씩 쉬어 가며 색을 입혀 다가간 뒤의 연출이 걸리지 않게 한다
      for(const tone of lean ? [] : [season,open.keys.size ? 'gray' : null])for(const id of tone ? need : []){
        dye('map'+id,sharp.get(id),tone);
        await new Promise(r=>setTimeout(r,8));
        if(view!==crispView)return;
      }
      colour=put(season);dull=put('gray');
    }
    const canvas=document.createElement('canvas');
    canvas.width=Math.round((r-l)*k);canvas.height=Math.round((b-t)*k);
    const c=canvas.getContext('2d');
    if(!c)return;
    c.scale(canvas.width/(r-l),canvas.height/(b-t));
    c.translate(-l,-t);
    const seen=new Map([...reliefs].filter(([key])=>{
      const [x,y,w,h]=art.regions[key].box;
      return x<r && x+w>l && y<b+40 && y+h>t-40;
    }));
    const near=new Map();
    paintBox(c,{geometry:art.box,regions:art.regions,images:seen,cutouts:near,fine:Math.min(4,Math.max(2,Math.round(k))),soft:k*sink.k<2,
      colour,gray:dull,zones:open.zones,grayKeys:open.keys,skin:art.skin?.box,ridge:peaks && sharpRidge});
    discard(near);
    canvas.className='map-detail';
    canvas.setAttribute('aria-hidden','true');
    canvas.style.cssText='position:absolute;pointer-events:none;left:'+l+'px;top:'+t+'px;width:'+(r-l)+'px;height:'+(b-t)+'px';
    drop(crisp);
    art.layer.before(canvas);
    crisp=canvas;
  }
  // 소유권을 칠하기 직전의 조각만 뜬다. 벽 그늘과 돌출된 명소까지 원래 위치를 유지한다.
  function veil(key,pts){
    if(!art.box || !pts)return;
    const reg=art.regions[key],img=reg?.lift && reliefs.get(key);
    const pairs=[...pts.matchAll(/(-?[\d.]+),(-?[\d.]+)/g)];
    if(!pairs.length)return;
    const xs=pairs.map(p=>+p[1]),ys=pairs.map(p=>+p[2]);
    if(img){
      const [x,y,w,h]=reg.box;
      xs.push(x,x+w);ys.push(y,y+h+reg.lift);
    }
    const l=Math.floor(Math.min(...xs)),t=Math.floor(Math.min(...ys)),w=Math.ceil(Math.max(...xs))-l,h=Math.ceil(Math.max(...ys))-t;
    const canvas=document.createElement('canvas');
    canvas.width=w;canvas.height=h;
    const c=canvas.getContext('2d');
    if(!c)return;
    c.translate(-l,-t);
    c.fill(new Path2D(pts),'evenodd');
    if(img){
      const [x,y,w,h]=reg.box;
      for(let dy=0;dy<=reg.lift;dy+=1.5)c.drawImage(img,x,y+dy,w,h);
    }
    c.globalCompositeOperation='source-in';
    c.drawImage(art.models?.canvas ?? base,l,t,w,h,l,t,w,h);
    canvas.className='grayfade';
    canvas.setAttribute('aria-hidden','true');
    canvas.style.cssText='left:'+l+'px;top:'+t+'px;width:'+w+'px;height:'+h+'px';
    art.layer.before(canvas);
    return canvas;
  }
  // Paint only the ivory bed. Baked wooden blocks must not peek out during a lift.
  // spot: 다시 칠할 네모. 없으면 모든 칸
  function bed(ctx,spot){
    if(art.rail && !art.skin?.baked)northRail(ctx,art.actions.size?null:art.chance,art.illustrated);
    for(const [i,t] of art.skin?.baked ? [] : art.tiles.entries()){
      if(spot && Math.max(spot.l-t.c[0],t.c[0]-spot.r,spot.t-t.c[1],t.c[1]-spot.b)>190)continue;
      const slot=art.slots[i];
      if(!art.actions.has(i) && (!slot || slot.missing))continue;
      const {c,u,v}=t;
      ctx.save();
      ctx.transform(u[0],u[1],v[0],v[1],...c);
      const fill=ctx.createLinearGradient(0,-.64,0,.84);
      fill.addColorStop(0,'#efdcba');
      fill.addColorStop(.48,'#faeacb');
      fill.addColorStop(1,'#dfc39d');
      ctx.fillStyle=fill;
      ctx.beginPath();
      if(t.wide)ctx.roundRect(-.55,-.55,1.1,1.15,.09);
      else ctx.roundRect(-.65,-.62,1.3,1.46,.14);
      ctx.fill();
      ctx.restore();
    }
  }
  function paintCached(){
    ctx.resetTransform();
    ctx.clearRect(0,0,2048,2048);
    sunken();
    bed(ctx);
  }
  function cached(){
    paintCached();
    base.style.cssText='position:absolute;inset:0;pointer-events:none';
    base.setAttribute('aria-hidden','true');
    art.layer.before(base);
    stage.dataset.renderer='cached';
  }
  function turn(key){
    forget('gray'); // 빈 땅의 색은 계절과 상관없다
    season=key;
  }
  if(!tablet && params.get('render')!=='gpu'){
    let shown=false;
    // 그래픽 장치가 끊겼다 돌아오면 지도가 비어 있다. 남은 조각도 모두 비었으니 버리고 새로 그린다
    watchLoss(()=>{
      if(!shown)return;
      if(ctx.isContextLost?.())return false;
      forget();
      paintCached();
      if(crisp)detail(crispView);
    })(base);
    return {
      async init(){
        // 지도 조각 하나를 못 받아도 판은 펼친다. 그 자리는 다음에 다시 그릴 때 채워진다
        const pictures=art.box ? [...baseImgs.map(im=>im.decode()),reliefReady(),peakReady()] : [];
        await Promise.all([art.ready,...pictures.map(p=>p.catch(()=>{}))]);
        cached();
        shown=true;
      },
      mask(path,zones){
        if(path===mask)return;
        mask=path;open=zones ?? open;
        if(shown && art.box)paintCached();
        if(crisp)detail(crispView);
      },
      season(key){turn(key);if(shown && art.box)paintCached();if(crisp)detail(crispView)},
      detail,veil,
    };
  }
  let renderer, frame=0, camera, failed=false, table, tableInk;
  const room=[...world.querySelectorAll('.room img')];
  const shadow=document.getElementById('bshadow');
  const readiness=Promise.all([art.ready,...baseImgs.concat(room,shadow).map(im=>im.decode()),reliefReady(),peakReady()]);
  function render(){
    if(!camera || !renderer?.draw)return;
    renderer.draw(camera,stage.clientWidth,stage.clientHeight);
  }
  /** 판의 바탕: 테두리, 상자에 담긴 지도, 칸 바닥. spot을 주면 그 네모에 걸리는 것만 그린다 */
  function ground(c,spot){
    lay(baseImgs)(c);
    if(!spot || !art.box || touches(spot,art.box.map.concat(art.box.rim)))sunken(c);
    bed(c,spot);
  }
  function compose(){
    if(!renderer){if(failed)paintCached();return}
    if(!tablet){
      ctx.resetTransform();
      ctx.clearRect(0,0,2048,2048);
      ground(ctx);
    }
    renderer.update();
    render();
  }
  // 그래픽 장치가 끊겼다 돌아왔다. 책상, 밑그림, 판, 건물 띠를 <img> 원본에서 차례로 다시 그린다
  const watch=watchLoss(()=>{
    if(!renderer && !failed)return;
    // 태블릿은 ctx를 쓰지 않는다(크기 0). 쓰는 것이 모두 돌아왔는지만 본다
    if((tableInk ?? ctx).isContextLost?.() || art.models?.lost())return false;
    forget();
    table?.();
    if(art.models)art.models.restore();
    else compose();
    if(crisp)detail(crispView);
  });
  watch(base);
  function fallback(){
    if(failed)return;
    failed=true;
    forget();
    renderer?.canvas?.remove();
    renderer=null;
    world.classList.remove('city-gpu');
    base.width=base.height=2048;
    cached();
  }
  // Static textures use a bounded pixel size independent of display density.
  // Only a change to the season or ownership requires a board redraw.
  function tabletBoard(){
    const backdrop=watch(document.createElement('canvas'));
    backdrop.width=fast?1280:1792;backdrop.height=fast?720:1008;
    backdrop.setAttribute('aria-hidden','true');
    backdrop.style.cssText='position:absolute;left:-1342px;top:-313px;width:4720px;height:2655px;pointer-events:none';
    const pen=tableInk=backdrop.getContext('2d',{alpha:false});
    table=()=>{
      pen.resetTransform();
      for(const im of room){
        const pct=(key,size)=>parseFloat(im.style[key])*size/100;
        pen.drawImage(im,pct('left',backdrop.width),pct('top',backdrop.height),pct('width',backdrop.width),pct('height',backdrop.height));
      }
      pen.scale(backdrop.width/4720,backdrop.height/2655);
      pen.drawImage(shadow,1342-240,313-226,2560,2560);
    };
    table();
    drop(base); // 바탕을 따로 만들어 두지 않는다. 판에 바로 그리고, 칸 하나를 고칠 때는 그 네모만 다시 그린다
    renderer={update(){art.models?.refresh()}};
    art.layer.before(backdrop);
    world.classList.add('city-gpu');
    stage.dataset.renderer=fast?'tablet-fast':'tablet';
    art.models=modelCache(art,backdrop,ground,watch);
    if(!art.models)throw new Error('2D canvas unavailable');
  }
  async function init(){
    try{

      if(tablet){await readiness;tabletBoard();return}
      const [, gpu]=await Promise.all([readiness,import('./city-gpu.js')]);
      renderer=await gpu.createBoard(base,room,shadow,fallback);
      if(failed)return;
      stage.insertBefore(renderer.canvas,world);
      world.classList.add('city-gpu');
      stage.dataset.renderer=renderer.type;
      compose();
    }catch(e){console.warn('Using DOM board',e);fallback()}
  }
  function move(next,ms){
    cancelAnimationFrame(frame);
    const start=camera,begin=performance.now();
    world.style.transition='none';
    function tick(now){
      const t=start&&ms?Math.max(0,Math.min(1,(now-begin)/ms)):1;
      const k=t<1?easing(t):1;
      camera=t===1?next:next.map((n,i)=>start[i]+(n-start[i])*k);
      const [x,y,sx,sy]=camera;
      world.style.transform='matrix('+[sx,0,0,sy,x,y].join(',')+')';
      render();
      if(t<1)frame=requestAnimationFrame(tick);
    }
    tick(begin);
  }
  return {init,detail,move:tablet?null:move,mask(path,zones){if(path!==mask){mask=path;open=zones ?? open;compose();if(crisp)detail(crispView)}},
    veil,
    season(key){
      turn(key);
      compose();
      if(crisp)detail(crispView);
    }};
}
