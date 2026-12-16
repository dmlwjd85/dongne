// One small transparent canvas replaces the active model during construction.
// All coordinates are local to the top of the button. The live board stays cached.
const clamp=x=>Math.min(1,Math.max(0,x));
const ease=x=>1-(1-clamp(x))**3;
const beats=[0,170,490,665,838]; // hammer.mp3 onsets, ms
const gold='#ffc65c',ink='#252d3a',cream='#fff3bd',timber='#94562e';
function paintSite(c,slot,prior,img,site,level,t,first){
  const {tile,m}=slot;
  const w=tile.w,h=tile.d;
  const time=t-318;
  const done=clamp((time-838)/480);
  const Y=level===1?66:level===2?99:138;
  const q=(a,b,z=0)=>[a*tile.u[0]+b*tile.v[0],a*tile.u[1]+b*tile.v[1]-z];
  const line=(a,b,color,width)=>{
    c.beginPath();c.moveTo(...a);c.lineTo(...b);c.strokeStyle=color;c.lineWidth=width;c.stroke();
  };
  const disk=(x,y,r,k)=>{c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=k;c.fill()};
  const plate=(image,y=0)=>{
    c.save();c.translate(0,y);c.transform(m.a,m.b,m.c,m.d,m.e-tile.c[0],m.f-tile.c[1]);
    c.drawImage(image,0,0,13,16);c.restore();
  };
  const rect=(x,y,a,b,r,k,edge)=>{
    c.beginPath();c.roundRect(x,y,a,b,r);c.fillStyle=k;c.fill();
    if(edge){c.lineWidth=1.8;c.strokeStyle=edge;c.stroke()}
  };
  const sparkle=(x,y,r,angle)=>{
    c.save();c.translate(x,y);c.rotate(angle);
    c.beginPath();c.moveTo(-r,0);c.quadraticCurveTo(0,0,0,-1.5*r);
    c.quadraticCurveTo(0,0,r,0);c.quadraticCurveTo(0,0,0,1.5*r);
    c.quadraticCurveTo(0,0,-r,0);c.fillStyle=cream;c.fill();c.restore();
  };
  c.lineJoin='round';c.lineCap='round';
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
  // Forged hammer. The head follows an arc about the handle instead of spinning in place.
  if(time>=-150 && time<1040){
    let next=beats.findIndex(v=>v>time);
    if(next<0)next=5;
    const prev=next?beats[next-1]:-150;
    const f=clamp((time-prev)/((beats[next]??1040)-prev));
    const rise=next===0?1-f:next===5?f:Math.sin(f*Math.PI);
    const u=n=>[-.21,.2,-.12,.14,-.01][Math.max(0,Math.min(n,4))];
    const at=q(u(next-1)+(u(next)-u(next-1))*ease(f),.12,lift+9);
    c.save();c.globalAlpha=glimpse*.98;
    c.translate(at[0]+30,at[1]-17);
    c.rotate(.94*rise);
    c.translate(-30,17);
    c.rotate(-.48);
    rect(-3,-15,57,9,3,timber,ink);rect(-1,-14,52,2,1,'#f2b965');
    rect(31,-16,25,11,3,ink,'#765227');
    for(let n=0;n<4;n++)line([34+n*6,-15],[32+n*6,-7],gold,1.6);
    const metal=c.createLinearGradient(-12,0,11,0);
    ['#765026','#ffeba0','#cf8627','#fff6cf'].forEach((v,i)=>metal.addColorStop(i/3,v));
    rect(-11,-34,22,39,4,metal,ink);
    for(const y of [-35,-4])rect(-13,y,26,8,2,ink,gold);
    disk(0,-15,5,ink);disk(0,-15,2.6,gold);c.restore();
  }
  // A second bank passes in front. Only brief openings reveal the striking head.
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
      disk(x,y,1.1+.56*(j%4),j%3?'#b18b60':'#fff5d3');
    }
    c.restore();
  }
  for(let j=0;j<beats.length;j++){
    const k=(time-beats[j])/265;
    if(k<0||k>1)continue;
    const [u,v]=q([-.21,.2,-.12,.14,-.01][j],.12,top[j]);
    c.globalAlpha=(1-k)*.8;
    for(let a=0;a<8;a++){
      const angle=a*2.4,r=(j===4?71:39)*ease(k)*(.55+a%4*.15);
      const pos=d=>[u+d*Math.cos(angle),v+d*Math.sin(angle)+k*k*23];
      line(pos(r),pos(r+9*(1-k)),a%2?cream:gold,2.6*(1-k)+.7);
    }
    c.globalAlpha=1;
  }
  if(done>0)for(let i=0;i<11;i++){
    const a=2*Math.PI*i/11;
    sparkle((.41+done*.16)*w*Math.cos(a),-Y*.39+(.41+done*.14)*h*Math.sin(a),Math.sin(done*Math.PI)*(5+i%4),done*.7);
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
let site,dustSprite;
export function prepareSite(){
  if(!site){site=new Image();site.src='img/city/foundation.webp';site.decode().catch(()=>{})}
  return site;
}
export async function construct({slot,prior,img,level,host,first,cues}){
  const canvas=document.createElement('canvas');
  canvas.width=560;canvas.height=640;
  canvas.className='construction';
  const [x,y]=slot.tile.c;
  canvas.style.cssText='position:absolute;pointer-events:none;width:280px;height:320px;left:'+(x-140)+'px;top:'+(y-211)+'px;z-index:'+Math.round(y-105);
  const c=canvas.getContext('2d');
  if(!c)return;
  dustSprite??=makeDust();
  host.appendChild(canvas);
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
    canvas.remove();
    cancelAnimationFrame(frame);
    resume?.();
  }
  timer=setTimeout(watchdog,3500);
  try{
    while(canvas.isConnected){
      const now=performance.now();
      if(!document.getElementById('pauseVeil').hidden){previous=now;await nextFrame();continue}
      elapsed+=now-previous;previous=now;
      c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,560,640);
      c.setTransform(2,0,0,2,280,400);
      paintSite(c,slot,prior,img,site,level,Math.min(1636,elapsed),first);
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
  }finally{clearTimeout(timer);canvas.remove()}
}
