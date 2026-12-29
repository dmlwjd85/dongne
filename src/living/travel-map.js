import {packOf, travelFee, tollAfterCoupon, won} from '../engine/engine';

// Keep hit areas in board space so resizing, fullscreen and the tablet's
// non-uniform camera transform move the painted tile and its target together.
export function travelMap({state, world, tiles, regions, zones, fit, choose}) {
  const $ = id => document.getElementById(id);
  const bar = $('travelBar'), hint = $('travelHint'), cost = $('travelCost');
  const pending = state.pending, seat = pending.actor, pack = packOf(state);
  const fee = travelFee(state,seat);
  const instruction = (pending.double ? '더블! ' : '') + '여행할 곳을 누르세요';
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.id = 'travelMap';
  svg.setAttribute('viewBox','0 0 2048 2048');
  svg.setAttribute('aria-hidden','true'); // Keyboard users can choose the same destinations in the list.
  const hits = [], centres = [], targets = new Map();
  for (const [i,t] of pack.tiles.entries()) {
    if (t.kind === 'travel') continue;
    hits.push(`<polygon data-dest="${i}" points="${tiles[i].q.join(' ')}"/>`);
    if (zones[i]) hits.push(`<path data-dest="${i}" d="${zones[i]}" fill-rule="evenodd"/>`);
    // A lifted landmark or a tiny island can project outside its ground polygon.
    const c = regions[i]?.c;
    if (c) centres.push(`<circle data-dest="${i}" cx="${c[0]}" cy="${c[1]}"/>`);
  }
  svg.innerHTML = hits.join('') + centres.join('');
  for (const node of svg.children) {
    const i = Number(node.dataset.dest);
    if (!targets.has(i)) targets.set(i,[]);
    targets.get(i).push(node);
  }
  // Use the actual caption layout, including labels moved to avoid overlap.
  const labels = document.createElementNS(svg.namespaceURI,'g');
  svg.insertBefore(labels,svg.querySelector('circle'));
  const icons = [...svg.querySelectorAll('circle')];
  function placeLabels() {
    const rects = [];
    const points = Object.entries(regions).filter(([,r])=>r.c).map(([key,r])=>[Number(key),...r.c]);
    for (const el of $('nms').querySelectorAll('.mn[data-region]')) {
      const i = Number(el.dataset.region);
      if (!targets.has(i)) continue;
      points.push([i,el.offsetLeft,el.offsetTop]);
      const w = el.offsetWidth, h = el.offsetHeight;
      rects.push(`<rect data-dest="${i}" x="${el.offsetLeft-w/2}" y="${el.offsetTop-h/2}" width="${w}" height="${h}"/>`);
    }
    labels.innerHTML = rects.join('');
    // Dense landmarks must not steal a neighbouring icon or caption. When
    // two icons share a centre the separated captions remain selectable.
    for (const icon of icons) {
      const i = Number(icon.dataset.dest), [x,y] = regions[i].c;
      let radius = 28;
      for (const [j,u,v] of points) {
        if (i !== j) radius = Math.min(radius,Math.hypot(x-u,y-v)/2);
      }
      icon.setAttribute('r',String(radius));
    }
  }
  const layout = new MutationObserver(placeLabels);
  let current;
  function highlight(i) {
    targets.get(current)?.forEach(n=>n.classList.remove('aimed'));
    current = i;
    targets.get(i)?.forEach(n=>n.classList.add('aimed'));
    hint.textContent = pack.tiles[i] ? pack.tiles[i].name + ' · 눌러서 여행' : instruction;
    const owner = state.owners[i]?.owner;
    const toll = owner != null && owner !== seat ? tollAfterCoupon(state,seat,i) : 0;
    cost.textContent = '여행비 ' + (fee ? won(fee) : '무료') + (toll ? ' · 통행료 ' + won(toll) : owner === seat ? ' · 내 땅' : '');
  }
  svg.onpointermove = e => {
    const dest = e.target.dataset.dest;
    const i = dest == null ? undefined : Number(dest);
    if (current !== i) highlight(i);
  };
  svg.onpointerleave = () => highlight();
  svg.onclick = e => {
    e.preventDefault(); // A destination tap must not open the price lookup.
    const i = Number(e.target.dataset.dest);
    if (e.detail <= 1 && targets.has(i) && svg.isConnected) choose({type:'pick',tile:i});
  };
  return {
    show(list) {
      highlight();
      $('travelRoll').textContent = pending.now ? '여기 머물기' : pending.double ? '한 번 더 굴리기' : '주사위 굴리기';
      $('travelRoll').onclick = () => choose({type:'roll'});
      $('travelList').onclick = list;
      placeLabels();
      layout.observe($('nms'),{childList:true});
      world.append(svg);
      bar.hidden = false;
      fit();
      $('travelList').focus({preventScroll:true});
    },
    hide() {
      layout.disconnect();
      svg.remove();
      $('travelRoll').onclick = $('travelList').onclick = null;
      if (!bar.hidden) { bar.hidden = true; fit(); }
    }
  };
}
