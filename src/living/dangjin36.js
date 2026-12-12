// Keep the original illustration and recorded file numbers independent of board order.
export function layout36(geo,art,regions){
  const old=geo.tiles;
  const tiles=old.slice();
  tiles.splice(13,0,old[13]);
  const keys=obj=>Object.fromEntries(Object.entries(obj).map(([k,v])=>[+k>=13?+k+1:+k,v]));
  const a=keys(art.tiles);
  const r=keys(regions);
  const stages=Object.fromEntries(Object.entries(art.stages).map(([k,v])=>[k,keys(v)]));
  a[13]={...a[14]};
  const angle=Math.atan2(old[10].c[1]-old[16].c[1],old[10].c[0]-old[16].c[0]);
  const u=Math.cos(angle),v=Math.sin(angle);
  for(let i=10;i<=17;i++){
    const src=tiles[i];
    const d=(13.5-i)*126;
    const c=[1198.3+u*d,374.9+v*d];
    const q=src.q.map(([x,y])=>{
      const dx=x-src.c[0],dy=y-src.c[1],shrink=(dx*u+dy*v)/8;
      return [c[0]+dx-shrink*u,c[1]+dy-shrink*v];
    });
    tiles[i]={c,q};
    const x=box=>Math.round(c[0]+(box[0]-src.c[0])*.875);
    const y=box=>Math.round(c[1]+box[1]-src.c[1]);
    const entry=a[i],box=[entry.x,entry.y];
    const left=x(box),top=y(box);
    a[i]={...entry,x:left,y:top,w:Math.round(entry.w*.875),ox:entry.ox*.875};
    for(const stage of Object.values(stages)){
      const b=stage[i];
      if(b)stage[i]=[x([b[0]+entry.x,b[1]+entry.y])-left,y([b[0]+entry.x,b[1]+entry.y])-top,b[2]*.875,b[3]];
    }
  }
  // Split the industrial waterfront from the old combined illustration.
  const zone=r[25].zone;
  const start=zone.indexOf('L1278,690'),end=zone.indexOf('L1150,745');
  const edge='L1174,735L1250,730';
  // The existing cutout is the steelworks. Songak now points inland,
  // so a visit there must not lift that same factory a second time.
  const factory=r[25];
  r[13]={name:'당진제철소',img:factory.img,box:factory.box,r:85,
    zone:'M'+zone.slice(start+1,end)+edge+'Z',amb:{t:'smoke',pts:[[1231,648],[1243,655]]}};
  r[25]={name:factory.name,c:[1193,781],r:40,
    zone:zone.slice(0,start)+'L1278,690L1250,730L1174,735L1172,693'+zone.slice(end),
    amb:{...factory.amb,base:undefined}};
  // Anchor the camera, stamp, map label and postcard to the same artwork.
  for(const [i,reg] of Object.entries(r)){
    if(!reg.img || !reg.box)continue;
    const [x,y,w,h]=reg.box;
    r[i]={...reg,c:[x+w/2,y+h/2]};
  }
  r[8]={...r[8],c:[1246,1050],r:82}; // museum and garden
  r[35]={...r[35],c:[764,1131],r:75}; // circular flower beds
  return {geo:{tiles},art:{tiles:a,stages,corners:keys(art.corners)},regions:r};
}

// Replace the old seven sockets inside the existing trim, keeping the corner artwork intact.
export function northRail(ctx){
  ctx.save();
  ctx.translate(1198.3,374.9);
  ctx.rotate(Math.atan2(161.9,849.2));
  const bed=ctx.createLinearGradient(0,-50,0,68);
  bed.addColorStop(0,'#e1c199');bed.addColorStop(.55,'#fceacc');bed.addColorStop(1,'#c6a889');
  ctx.fillStyle=bed;
  ctx.fillRect(-504,-50,1008,118);
  ctx.restore();
}
