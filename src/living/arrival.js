import {drop} from './canvas-care';
import {edgeFrame,paintEdge} from './arrival-edge.js';
import {ask} from './tile-pictures.js';
// Start decoding while the pawn is moving. A missing cutout must never
// block a turn: the seasonal board already contains the complete artwork.
const art = new Map();
// 말이 가고 있는 곳의 테두리. 일꾼이 걷는 동안 그려서 넘긴다. 한 곳만 들고 있는다
let ahead = null;
/** scale: 도착해서 볼 때 판 한 눈금이 차지하는 화소 */
export function prepareArrival(reg, scale) {
  if (reg?.zone && scale && !(ahead?.reg === reg && ahead.scale === scale)) {
    const box = reg.img && reg.box, frame = edgeFrame(reg.zone, box), job = ahead = {reg, scale, frame, picture: null};
    if (frame) ask({edge: {zone: reg.zone, box, frame, scale}, url: box ? new URL(reg.img, document.baseURI).href : null})
      .then(({image}) => { job.picture = image ?? null; });
  }
  if (!reg?.img || !reg.box || art.has(reg.img)) return;
  const img = new Image();
  img.src = reg.img;
  art.set(reg.img, img);
  img.decode().catch(() => art.delete(reg.img));
}

/** 미리 그려 둔 테두리. 아직 없으면 null이고, 그때는 여기서 바로 그린다 */
function ready(reg) {
  const {picture, frame, reg: whose} = ahead ?? {};
  if (whose !== reg || !picture) return null;
  ahead = null;
  const canvas = document.createElement('canvas');
  canvas.width = picture.width; canvas.height = picture.height;
  const pen = canvas.getContext('bitmaprenderer');
  if (!pen) return null;
  pen.transferFromImageBitmap(picture);
  return {canvas, frame};
}

// The Dangjin boundaries use absolute M/L/Z coordinates, including islands.
// Only rasterize the local patch. Neither the whole board nor the ownership
// masks change when visiting a place.
export function arrivalZone(reg, scale = 2) {
  let made = ready(reg);
  if (!made) {
    const image = art.get(reg.img), box = image?.naturalWidth ? reg.box : null, frame = edgeFrame(reg.zone, box);
    const canvas = frame && paintEdge({zone: reg.zone, box, frame, scale}, box && image,
      (width, height) => Object.assign(document.createElement('canvas'), {width, height}), drop);
    if (!canvas) return null;
    made = {canvas, frame};
  }
  const {canvas, frame: {x, y, w, h}} = made;
  canvas.className = 'arrival-edge';
  canvas.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px`;

  const layer = document.createElement('div');
  layer.className = 'mapfx arrival-zone';
  const label = document.createElement('div');
  label.className = 'mlabel';
  label.textContent = reg.name.replace(/\(.*\)/, '');
  label.style.left = reg.c[0]+'px';
  label.style.top = y+'px';
  layer.append(canvas, label);
  return {
    layer,
    show(reduce, duration) {
      if (reduce) return;
      const outline=canvas.animate([{opacity:0},{opacity:1}],
        {duration:duration(115), fill:'backwards', easing:'ease-out'});
      label.animate([
        {opacity:0, transform:'translate(-50%,-75%)'},
        {opacity:1, transform:'translate(-50%,-100%)'}
      ], {duration:duration(190), delay:duration(190), easing:'ease-out', fill:'backwards'});
      return outline;
    },
    hide(ms) {
      return Promise.all([...layer.children].map(el => el.animate([{opacity:1},{opacity:0}],
        {duration:ms,fill:'forwards'}).finished));
    }
  };
}

// The marker follows the camera's easing. A short trail bridges the recessed
// map and the inner lip of the actual button, below buildings and pawns.
// reach: the box the trail stays in. The tablet lifts its labels and roofs above it (tablet.js shelter).
export function traceArrival(layer, from, tile, ms, curve) {
  if (!ms) return;
  const [x,y] = from;
  const [u,v] = tile.c;
  const distance = Math.hypot(u-x,v-y);
  if (distance < 1) return;
  // Intersect the centre line with the rotated four-sided tile.
  let stop = 1;
  tile.q.forEach(([a,b],i) => {
    const [c,d] = tile.q[(i+1)%4];
    const det = (u-x)*(d-b) - (v-y)*(c-a);
    if (!det) return;
    const t = ((a-x)*(d-b) - (b-y)*(c-a)) / det;
    const edge = ((a-x)*(v-y) - (b-y)*(u-x)) / det;
    if (t>0 && edge>=0 && edge<=1) stop = Math.min(stop,t);
  });
  const rise = Math.min(66,distance*.13);
  const spots = Array.from({length:13},(_,i) => [x+(u-x)*i/12*stop, y+(v-y)*i/12*stop-4*rise*i/12*(1-i/12)]);
  const frames = spots.map(([px,py],i) => ({
    transform:`translate3d(${px}px,${py}px,0)`,
    opacity:i===0 || i===12 ? 0 : 1
  }));
  const reach = {l:Math.min(x,spots[12][0])-34, r:Math.max(x,spots[12][0])+34,
    t:Math.min(...spots.map(p=>p[1]))-34, b:Math.max(...spots.map(p=>p[1]))+34};
  for(let i=3;i>=0;i--) {
    const dot=document.createElement('i');
    dot.className='map-trace';
    dot.reach=reach;
    dot.setAttribute('aria-hidden','true');
    layer.appendChild(dot);
    const run=dot.animate(frames.map(f=>({
      transform:f.transform+' scale('+(1.12-i*.21)+')',opacity:f.opacity*(1-i*.17)
    })),{duration:ms,delay:i*ms*.047,easing:'cubic-bezier('+curve+')',fill:'both'});
    run.onfinish=run.oncancel=()=>dot.remove();
  }
}
