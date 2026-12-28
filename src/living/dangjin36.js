import {NATION_IDS} from '../packs/nationLife.js';

// Every board has its own 36 regions (map.json) and uses the full-width illustrated tiles.
export const hasCityMap = id => NATION_IDS.includes(id) || ['dangjin','chungnam','pyeongtaek','suncheon','seosan','daejeon','seoul','cheonan','gyeongju','busan','samcheok','gyeryong','nonsan','asan','boryeong','gongju'].includes(id);

// Keep the original illustration and recorded file numbers independent of board order.
export function layout36(geo,art,regions){
  const old=geo.tiles;
  const tiles=old.slice();
  tiles.splice(13,0,old[13]);
  const keys=obj=>Object.fromEntries(Object.entries(obj).map(([k,v])=>[+k>=13?+k+1:+k,v]));
  const a=keys(art.tiles);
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
  return {...layout,regions};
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
