import { drop } from './canvas-care';
import { contourOf } from './tile-contour.js';
import { shrunk, unpack, unpacked } from './tile-pictures.js';
import { joinSpans, overlaps } from './box-map.js';

const WHOLE={l:0,t:0,r:2048,b:2048};
const later=fn=>globalThis.requestIdleCallback ? requestIdleCallback(fn,{timeout:500}) : setTimeout(fn,60);

// 태블릿 그리기. 판은 늘 '한 장'으로 보인다.
//   live   판 바탕과 눌린 칸을 구운 원본 (2048×2048, 한 눈금에 화소 하나)
//   strips 솟은 건물만 모은 가장자리 띠 넷. 판을 막 펼쳤을 때와, 한 장에 구울 때 쓴다
//   far    판 전체를 볼 때의 한 장: 바탕, 글자(labels.js), 건물, 소유 표식을 겹치는 순서대로 구웠다. 화면이 움직이는 동안에도 이것만 옮긴다
//   near   칸으로 다가가서 멈췄을 때의 한 장: 화면에 보이는 만큼을 그 배율로 새로 구웠다
// 따로 겹치면 판만 한 투명한 층을 서너 겹 더 칠하고, 다가갈 때마다 글자를 다시 그리느라 멈칫한다.
// 두 장 모두 화면의 화소에 딱 맞춰 구워서(한 눈금에 kx×ky 화소) 흐려지지 않는다.
//
// ground(pen,네모): 판의 바탕을 그리는 함수. 큰 바탕 그림을 따로 들고 있지 않으려고 고칠 네모만 그때그때 다시 그린다
// watch: 그래픽 장치가 끊기는지 지켜볼 캔버스를 넘기는 곳 (canvas-care.js)
export function modelCache(art,backdrop,ground,watch=c=>c) {
  const canvas = watch(document.createElement('canvas'));
  canvas.width = canvas.height = 2048;
  canvas.style.cssText = 'position:absolute;inset:0;pointer-events:none';
  canvas.setAttribute('aria-hidden','true');
  const ctx = canvas.getContext('2d',{alpha:false});
  if (!ctx) return;
  const world=art.layer.parentElement;
  canvas.className='live-board';
  /** 구운 한 장. at: 왼쪽 위의 판 좌표, w×h 화소 */
  function plate(name,at){
    const sheet=watch(document.createElement('canvas'));
    sheet.className=name;
    sheet.setAttribute('aria-hidden','true');
    const pen=sheet.getContext('2d',{alpha:false});
    return pen && place({pen,under:[],over:[],owed:[],ready:false},at);
  }
  function place(p,{l,t,w,h,kx,ky}){
    const sheet=p.pen.canvas;
    if(sheet.width!==w || sheet.height!==h){sheet.width=w;sheet.height=h}
    lay(sheet,l,t,kx,ky);
    return Object.assign(p,{l,t,w,h,kx,ky});
  }
  // left·width로 놓으면 브라우저가 판 좌표의 정수에 맞춰 조금 밀고 늘여서 화소가 어긋난다. transform은 그대로 둔다
  function lay(sheet,l,t,kx,ky){
    sheet.style.cssText=`position:absolute;left:0;top:0;pointer-events:none;transform-origin:0 0;transform:matrix(${1/kx},0,0,${1/ky},${l},${t})`;
  }
  let far=null, near=null, grid=null;
  const floor=document.getElementById('tfxl'),pulse=document.getElementById('pulse');
  let covers=[]; // 한 장 위에 덮어 둔 글자와 지붕 조각 (shelter). l,t,r,b는 그 한 장의 화소다
  /** 판 전체를 볼 때 한 눈금이 화면에서 차지하는 화소. 바뀌면(창 크기, 전체 화면) 새로 굽는다 */
  function fit(kx,ky){
    // 화소가 적은 화면에서는 두 배로 굽는다. 다가가는 동안에도 이 그림을 늘여 쓰기 때문이다.
    // 종이가 너무 커지는 화면(5K)에서는 줄여 굽고, 멈춰 있을 때는 쓰지 않는다.
    // 빠른 반응을 고른 기기는 판 원본(2048×2048)만큼만 굽고 늘 이 한 장을 쓴다
    const quick=!!window.GFX?.fastRes,most=quick ? 2048*2048 : 9e6;
    const big=Math.min(1,4096/(2048*Math.max(kx,ky)),Math.sqrt(most/(2048*kx*2048*ky)));
    const m=Math.min(kx,ky)<.55 ? 2 : big,w=Math.round(Math.round(2048*kx)*m),h=Math.round(Math.round(2048*ky)*m);
    if(grid?.w===w && grid.h===h)return false;
    grid={l:0,t:0,w,h,kx:kx*m,ky:ky*m,exact:quick || m>=1};
    fold();
    present();
    return true;
  }
  /** 구운 것을 모두 치운다 */
  function fold(){
    for(const c of covers)drop(c.pen.canvas);
    covers=[];
    drop(far?.pen.canvas);drop(near?.pen.canvas);
    far=near=null;
  }
  // 글자까지 구운 한 장이 없을 때만 원래 층들이 보인다 (판을 막 펼쳤을 때)
  let moving=false, away=true;
  function present(){
    const set=(name,on)=>world.classList.toggle(name,on);
    const one=!!far?.ready && (moving || !away || grid.exact);
    set('zooming',moving && !!far);
    set('flat',one);
    set('near',one && !moving && !away && !!near?.ready);
    shelter();
  }
  /** 화면이 움직이는가, 판 전체를 보는가 */
  function camera(next){
    if(next.moving || next.far)pay(true);
    moving=next.moving;away=next.far;
    present();
  }
  let run=0;
  /** 다가가 멈출 자리 {l,t,w,h,kx,ky}. 움직이는 동안 구워 둔다. null이면 물러난다 */
  function approach(at){
    if(at && near?.kept && ['l','t','w','h','kx','ky'].every(n=>near[n]===at[n]))return;
    run++;
    if(!at){if(near)near.ready=near.kept=false;return}
    if(near)place(near,at);
    else if(near=plate('near-board',at))(far?.pen.canvas ?? canvas).after(near.pen.canvas);
    if(near){
      forgetMaps();
      Object.assign(near,{under:[],over:[],owed:[],at,ready:false,kept:true,busy:false});
    }
  }
  /** 그 촘촘함에서 줄여 둔 그림(312×384)보다 크게 보이는 칸인가 */
  const large=({m:{a,b}},kx)=>kx*13*Math.hypot(a,b)>330;
  /** 곧 다가갈 자리에서 크게 보일 칸 그림을 원래 크기로 풀어 둔다. 끝나면 끝나는 약속을 돌려준다 */
  const foresee=at=>Promise.all(sorted.filter(spot=>large(spot,at.kx) && overlaps(spot,at) && cached.has(spot.i))
    .map(spot=>unpack(cached.get(spot.i).img.src)));
  /** 자세한 지도 {image, frame}이 왔다 (map-painter.js). patch: 있던 것 위에 덧대는 조각인가 */
  function chart(map,patch=false){
    if(!near?.kept){map.image.close?.();return}
    if(!patch)forgetMaps();
    near.maps.push(map);
    touch(near,map.frame);
  }
  function forgetMaps(){
    for(const {image} of near.maps ?? [])image.close?.();
    near.maps=[];
  }
  const drawMaps=pen=>{for(const {image,frame:{l,t,r,b}} of near.maps)pen.drawImage(image,l,t,r-l,b-t)};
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
    for (const box of sorted) {
      if (box.l>=r || box.r<=l || box.t>=b || box.b<=t) continue;
      const item = cached.get(box.i);
      if (!item) continue;
      // A flat face in front cuts the rear plinth out of its strip. Its
      // printed face stays on the floor, under the player's highlight.
      const cut=strip && !item.strip && Math.floor(box.i/9)===strip.edge;
      if (!cut && item.strip!==strip) continue;
      pen.globalCompositeOperation=cut?'destination-out':'source-over';
      stand(pen,box,item,!cut);
    }
    pen.restore();
  }
  /**
   * 칸 그림 하나를 제자리에. 붓은 판 좌표로 맞춰져 있다. close는 다가간 화면의 촘촘함이다.
   * 보일 크기와 가장 가까운 그림을 골라 한 번만 줄인다. 더 줄여 둔 단계를 섞으면 도트의 테두리가 흐려진다
   */
  function stand(pen,box,item,marks=true,close=0) {
    const {a,b,c,d,e,f} = box.m,big=large(box,close);
    pen.save();
    pen.transform(a,b,c,d,e,f-item.lift);
    pen.imageSmoothingQuality=close ? 'low' : 'high'; // 판 원본에서는 네 배쯤 줄어든다. 낮은 품질로 줄이면 자글거린다
    pen.drawImage(big ? unpacked(item.img.src)?.image ?? item.img : picture(item.img),0,0,13,16);
    pen.restore();
    if(marks && item.level)paintPips(pen,item);
  }
  // 줄여 둔 그림(tile-pictures.js)이 있으면 그것으로 굽는다. 원래 그림을 화면 쪽에서 다시 풀지 않는다.
  const picture=img=>shrunk(img.src)?.image ?? img;
  // 단계를 알리는 금빛 마름모. 따로 겹쳐 두면 칸마다 층이 하나씩 늘어서 건물과 함께 굽는다.
  // 자리와 색은 app.css의 .pips와 같다. 돌린 정사각형이라 빗변이 세로로 선다.
  let metal;
  function paintPips(pen,{level,ink,at}){
    pen.save();
    pen.translate(at[0],at[1]);
    const square=(n,size,fill)=>{
      const d=size/Math.SQRT2,cx=n*12+4.5;
      pen.fillStyle=fill;
      pen.beginPath();pen.moveTo(cx,4.5-d);pen.lineTo(cx+d,4.5);pen.lineTo(cx,4.5+d);pen.lineTo(cx-d,4.5);pen.fill();
    };
    metal??=['--gold-hi','--gold','--gold-lo'].map(name=>getComputedStyle(world).getPropertyValue(name).trim());
    const gold=pen.createLinearGradient(0,-.5,0,9.5);
    [0,.6,1].forEach((at,i)=>gold.addColorStop(at,metal[i]));
    for(let n=0;n<Math.min(4,level);n++){square(n,11,ink);square(n,9,'#3a2a10');square(n,7,gold)}
    pen.restore();
  }
  /** 네모에 걸리는 글자를 겹치는 순서대로 */
  function letter(pen,list,box){
    for(const item of list)if(overlaps(item,box))item.draw(pen);
  }
  /** 다가간 화면의 눌린 칸. 원본 판에는 한 눈금에 화소 하나뿐이라 칸 그림에서 다시 찍는다 */
  function flats(pen,box,kx){
    for(const spot of sorted){
      const item=overlaps(spot,box) && cached.get(spot.i);
      if(item && !item.strip)stand(pen,spot,item,true,kx);
    }
  }
  /** 다가간 화면의 솟은 건물. 앞에 있는 눌린 칸이 뒤 건물의 받침을 가리므로, 따로 떠서 그만큼 지운 다음 옮긴다 */
  let rough=null;
  function raise(pen,box,kx){
    const spots=sorted.filter(spot=>cached.has(spot.i) && overlaps(spot,box));
    spots.splice(0,Math.max(0,spots.findIndex(spot=>cached.get(spot.i).strip)));
    if(!spots.length || !cached.get(spots[0].i).strip)return;
    const m=pen.getTransform(),x=Math.round(box.l*m.a+m.e),y=Math.round(box.t*m.d+m.f);
    const w=Math.round((box.r-box.l)*m.a),h=Math.round((box.b-box.t)*m.d),deep=320; // 한 번에 뜨는 종이를 작게 둔다
    rough??=watch(document.createElement('canvas'));
    if(rough.width<w || rough.height<deep){rough.width=Math.max(w,rough.width);rough.height=deep}
    const c=rough.getContext('2d');
    if(!c)return;
    for(let at=0;at<h;at+=deep){
      c.resetTransform();
      c.globalCompositeOperation='source-over';
      c.clearRect(0,0,rough.width,deep);
      c.setTransform(m.a,0,0,m.d,m.e-x,m.f-y-at);
      for(const spot of spots){
        const item=cached.get(spot.i);
        c.globalCompositeOperation=item.strip ? 'source-over' : 'destination-out';
        stand(c,spot,item,!!item.strip,kx);
      }
      const tall=Math.min(deep,h-at);
      pen.save();
      pen.resetTransform();
      pen.drawImage(rough,0,0,w,tall,x,y+at,w,tall);
      pen.restore();
    }
  }
  /** 바닥 위에 서는 것: 글자, 솟은 건물, 앞줄 지붕과 소유 표식 */
  function upper(pen,p,box){
    letter(pen,p.under,box);
    // stripFor inserts each new layer directly after art.layer, so the
    // first strip created is the last one painted by the compositor.
    if(p===far)for(const {pen:{canvas:row},x,y} of [...strips.values()].reverse()){
      if(overlaps({l:x,t:y,r:x+row.width,b:y+row.height},box))pen.drawImage(row,x,y);
    }else raise(pen,box,p.kx);
    letter(pen,p.over,box);
  }
  /** 판 좌표의 네모를 그 한 장의 화소로. 걸친 화소까지 넣는다. 벗어나면 null */
  function pixels(p,{l,r,t,b}){
    const x=Math.max(0,Math.floor((l-p.l)*p.kx)),y=Math.max(0,Math.floor((t-p.t)*p.ky));
    const R=Math.min(p.w,Math.ceil((r-p.l)*p.kx)),B=Math.min(p.h,Math.ceil((b-p.t)*p.ky));
    return R>x && B>y ? {l:x,t:y,r:R,b:B} : null;
  }
  const boardOf=(p,{l,t,r,b})=>({l:p.l+l/p.kx,t:p.t+t/p.ky,r:p.l+r/p.kx,b:p.t+b/p.ky});
  /** 한 장(far, near)에서 네모(판 좌표)를 다시 굽는다. 덮개(shelter)가 있는 자리는 바닥만 굽고, 그 위의 것은 덮개에 굽는다 */
  function bake(p,area){
    // 화소 단위로 맞춰 자른다. 걸친 화소를 반만 칠하면 다시 칠할 때마다 이음새가 생긴다
    const spot=p && pixels(p,area);
    if(!spot)return;
    const {pen,kx,ky}=p,box=boardOf(p,spot),mine=covers.filter(c=>c.p===p && overlaps(c,spot));
    const frame=(pen,{l,t,r,b},x=0,y=0)=>{
      pen.resetTransform();
      pen.beginPath();pen.rect(l-x,t-y,r-l,b-t);
      if(pen===p.pen)for(const c of mine)pen.rect(c.l,c.t,c.r-c.l,c.b-c.t);
      pen.clip('evenodd');
      pen.setTransform(kx,0,0,ky,-p.l*kx-x,-p.t*ky-y);
    };
    pen.save();
    pen.resetTransform();
    pen.beginPath();pen.rect(spot.l,spot.t,spot.r-spot.l,spot.b-spot.t);pen.clip();
    pen.setTransform(kx,0,0,ky,-p.l*kx,-p.t*ky);
    if(p!==far)pen.drawImage(backdrop,-1342,-313,4720,2655);
    pen.drawImage(canvas,0,0);
    if(p!==far){
      drawMaps(pen);
      flats(pen,box,kx);
    }
    frame(pen,spot);
    upper(pen,p,box);
    pen.restore();
    for(const c of mine){
      const part={l:Math.max(spot.l,c.l),t:Math.max(spot.t,c.t),r:Math.min(spot.r,c.r),b:Math.min(spot.b,c.b)};
      c.pen.save();
      frame(c.pen,part,c.l,c.t);
      const see=boardOf(p,part);
      c.pen.clearRect(see.l,see.t,see.r-see.l,see.b-see.t);
      upper(c.pen,p,see);
      c.pen.restore();
    }
  }
  // 바뀐 네모는 적어 두었다가(owed) 하던 일이 끝나면 한꺼번에 굽는다. 땅 하나를 사면 여남은 군데가 함께 바뀐다.
  // 굽는 중이면 이미 구운 띠에 걸치는 만큼만 적어 둔다(late). 아직 안 구운 띠에는 저절로 들어간다
  let due=false;
  const touch=(p,box)=>{
    if(p?.ready){
      p.owed.push(box);
      if(!due){due=true;queueMicrotask(()=>{due=false;pay()})}
    }else if(p?.busy && box.t<p.done)p.late.push({...box,b:Math.min(box.b,p.done)});
  };
  const size=({l,t,r,b})=>(r-l)*(b-t);
  /** 따로 굽는 것보다 싸면 겹치는 네모를 하나로 합친다 */
  function merge(boxes){
    const out=[];
    for(let box of boxes){
      for(let i;(i=out.findIndex(o=>overlaps(o,box) && size(joinSpans([o,box]))<=1.2*(size(o)+size(box))))>=0;)box=joinSpans([box,...out.splice(i,1)]);
      out.push(box);
    }
    return out;
  }
  /** 적어 둔 것을 굽는다. 판 전체를 구운 한 장은 다가가 있는 동안 보이지 않으므로 한가할 때 하나씩, 물러나기 시작하면(all) 바로 굽는다 */
  let idle=0;
  function pay(all=false){
    if(near?.ready)merge(near.owed.splice(0)).forEach(box=>bake(near,box));
    if(!far?.ready || !far.owed.length)return;
    if(all || !world.classList.contains('near'))merge(far.owed.splice(0)).forEach(box=>bake(far,box));
    else if(!idle){
      far.owed=merge(far.owed);
      idle=later(()=>{
        idle=0;
        const box=far?.ready && far.owed.shift();
        if(box)bake(far,box);
        pay();
      });
    }
  }
  const both=box=>{touch(far,box);touch(near,box)};
  // During a move the roof is baked below the text layer. Cut its outline
  // out of the rim signs and zone strokes so neither can flash over a roof.
  // Read each unique model once, at thumbnail resolution, never the board.
  const outlines=new Map();
  function outline(img,m,lift){
    if(!outlines.has(img.src)){
      let contour=shrunk(img.src)?.contour;
      if(!contour){
        const sample=document.createElement('canvas');
        sample.width=78;
        sample.height=96;
        const pen=sample.getContext('2d',{willReadFrequently:true});
        if(!pen)return [];
        pen.drawImage(img,0,0,78,96);
        contour=contourOf(pen.getImageData(0,0,78,96).data);
      }
      outlines.set(img.src,contour);
    }
    return outlines.get(img.src).map(([x,y])=>{
      const p=m.transformPoint({x,y});
      return [Math.round(p.x),Math.round(p.y-lift)];
    });
  }
  let pending=false;
  function queueClip(){
    if(pending)return;
    pending=true;
    queueMicrotask(()=>{
      pending=false;
      const path='M0 0H2048V2048H0Z'+[...cached.values()].map(item=>item.clip||'').join('');
      world.style.setProperty('--roof-cut','path(evenodd,"'+path+'")');
    });
  }
  function show(item,on){
    if(!item)return;
    item.img.style.visibility=on?'':'hidden';
    if(item.pips)item.pips.style.visibility=on?'':'hidden';
  }
  // 바닥에 깔리는 것(#tfxl의 빛과 점, 땅을 사기 전의 색 .grayfade)은 글자와 지붕 아래에 있어야 한다.
  // 그것이 닿는 네모(el.reach, 판 좌표)에서는 한 장에 바닥만 남기고, 글자와 지붕은 작은 종이에 따로 떠서 그 위에 덮는다.
  function shelter(){
    const p=!world.classList.contains('flat') ? null : world.classList.contains('near') ? near : far;
    const things=p ? [...floor.children,...pulse.children,...world.querySelectorAll(':scope>.grayfade')] : [],next=[];
    for(const {reach} of things){
      let spot=reach && pixels(p,reach);
      // 겹치는 것끼리는 한 네모로 묶는다. 같은 글자를 두 번 덮으면 그림자가 진해진다
      for(let i;spot && (i=next.findIndex(other=>overlaps(other,spot)))>=0;)spot=joinSpans([spot,...next.splice(i,1)]);
      if(spot)next.push(spot);
    }
    if(!next.length && !covers.length)return;
    const same=(c,spot)=>c.p===p && ['l','t','r','b'].every(n=>c[n]===spot[n]);
    const gone=covers.filter(c=>!next.some(spot=>same(c,spot))),fresh=next.filter(spot=>!covers.some(c=>same(c,spot)));
    covers=covers.filter(c=>!gone.includes(c));
    for(const c of gone)drop(c.pen.canvas);
    for(const spot of fresh){
      const sheet=document.createElement('canvas'),{l,t}=boardOf(p,spot),pen=sheet.getContext('2d');
      if(!pen)continue;
      sheet.width=spot.r-spot.l;sheet.height=spot.b-spot.t;
      sheet.className='roof-cover';
      sheet.setAttribute('aria-hidden','true');
      lay(sheet,l,t,p.kx,p.ky);
      floor.after(sheet);
      covers.push({...spot,p,pen});
    }
    // 걷힌 자리는 한 장에 되돌리고, 새로 덮은 자리는 바닥만 남긴다
    for(const c of gone)if(c.p.ready && (c.p===far || c.p===near))bake(c.p,boardOf(c.p,c));
    for(const spot of fresh)bake(p,boardOf(p,spot));
  }
  // A bouncing or building tile moves temporarily from the cheap texture
  // to the DOM. Copy only the overlapping foreground once for that motion.
  const guards=new Map();
  function protectFront(i) {
    const box=order[i];
    if(!box)return;
    const {l,r,t,b,depth}=box;
    const guard=document.createElement('canvas');
    // 다가간 화면에서는 그 배율로 떠야 앞 건물만 흐려 보이지 않는다
    const fine=near?.ready && !away ? {x:Math.max(1,near.kx),y:Math.max(1,near.ky)} : {x:1,y:1};
    guard.width=Math.ceil((r-l)*fine.x);guard.height=Math.ceil((b-t)*fine.y);
    const pen=guard.getContext('2d');
    if(!pen)return;
    pen.scale(fine.x,fine.y);
    pen.translate(-l,-t);
    let used=false;
    for(const front of sorted){
      if(front.depth<=depth || front.l>=r || front.r<=l || front.t>=b || front.b<=t)continue;
      const item=cached.get(front.i);
      if(!item)continue;
      stand(pen,front,item,true,fine.x>1 ? fine.x : 0);
      used=true;
    }
    if(!used)return;
    guard.style.cssText='position:absolute;pointer-events:none;left:'+l+'px;top:'+t+'px;width:'+guard.width/fine.x+'px;height:'+guard.height/fine.y+'px;z-index:'+(Math.round(depth)-1);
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
    const roof=strip && outline(img,order[i].m,lift),clip=roof?.length ? 'M'+roof.map(p=>p.join(' ')).join('L')+'Z' : '';
    const pips=strip && img.parentElement.querySelector('.pips');
    const item={img,lift,strip,clip,pips};
    if(pips){
      const home=img.parentElement.style,place=pips.style;
      item.level=pips.childElementCount;
      item.ink=place.getPropertyValue('--c');
      item.at=[parseFloat(home.left)+parseFloat(place.left),parseFloat(home.top)+parseFloat(place.top)-lift-9];
    }
    cached.set(i,item);
    if(clip)queueClip();
    show(item,false);
    paint(order[i],strip);
    if(!strip && strips.has(Math.floor(i/9)))paint(order[i],strips.get(Math.floor(i/9)));
    both(order[i]);
  }
  function release(i) {
    const item=cached.get(i);
    if (!item) return;
    guards.get(i)?.();
    guards.set(i,protectFront(i));
    show(item,true);
    cached.delete(i);
    if(item.clip)queueClip();
    paint(order[i],item.strip);
    if(!item.strip && strips.has(Math.floor(i/9)))paint(order[i],strips.get(Math.floor(i/9)));
    both(order[i]);
  }
  /** 밑그림이 바뀐 곳만 다시 굽는다. 네모를 주지 않으면 판 전체다 */
  const refresh=(box=WHOLE)=>{
    paint(box);
    both(box);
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
  const lost=()=>[ctx,far?.pen,near?.pen,...[...strips.values()].map(s=>s.pen)].some(pen=>pen?.isContextLost?.());
  // 글자(labels.js)는 바뀐 것이 있던 자리와 새 자리만 다시 굽는다. close면 다가간 한 장의 글자다
  function setLabels(under,over,close=false) {
    if(!close && !far && grid){
      far=plate('zoom-board',grid);
      if(far)canvas.after(far.pen.canvas);
    }
    const p=close ? near : far;
    if(!p || close && !p.kept)return;
    const before=new Set([...p.under,...p.over]),after=new Set([...under,...over]);
    const dirty=[...before].filter(x=>!after.has(x)).concat([...after].filter(x=>!before.has(x)));
    p.under=under;p.over=over;
    const all={l:p.l,t:p.t,r:p.l+p.w/p.kx,b:p.t+p.h/p.ky};
    if(p.ready || p.busy){
      if(p.ready && (dirty.length>24 || dirty.reduce((n,box)=>n+size(box),0)>1.5e6))touch(p,all);
      else dirty.forEach(box=>touch(p,box));
    }else if(!close || !moving){
      bake(p,all);
      p.ready=true;
      present();
    }else void unfold(p,all);
  }
  /** 다가가는 동안 한 장면에 한 띠씩 굽는다. 한 번에 구우면 그 장면이 늦는다 */
  async function unfold(p,all){
    const mine=run,step=(all.b-all.t)/10,late=p.late=[all];
    p.busy=true;p.done=all.t;
    await Promise.race([foresee(p.at),new Promise(resolve=>setTimeout(resolve,600))]);
    while(late.length){
      const {l,r,t,b}=late.shift();
      for(let y=t;y<b;y+=step){
        if(mine!==run || p!==near)return;
        bake(p,{l,r,t:y-1,b:Math.min(b,y+step)+1});
        p.done=Math.max(p.done,y+step);
        await new Promise(requestAnimationFrame);
      }
    }
    if(mine!==run || p!==near)return;
    p.busy=false;
    p.ready=true;
    present();
  }
  /** 다가가서 멈춘 화면이면 그 촘촘함 {kx,ky} */
  const closeScale=()=>near?.ready && !away ? near : null;
  /** 지금 보이는 바탕을 글자와 솟은 건물 없이 옮긴다. 붓은 판 좌표로 맞춰져 있다 */
  function floorInto(pen){
    pen.drawImage(canvas,0,0);
    if(closeScale())drawMaps(pen);
  }
  function reset() {
    for(const item of cached.values())show(item,true);
    cached.clear();
    for(const remove of guards.values())remove?.();
    guards.clear();
    for(const {pen} of strips.values())drop(pen.canvas);
    strips.clear();
    fold();
    moving=false;
    present();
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
  for(const el of [floor,pulse])new MutationObserver(shelter).observe(el,{childList:true});
  new MutationObserver(list=>{
    if(list.some(({addedNodes,removedNodes})=>[...addedNodes,...removedNodes].some(el=>el.className==='grayfade')))shelter();
  }).observe(world,{childList:true});
  return {canvas,boxes:sorted,bind,release,reset,refresh,restore,lost,fit,camera,approach,chart,setLabels,closeScale,floorInto,protectFront,foresee,get grid(){return grid},get near(){return near}};
}

// 지도 위의 배, 자동차, 물고기, 굴뚝 연기, 반짝임. 조각마다 움직임을 한 번 걸어 두면 그다음은 브라우저의 합성 쪽이 옮긴다.
// 종이 한 장을 매 순간 지우고 다시 그리면, 아무 일 없는 판에서도 화면 전체를 1초에 60번 새로 겹치게 되어 약한 태블릿이 늘 바쁘다.
// 자리는 판 좌표다. 구역 번호로 시작 시각을 어긋나게 두어 한꺼번에 움직이지 않는다.
export function mapLife(host,regions) {
  const shown=new Map();
  /** 가운데(ox,oy)를 축으로 도는 w×h 조각 */
  function put(box,el,w,h,ox,oy){
    el.style.cssText+=`;position:absolute;left:${-ox}px;top:${-oy}px;width:${w}px;height:${h}px;margin:0;transform-origin:${ox}px ${oy}px;opacity:0`;
    box.append(el);
    return el;
  }
  function picture(box,name,w,h,ox,oy){
    const img=new Image();
    img.src='img/s/'+name+'.webp';img.alt='';
    return put(box,img,w,h,ox,oy);
  }
  /** cycle초에 한 바퀴. 그림이 다 오기 전에 건 움직임은 브라우저가 끝까지 매 순간 다시 셈하므로, 받은 뒤에 건다 */
  async function run(el,frames,cycle,phase){
    if(el.decode)await el.decode().catch(()=>{});
    if(el.isConnected)el.animate(frames,{duration:cycle*1000,delay:-(phase%cycle)*1000,iterations:Infinity});
  }
  const steps=(n,make)=>Array.from({length:n+1},(_,i)=>make(i/n));
  function make(key,{amb:a,box:spot}){
    const box=document.createElement('div'),phase=Number(key)*5.37;
    box.className='ambk';box.dataset.tile=key;
    if(a.a && a.b){
      const boat=a.t==='boat',[x,y]=a.a,dx=a.b[0]-x,dy=a.b[1]-y;
      const time=Math.max(boat?14:7,Math.hypot(dx,dy)*(boat ? .14 : .11)),cycle=time+4;
      // 배는 뱃머리(그림에서 오른쪽 아래 34도)가 가는 쪽을 본다. 자동차는 좌우로만 뒤집는다
      const turn=boat ? `rotate(${Math.atan2(dy,dx)*180/Math.PI-(dx<0?146:34)}deg) scaleX(${dx<0?-1:1})` : `scaleX(${a.flip?-1:1})`;
      const at=u=>`translate(${x+dx*u}px,${y+dy*u}px) ${turn}`;
      const el=boat ? picture(box,'boat',41,35,20,26) : picture(box,a.car,38,'',19,22);
      if(!boat)el.style.height='auto';
      run(el,[{opacity:0,transform:at(0)},{opacity:1,transform:at(.1),offset:.1*time/cycle},{opacity:1,transform:at(.9),offset:.9*time/cycle},
        {opacity:0,transform:at(1),offset:time/cycle},{opacity:0,transform:at(1)}],cycle,phase);
    }
    if(a.fish){ // 12초에 한 번 톡 튀어 오른다. 물보라는 나올 때와 들어갈 때만
      const [x,y]=a.fish,off=t=>t/12;
      const splash=picture(box,'splash',18,8,0,0);
      splash.style.transform=`translate(${x-9}px,${y-3}px)`;
      run(splash,[[0,1],[.35,1],[.35,0],[1.1,0],[1.1,1],[1.6,1],[1.6,0],[12,0]].map(([t,opacity])=>({opacity,offset:off(t)})),12,phase);
      const leap=t=>`translate(${x-14+12*t}px,${y-12-15*Math.sin(t*Math.PI/1.25)}px)`;
      const fish=picture(box,'fish',14,12,0,0);
      run(fish,[...steps(8,u=>({opacity:1,transform:leap(1.25*u),offset:off(1.25*u)})),
        {opacity:0,transform:leap(1.25),offset:off(1.25)},{opacity:0,transform:leap(1.25)}],12,phase);
    }
    if(a.t==='smoke'||a.base==='smoke')for(const [x,y] of a.pts||[[1231,648],[1243,655]])for(let j=0;j<3;j++){
      const puff=put(box,document.createElement('i'),18,18,9,9);
      puff.style.borderRadius='50%';puff.style.background='#fff';
      run(puff,steps(8,u=>({opacity:.42*Math.sin(Math.PI*u),transform:`translate(${x+10*u}px,${y-34*u}px) scale(${(3+6*u)/9})`})),4.2,phase+j*1.4+x);
    }
    if(spot && ['glow','sway','ripple'].includes(a.t)){
      const [x,y,w,h]=spot,ink=a.t==='ripple' ? '%23ceffff' : '%23fff8ce';
      const star=put(box,document.createElement('i'),26,32,13,16);
      star.style.background=`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='-13 -16 26 32'%3E%3Cpath fill='${ink}' d='M0 -16Q2 -2 13 0Q2 2 0 16Q-2 2 -13 0Q-2 -2 0 -16'/%3E%3C/svg%3E")`;
      star.style.opacity=1;star.style.transform='scale(0)';
      const at=k=>`translate(${x+w*.55}px,${y+h*.35}px) scale(${k})`;
      run(star,[...steps(8,u=>({transform:at(Math.sin(u*Math.PI)),offset:u*.2})),{transform:at(0)}],8,phase);
    }
    return box;
  }
  return want=>{
    for(const [key,box] of shown)if(!want.has(key)){box.remove();shown.delete(key)}
    for(const key of want){
      if(shown.has(key))continue;
      const box=make(key,regions[key]);
      shown.set(key,box);
      host.append(box);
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
