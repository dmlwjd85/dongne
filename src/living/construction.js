import {drop} from './canvas-care';
import {shelf,shrunk,unpacked} from './tile-pictures.js';
// One small transparent canvas replaces the active model during construction.
// All coordinates are local to the top of the button. The live board stays cached.
const clamp=x=>Math.min(1,Math.max(0,x));
const ease=x=>1-(1-clamp(x))**3;
const beats=[0,170,490,665,838]; // hammer.mp3 onsets, ms
// Pre-rendered 3D frames, cut to a pixel grid by scripts/diorama/hammer.py.
// The butt of the handle stays put in every cell. FACE is where frame 0 touches the work.
// One cell is 144 board units wide. DOT is the width of a dot in those units.
const CELL=288,DOT=144/CELL,SWING=14,FACE=[102,243],HIT=96/DOT,FLASH=7;
const WIDE=280,TALL=360,FOOT=240,SHARP=2; // CSS size, most canvas pixels per unit behind the mallet
// 명소는 망치질 뒤에 한 번 더 자란다. 새 모습이 금빛으로 솟아 부풀었다가 무겁게 내려앉고,
// 빛살과 고리와 별이 퍼진다. 단계가 높을수록 길고 크며, 마지막 단계에는 불꽃이 터진다.
const SWELL=1150,LAND=SWELL+390;
const CROWN=[0,820,1060,1500];
const GOLD=['#fff8dc','#ffe28a','#ffc65c','#ffb02e'];
const SKY=['#ff7f6b','#ffd35c','#7fd8ff','#b8f08a','#ff9ed2'];
const BIG=[470,540,372]; // 명소의 절정에 쓰는 넓은 종이(너비, 높이, 땅의 자리)
export const buildMs=(level,spot)=>spot&&level>0 ? 318+SWELL+CROWN[Math.min(level,3)] : 1636;
// c holds the plinth, the building and the dust. front holds the mallet and its hits.
// A growing landmark's glints spread over the wide sheet, so they go on c: a second wide
// sheet at the mallet's density would cost 16 MB of graphics memory for every buffered frame.
// pic: the unpacked copy of a picture, or the picture itself.
function paintSite(c,front,slot,prior,img,site,level,t,first,crown,pic){
  const {tile,m}=slot;
  const w=tile.w,h=tile.d;
  const time=t-318;
  const done=clamp((time-(crown?LAND:838))/480);
  const Y=crown?[0,84,104,128][Math.min(level,3)]:level===1?44:level===2?56:78;
  const q=(a,b,z=0)=>[a*tile.u[0]+b*tile.v[0],a*tile.u[1]+b*tile.v[1]-z];
  const snap=n=>Math.round(n/DOT)*DOT;
  const dot=(pen,x,y,n,k)=>{pen.fillStyle=k;pen.fillRect(snap(x),snap(y),n*DOT,n*DOT)};
  // Whole cells only, on whole dots, never rotated or smoothed.
  const cell=(sheet,size,n,x,y,alpha)=>{
    if(!(sheet=pic(sheet)) || alpha<=0)return;
    front.globalAlpha=Math.min(1,alpha);
    front.drawImage(sheet,n*size,0,size,size,snap(x),snap(y),size*DOT,size*DOT);
    front.globalAlpha=1;
  };
  const plate=(image,y=0)=>{
    c.save();c.translate(0,y);c.transform(m.a,m.b,m.c,m.d,m.e-tile.c[0],m.f-tile.c[1]);
    c.drawImage(pic(image) ?? image,0,0,13,16);c.restore();
  };
  const glints=crown?c:front;
  // 반짝임 하나는 점 수십 개다. 크기마다 한 번 찍어 둔 것을 옮겨 그린다.
  // 가운데는 점이 서로 겹쳐 사라질 때도 더 진하게 남으므로 한 번 더 겹친다.
  const sparkle=(x,y,r,alpha)=>{
    if(alpha<=0 || r<0)return;
    const n=Math.min(MAXSPARK,r)*SPARK,left=snap(x)-(SPARK-1)/2*DOT,top=snap(y)-(SPARK-1)/2*DOT;
    glints.globalAlpha=alpha;
    glints.drawImage(sparks,n,0,SPARK,SPARK,left,top,SPARK*DOT,SPARK*DOT);
    glints.globalAlpha=1-(1-alpha)**2;
    glints.drawImage(sparks,n,SPARK,SPARK,SPARK,left,top,SPARK*DOT,SPARK*DOT);
    glints.globalAlpha=1;
  };
  const top=[.08,.23,.42,.60,.78].map(n=>n*Y);
  const beat=beats.filter(v=>time>=v).length-1;
  const hit=beat<0?0:time-beats[beat];
  const lift=beat<0?0:top[beat]-(1-ease(hit/135))*(top[beat]-(top[beat-1]||0));
  const kick=beat<0?0:Math.sin(Math.PI*clamp(hit/145));
  const sink=clamp((t-42)/220)**2;
  const emerge=clamp((time-475)/905);
  const clear=ease((time-848)/530);
  const glimpse=Math.max(...beats.map(b=>clamp((109-Math.abs(time-b+12))/59)));
  // Pin the outside edge of the plinth. Its top is the only area that changes.
  const slab=(texture,rise,alpha,y)=>{
    c.save();
    c.globalAlpha=alpha;
    c.translate(0,h*.36*(1-rise)+y);
    c.scale(1,rise);
    plate(texture);
    c.restore();
  };
  if(crown)crown.back(c,time,q);
  if(t<262){
    slab(prior,1-.53*sink,1-clamp((sink-.48)/.5),first?11:0);
  }else if(emerge<.4 && pic(site))plate(site);
  if(emerge>0){
    // Let the roof emerge first. Finish with a short spring and a firm landing.
    const k=emerge*emerge*(3-2*emerge);
    const pop=Math.sin(Math.PI*clamp((time-830)/345));
    if(crown)crown.body(c,time,.38+.62*k,clamp(emerge*2.5),kick*1.8,h*.36,plate,img);
    else slab(img,.38+.62*k+.045*pop,clamp(emerge*2.5),-pop*5+kick*1.8);
  }
  // Soft shadow under the moving cloud. Every plume uses a small cached sprite.
  const thick=ease(t/340)*(1-clamp((time-915)/395));
  function plume(x,y,r,a){
    if(a<.01 || r<.1)return;
    c.globalAlpha=clamp(a);
    c.drawImage(dustSprite,x-r,y-r,2*r,2*r);
  }
  if(thick>0){
    c.save();
    c.globalAlpha=.34*thick;c.fillStyle='#66422d';
    c.beginPath();c.ellipse(0,9,w*.53,h*.37,.17,0,Math.PI*2);c.fill();
    // The lower bank expands first, then hot dust mushrooms around the rising roof.
    for(let j=0;j<18;j++){
      const a=j*2.4, grow=ease((t-(j%4)*35)/360);
      const x=w*(Math.sin(a)*(.37*grow+.18*clear)+.035*Math.sin(3*a+t/161));
      const y=h*(.2-.31*grow+.23*Math.cos(a))-(j%3)*(.13*lift+5)-kick*4;
      const r=w*(.29+(j%4)*.026)*grow*(1-.37*clear);
      plume(x,y,r,.88*thick);
    }
    c.restore();
  }
  // A second bank passes in front of the building and parts at each strike.
  if(thick>0){
    c.save();
    for(let j=0;j<12;j++){
      const side=j%2===0?-1:1;
      const swell=ease((t-j%3*43)/265);
      const [x,y]=q(side*(.04+.068*(j%6)+.32*clear+.043*Math.sin(j+t/137)),.31-j%4*.105);
      const z=swell*(j%3*10+4+lift*.34)+kick*6;
      const opacity=thick*(1-glimpse*(j%3===0?.83:.966));
      plume(x,y-z,w*(.24+.028*(j%3))*swell*(1-.48*clear),opacity);
    }
    // Dust kicked past the cloud's edge falls under gravity.
    for(let j=0;j<22;j++){
      const age=(t-j*7)%430/430;
      if(age<0)continue;
      const side=j%2===0?-1:1;
      const x=side*(.32+.28*age)*w;
      const y=Math.sin(j*14)*.23*h-(45+j%6*10)*age+83*age*age-lift*.26;
      c.globalAlpha=thick*(1-age)*.92;
      dot(c,x,y,3+2*(j%4>1),j%3?'#b18b60':'#fff5d3');
    }
    c.restore();
  }
  // The mallet swings in front of the dust: a slow lift, then a fast heavy drop.
  const spot=n=>q([-.21,.2,-.12,.14,-.01][Math.max(0,Math.min(n,4))],.12,top[Math.max(0,Math.min(n,4))]);
  if(time>=-150 && time<1080){
    let next=beats.findIndex(v=>v>time);
    if(next<0)next=5;
    const prev=next?beats[next-1]:-150;
    const f=clamp((time-prev)/((beats[next]??1080)-prev));
    // Rest on the work for a moment, swing back up, then drop faster and faster.
    const raise=v=>next===0?1-clamp(v)**2.4:next===5?ease((v-.24)*1.1):v<.22?0:v<.68?Math.sin((v-.22)/.46*Math.PI/2):1-((v-.68)/.32)**2.2;
    const from=spot(next-1),to=spot(next),k=ease(f);
    const x=from[0]+(to[0]-from[0])*k-FACE[0]*DOT,y=from[1]+(to[1]-from[1])*k+3-FACE[1]*DOT;
    const alpha=clamp((time+150)/70)*(1-clamp((time-900)/180));
    const pose=v=>Math.round(clamp(raise(v))*(SWING-1));
    if(next<5)for(const [late,faint] of [[.17,.13],[.09,.24]])if(pose(f-late)>pose(f)+2)cell(mallet,CELL,pose(f-late),x,y,alpha*faint);
    cell(mallet,CELL,pose(f),x,y,alpha);
  }
  for(let j=0;j<beats.length;j++){
    const k=(time-beats[j])/250;
    if(k<0||k>=1)continue;
    const [u,v]=spot(j);
    cell(flash,HIT,Math.floor(k*FLASH),u-HIT*DOT/2,v+3-HIT*DOT/2,1);
  }
  if(crown)crown.front(glints,time,q,dot,sparkle,Y);
  if(done>0)for(let i=0;i<11;i++){
    const a=2*Math.PI*i/11;
    sparkle((.41+done*.16)*w*Math.cos(a),-Y*.39+(.41+done*.14)*h*Math.sin(a),Math.round(Math.sin(done*Math.PI)*(9+i%5*1.5)),Math.sin(done*Math.PI));
  }
}

// Twinkles of every size: the whole shape on top, the overlapping middle below it.
const MAXSPARK=15,SPARK=2*(MAXSPARK+1)+1;
function makeSparks(){
  const sheet=document.createElement('canvas');
  sheet.width=SPARK*(MAXSPARK+1);sheet.height=SPARK*2;
  const pen=sheet.getContext('2d',{willReadFrequently:true}),mid=(SPARK-1)/2;
  for(let r=0;r<=MAXSPARK;r++){
    const count=new Uint8Array(SPARK*SPARK);
    for(let n=0;n<=r;n++){
      const thick=n<r*.4?1:0,ink=n>r*.7?'#ffc65c':'#fff8dc'; // a plump middle, then arms one dot wide
      for(const [i,j] of n?[[n,0],[-n,0],[0,n],[0,-n]]:[[0,0]])for(let y=-thick;y<=thick;y++)for(let x=-thick;x<=thick;x++){
        const u=mid+i+x,v=mid+j+y;
        pen.fillStyle=ink;pen.fillRect(r*SPARK+u,v,1,1);
        if(++count[v*SPARK+u]>1){pen.clearRect(r*SPARK+u,SPARK+v,1,1);pen.fillRect(r*SPARK+u,SPARK+v,1,1)}
      }
    }
  }
  return sheet;
}

// Bake the lit, scalloped edge once. No per-frame blur or full-screen filter.
function makeDust(){
  const sprite=document.createElement('canvas');
  sprite.width=sprite.height=160;
  // Kept for the whole game, so it lives in ordinary memory and outlasts a lost graphics context.
  const pen=sprite.getContext('2d',{willReadFrequently:true});
  // A fixed seed keeps fine detail stable while the puffs move and expand.
  let seed=17421;
  const grid=Float32Array.from({length:4096},()=>{
    seed=(Math.imul(1664525,seed)+1013904223)>>>0;
    return seed/4294967296-.5;
  });
  const fade=x=>x*x*(3-2*x);
  const mix=(a,b,k)=>a+(b-a)*k;
  const noise=(x,y)=>{
    const i=Math.floor(x),j=Math.floor(y),a=fade(x-i),b=fade(y-j);
    const k=j*64+i;
    return mix(mix(grid[k],grid[k+1],a),mix(grid[k+64],grid[k+65],a),b);
  };
  const pixels=pen.createImageData(160,160);
  for(let j=0;j<160;j++)for(let i=0;i<160;i++){
    const x=i/160,y=j/160,p=4*(j*160+i);
    const n=noise(5*x,5*y)+.49*noise(12*x,12*y)+.23*noise(26*x,26*y)+.11*noise(55*x,55*y);
    const radius=Math.hypot(x-.5,y-.5);
    const density=fade(clamp((.43-radius+n*.14)*4.5))*clamp((.5-radius)*18);
    const light=clamp(.92-.68*y+.31*n-.31*(x-.5));
    pixels.data[p]=174+light*84;
    pixels.data[p+1]=139+light*100;
    pixels.data[p+2]=101+light*107;
    pixels.data[p+3]=density*231;
  }
  pen.putImageData(pixels,0,0);
  return sprite;
}
// 명소의 절정. 뒤에는 어스름과 빛살, 몸에는 금빛 실루엣, 앞에는 고리와 별과 불꽃을 그린다.
function makeCrown(level,img){
  const n=Math.min(level,3),span=CROWN[n],end=SWELL+span,[W,H,O]=BIG;
  const glow=document.createElement('canvas');
  glow.width=W;glow.height=H;
  const g=glow.getContext('2d');
  g.translate(W/2,O);
  // 금빛을 끼얹은 모습은 한 번만 만든다. 절반 크기면 판 위의 도트와 같은 촘촘함이다
  const gold=document.createElement('canvas');
  gold.width=312;gold.height=384;
  const pen=gold.getContext('2d');
  pen.imageSmoothingEnabled=false;
  pen.drawImage(img,0,0,312,384);
  pen.globalCompositeOperation='source-atop';
  const paint=pen.createLinearGradient(0,30,0,370);
  paint.addColorStop(0,'rgba(255,252,232,.84)');paint.addColorStop(.5,'rgba(255,226,130,.74)');paint.addColorStop(1,'rgba(255,184,62,.70)');
  pen.fillStyle=paint;pen.fillRect(0,0,312,384);
  const reach=[0,176,206,240][n],arms=[0,9,11,14][n],bright=[0,.74,.88,1][n];
  const shade=g.createRadialGradient(0,-60,20,0,-60,232);
  shade.addColorStop(0,'rgba(34,16,52,.72)');shade.addColorStop(.55,'rgba(34,16,52,.50)');shade.addColorStop(1,'rgba(34,16,52,0)');
  const beam=g.createRadialGradient(0,-58,8,0,-58,reach);
  beam.addColorStop(0,'rgba(255,252,226,1)');beam.addColorStop(.45,'rgba(255,226,128,.92)');beam.addColorStop(.75,'rgba(255,200,86,.50)');beam.addColorStop(1,'rgba(255,186,64,0)');
  const burst=g.createRadialGradient(0,-34,4,0,-34,150);
  burst.addColorStop(0,'rgba(255,255,240,.95)');burst.addColorStop(.4,'rgba(255,236,160,.55)');burst.addColorStop(1,'rgba(255,214,110,0)');
  const lit=time=>clamp((time-SWELL+420)/330)*clamp((end-time)/360);
  // 0에서 1로 커졌다가 살짝 눌리고 제 크기로 돌아온다. 1보다 큰 만큼이 부푼 정도다
  const swell=time=>{
    const u=time-SWELL,big=[0,.12,.16,.21][n];
    if(u<=0)return 1-.05*clamp((u+240)/240);
    if(u<230)return .95+(.05+big)*ease(u/230);
    if(u<390)return 1+big-(big+.055)*((u-230)/160)**2;
    if(u<540)return .945+.055*ease((u-390)/150)+.018*Math.sin(Math.PI*(u-390)/150);
    return 1;
  };
  return {
    end,
    free(){drop(glow);drop(gold)},
    back(c,time){
      const k=lit(time);
      if(k<=0)return;
      g.clearRect(-W/2,-O,W,H);
      g.globalAlpha=k;g.fillStyle=shade;g.fillRect(-W/2,-O,W,H);
      g.fillStyle=beam;
      const spin=time/3100;
      for(let j=0;j<arms;j++){
        const a=2*Math.PI*j/arms+spin,wide=(j%2?.20:.33)*Math.PI*2/arms,r=reach*(j%2?.84:1);
        g.globalAlpha=k*bright*(j%2?.70:.96);
        g.beginPath();g.moveTo(0,-58);
        g.lineTo(Math.cos(a-wide)*r,-58+Math.sin(a-wide)*r);
        g.lineTo(Math.cos(a+wide)*r,-58+Math.sin(a+wide)*r);
        g.fill();
      }
      const f=clamp((time-LAND+40)/60)*(1-clamp((time-LAND-20)/330)); // 내려앉는 순간의 섬광
      if(f>0){g.globalAlpha=f;g.fillStyle=burst;g.fillRect(-W/2,-O,W,H)}
      const soft=c.imageSmoothingEnabled;
      c.imageSmoothingEnabled=false;
      c.drawImage(glow,-W/2,-O);
      c.imageSmoothingEnabled=soft;
    },
    body(c,time,rise,alpha,y,foot,plate,img){
      const u=time-SWELL,s=swell(time),k=time<SWELL-240?rise:rise*s,wide=time<SWELL-240?1:s;
      // 다 부풀 때까지는 금빛이고, 내려앉으면서 제 색이 드러난다
      const shine=clamp((time-620)/200)*(1-clamp((u-235)/230));
      const put=(im,a,w,v)=>{
        if(a<=0)return;
        c.save();c.globalAlpha=a;c.translate(0,foot+y);c.scale(w,v);c.translate(0,-foot);plate(im);c.restore();
      };
      if(shine>0)for(const [grow,faint] of [[1.10,.16],[1.05,.34]])put(gold,alpha*shine*faint,wide*grow,k*grow);
      put(img,alpha,wide,k);
      put(gold,alpha*shine,wide,k);
    },
    front(pen,time,q,dot,sparkle,Y){
      const after=time-LAND;
      if(after<0)return;
      // 바닥을 울리며 퍼지는 고리
      for(let ring=0;ring<n;ring++){
        const k=clamp((after-ring*120)/560);
        if(k<=0||k>=1)continue;
        const many=72+16*n,fat=[11,8,5];
        for(let row=0;row<3;row++){
          const r=.50+(.56+.12*n)*ease(k)-row*.045;
          pen.globalAlpha=(1-k)**1.2*[1,.75,.45][row];
          for(let j=0;j<many;j++){
            const a=2*Math.PI*(j+row*.5)/many,[x,y]=q(r*Math.cos(a),r*Math.sin(a));
            dot(pen,x-1,y+4,Math.max(2,Math.round(fat[row]*(1-.6*k))),GOLD[(j+row)%4]);
          }
        }
      }
      // 지붕에서 솟아 떨어지는 별
      const stars=[0,26,38,54][n];
      for(let j=0;j<stars;j++){
        const age=(after-(j%5)*26)/1000,life=.70+.05*n+(j%7)*.05;
        if(age<=0||age>=life)continue;
        const side=Math.sin(j*2.4),up=165+26*n+(j*37%9)*12;
        const x=side*(84+20*n)*age*1.5+side*16,y=-Y*.70-up*age+275*age*age;
        const fade=1-clamp((age/life-.6)/.4);
        if(j%3===0)sparkle(x,y,13-Math.round(8*age/life),fade);
        else{pen.globalAlpha=fade;dot(pen,x-2,y-2,j%3===1?8:6,GOLD[j%4]);pen.globalAlpha=fade*.5;dot(pen,x-side*4,y+6,4,GOLD[3])}
      }
      // 마지막 단계의 불꽃
      if(n===3)[[-122,-188,60],[118,-214,230],[-52,-272,420],[142,-128,600],[34,-300,760]].forEach(([x,y,at],b)=>{
        const age=(after-at)/680;
        if(age<=0||age>=1)return;
        const r=62*ease(age),fall=20*age*age;
        for(let j=0;j<36;j++){
          const inner=j%3===0?.55:1,a=2*Math.PI*j/36+b;
          pen.globalAlpha=(1-age)**.7;
          const px=x+Math.cos(a)*r*inner,py=y+Math.sin(a)*r*inner+fall;
          dot(pen,px,py,age<.45?8:5,j%3===0?'#fff8dc':SKY[(b+j%2)%5]);
          if(age>.12){pen.globalAlpha*=.45;dot(pen,x+Math.cos(a)*r*inner*.82,y+Math.sin(a)*r*inner*.82+fall,4,SKY[(b+j%2)%5])}
        }
        if(age<.3){pen.globalAlpha=1-age/.3;dot(pen,x-4,y-4,16,'#fffdf0')}
      });
      pen.globalAlpha=1;
    },
  };
}

let site,dustSprite,sparks,mallet,flash;
// The mallet sheet is 4032 pixels wide. Unpacked during a strike it would hold that frame back.
const tools=shelf({},4);
const load=src=>{const i=new Image();i.src=src;i.decode().catch(()=>{});tools.fetch(i.src);return i};
export function prepareSite(){
  if(!site){
    site=load('img/city/foundation.webp');mallet=load('img/city/hammer.webp');flash=load('img/city/hit.webp');
    setTimeout(()=>{dustSprite??=makeDust();sparks??=makeSparks()},900);
  }
  return site;
}
/** at: 이만큼(ms) 지난 모습부터 시작한다. 미리 그려 볼 때만 쓴다 (rehearsal.js) */
export async function construct({slot,prior,img,level,host,first,cues,quake,at=0}){
  const [wide,tall,foot]=slot.key!=='land' && level>0 ? BIG : [WIDE,TALL,FOOT];
  const canvas=document.createElement('canvas');
  canvas.className='construction';
  const [x,y]=slot.tile.c;
  const place=(el,w,h,f)=>{
    el.style.cssText='position:absolute;pointer-events:none;width:'+w+'px;height:'+h+'px;left:'+(x-w/2)+'px;top:'+(y-f-11)+'px;z-index:'+Math.round(y-105);
  };
  place(canvas,wide,tall,foot);
  dustSprite??=makeDust();sparks??=makeSparks();
  host.appendChild(canvas);
  // As many pixels as this screen shows of one unit. More would only be shrunk again on every frame.
  const shown=canvas.getBoundingClientRect().width/wide*(window.devicePixelRatio||1);
  const sharp=Math.min(SHARP,Math.max(1,Math.ceil(shown*4)/4));
  const pic=im=>tools.get(im?.src)?.image ?? (shown>1.25 && unpacked(im?.src)?.image || shrunk(im?.src)?.image) ?? (im?.naturalWidth ? im : null);
  const crown=wide===WIDE ? null : makeCrown(level,pic(img) ?? img);
  canvas.width=wide*sharp;canvas.height=tall*sharp;
  const c=canvas.getContext('2d');
  if(!c){canvas.remove();return}
  // The dots get a canvas of their own. Two pixels per dot on a sharp screen,
  // one on a small one, so the dots stay even and thin outlines never break up.
  const tool=document.createElement('canvas');
  const fine=(shown*DOT>1.15?2:1)/DOT;
  tool.width=WIDE*fine;tool.height=TALL*fine;
  tool.className='construction-tool';
  place(tool,WIDE,TALL,FOOT);
  const front=tool.getContext('2d');
  front.imageSmoothingEnabled=false;
  host.appendChild(tool);
  const clear=()=>{drop(canvas);drop(tool)};
  const sheets=[[c,sharp,wide,tall,foot],[front,fine,WIDE,TALL,FOOT]];
  const start=performance.now();
  const total=buildMs(level,!!crown),early=cues.lag || 0; // 소리는 이만큼 먼저 내야 망치가 닿을 때 들린다
  let elapsed=at,previous=start,swept=false,hammer=false,lock=false,chord=false;
  // Keep a single watchdog per construction. A throttled WebView can stop
  // delivering animation frames while the game and network timers still run.
  let frame, resume, timer;
  const nextFrame=()=>new Promise(resolve=>{
    resume=resolve;
    frame=requestAnimationFrame(resolve);
  });
  function watchdog(){
    if(!document.getElementById('pauseVeil').hidden){timer=setTimeout(watchdog,2500);return}
    clear();
    cancelAnimationFrame(frame);
    resume?.();
  }
  timer=setTimeout(watchdog,total+1900);
  try{
    while(canvas.isConnected){
      const now=performance.now();
      if(!document.getElementById('pauseVeil').hidden){previous=now;await nextFrame();continue}
      elapsed+=now-previous;previous=now;
      // The mallet's sheet is blank after its last hit. Take it off the screen instead of wiping it every frame.
      if(crown && elapsed>318+1100 && sheets.length>1){sheets.pop();tool.style.display='none'}
      for(const [pen,scale,w,h,f] of sheets){
        pen.setTransform(1,0,0,1,0,0);pen.clearRect(0,0,w*scale,h*scale);
        pen.setTransform(scale,0,0,scale,w/2*scale,f*scale);
      }
      paintSite(c,front,slot,prior,img,site,level,Math.min(total,elapsed),first,crown,pic);
      // Paint first. The first strike anchors the five recorded impacts.
      // Skip obsolete events after a long stall instead of playing a pile-up.
      if(elapsed>=42-early && !swept){
        swept=true;
        if(elapsed<260)cues.fx(canvas,'sweep',1,.72,{painted:true});
      }
      if(elapsed>=318-early && !hammer){
        hammer=true;
        if(elapsed<488)cues.fx(canvas,'hammer',1,.86,{painted:true});
      }
      if(crown && elapsed>=318+SWELL-60-early && !chord){
        chord=true;
        cues.fx(canvas,'landmark',1,.62+.1*level,{painted:true});
      }
      if(elapsed>=(crown?318+LAND:1493)-early && !lock){
        lock=true;
        cues.fx(canvas,crown?'drum':'build',crown?1.12-.08*level:1+.065*level,crown?.9:.62,{painted:true});
        if(crown)quake?.(level);
      }
      if(elapsed>=total)break;
      await nextFrame();
    }
  }finally{clearTimeout(timer);clear();crown?.free()}
}
