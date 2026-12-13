import {modelCache} from './tablet.js';
import {northRail} from './dangjin36.js';
// The engine owns prices, ownership and levels. Region data only selects artwork.
const manifests = import.meta.glob('../packs/*/models.json', { eager: true, import: 'default' });
const params = new URLSearchParams(location.search);
const tablet=window.GFX?.tablet;
// 화질 '빠른 반응': 거실·판 그림을 화면 크기 WebGL 캔버스 한 장에 최대 1920×1080으로 그린다 (city-gpu.js).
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
  const a = new DOMMatrix([t.u[0]*1.17, t.u[1]*1.17, t.v[0]*1.14, t.v[1]*1.14, ...t.c]);
  return a.multiply(new DOMMatrix([9.25,1.94,-1.74,7.55,0,0]).inverse()).translate(-6.5,-9.528);
}

export function cityArt(pack, tiles) {
  const models = manifests['../packs/'+pack.id+'/models.json'];
  const rail=tiles.length===36;
  if ((!preview && !rail) || !models) return null;
  const slots = pack.tiles.map((tile,i) => {
    if(!preview && pack.id!=='pyeongtaek' && (i<10 || i>17))return null;
    const key = tile.kind === 'land' ? 'land' :
      tile.kind === 'spot' && models[tile.name] ? pack.id+'/'+models[tile.name] : null;
    if (!key) return null;
    const m = placement(tiles[i]);
    return {m, tile:tiles[i], path: level => assets + key + '-' + level + '.webp'};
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
  return {slots,ready,node,rail,chance,layer,reset,illustrated:pack.id==='pyeongtaek'};
}

// Same cubic-bezier as the CSS camera. One timeline drives both the GPU and the text layer.
function easing(t) {
  const curve = (v,a,b) => 3*v*(1-v)*((1-v)*a+v*b)+v*v*v;
  let lo=0, hi=1;
  for(let i=0;i<14;i++){
    const mid=(lo+hi)/2;
    if(curve(mid,.45,.25)<t) lo=mid; else hi=mid;
  }
  return curve((lo+hi)/2,.05,1);
}

export function cityBoard(world, stage, art, root, boxes) {
  const base = document.createElement('canvas');
  base.width=base.height=2048;
  const ctx=base.getContext('2d');
  document.getElementById('grayl').after(art.layer);
  // Paint only the ivory bed. Baked wooden blocks must not peek out during a lift.
  function bed(){
    if(art.rail)northRail(ctx,art.chance,art.illustrated);
    for(const slot of art.slots){
      if(!slot || slot.missing)continue;
      const {c,u,v}=slot.tile;
      ctx.save();
      ctx.transform(u[0],u[1],v[0],v[1],...c);
      const fill=ctx.createLinearGradient(0,-.64,0,.84);
      fill.addColorStop(0,'#efdcba');
      fill.addColorStop(.48,'#faeacb');
      fill.addColorStop(1,'#dfc39d');
      ctx.fillStyle=fill;
      ctx.beginPath();
      ctx.roundRect(-.65,-.62,1.3,1.46,.14);
      ctx.fill();
      ctx.restore();
    }
    ctx.resetTransform();
  }
  function cached(){
    ctx.resetTransform();
    ctx.clearRect(0,0,2048,2048);
    bed();
    base.style.cssText='position:absolute;inset:0;pointer-events:none';
    base.setAttribute('aria-hidden','true');
    art.layer.before(base);
    stage.dataset.renderer='cached';
  }
  if(!tablet && !fast && params.get('render')!=='gpu'){
    return {async init(){await art.ready;cached()}};
  }
  let renderer, gray, version=0, mask='', frame=0, camera, failed=false;
  const baseImgs=[...world.querySelectorAll(':scope > .base img')];
  const room=[...world.querySelectorAll('.room img')];
  const shadow=document.getElementById('bshadow');
  const readiness=Promise.all([art.ready,...baseImgs.concat(room,shadow).map(im=>im.decode()),
    Promise.all(boxes.map(t=>load(root+'tiles/gray-'+t.k+'.webp'))).then(images=>{gray=images})]);
  function render(){
    if(!camera || !renderer?.draw)return;
    renderer.draw(camera,stage.clientWidth,stage.clientHeight);
  }
  function compose(){
    if(!gray || !renderer)return;
    ctx.resetTransform();
    ctx.clearRect(0,0,2048,2048);
    const scale=base.width/2048;
    ctx.scale(scale,scale);
    const draw=images=>boxes.forEach((t,i)=>ctx.drawImage(images[i],t.x,t.y,t.w,t.h));
    draw(baseImgs);
    if(mask){
      ctx.save();
      ctx.clip(new Path2D(mask),'evenodd');
      draw(gray);
      ctx.restore();
    }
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
    // 빠른 반응에서 WebGL이 안 되면 태블릿은 고화질 그리기로 돌아간다.
    if(tablet){
      try{tabletBoard();return}catch(e){console.warn('Using DOM board',e)}
    }
    cached();
  }
  // Static textures use a bounded pixel size independent of display density.
  // Only a change to the season or ownership requires a board redraw.
  function tabletBoard(){
    const backdrop=document.createElement('canvas');
    backdrop.width=1792;backdrop.height=1008;
    backdrop.setAttribute('aria-hidden','true');
    backdrop.style.cssText='position:absolute;left:-1342px;top:-313px;width:4720px;height:2655px;pointer-events:none';
    const pen=backdrop.getContext('2d',{alpha:false});
    for(const im of room){
      const pct=(key,size)=>parseFloat(im.style[key])*size/100;
      pen.drawImage(im,pct('left',1792),pct('top',1008),pct('width',1792),pct('height',1008));
    }
    pen.scale(1792/4720,1008/2655);
    pen.drawImage(shadow,1342-240,313-226,2560,2560);
    base.width=base.height=1536;
    base.setAttribute('aria-hidden','true');
    base.style.cssText='position:absolute;inset:0;width:2048px;height:2048px;pointer-events:none';
    renderer={update(){art.models?.refresh()}};
    compose();
    art.layer.before(backdrop);
    world.classList.add('city-gpu');
    stage.dataset.renderer='tablet';
    art.models=modelCache(art,backdrop,base);
    if(!art.models)art.layer.before(base);
  }
  async function init(){
    try{

      if(tablet && !fast){await readiness;tabletBoard();return}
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
    // 빠른 반응: 움직이는 동안만 글자 층을 한 장으로 들어(will-change) 매 프레임 다시 그리지 않게 하고,
    // 멈추면 내려놓아 새 크기로 한 번 선명하게 다시 그린다.
    const lift=fast && !!ms && !!start;
    if(fast)world.style.willChange=lift?'transform':'';
    function tick(now){
      const t=start&&ms?Math.max(0,Math.min(1,(now-begin)/ms)):1;
      const k=t<1?easing(t):1;
      camera=t===1?next:next.map((n,i)=>start[i]+(n-start[i])*k);
      const [x,y,sx,sy]=camera;
      world.style.transform='matrix('+[sx,0,0,sy,x,y].join(',')+')';
      render();
      if(t<1)frame=requestAnimationFrame(tick);
      else if(lift)world.style.willChange='';
    }
    tick(begin);
  }
  return {init,move:tablet && !fast?null:move,mask(path){if(path!==mask){mask=path;compose()}},
    season(){
      const request=++version;
      Promise.all(baseImgs.map(im=>im.decode())).then(()=>{if(request===version)compose()}).catch(()=>{});
    }};
}
