// One overlay in board coordinates, shared by the list's legal targets.
// Keep inactive regions as transparent hit shields. A caption or raised
// landmark can extend into a neighbour, which must not receive that tap.
export function mapOverlay({world,tiles,regions,zones,options,travel,hover,select}) {
  const $ = id => document.getElementById(id);
  const attr = i => options.has(i) ? `data-dest="${i}"` : 'data-blocked=""';
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.id = 'travelMap';
  svg.setAttribute('viewBox','0 0 2048 2048');
  svg.setAttribute('aria-hidden','true'); // Keyboard users can choose the same destinations in the list.
  svg.classList.toggle('targeting',!travel);
  const hits = [], centres = [], badges = [], targets = new Map();
  for (const [i,t] of tiles.entries()) {
    const option = options.get(i);
    if (option) {
      hits.push(`<polygon ${attr(i)} points="${t.q.join(' ')}"/>`);
      if (!travel) {
        const x=t.c[0]-t.v[0]*.30, y=t.c[1]-t.v[1]*.30;
        badges.push(`<g class="target-mark" data-mark="${i}" transform="translate(${x} ${y})">
          <circle r="24"/><text y="10">${option.sum ?? '+'}</text>
          <path d="M-11,0 L-3,9 L13,-9"/></g>`);
      }
    }
    if (zones[i]) hits.push(`<path ${attr(i)} d="${zones[i]}" fill-rule="evenodd"/>`);
    const c = regions[i]?.c;
    if (c) centres.push(`<circle ${attr(i)} data-icon="${i}" cx="${c[0]}" cy="${c[1]}"/>`);
  }
  svg.innerHTML = hits.join('') + centres.join('') + badges.join('');
  for (const node of svg.children) {
    const i = Number(node.dataset.dest ?? node.dataset.mark);
    if (!options.has(i)) continue;
    if (!targets.has(i)) targets.set(i,[]);
    targets.get(i).push(node);
  }
  // Use the actual caption layout, including labels moved to avoid overlap.
  const labels = document.createElementNS(svg.namespaceURI,'g');
  const icons = [...svg.querySelectorAll(':scope > circle')];
  svg.insertBefore(labels,icons[0] ?? null);
  function placeLabels() {
    const rects = [];
    const points = Object.entries(regions).filter(([,r])=>r.c).map(([key,r])=>[Number(key),...r.c]);
    for (const el of $('nms').querySelectorAll('.mn[data-region]')) {
      const i = Number(el.dataset.region);
      points.push([i,el.offsetLeft,el.offsetTop]);
      const w = el.offsetWidth, h = el.offsetHeight;
      rects.push(`<rect ${attr(i)} x="${el.offsetLeft-w/2}" y="${el.offsetTop-h/2}" width="${w}" height="${h}"/>`);
    }
    labels.innerHTML = rects.join('');
    // Dense landmarks must not steal a neighbouring icon or caption. When
    // two icons share a centre the separated captions remain selectable.
    for (const icon of icons) {
      const i = Number(icon.dataset.icon), [x,y] = regions[i].c;
      let radius = 28;
      for (const [j,u,v] of points) {
        if (i !== j) radius = Math.min(radius,Math.hypot(x-u,y-v)/2);
      }
      icon.setAttribute('r',String(radius));
    }
  }
  const layout = new MutationObserver(placeLabels);
  let current;
  function mark(i, name, on) {
    targets.get(i)?.forEach(n=>n.classList.toggle(name,on));
  }
  function aim(i) {
    if (current === i) return;
    mark(current,'aimed',false);
    current = i;
    mark(i,'aimed',true);
    hover(i);
  }
  svg.onpointermove = e => {
    if (e.pointerType !== 'touch') aim(e.target.hasAttribute('data-dest') ? Number(e.target.dataset.dest) : undefined);
  };
  svg.onpointerleave = () => aim();
  svg.onclick = e => {
    e.preventDefault(); // Do not open the price book underneath this map.
    const i = Number(e.target.dataset.dest);
    if ((!travel || e.detail <= 1) && options.has(i) && svg.isConnected) select(i);
  };
  return {
    show() {
      placeLabels();
      layout.observe($('nms'),{childList:true});
      world.append(svg);
    },
    update(chosen, blocked) {
      for (const i of targets.keys()) {
        mark(i,'chosen',chosen.has(i));
        mark(i,'locked',blocked.has(i));
      }
    },
    hide() {
      layout.disconnect();
      svg.remove();
      mark(current,'aimed',false);
      current = undefined;
    }
  };
}
