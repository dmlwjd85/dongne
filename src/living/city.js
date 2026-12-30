import {modelCache} from './tablet.js';
import {northRail,hasCityMap} from './dangjin36.js';
import {boxGeometry,tints,overlaps,spanOf,joinSpans} from './box-map.js';
import {mapGround} from './map-ground.js';
import {mapPainter} from './map-painter.js';
import {drop,lossCount,watchLoss} from './canvas-care';
import {shrink} from './tile-pictures.js';
import {citySkin} from './city-skin.js';
import {lowMemory} from '../gfx';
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
  // The tablet bakes the shrunk copy. Only a DOM board has to decode the full picture up front.
  const prepared=async img=>(tablet && await shrink(img.src)) || img.decode();
  const ready=Promise.all(slots.map(async(slot,i)=>{
    const action=actions.get(i);
    if(action){
      const face=actionFace(i);
      await prepared(face).then(()=>{action.img=face},()=>{});
      return;
    }
    if(!slot)return;
    const cap=node(i,-1,0,0);
    cap.dataset.cap=i;
    slot.cap=cap;
    await prepared(cap).catch(()=>{slot.missing=true});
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

/** 판의 바탕을 그리는 데 드는 자료. 일꾼에게도 넘기므로 글자와 숫자만 담는다 */
function sceneOf(art,root,boxes,images) {
  const url=src=>new URL(src,document.baseURI).href,baked=art.skin?.baked;
  const regions=Object.fromEntries(Object.entries(art.regions ?? {}).filter(([,r])=>r.box)
    .map(([key,{box,lift,wild,img}])=>[key,{box,lift,wild,img:img && url(img)}]));
  return {box:art.box,regions,wood:art.skin?.box,root:url(root),
    tiles:boxes.map(({x,y,w,h},i)=>({x,y,w,h,url:images[i].src})),
    beds:baked ? [] : art.tiles.filter((_,i)=>art.actions.has(i) || (art.slots[i] && !art.slots[i].missing)).map(({c,u,v,wide})=>({c,u,v,wide})),
    rail:art.rail && !baked ? {chance:art.actions.size || !art.chance ? null : {c:art.chance.c},illustrated:art.illustrated} : null};
}

export function cityBoard(world, stage, art, root, boxes) {
  const base = document.createElement('canvas');
  base.className='board-bed';
  base.width=base.height=2048;
  const ctx=base.getContext('2d');
  document.getElementById('grayl').after(art.layer);
  const baseImgs=[...world.querySelectorAll(':scope > .base img')];
  let open={paths:{},keys:new Set()}, season, rev=0; // rev: 땅 주인이 바뀐 횟수
  // 바탕을 그리는 이 (map-ground.js). 칸 그림 중에 못 받은 것이 정해진 뒤(art.ready)에 처음 쓴다
  let own;
  function self(){
    if(own)return own;
    own=mapGround(sceneOf(art,root,boxes,baseImgs),{base:baseImgs,load,lean:!!tablet && tints(),
      make:(width,height)=>Object.assign(document.createElement('canvas'),{width,height})});
    own.season(season);own.open(open);
    return own;
  }
  /** 주인이 바뀐 구역이 차지하는 네모. 바뀐 곳이 없으면 null, 너무 많으면 판 전체(undefined) */
  function changed(next){
    const keys=[...new Set([...open.keys,...next.keys])].filter(k=>open.keys.has(k)!==next.keys.has(k));
    open=next;
    own?.open(open);
    if(!keys.length)return null;
    rev++;
    if(keys.length>6 || !art.box)return undefined;
    // 솟은 명소는 구역 밖으로도 나온다
    const {l,t,r,b}=joinSpans(keys.flatMap(k=>{
      const reg=art.regions[k],list=[spanOf(next.paths[k]),spanOf(reg?.wild)];
      if(reg?.box){const [x,y,w,h]=reg.box;list.push({l:x,t:y,r:x+w,b:y+h+(reg.lift || 0)})}
      return list;
    }));
    return {l:Math.max(0,Math.floor(l-6)),t:Math.max(0,Math.floor(t-6)),r:Math.min(2048,Math.ceil(r+6)),b:Math.min(2048,Math.ceil(b+6))};
  }
  // 다가가서 멈춘 동안에만 보이는 자세한 지도 (map-ground.js의 closeUp)
  // view: 판 좌표의 화면 네모 {l,t,r,b}와 한 눈금의 화소 수 k. 없으면(움직이기 전에) 치운다
  // stale: 이미 덧그린 화면에서 땅 주인이 바뀌어 낡은 네모. 태블릿은 그만큼만 다시 받는다
  let crisp=null,crispView=null,crispWait=0,foreseen=null,painter=null,laid=false,stale=null;
  function detail(view,area){
    clearTimeout(crispWait);
    if(laid && area && view===crispView)stale=joinSpans(stale ? [stale,area] : [area]);
    else{laid=false;stale=null}
    crispView=view ? {...view} : null; // 앞서 맡긴 것은 이제 받지 않는다
    if(!view){drop(crisp);crisp=null;return}
    // 그래픽 장치가 거듭 끊기는 기기에서는 덧그리지 않는다. 판을 구운 그림만으로도 게임은 그대로다
    if(!art.box || fast || lossCount()>=2)return;
    if(art.models)void crispen(); // 태블릿은 다가가는 동안 구워 둔다
    else crispWait=setTimeout(crispen,60);
  }
  const sameView=(a,b)=>['l','t','r','b','k'].every(n=>Math.abs(a[n]-b[n])<.02);
  /** 곧 다가갈 화면. 걷는 동안 일꾼이 미리 그려 둔다 */
  function foresee(view){
    if(!painter?.alive || !view || fast || lossCount()>=2)return;
    foreseen={view,season,rev,job:painter.view(view)};
  }
  async function crispen(){
    const view=crispView,now=()=>view===crispView;
    if(painter?.alive){
      const ready=foreseen && foreseen.season===season && foreseen.rev===rev && sameView(foreseen.view,view) ? foreseen.job : painter.view(view,stale);
      foreseen=null;
      const made=await ready;
      if(!now())return;
      if(made){
        if(made.image)showCrisp(made.image,made.frame);
        return;
      }
    }
    await self().ready();
    const frame=now() && self().frame(view,stale);
    if(!frame)return;
    // 한 조각씩 쉬어 가며 색을 입혀 다가간 뒤의 연출이 걸리지 않게 한다
    const canvas=await self().closeUp(frame,()=>new Promise(r=>setTimeout(()=>r(now()),8)));
    if(canvas && now())showCrisp(canvas,frame);
    else drop(canvas);
  }
  function showCrisp(canvas,frame){
    if(art.models){
      art.models.chart({image:canvas,frame},!!stale);
      laid=true;stale=null;
      return;
    }
    const {l,t,r,b}=frame;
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
    const reg=art.regions[key],img=reg?.lift && self().reliefs.get(key);
    const pairs=[...pts.matchAll(/(-?[\d.]+),(-?[\d.]+)/g)];
    if(!pairs.length)return;
    const xs=pairs.map(p=>+p[1]),ys=pairs.map(p=>+p[2]);
    if(img){
      const [x,y,w,h]=reg.box;
      xs.push(x,x+w);ys.push(y,y+h+reg.lift);
    }
    const l=Math.floor(Math.min(...xs)),t=Math.floor(Math.min(...ys)),w=Math.ceil(Math.max(...xs))-l,h=Math.ceil(Math.max(...ys))-t;
    // 다가간 화면에서는 그 배율로 떠야 덮은 자리만 흐려 보이지 않는다
    const close=art.models?.closeScale() ?? {kx:1,ky:1};
    const canvas=document.createElement('canvas');
    canvas.width=Math.ceil(w*close.kx);canvas.height=Math.ceil(h*close.ky);
    const c=canvas.getContext('2d');
    if(!c)return;
    c.scale(canvas.width/w,canvas.height/h);
    c.translate(-l,-t);
    c.fill(new Path2D(pts),'evenodd');
    if(img){
      const [x,y,w,h]=reg.box;
      for(let dy=0;dy<=reg.lift;dy+=1.5)c.drawImage(img,x,y+dy,w,h);
    }
    c.globalCompositeOperation='source-in';
    if(art.models)art.models.floorInto(c);
    else c.drawImage(base,l,t,w,h,l,t,w,h);
    canvas.className='grayfade';
    canvas.reach={l,t,r:l+w,b:t+h};
    canvas.setAttribute('aria-hidden','true');
    canvas.style.cssText='left:'+l+'px;top:'+t+'px;width:'+w+'px;height:'+h+'px';
    art.layer.before(canvas);
    return canvas;
  }
  /** 판을 처음부터 다시 그린다. area를 주면 그 네모 안만 (네모 안의 모습은 전체를 그린 것과 같다) */
  function redraw(paint,area){
    ctx.resetTransform();
    ctx.save();
    if(area){ctx.beginPath();ctx.rect(area.l,area.t,area.r-area.l,area.b-area.t);ctx.clip()}
    ctx.clearRect(0,0,2048,2048);
    paint(ctx,area);
    ctx.restore();
  }
  const paintCached=area=>redraw((c,area)=>{self().sunken(c,area);self().bed(c,area)},area);
  function cached(){
    paintCached();
    base.style.cssText='position:absolute;inset:0;pointer-events:none';
    base.setAttribute('aria-hidden','true');
    art.layer.before(base);
    stage.dataset.renderer='cached';
  }
  function turn(key){
    season=key;
    own?.season(key);
  }
  if(!tablet && params.get('render')!=='gpu'){
    let shown=false;
    // 그래픽 장치가 끊겼다 돌아오면 지도가 비어 있다. 남은 조각도 모두 비었으니 버리고 새로 그린다
    watchLoss(()=>{
      if(!shown)return;
      if(ctx.isContextLost?.())return false;
      self().forget();
      paintCached();
      if(crispView)detail(crispView);
    })(base);
    return {
      async init(){
        // 지도 조각 하나를 못 받아도 판은 펼친다. 그 자리는 다음에 다시 그릴 때 채워진다
        await art.ready;
        const pictures=art.box ? [...baseImgs.map(im=>im.decode()),self().ready()] : [];
        await Promise.all(pictures.map(p=>p.catch(()=>{})));
        cached();
        shown=true;
      },
      mask(zones){
        const area=changed(zones);
        if(area===null)return;
        if(shown && art.box)paintCached(area);
        if(crispView)detail(crispView);
      },
      season(key){turn(key);if(shown && art.box)paintCached();if(crispView)detail(crispView)},
      detail,veil,
    };
  }
  let renderer, frame=0, camera, failed=false, table, tableInk;
  const room=[...world.querySelectorAll('.room img')];
  const shadow=document.getElementById('bshadow');
  const furniture=Promise.all([...room,shadow].map(im=>im.decode()));
  function render(){
    if(!camera || !renderer?.draw)return;
    renderer.draw(camera,stage.clientWidth,stage.clientHeight);
  }
  // 일꾼이 그려 준 바탕 조각들 [{l,t,r,b,image}]. 뒤의 것이 앞의 것을 덮는다. 없으면 여기서 직접 그린다
  let plate=null, coming=null;
  /** 판의 바탕. area를 주면 그 네모에 걸리는 것만 그린다 */
  function ground(c,area){
    if(!plate){self().ground(c,area);return}
    for(const part of plate)if(!area || overlaps(part,area))c.drawImage(part.image,part.l,part.t);
  }
  function compose(area){
    if(!renderer){if(failed)paintCached(area);return}
    if(!tablet)redraw(ground,area);
    renderer.update(area);
    render();
  }
  /** 바뀐 바탕을 일꾼에게 받아 판에 옮긴다. 일꾼이 없으면 바로 그린다 */
  async function repaint(area){
    if(!painter?.alive || !renderer){compose(area);return}
    painter.tell(season,open);
    const made=await (area ? painter.patch(area) : painter.board());
    if(made)accept(made,area);
    else if(!painter.alive)await alone();
  }
  function accept(parts,area){
    // 새 조각에 다 덮이는 옛 조각은 버린다
    const under=p=>!area || p.l>=area.l && p.t>=area.t && p.r<=area.r && p.b<=area.b,old=plate ?? [];
    plate=[...old.filter(p=>!under(p)),...parts];
    toss(old.filter(under));
    compose(area);
    slim();
  }
  /** 메모리가 적은 기기: 판에 옮긴 뒤에는 칸을 고칠 때 다시 쓸 조각만 남긴다. 가운데 지도는 바뀔 때마다 새로 받는다 */
  function slim(){
    if(!lowMemory || !plate || !art.models)return;
    const used=p=>art.models.boxes.some(box=>overlaps(box,p));
    toss(plate.filter(p=>!used(p)));
    plate=plate.filter(used);
  }
  const toss=parts=>parts?.forEach(p=>p.image.close());
  /** 일꾼이 멈췄다. 그림을 받아 와서 여기서 그린다 */
  async function alone(){
    if(!plate && own)return;
    await Promise.all([...baseImgs.map(im=>im.decode()),self().ready()]);
    plate=coming=null;
    compose();
  }
  // 그래픽 장치가 끊겼다 돌아왔다. 책상, 밑그림, 판, 건물 띠를 <img> 원본에서 차례로 다시 그린다
  const watch=watchLoss(()=>{
    if(!renderer && !failed)return;
    // 태블릿은 ctx를 쓰지 않는다(크기 0). 쓰는 것이 모두 돌아왔는지만 본다
    if((tableInk ?? ctx).isContextLost?.() || art.models?.lost())return false;
    own?.forget();
    table?.();
    if(art.models)art.models.restore();
    else compose();
    if(lowMemory && plate)void repaint(); // 버린 조각은 새로 받는다
    if(crispView)detail(crispView);
  });
  watch(base);
  async function fallback(){
    if(failed)return;
    failed=true;
    own?.forget();
    renderer?.canvas?.remove();
    renderer=null;
    world.classList.remove('city-gpu');
    base.width=base.height=2048;
    await self().ready();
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
    renderer={update(area){art.models?.refresh(area)}};
    art.layer.before(backdrop);
    world.classList.add('city-gpu');
    stage.dataset.renderer=fast?'tablet-fast':'tablet';
    art.models=modelCache(art,backdrop,ground,watch);
    if(!art.models)throw new Error('2D canvas unavailable');
  }
  /** 태블릿: 바탕은 일꾼에게 받는다. 그리는 사이 계절이 정해졌으면 그 색으로 한 번 더 받는다 */
  async function openTablet(){
    await art.ready;
    painter=art.box ? mapPainter(sceneOf(art,root,boxes,baseImgs),lowMemory) : null;
    // 명소 조각은 산 땅을 가리는 덮개(veil)에도 쓰인다
    const cutouts=self().shapes();
    for(let tone,turn;painter?.alive;){
      tone=season;turn=rev;
      painter.tell(season,open);
      toss(plate);
      plate=await painter.board();
      if(tone===season && turn===rev)break;
    }
    if(!plate)await Promise.all(baseImgs.map(im=>im.decode()));
    await Promise.all([furniture,cutouts]);
    tabletBoard();
    slim();
  }
  async function init(){
    try{
      if(tablet){await openTablet();return}
      const [, gpu]=await Promise.all([Promise.all([art.ready,furniture,...baseImgs.map(im=>im.decode())]),import('./city-gpu.js')]);
      await self().ready();
      renderer=await gpu.createBoard(base,room,shadow,fallback);
      if(failed)return;
      stage.insertBefore(renderer.canvas,world);
      world.classList.add('city-gpu');
      stage.dataset.renderer=renderer.type;
      compose();
    }catch(e){console.warn('Using DOM board',e);await fallback()}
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
  return {init,detail,foresee,move:tablet?null:move,
    /** 주인이 바뀐 구역을 다시 칠한다. 다 칠하면 끝나는 약속을 돌려준다 */
    async mask(zones){
      const area=changed(zones);
      if(area===null)return;
      await repaint(area);
      if(crispView)detail(crispView,area);
    },
    veil,
    /** 다음 계절의 판을 미리 받아 둔다 */
    async prepare(key){
      if(!painter?.alive || !renderer || key===season || coming && coming.key===key && coming.rev===rev)return;
      toss(coming?.parts);
      const mine=coming={key,rev};
      painter.tell(season,open);
      const parts=await painter.board(key);
      if(coming===mine)mine.parts=parts;
      else toss(parts);
    },
    async season(key){
      if(key===season)return;
      turn(key);
      if(!renderer)return; // 판을 펼치기 전이면 색만 정해 두고, 처음부터 그 색으로 그린다
      const ready=coming && coming.key===key && coming.rev===rev && coming.parts;
      if(!ready)toss(coming?.parts);
      coming=null;
      if(ready){painter.tell(season,open);accept(ready)}
      else await repaint();
      if(crispView)detail(crispView);
    }};
}
