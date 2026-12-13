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
export function arrivalZone(reg, world, tiles) {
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
  const colour = surface('arrival-colour');
  const edge = surface('arrival-edge');
  if (!colour || !edge) return null;
  colour.save();
  colour.clip(path, 'evenodd');
  const images = world.querySelectorAll(':scope > .base img');
  for (const [i,t] of tiles.entries()) {
    if (t.x >= x+w || t.x+t.w <= x || t.y >= y+h || t.y+t.h <= y) continue;
    if (!images[i]?.naturalWidth) return null;
    colour.drawImage(images[i], t.x, t.y, t.w, t.h);
  }
  colour.restore();
  if (box) colour.drawImage(image, ...box);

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
  edge.globalCompositeOperation = 'destination-out';
  edge.drawImage(colour.canvas,x,y,w,h);

  const layer = document.createElement('div');
  layer.className = 'mapfx arrival-zone';
  const dim = document.createElement('div');
  dim.className = 'mdimall';
  const label = document.createElement('div');
  label.className = 'mlabel';
  label.textContent = reg.name.replace(/\(.*\)/, '');
  label.style.left = reg.c[0]+'px';
  label.style.top = y+'px';
  layer.append(dim, edge.canvas, colour.canvas, label);
  return {
    layer,
    show(reduce, duration) {
      if (reduce) return;
      const fadeIn = (el, ms) => el.animate([{opacity:0},{opacity:1}],
        {duration:duration(ms), fill:'backwards', easing:'ease-out'});
      fadeIn(dim, 145);
      fadeIn(edge.canvas, 115);
      colour.canvas.animate([
        {opacity:0, transform:'scale(.98)'},
        {opacity:1, transform:'scale(1.035)', offset:.38},
        {opacity:1, transform:'none'}
      ], {duration:duration(315), delay:duration(150), easing:'ease-out', fill:'backwards'});
      label.animate([
        {opacity:0, transform:'translate(-50%,-75%)'},
        {opacity:1, transform:'translate(-50%,-100%)'}
      ], {duration:duration(190), delay:duration(190), easing:'ease-out', fill:'backwards'});
    },
    hide(ms) {
      return Promise.all([...layer.children].map(el => el.animate([{opacity:1},{opacity:0}],
        {duration:ms,fill:'forwards'}).finished));
    }
  };
}
