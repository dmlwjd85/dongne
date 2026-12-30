import {drop} from './canvas-care';
// Start decoding while the pawn is moving. A missing cutout must never
// block a turn: the seasonal board already contains the complete artwork.
const art = new Map();
export function prepareArrival(reg) {
  if (!reg?.img || !reg.box || art.has(reg.img)) return;
  const img = new Image();
  img.src = reg.img;
  art.set(reg.img, img);
  img.decode().catch(() => art.delete(reg.img));
}

// The Dangjin boundaries use absolute M/L/Z coordinates, including islands.
// Only rasterize the local patch. Neither the whole board nor the ownership
// masks change when visiting a place.
export function arrivalZone(reg) {
  const points = [...reg.zone.matchAll(/([\d.]+),([\d.]+)/g)];
  if (!points.length) return null;
  const xs = points.map(p => +p[1]), ys = points.map(p => +p[2]);
  const image = art.get(reg.img);
  const box = image?.naturalWidth ? reg.box : null;
  if (box) {
    xs.push(box[0], box[0]+box[2]);
    ys.push(box[1], box[1]+box[3]);
  }
  const x = Math.min(...xs) - 14, y = Math.min(...ys) - 14;
  const w = Math.max(...xs) + 14 - x, h = Math.max(...ys) + 14 - y;
  const path = new Path2D(reg.zone);
  function surface(name) {
    const canvas = document.createElement('canvas');
    canvas.className = name;
    canvas.width = w * 2;
    canvas.height = h * 2;
    canvas.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px`;
    const ctx = canvas.getContext('2d');
    if (!ctx) return null;
    ctx.scale(2, 2);
    ctx.translate(-x, -y);
    return ctx;
  }
  const edge = surface('arrival-edge');
  if (!edge) return null;

  // Extend the perimeter around artwork that projects beyond the zone
  // (steelworks, lighthouse). Stamp its alpha at a few offsets only once.
  const gold = edge.createLinearGradient(x,y,x+w,y+h);
  gold.addColorStop(0,'#fff9c5');
  gold.addColorStop(.36,'#ffb82a');
  gold.addColorStop(.66,'#fff5a0');
  gold.addColorStop(1,'#f4a52b');
  const mask = box && surface('');
  function outline(radius, ink) {
    const pen = mask || edge;
    if (mask) {
      pen.clearRect(x,y,w,h);
      for (let i=0; i<12; i++) {
        const angle = i * Math.PI / 6;
        pen.drawImage(image, box[0]+radius*Math.cos(angle), box[1]+radius*Math.sin(angle), box[2], box[3]);
      }
    }
    pen.lineJoin = 'round';
    pen.strokeStyle = ink;
    pen.lineWidth = radius * 2;
    pen.stroke(path);
    if (mask) {
      pen.globalCompositeOperation = 'source-in';
      pen.fillStyle = ink;
      pen.fillRect(x,y,w,h);
      pen.globalCompositeOperation = 'source-over';
      edge.drawImage(pen.canvas,x,y,w,h);
    }
  }
  outline(9,'#48260b');
  outline(7,gold);
  outline(2,'#fff9d8');
  if (mask) drop(mask.canvas);
  edge.globalCompositeOperation = 'destination-out';
  // Punch out the interior instead of repainting it. Only ownership changes
  // the map's colour, including on parts of a landmark outside its boundary.
  edge.fill(path, 'evenodd');
  if (box) edge.drawImage(image, ...box);

  const layer = document.createElement('div');
  layer.className = 'mapfx arrival-zone';
  const label = document.createElement('div');
  label.className = 'mlabel';
  label.textContent = reg.name.replace(/\(.*\)/, '');
  label.style.left = reg.c[0]+'px';
  label.style.top = y+'px';
  layer.append(edge.canvas, label);
  return {
    layer,
    show(reduce, duration) {
      if (reduce) return;
      const outline=edge.canvas.animate([{opacity:0},{opacity:1}],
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
  const frames = Array.from({length:13},(_,i) => {
    const t=i/12;
    return {
      transform:`translate3d(${x+(u-x)*t*stop}px,${y+(v-y)*t*stop-4*rise*t*(1-t)}px,0)`,
      opacity:i===0 || i===12 ? 0 : 1
    };
  });
  for(let i=3;i>=0;i--) {
    const dot=document.createElement('i');
    dot.className='map-trace';
    dot.setAttribute('aria-hidden','true');
    layer.appendChild(dot);
    const run=dot.animate(frames.map(f=>({
      transform:f.transform+' scale('+(1.12-i*.21)+')',opacity:f.opacity*(1-i*.17)
    })),{duration:ms,delay:i*ms*.047,easing:'cubic-bezier('+curve+')',fill:'both'});
    run.onfinish=run.oncancel=()=>dot.remove();
  }
}
