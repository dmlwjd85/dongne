// One small transparent canvas replaces the active model during construction.
// All coordinates are local to the top of the button. The live board stays cached.
const clamp=x=>Math.min(1,Math.max(0,x));
const ease=x=>1-(1-clamp(x))**3;
const beats=[0,170,490,665,838]; // hammer.mp3 onsets, ms
// Pre-rendered 3D frames, cut to a pixel grid by scripts/diorama/hammer.py.
// The butt of the handle stays put in every cell. FACE is where frame 0 touches the work.
// One cell is 144 board units wide. DOT is the width of a dot in those units.
const CELL=288,DOT=144/CELL,SWING=14,FACE=[102,243],HIT=96/DOT,FLASH=7;
const WIDE=280,TALL=360,SHARP=2; // CSS size, canvas pixels per unit behind the mallet
// c holds the plinth, the building and the dust. front holds everything made of dots.
function paintSite(c,front,slot,prior,img,site,level,t,first){
  const {tile,m}=slot;
  const w=tile.w,h=tile.d;
  const time=t-318;
  const done=clamp((time-838)/480);
  const Y=level===1?66:level===2?99:138;
  const q=(a,b,z=0)=>[a*tile.u[0]+b*tile.v[0],a*tile.u[1]+b*tile.v[1]-z];
  const snap=n=>Math.round(n/DOT)*DOT;
  const dot=(pen,x,y,n,k)=>{pen.fillStyle=k;pen.fillRect(snap(x),snap(y),n*DOT,n*DOT)};
  // Whole cells only, on whole dots, never rotated or smoothed.
  const cell=(sheet,size,n,x,y,alpha)=>{
    if(!sheet?.naturalWidth || alpha<=0)return;
    front.globalAlpha=Math.min(1,alpha);
    front.drawImage(sheet,n*size,0,size,size,snap(x),snap(y),size*DOT,size*DOT);
    front.globalAlpha=1;
  };
  const plate=(image,y=0)=>{
    c.save();c.translate(0,y);c.transform(m.a,m.b,m.c,m.d,m.e-tile.c[0],m.f-tile.c[1]);
    c.drawImage(image,0,0,13,16);c.restore();
  };
  const sparkle=(x,y,r,alpha)=>{
    front.globalAlpha=alpha;
    for(let n=0;n<=r;n++){
      const thick=n<r*.4?1:0; // a plump middle, then arms one dot wide
      for(const [i,j] of n?[[n,0],[-n,0],[0,n],[0,-n]]:[[0,0]])
        dot(front,x+(i-thick)*DOT,y+(j-thick)*DOT,1+2*thick,n>r*.7?'#ffc65c':'#fff8dc');
    }
    front.globalAlpha=1;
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
  if(t<262){
    slab(prior,1-.53*sink,1-clamp((sink-.48)/.5),first?11:0);
  }else if(emerge<.4 && site.naturalWidth)plate(site);
  if(emerge>0){
    // Let the roof emerge first. Finish with a short spring and a firm landing.
    const k=emerge*emerge*(3-2*emerge);
    const pop=Math.sin(Math.PI*clamp((time-830)/345));
    slab(img,.38+.62*k+.045*pop,clamp(emerge*2.5),-pop*5+kick*1.8);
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
  if(done>0)for(let i=0;i<11;i++){
    const a=2*Math.PI*i/11;
    sparkle((.41+done*.16)*w*Math.cos(a),-Y*.39+(.41+done*.14)*h*Math.sin(a),Math.round(Math.sin(done*Math.PI)*(9+i%5*1.5)),Math.sin(done*Math.PI));
  }
}

// Bake the lit, scalloped edge once. No per-frame blur or full-screen filter.
function makeDust(){
  const sprite=document.createElement('canvas');
  sprite.width=sprite.height=160;
  const pen=sprite.getContext('2d');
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
let site,dustSprite,mallet,flash;
const load=src=>{const i=new Image();i.src=src;i.decode().catch(()=>{});return i};
export function prepareSite(){
  if(!site){site=load('img/city/foundation.webp');mallet=load('img/city/hammer.webp');flash=load('img/city/hit.webp')}
  return site;
}
export async function construct({slot,prior,img,level,host,first,cues}){
  const canvas=document.createElement('canvas');
  canvas.width=WIDE*SHARP;canvas.height=TALL*SHARP;
  canvas.className='construction';
  const [x,y]=slot.tile.c;
  canvas.style.cssText='position:absolute;pointer-events:none;width:'+WIDE+'px;height:'+TALL+'px;left:'+(x-WIDE/2)+'px;top:'+(y-251)+'px;z-index:'+Math.round(y-105);
  const c=canvas.getContext('2d');
  if(!c)return;
  dustSprite??=makeDust();
  host.appendChild(canvas);
  // The dots get a canvas of their own. Two pixels per dot on a sharp screen,
  // one on a small one, so the dots stay even and thin outlines never break up.
  const tool=document.createElement('canvas');
  const shown=canvas.getBoundingClientRect().width/WIDE*(window.devicePixelRatio||1);
  const fine=(shown*DOT>1.15?2:1)/DOT;
  tool.width=WIDE*fine;tool.height=TALL*fine;
  tool.className='construction-tool';
  tool.style.cssText=canvas.style.cssText;
  const front=tool.getContext('2d');
  front.imageSmoothingEnabled=false;
  host.appendChild(tool);
  const clear=()=>{canvas.remove();tool.remove()};
  const start=performance.now();
  let elapsed=0,previous=start,swept=false,hammer=false,lock=false;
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
  timer=setTimeout(watchdog,3500);
  try{
    while(canvas.isConnected){
      const now=performance.now();
      if(!document.getElementById('pauseVeil').hidden){previous=now;await nextFrame();continue}
      elapsed+=now-previous;previous=now;
      for(const [pen,scale] of [[c,SHARP],[front,fine]]){
        pen.setTransform(1,0,0,1,0,0);pen.clearRect(0,0,WIDE*scale,TALL*scale);
        pen.setTransform(scale,0,0,scale,WIDE/2*scale,240*scale);
      }
      paintSite(c,front,slot,prior,img,site,level,Math.min(1636,elapsed),first);
      // Paint first. The first strike anchors the five recorded impacts.
      // Skip obsolete events after a long stall instead of playing a pile-up.
      if(elapsed>=42 && !swept){
        swept=true;
        if(elapsed<260)cues.fx(canvas,'sweep',1,.72,{painted:true});
      }
      if(elapsed>=318 && !hammer){
        hammer=true;
        if(elapsed<488)cues.fx(canvas,'hammer',1,.86,{painted:true});
      }
      if(elapsed>=1493 && !lock){
        lock=true;
        cues.fx(canvas,'build',1+.065*level,.62,{painted:true});
      }
      if(elapsed>=1636)break;
      await nextFrame();
    }
  }finally{clearTimeout(timer);clear()}
}
