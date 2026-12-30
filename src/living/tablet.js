import { SceneryPacer } from './frame-rate';
import { SCENERY_GAP_MS } from './frame-governor';
import { drop } from './canvas-care';

// Pressed buttons stay in the opaque board. Raised buildings sit on narrow
// edge strips above the floor FX, below moving pieces. Only repaint the dirty
// rectangle when an animation hands a tile to or from a strip.
// ground(pen,네모): 판의 바탕을 그리는 함수. 큰 바탕 그림을 따로 들고 있지 않으려고 고칠 네모만 그때그때 다시 그린다
// watch: 그래픽 장치가 끊기는지 지켜볼 캔버스를 넘기는 곳 (canvas-care.js)
export function modelCache(art,backdrop,ground,watch=c=>c) {
  const canvas = watch(document.createElement('canvas'));
  canvas.width = canvas.height = 2048;
  canvas.style.cssText = 'position:absolute;inset:0;pointer-events:none';
  canvas.setAttribute('aria-hidden','true');
  const ctx = canvas.getContext('2d',{alpha:false});
  if (!ctx) return;
  // Build the camera texture before movement. The rim sits between the
  // original floor and the roof strips. No copies or readbacks during zoom.
  const world=art.layer.parentElement;
  let flat=null,rim=[];
  canvas.className='live-board';
  // 카메라가 움직이는 동안에만 보이는 그림이라 조금 작게 둔다
  const scale=window.GFX?.fastRes ? 1280/2048 : 1536/2048;
  function makeFlat(){
    const copy=watch(canvas.cloneNode(false));
    if(scale!==1){
      copy.width=copy.height=2048*scale;
      copy.style.width=copy.style.height='2048px';
    }
    const pen=copy.getContext('2d',{alpha:false});
    if(!pen)return;
    copy.className='zoom-board';
    pen.scale(scale,scale);
    pen.drawImage(canvas,0,0);
    canvas.after(copy);
    flat=pen;
  }
  const order = art.slots.map((slot,i) => {
    slot ??= art.actions.get(i);
    if (!slot) return null;
    const {m,tile} = slot;
    const corners = [[0,0],[13,0],[13,16],[0,16]].map(([x,y])=>m.transformPoint({x,y}));
    const xs = corners.map(p=>p.x), ys = corners.map(p=>p.y);
    return {i,m,depth:Math.min(...tile.q.map(p=>p[1])),
      l:Math.floor(Math.min(...xs))-2,r:Math.ceil(Math.max(...xs))+2,
      t:Math.floor(Math.min(...ys))-13,b:Math.ceil(Math.max(...ys))+2};
  });
  const sorted = order.filter(Boolean).sort((a,b)=>a.depth-b.depth);
  const cached = new Map();
  const strips = new Map();
  function stripFor(i) {
    const edge = Math.floor(i / (order.length / 4));
    if (strips.has(edge)) return strips.get(edge);
    const boxes = sorted.filter(box=>Math.floor(box.i / (order.length / 4))===edge);
    const x = Math.min(...boxes.map(box=>box.l)), y = Math.min(...boxes.map(box=>box.t));
    const layer = watch(document.createElement('canvas'));
    layer.width = Math.max(...boxes.map(box=>box.r))-x;
    layer.height = Math.max(...boxes.map(box=>box.b))-y;
    const pen = layer.getContext('2d');
    if (!pen) return null; // keep the live DOM piece
    layer.className='raised-row';
    layer.style.cssText='left:'+x+'px;top:'+y+'px';
    layer.setAttribute('aria-hidden','true');
    art.layer.after(layer);
    const strip = {pen,x,y,edge};
    strips.set(edge,strip);
    return strip;
  }
  function paint({l,r,t,b},strip=null) {
    const {pen,x,y} = strip || {pen:ctx,x:0,y:0};
    pen.save();
    pen.translate(-x,-y);
    pen.beginPath();
    pen.rect(l,t,r-l,b-t);
    pen.clip();
    if (strip) pen.clearRect(l,t,r-l,b-t);
    else {
      pen.drawImage(backdrop,-1342,-313,4720,2655);
      ground(pen,r-l<2048 ? {l,t,r,b} : undefined);
    }
    pen.imageSmoothingQuality='high'; // 도트 그림은 네 배쯤 줄어든다. 낮은 품질로 줄이면 자글거린다
    for (const box of sorted) {
      if (box.l>=r || box.r<=l || box.t>=b || box.b<=t) continue;
      const item = cached.get(box.i);
      if (!item) continue;
      // A flat face in front cuts the rear plinth out of its strip. Its
      // printed face stays on the floor, under the player's highlight.
      const cut=strip && !item.strip && Math.floor(box.i/9)===strip.edge;
      if (!cut && item.strip!==strip) continue;
      pen.globalCompositeOperation=cut?'destination-out':'source-over';
      const {a,b:skew,c,d,e,f} = box.m;
      pen.setTransform(a,skew,c,d,e-x,f-y-item.lift);
      pen.drawImage(item.img,0,0,13,16);
    }
    pen.restore();
  }
  function updateFlat({l,r,t,b}){
    if(!flat)return;
    // 8 board pixels map to 5 or 6 texture pixels. Align partial updates to avoid seams.
    if(scale!==1){
      l=Math.floor(l/8)*8;t=Math.floor(t/8)*8;r=Math.ceil(r/8)*8;b=Math.ceil(b/8)*8;
    }
    const copy=(source,x,y)=>{
      const left=Math.max(l,x),top=Math.max(t,y);
      const w=Math.min(r,x+source.width)-left,h=Math.min(b,y+source.height)-top;
      if(w>0 && h>0)flat.drawImage(source,left-x,top-y,w,h,left,top,w,h);
    };
    copy(canvas,0,0);
    for(const item of rim)copy(item.canvas,item.l,item.t);
    // stripFor inserts each new layer directly after art.layer, so the
    // first strip created is the last one painted by the compositor.
    for(const {pen,x,y} of [...strips.values()].reverse())copy(pen.canvas,x,y);
  }
  // During a move the roof is baked below the text layer. Cut its outline
  // out of the rim signs and zone strokes so neither can flash over a roof.
  // Read each unique model once, at thumbnail resolution, never the board.
  const outlines=new Map();
  function outline(img,m,lift){
    if(!outlines.has(img.src)){
      const sample=document.createElement('canvas');
      sample.width=78;
      sample.height=96;
      const pen=sample.getContext('2d',{willReadFrequently:true});
      if(!pen)return '';
      pen.drawImage(img,0,0,78,96);
      const pixels=pen.getImageData(0,0,78,96).data;
      const top=[],bottom=[];
      for(let x=0;x<78;x++){
        let y=0,z=95;
        while(y<96 && pixels[4*(78*y+x)+3]<120)y++;
        if(y===96)continue;
        while(z>y && pixels[4*(78*z+x)+3]<120)z--;
        top.push([(x+.5)/6,y/6]);
        bottom.push([(x+.5)/6,(z+1)/6]);
      }
      const contour=top.concat(bottom.reverse());
      // Keep silhouette corners only. This also bounds the CSS path on a full board.
      outlines.set(img.src,contour.filter(([x,y],i)=>{
        const prev=contour[i-1],next=contour[i+1];
        return !prev || !next || (x-prev[0])*(next[1]-y)!==(y-prev[1])*(next[0]-x);
      }));
    }
    const points=outlines.get(img.src).map(([x,y])=>{
      const p=m.transformPoint({x,y});
      return Math.round(p.x)+' '+Math.round(p.y-lift);
    });
    return points.length?'M'+points.join('L')+'Z':'';
  }
  let pending=false;
  function queueClip(){
    if(pending)return;
    pending=true;
    queueMicrotask(()=>{
      pending=false;
      if(!flat)return;
      const path='M0 0H2048V2048H0Z'+[...cached.values()].map(item=>item.clip||'').join('');
      world.style.setProperty('--roof-cut','path(evenodd,"'+path+'")');
    });
  }
  // 판 전체를 구운 그림은 한 눈금이 화소 하나라 다가가면 도트가 뭉개진다.
  // 다가가서 멈춘 동안에만 그 칸과 양옆 세 칸을 원래 그림으로 보여 준다. 움직이기 전에는 다시 구운 그림으로 돌린다.
  let near=new Set();
  function sharpen(tile){
    const was=near;
    near=new Set(tile==null?[]:[-3,-2,-1,0,1,2,3].map(d=>(tile+d+order.length)%order.length));
    for(const i of new Set([...was,...near])){
      const img=cached.get(i)?.img;
      if(img)img.style.visibility=near.has(i)?'':'hidden';
    }
  }
  // A bouncing or building tile moves temporarily from the cheap texture
  // to the DOM. Copy only the overlapping foreground once for that motion.
  const guards=new Map();
  function protectFront(i) {
    const box=order[i];
    if(!box)return;
    const {l,r,t,b,depth}=box;
    const guard=document.createElement('canvas');
    guard.width=r-l;guard.height=b-t;
    const pen=guard.getContext('2d');
    if(!pen)return;
    let used=false;
    for(const front of sorted){
      if(front.depth<=depth || front.l>=r || front.r<=l || front.t>=b || front.b<=t)continue;
      const item=cached.get(front.i);
      if(!item)continue;
      const m=front.m;
      pen.setTransform(m.a,m.b,m.c,m.d,m.e-l,m.f-t-item.lift);
      pen.drawImage(item.img,0,0,13,16);
      used=true;
    }
    if(!used)return;
    guard.style.cssText='position:absolute;pointer-events:none;left:'+l+'px;top:'+t+'px;z-index:'+(Math.round(depth)-1);
    guard.setAttribute('aria-hidden','true');
    document.getElementById('ents')?.append(guard);
    return ()=>drop(guard);
  }
  function bind(i,img,lift=0) {
    guards.get(i)?.();
    guards.delete(i);
    if (!img?.naturalWidth || !img.isConnected) return;
    const strip = lift ? stripFor(i) : null;
    if (lift && !strip) return;
    const clip=strip?outline(img,order[i].m,lift):'';
    cached.set(i,{img,lift,strip,clip});
    if(clip)queueClip();
    img.style.visibility=near.has(i)?'':'hidden';
    paint(order[i],strip);
    if(!strip && strips.has(Math.floor(i/9)))paint(order[i],strips.get(Math.floor(i/9)));
    if(strip && !flat)makeFlat();
    updateFlat(order[i]);
  }
  function release(i) {
    const item=cached.get(i);
    if (!item) return;
    guards.get(i)?.();
    guards.set(i,protectFront(i));
    item.img.style.visibility='';
    cached.delete(i);
    if(item.clip)queueClip();
    paint(order[i],item.strip);
    if(!item.strip && strips.has(Math.floor(i/9)))paint(order[i],strips.get(Math.floor(i/9)));
    updateFlat(order[i]);
  }
  const refresh=()=>{
    const full={l:0,t:0,r:2048,b:2048};
    paint(full);
    updateFlat(full);
  };
  // 그래픽 장치가 끊겼다 돌아온 뒤: 비어 버린 건물 띠와 가림 조각까지 새로 그린다. 바탕과 책상은 부른 쪽이 먼저 그려 둔다
  function restore(){
    for(const strip of strips.values()){
      const {width,height}=strip.pen.canvas;
      paint({l:strip.x,t:strip.y,r:strip.x+width,b:strip.y+height},strip);
    }
    for(const [i,remove] of guards){remove?.();guards.set(i,protectFront(i))}
    refresh();
  }
  const lost=()=>[ctx,flat,...[...strips.values()].map(s=>s.pen)].some(pen=>pen?.isContextLost?.());
  function setRim(items) {
    if(!flat && items.length)makeFlat();
    if(!flat)return;
    const prev=rim;
    rim=items;
    world.classList.toggle('cached-rim',rim.length>0);
    // Redraw old and new bounds on ownership or layout changes.
    const dirty=[];
    for(let i=0;i<Math.max(prev.length,rim.length);i++){
      if(prev[i]===rim[i])continue;
      if(prev[i])dirty.push(prev[i]);
      if(rim[i])dirty.push(rim[i]);
    }
    if(dirty.length>6)updateFlat({l:0,t:0,r:2048,b:2048});
    else for(const {l,t,canvas} of dirty)updateFlat({l,t,r:l+canvas.width,b:t+canvas.height});
  }
  function reset() {
    for(const item of cached.values())item.img.style.visibility='';
    cached.clear();
    sharpen();
    for(const remove of guards.values())remove?.();
    guards.clear();
    for(const {pen} of strips.values())drop(pen.canvas);
    strips.clear();
    drop(flat?.canvas);
    flat=null;
    rim=[];
    world.classList.remove('cached-rim');
    world.classList.remove('zooming');
    world.style.removeProperty('--roof-cut');
    art.slots.forEach((slot,i)=>{
      const action=art.actions.get(i);
      if(action?.img){
        cached.set(i,{img:action.img,lift:0,strip:null});
        action.face.style.visibility='hidden';
        return;
      }
      if (!slot || slot.missing || slot.cap.hidden) return;
      cached.set(i,{img:slot.cap,lift:0,strip:null});
      slot.cap.style.visibility='hidden';
    });
    refresh();
  }
  reset();
  art.layer.before(canvas);
  return {canvas,bind,release,reset,refresh,restore,lost,setRim,sharpen,protectFront,get canZoom(){return !!flat}};
}

// Local map only. Boats, smoke and highlights share one texture; hold the
// last frame while the camera moves instead of pausing dozens of DOM layers.
// tier()는 덜 그리기 단계(frame-governor.ts). 화소가 많은 화면에서는 이 층 하나가 화면 한 장 값이라,
// 1단계는 새로 그리는 횟수를 줄이고 2단계는 층을 아예 치운다.
export function mapLife(host,regions,stopped,tier=()=>0) {
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=768;
  canvas.style.cssText='position:absolute;left:256px;top:256px;width:1536px;height:1536px';
  const c=canvas.getContext('2d');
  if(!c)return;
  host.append(canvas);
  const aim=()=>c.setTransform(.5,0,0,.5,-128,-128);
  aim();
  canvas.addEventListener('contextrestored',aim); // 그래픽 장치가 끊겼다 돌아오면 좌표 맞춤도 처음으로 돌아간다
  const glint=new Path2D('M0 -16 Q2 -2 13 0 Q2 2 0 16 Q-2 2 -13 0 Q-2 -2 0 -16');
  const images=new Map();
  function sprite(name,x,y,w,h){
    let image=images.get(name);
    if(!image){
      image=new Image();
      image.src='img/s/'+name+'.webp';
      images.set(name,image);
    }
    if(image.naturalWidth)c.drawImage(image,x,y,w,h||w*image.naturalHeight/image.naturalWidth);
  }
  function draw(reg,time){
    const a=reg.amb;
    if(a.a && a.b){
      const boat=a.t==='boat';
      const [x,y]=a.a,dx=a.b[0]-x,dy=a.b[1]-y;
      const duration=Math.max(boat?14:7,Math.hypot(dx,dy)*(boat ? .14 : .11));
      const u=(time%(duration+4))/duration;
      if(u<1){
        c.save();
        c.globalAlpha=Math.min(1,u*10,(1-u)*10);
        c.translate(x+dx*u,y+dy*u);
        if(boat){
          c.rotate(Math.atan2(dy,dx)-(dx<0?146:34)*Math.PI/180);
          c.scale(dx<0?-1:1,1);
          sprite('boat',-20,-26,41,35);
        }else{
          c.scale(a.flip?-1:1,1);
          sprite(a.car,-19,-22,38);
        }
        c.restore();
      }
    }
    if(a.fish){
      const f=time%12;
      if(f<1.6){
        const [x,y]=a.fish;
        if(f<.35||f>1.1)sprite('splash',x-9,y-3,18);
        if(f<1.25)sprite('fish',x-14+12*f,y-12-15*Math.sin(f*Math.PI/1.25),14);
      }
    }
    if(a.t==='smoke'||a.base==='smoke'){
      c.save();
      c.fillStyle='white';
      for(const [x,y] of a.pts||[[1231,648],[1243,655]]){
        for(let j=0;j<3;j++){
          const u=((time+j*1.4+x)%4.2)/4.2;
          c.globalAlpha=.42*Math.sin(Math.PI*u);
          c.beginPath();
          c.arc(x+10*u,y-34*u,3+6*u,0,2*Math.PI);
          c.fill();
        }
      }
      c.restore();
    }
    if(reg.box && ['glow','sway','ripple'].includes(a.t)){
      const u=time%8;
      if(u>=1.6)return;
      const [x,y,w,h]=reg.box;
      c.save();
      c.translate(x+w*.55,y+h*.35);
      const s=Math.sin(u*Math.PI/1.6);
      c.scale(s,s);
      c.fillStyle=a.t==='ripple'?'#ceffff':'#fff8ce';
      c.fill(glint);
      c.restore();
    }
  }
  let keys=[],frame,wake,last=0,elapsed=0,drawn=0,hidden=false;
  const pacer=new SceneryPacer();
  function tick(now){
    const level=tier();
    if((level>=2)!==hidden){
      hidden=level>=2;
      canvas.style.display=hidden?'none':'';
    }
    if(hidden || stopped()){
      last=0;
      wake=setTimeout(()=>{frame=requestAnimationFrame(tick)},hidden?400:80);
      return;
    }
    frame=requestAnimationFrame(tick);
    if(last)elapsed+=Math.max(0,Math.min(70,now-last))/1000;
    last=now;
    if(!pacer.due(now))return;
    // 1단계: 1초에 30번쯤만 새로 그린다. 움직임은 시간으로 계산하므로 빠르기는 그대로다.
    if(level>=1 && now-drawn<SCENERY_GAP_MS)return;
    drawn=now;
    c.clearRect(256,256,1536,1536);
    for(const key of keys)draw(regions[key],elapsed+Number(key)*5.37);
  }
  return want=>{
    if(want.size===keys.length && keys.every(k=>want.has(k)))return;
    keys=[...want];
    if(keys.length){
      if(!frame)frame=requestAnimationFrame(tick);
    }else{
      clearTimeout(wake);
      cancelAnimationFrame(frame);
      frame=last=0;
      c.clearRect(256,256,1536,1536);
    }
  };
}

// All stages use the same authored spark data, including all 82 particles
// at the top level. One small surface, no full-screen per-particle layers.
export function sparkCanvas(host,specs,paused) {
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=448;
  canvas.setAttribute('aria-hidden','true');
  canvas.style.cssText='position:absolute;left:-224px;top:-224px;pointer-events:none';
  const c=canvas.getContext('2d');
  if(!c)return;
  host.replaceChildren(canvas);
  const star=new Path2D('M0 -1 Q.12 -.14 1 0 Q.12 .14 0 1 Q-.12 .14 -1 0 Q-.12 -.14 0 -1');
  const dot=new Path2D();
  dot.arc(0,0,.62,0,2*Math.PI);
  const particles=specs.map(p=>({
    dx:p.dx*11.26,dy:p.dy*11.26,size:p.size*7.17,spin:p.rot*Math.PI/180,
    bar:p.shape==='bar',path:p.shape==='star'?star:dot,delay:p.delay,color:p.color
  }));
  let last=performance.now(),time=0;
  function tick(now){
    if(!canvas.isConnected)return;
    if(!paused()){
      time+=Math.min(64,Math.max(0,now-last))/1000;
      c.resetTransform();
      c.clearRect(0,0,448,448);
      let done=true;
      for(const p of particles){
        const bar=p.bar;
        const t=(time-p.delay)/(bar?1.7:1.15);
        if(t>=1)continue;
        done=false;
        if(t<0)continue;
        const travel=1-(1-t)**3;
        const x=224+p.dx*travel;
        const y=224+p.dy*(bar?t*t:travel)+(bar?-45:40*t*t);
        const r=p.size*(bar?1:.3+.7*travel);
        c.setTransform(r,0,0,r,x,y);
        c.rotate(p.spin*t);
        c.globalAlpha=Math.min(1,(1-t)*(bar?5:1.6));
        c.fillStyle=p.color;
        if(bar)c.fillRect(-.5,-1.3,1,2.6);
        else c.fill(p.path);
      }
      if(done){drop(canvas);return}
    }
    last=now;
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  return true;
}
