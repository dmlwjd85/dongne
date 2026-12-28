import {oldSeat} from '../packs/seats.ts';

// These maps have their own 36 regions and use the full-width illustrated tiles.
export const hasCityMap = id => ['pyeongtaek','suncheon','seosan','daejeon','seoul','cheonan','gyeongju','busan','samcheok','gyeryong','nonsan','asan','boryeong','gongju'].includes(id);

// Regions were drawn before some lands traded places.
const seated=(id,r)=>Object.fromEntries(Object.keys(r).map(i=>[i,r[oldSeat(id,+i)]]));

// Keep the original illustration and recorded file numbers independent of board order.
export function layout36(geo,art,regions,packId){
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
  const layout={geo:{tiles},art:{tiles:a,stages,corners:keys(art.corners)}};
  if(hasCityMap(packId))return {...layout, regions};
  if(packId==='chungnam'){
    // The span crosses the inlet above the existing Dangjin district.
    const span='L1097,623L1077,613L1057,597L1057,578L1049,579L1042,595L1031,598L1013,591L987,575L987,546L977,546';
    const coast='L1097,623L1084,631L1061,620L1038,606L1009,599L974,578L977,546';
    r[29]={...r[29],zone:r[29].zone.replace(span,coast)};
    r[13]={name:'서해대교',c:[1014,589],r:82,
      zone:'M970,533L1004,537L1014,570L1039,580L1046,566L1063,570L1068,602'+coast+'Z'};
    r[9]={...r[9],zone:'M527,763L558,750L587,767L594,798L555,809L528,792Z'};
    return {...layout,regions:seated(packId,r)};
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
  // 상자 바닥에서 솟을 명소(box-map.js). 네모나게 오려진 들판·다리·시가지 조각은 바닥에 그대로 둔다.
  const lifts={6:20,9:8,11:16,12:16,13:15,15:14,20:16,21:6,23:10,24:12,28:16};
  for(const i of Object.keys(r))r[i]={...r[i],lift:lifts[i] ?? 0};
  r[8]={...r[8],c:[1246,1050],r:82}; // museum and garden
  r[35]={...r[35],c:[764,1131],r:75}; // circular flower beds
  return {...layout,regions:seated(packId,r)};
}

// Use the local spacing along the rim and grow the other axis inward.
// Three sides keep the original outer edge. The north labels use the widened buttons’ front edge.
export function wideButtons(rail){
  const buttons=rail.map((t,i)=>{
    if(i%9===0)return {...t,depth:t.depth*1.105};
    const row=Math.floor(i/9),vertical=row%2===0;
    const steps=[-1,1].filter(j=>(i+j)%9).map(j=>
      Math.hypot(...rail[i+j].c.map((x,k)=>x-t.c[k])));
    const pitch=steps.reduce((a,b)=>a+b)/steps.length;
    // The printed faces have transparent bevels on both edges. Bleed the
    // rim along its tangent so a scaled tablet texture never reveals the bed.
    const w=vertical?164*t.depth:pitch*1.041;
    const d=vertical?pitch*1.048:(row===1?149:170)*t.depth;
    const u=t.u.map(x=>x*w/t.w),v=t.v.map(y=>y*d/t.d);
    const inset=[-1,1,1,-1][row]*((vertical?w:d)/2-[69,52,63,72][row]);
    const c=t.c.map((x,k)=>x+inset*(vertical?u[k]/w:v[k]/d));
    const q=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>c.map((x,k)=>x+(u[k]*a+v[k]*b)/2));
    return {...t,c,u,v,w,d,q,wide:true};
  });
  // The left wall runs diagonally between the two corners. Using a perpendicular
  // to each old photo produces a different lean and opens triangular gaps.
  const first=buttons[19].c,last=buttons[26].c;
  const step=last.map((x,k)=>(x-first[k])/7);
  for(let i=19;i<=26;i++){
    const t=buttons[i], f=(i-19)/7;
    const c=first.map((x,k)=>x+step[k]*(i-19));
    const slope=.19+.023*f;
    const x=t.w/Math.hypot(1,slope),u=[x,x*slope];
    const v=step.map(n=>n*1.048);
    const q=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>c.map((x,k)=>x+(u[k]*a+v[k]*b)/2));
    Object.assign(t,{c,u,v,q,d:Math.hypot(...v),ang:Math.atan2(u[1],u[0])});
  }
  return buttons;
}

// Replace the old seven sockets inside the existing trim, keeping the corner artwork intact.
export function northRail(ctx,chance,illustrated=false){
  ctx.save();
  ctx.translate(1198.3,374.9);
  ctx.rotate(Math.atan2(161.9,849.2));
  const bed=ctx.createLinearGradient(0,-50,0,68);
  bed.addColorStop(0,'#e1c199');bed.addColorStop(.55,'#fceacc');bed.addColorStop(1,'#c6a889');
  ctx.fillStyle=bed;
  ctx.fillRect(-504,-50,1008,118);
  if(chance){
    const dx=(chance.c[0]-1198.3)*Math.hypot(1,161.9/849.2);
    ctx.translate(dx,0);
    for(const [y,colour] of [[8,'#814623'],[3,'#c98f54'],[0,'#f6e2bc']]){
      ctx.beginPath();ctx.roundRect(-54,-40+y,108,82,12);ctx.fillStyle=colour;ctx.fill();
      ctx.strokeStyle='#a87741';ctx.lineWidth=2;ctx.stroke();
    }
    if(illustrated) actionEmblem(ctx,false);
    else {
      ctx.font='bold 62px serif';ctx.textAlign='center';ctx.fillStyle='#935535';ctx.fillText('?',0,22);
    }
  }
  ctx.restore();
}

// Shared with the offline Pyeongtaek board painter and the live north rail.
export function actionEmblem(ctx,tax){
  ctx.save();
  const stamp=(fill,line,width=2)=>{
    ctx.fillStyle=fill;ctx.strokeStyle=line;ctx.lineWidth=width;ctx.fill();ctx.stroke();
  };
  if(tax){
    const grad=ctx.createLinearGradient(-19,-27,11,31);
    ['#fff6b1','#ffcd55','#db8627'].forEach((k,i)=>grad.addColorStop(i/2,k));
    for(const y of [5,0]){
      ctx.beginPath();ctx.arc(0,y,32,0,2*Math.PI);stamp(y?'#ae5f25':grad,'#743719',2.7);
    }
    ctx.beginPath();ctx.arc(0,0,26,0,2*Math.PI);stamp(grad,'#ba691b');
  }else{
    for(const [x,y,a,k] of [[-11,2,-.29,'#ad4433'],[6,-1,.14,'#245c6e']]){
      ctx.save();ctx.translate(x,y);ctx.rotate(a);
      ctx.beginPath();ctx.roundRect(-23,-31,46,62,6);stamp(k,'#512d1b',2.8);
      ctx.beginPath();ctx.roundRect(-19,-27,38,54,3);stamp(k,'#fed68b',1.7);
      ctx.restore();
    }
    ctx.translate(6,-1);ctx.rotate(.14);
  }
  ctx.font=tax?'900 39px sans-serif':'bold 48px serif';
  ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=tax?'#854116':'#fff5ce';
  ctx.fillText(tax?'₩':'?',0,3);
  ctx.restore();
}
