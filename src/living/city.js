import {modelCache} from './tablet.js';
import {northRail,actionEmblem,hasCityMap} from './dangjin36.js';
import {boxGeometry,paintBox} from './box-map.js';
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
  if ((!preview && !rail) || !models) return null;
  const slots = pack.tiles.map((tile,i) => {
    if(!preview && !illustrated && (i<10 || i>17))return null;
    const key = tile.kind === 'land' ? 'land' :
      tile.kind === 'spot' && models[tile.name] ? pack.id+'/'+models[tile.name] : null;
    if (!key) return null;
    const m = placement(tiles[i]);
    const northHome=rail && key==='land' && i>=10 && i<=17;
    return {m, key, tile:tiles[i], path: level => assets + (northHome && level>0?'land-north':key) + '-' + level + '.webp'};
  });
  function node(i, level, x, y) {
    const {m,path} = slots[i];
    const img = new Image();
    img.src = path(level);
    img.alt = '';
    img.className = 'city-model';
    img.style.cssText = 'position:absolute;left:0;top:0;width:364px;height:448px;transform-origin:0 0;transform:'+
      new DOMMatrix([m.a,m.b,m.c,m.d,m.e-x,m.f-y]).scale(1/28).toString();
    return img;
  }
  // A cap is either pressed or owned. Never bake it into the board.
  const layer=document.createElement('div');
  layer.className='city-caps';
  const grayCaps=new Map();
  async function prepareCap(img) {
    await img.decode();
    const url=img.src;
    if(!grayCaps.has(url)){
      const thumb=document.createElement('canvas');
      thumb.width=208;thumb.height=256;
      const pen=thumb.getContext('2d');
      pen.filter='grayscale(.93) brightness(.94)';
      pen.drawImage(img,0,0,208,256);
      grayCaps.set(url,new Promise(resolve=>thumb.toBlob(blob=>resolve(blob?URL.createObjectURL(blob):url))));
    }
    img.src=await grayCaps.get(url);
    await img.decode();
  }
  const ready=Promise.all(slots.map(async(slot,i)=>{
    if(!slot)return;
    const cap=node(i,-1,0,0);
    cap.dataset.cap=i;
    slot.cap=cap;
    layer.append(cap);
    await (tablet?prepareCap(cap):cap.decode()).catch(()=>{slot.missing=true});
  }));
  function reset(){
    for(const slot of slots)if(slot)slot.cap.hidden=false;
    this.models?.reset();
  }
  const chance=tiles.find((_,i)=>i>9 && i<18 && pack.tiles[i].kind==='chance');
  const actions=new Map();
  tiles.forEach((t,i)=>{
    if(!t.wide || !['tax','chance'].includes(pack.tiles[i].kind))return;
    const face=document.createElement('canvas');
    face.width=face.height=260;
    const ctx=face.getContext('2d');
    ctx.translate(130,130);
    ctx.transform(...t.u,...t.v,0,0);
    for(const [y,fill] of [[.04,'#814623'],[.018,'#c98f54'],[0,'#fff0cf']]){
      ctx.beginPath();ctx.roundRect(-.49,-.49+y,.98,.96,.09);
      ctx.fillStyle=fill;ctx.fill();ctx.strokeStyle='#a87741';ctx.lineWidth=.014;ctx.stroke();
    }
    ctx.setTransform(1.26,.25,-.25,1.26,130,129);
    actionEmblem(ctx,pack.tiles[i].kind==='tax');
    face.style.cssText='position:absolute;left:'+(t.c[0]-130)+'px;top:'+(t.c[1]-130)+'px';
    actions.set(i,face);
  });
  function actionFace(i){
    const src=actions.get(i),el=src.cloneNode();
    el.getContext('2d').drawImage(src,0,0);
    return el;
  }
  // 36칸 판은 가운데 지도를 상자 바닥으로 내린다. 지도 좌표도 같은 값으로 옮긴다 (app.js sinkRegions)
  const box=rail ? boxGeometry(tiles,illustrated) : null;
  return {slots,ready,node,rail,chance,layer,reset,illustrated,tiles,actions,actionFace,box};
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
  let baseImgs=[...world.querySelectorAll(':scope > .base img')];
  let gray, mask='', open={zones:'',keys:new Set()};
  const grayReady=()=>Promise.all(boxes.map(t=>load(root+'tiles/gray-'+t.k+'.webp'))).then(images=>{gray=images});
  // 상자 바닥에서 솟는 명소 그림. 없거나 늦으면 그 명소만 바닥에 납작하게 남는다
  const reliefs=new Map();
  const reliefReady=()=>art.box ? Promise.all(Object.entries(art.regions ?? {}).filter(([,r])=>r.lift>0)
    .map(([key,r])=>load(r.img).then(image=>reliefs.set(key,image)).catch(()=>{}))) : null;
  const lay=images=>c=>boxes.forEach((t,i)=>{if(images[i]?.naturalWidth)c.drawImage(images[i],t.x,t.y,t.w,t.h)});
  const cutouts=new Map(); // 솟은 명소 조각은 한 번 오려 두고 다시 쓴다. 계절이 바뀌면 새로 오린다
  function sunken(){
    if(!art.box)return;
    paintBox(ctx,{geometry:art.box,regions:art.regions,images:reliefs,cutouts,
      colour:lay(baseImgs),gray:gray && lay(gray),zones:open.zones,grayKeys:open.keys});
  }
  // Paint only the ivory bed. Baked wooden blocks must not peek out during a lift.
  function bed(){
    if(art.rail)northRail(ctx,art.actions.size?null:art.chance,art.illustrated);
    for(const [i,t] of art.tiles.entries()){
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
    for(const [i,face] of art.actions){
      const [x,y]=art.tiles[i].c;
      ctx.drawImage(face,x-130,y-130);
    }
    ctx.resetTransform();
  }
  function paintCached(){
    ctx.resetTransform();
    ctx.clearRect(0,0,2048,2048);
    sunken();
    bed();
  }
  function cached(){
    paintCached();
    base.style.cssText='position:absolute;inset:0;pointer-events:none';
    base.setAttribute('aria-hidden','true');
    art.layer.before(base);
    stage.dataset.renderer='cached';
  }
  if(!tablet && params.get('render')!=='gpu'){
    let shown=false;
    return {
      async init(){
        // 지도 조각 하나를 못 받아도 판은 펼친다. 그 자리는 다음에 다시 그릴 때 채워진다
        const pictures=art.box ? [...baseImgs.map(im=>im.decode()),grayReady(),reliefReady()] : [];
        await Promise.all([art.ready,...pictures.map(p=>p.catch(()=>{}))]);
        cached();
        shown=true;
      },
      mask(path,zones){
        if(path===mask)return;
        mask=path;open=zones ?? open;
        if(shown && art.box)paintCached();
      },
      season(decoded){baseImgs=decoded;cutouts.clear();if(shown && art.box)paintCached()},
    };
  }
  let renderer, frame=0, camera, failed=false;
  const room=[...world.querySelectorAll('.room img')];
  const shadow=document.getElementById('bshadow');
  const readiness=Promise.all([art.ready,...baseImgs.concat(room,shadow).map(im=>im.decode()),grayReady(),reliefReady()]);
  function render(){
    if(!camera || !renderer?.draw)return;
    renderer.draw(camera,stage.clientWidth,stage.clientHeight);
  }
  function compose(){
    if(!gray)return;
    if(!renderer){if(failed)paintCached();return}
    ctx.resetTransform();
    ctx.clearRect(0,0,2048,2048);
    const scale=base.width/2048;
    ctx.scale(scale,scale);
    const draw=images=>lay(images)(ctx);
    draw(baseImgs);
    if(mask){
      ctx.save();
      ctx.clip(new Path2D(mask),'evenodd');
      draw(gray);
      ctx.restore();
    }
    sunken();
    bed();
    renderer.update();
    render();
  }
  function fallback(){
    if(failed)return;
    failed=true;
    renderer?.canvas?.remove();
    renderer=null;
    world.classList.remove('city-gpu');
    base.width=base.height=2048;
    cached();
  }
  // Static textures use a bounded pixel size independent of display density.
  // Only a change to the season or ownership requires a board redraw.
  function tabletBoard(){
    const backdrop=document.createElement('canvas');
    backdrop.width=fast?1280:1792;backdrop.height=fast?720:1008;
    backdrop.setAttribute('aria-hidden','true');
    backdrop.style.cssText='position:absolute;left:-1342px;top:-313px;width:4720px;height:2655px;pointer-events:none';
    const pen=backdrop.getContext('2d',{alpha:false});
    for(const im of room){
      const pct=(key,size)=>parseFloat(im.style[key])*size/100;
      pen.drawImage(im,pct('left',backdrop.width),pct('top',backdrop.height),pct('width',backdrop.width),pct('height',backdrop.height));
    }
    pen.scale(backdrop.width/4720,backdrop.height/2655);
    pen.drawImage(shadow,1342-240,313-226,2560,2560);
    base.width=base.height=1536;
    base.setAttribute('aria-hidden','true');
    base.style.cssText='position:absolute;inset:0;width:2048px;height:2048px;pointer-events:none';
    renderer={update(){art.models?.refresh()}};
    compose();
    art.layer.before(backdrop);
    world.classList.add('city-gpu');
    stage.dataset.renderer=fast?'tablet-fast':'tablet';
    art.models=modelCache(art,backdrop,base);
    if(!art.models)art.layer.before(base);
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
  return {init,move:tablet?null:move,mask(path,zones){if(path!==mask){mask=path;open=zones ?? open;compose()}},
    season(decoded){
      baseImgs=decoded;cutouts.clear();
      compose();
    }};
}
