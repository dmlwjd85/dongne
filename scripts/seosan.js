// Offline miniatures. Same projection and plinth as the other illustrated boards.
const ssSites=new Set(['elephant','samgilpo','palbong','ganwol','haemi','birdland','smile','gaesim','bowon','pasture','daffodil','dongbu']);
const ssRock=0x8a7963, ssRose=0xdd977e;
function ssPetals(x,z,w,d,n,k){
  for(let j=0;j<n;j++){
    const a=x+w*(random()-.5),b=z+d*(random()-.5),y=.2+.26*random();
    ball(a,.15,b,.15,y*.68,.13,j%3?lime:moss);
    ball(a,y,b,.135,.108,.132,j%4?k:cream);
    ball(a,y+.067,b+.058,.064,.058,.06,0xc58927);
  }
}
function seosanCorner(id){
  if(id===0){
    box(-.32,1.57,-1.88,6.63,3.14,2.1,ivory);
    for(let j=0;j<3;j++){
      windows(-.32,.55+1.03*j,-.81,10,.61,.72);
      box(-.29,1.01+j*1.03,-1.92,6.8,.14,2.49,stone);
    }
    box(-.32,3.26,-1.91,6.42,.24,2.06,slate);
    box(-.6,3.61,-1.88,2.78,.67,1.46,ivory);
    for(let j=0;j<3;j++)for(let a of sides){
      box(a*(.68+j*.62),1.12,1.37,.59,2.02,.21,red);
      for(let i=0;i<3;i++)box(a*(.68+j*.62),.56+i*.51,1.52,.55,.086,.067,bronze);
    }
    for(let x of [-2.19,-.75,.75,2.19])pole([x,0,1.86],[x,2.24,1.86],.124,red);
    box(0,2.27,1.4,5,.38,1.48,teal);
    roof(0,2.52,1.38,5.87,2.34,ink,1.05);
    box(0,2.32,2.26,1.7,.44,.14,slate);
    for(let j=-1;j<2;j++)box(j*.42,2.32,2.35,.22,.23,.06,cream);
    paving(0,2.25,2.52,.46);pine(3.37,.15,1.12);startFlag();
    for(let a of sides)borderPlants(a*2.88,3.62,.84,pink);
  }else if(id===1){
    inlet(-4.6,10,0x367986);
    for(let j=0;j<17;j++){
      const t=j*PI*2/17,x=2.66*Math.sin(t),z=1.88*Math.cos(t);
      pebble(x,z,.98,.96+random()*.66,slate);
      ball(1.33*x,.11,1.56*z,.54,.074,.28,0xe0ece6);
    }
    ball(0,.46,.03,2.95,1.04,2.31,ssRock);pine(-1.32,-1.13,1.39,jade,1.05);
    pine(1.27,-1.44,.9,moss,.87);
    const fog=0xbdbcb1;
    ball(.59,1.54,.99,1.75,.69,.88,fog);
    for(let i=0;i<19;i++)ball(-.3+random()*2.1,1.49+random()*.36,1.74,.092,.077,.072,slate);
    for(let a of sides)ball(2.29,1.55,.96+a*.34,.68,.19,.27,slate).rotation.y=-a*.49;
    ball(-.77,2.09,1.25,.79,.83,.83,fog);
    for(let a of sides){
      ball(-.77+.37*a,2.24,1.95,.14,.16,.1,ink);
      ball(-.81+.37*a,2.31,2.03,.043,.057,.042,white);
      ball(-.77+a*.19,1.98,2.07,.28,.22,.19,ivory);
      for(let j=0;j<3;j++)pole([-.77+a*.29,2.04-j*.1,2.14],[-.77+a*.85,2.04-j*.14,2.23],.016,slate);
    }
    ball(-.77,2.12,2.23,.14,.1,.14,ink);
    boat(2.34,3.61);
  }else if(id===2){
    garland();
    for(let j=0;j<16;j++){
      const t=j*PI/15;
      shrub(2.69*Math.cos(t),.12,.62,j%2?jade:green,2.98*Math.sin(t)+.41);
    }
    for(let j=0;j<11;j++){
      const t=j*PI/10,x=2.71*Math.cos(t),y=.62+3.08*Math.sin(t);
      for(let i=0;i<18;i++){
        const a=i*PI/9;
        ball(x+.38*Math.cos(a),y+.38*Math.sin(a),.67,.29,.116,.22,[0xe7a72c,ssRose,cream][j%3]).rotation.z=a;
      }
      ball(x,y,.81,.25,.25,.19,0xb46027);
    }
    paving(.06,1.03,1.47,.92);
    for(let a of sides){
      for(let i=0;i<3;i++)flower(a*(1.61+i*.69),2.43,i%2?pink:gold);
      ssPetals(a*2.45,3.55,2.4,1.13,38,a>0?ssRose:gold);
      lamp(a*3.57,1.26,1.43);
    }
  }else{
    inlet(-1.19,7.1,0x357889);
    pyeongtaek('port',3);
    for(let i=0;i<5;i++)box(-3.33+i*1.38,.3,-3.62,1.34,.59,.78,[brick,gold,indigo,teal,brick][i]);
    boat(-1.66,3.19);
    for(let j=0;j<4;j++)pole([2+j*.49,.34,3.28],[2+j*.49,.65,3.28],.16,gold);
  }
}

// Art, light, terrain and a single shared 3D plinth are flattened offline.
// Keep the same camera, image extents and contact point in the tablet compositor.
const ssArt=new Map(), ssBases=new Map();
async function loadSeosan(sources){
  for(const [name,src] of Object.entries(sources)){
    const image=new Image();image.src=src;await image.decode();ssArt.set(name,image);
  }
  for(const level of [-1,0,1,2,3]){
    const image=new Image();
    image.src=bake(1,level,0,()=>{},true,false);
    await image.decode();ssBases.set(level,image);
  }
}

// Width, height, ground contact, vegetation accent, foreground path.
// Leave room above the four north-edge silhouettes for the fixed name rail.
const ssLayout={
  haemi:    [340,282,437,'#db8545','stone'],
  gaesim:   [328,340,419,'#ffb6c6','stone'],
  smile:    [304,327,413,'#cf6475','wood'],
  bowon:    [312,353,423,'#f1c778','stone'],
  elephant: [325,324,407,'#fff','sea'],
  ganwol:   [319,251,436,'#fff','sea'],
  samgilpo: [324,361,409,'#fff','sea'],
  palbong:  [312,261,439,'#ea8742','wood'],
  birdland: [285,245,440,'#f5e2ad','wood'],
  pasture:  [329,318,417,'#fff8cb','grass'],
  daffodil: [331,326,413,'#ffce2e','stone'],
  dongbu:   [320,331,422,'#ea6449','plaza']
};

// The illustrated boards use the shared inlay. Preserve the older Seosan bake for classic previews.
function illustratedTile(key,level,[width,height,foot,bloom,ground],north,draw,inlaid=false,paths=true){

  if(level<0 && inlaid)return printedFace(key,ground);
  const water=ground==='sea'||ground==='beach', tier=Math.max(0,level);
  const canvas=document.createElement('canvas');
  canvas.width=936;canvas.height=1152;
  const c=canvas.getContext('2d');
  c.scale(2,2);
  c.imageSmoothingQuality='high';
  // Rise along the vertical axis. The base, facade and contact shadow move
  // together, with the lower edge of the pedestal still seated on the rail.
  const site = !['hanok','apt','skyline','plot','foundation','hall','lake','midnight','station','cityhall','bam','fireworks','rail','cach','cheonho','danceca','railca','gjhall','bomun','sillafest','gjrail'].includes(key);
  const lift = inlaid && site && level>=0 ? 18+level*4 : 0;
  c.translate(0,-lift);
  if(inlaid)drawPlinth(c,level,lift);
  else c.drawImage(ssBases.get(level),0,0,468,576);
  // Same seeded ground across upgrades to avoid a jump while the dust settles.
  let state=key.charCodeAt(1)*83+key.length;
  const rnd=()=>((state=Math.imul(1664525,state)+1013904223>>>0)/4294967296);
  function oval(x,y,w,h,color,theta=0){
    c.fillStyle=color;c.beginPath();c.ellipse(x,y,w,h,theta,0,2*Math.PI);c.fill();
  }
  function wash(x,y,w,h,color){
    c.save();c.translate(x,y);c.scale(w,h);
    const g=c.createRadialGradient(0,0,0,0,0,1);
    g.addColorStop(0,color);g.addColorStop(1,'transparent');
    oval(0,0,1,1,g);c.restore();
  }
  function line(x,y,u,v,color,w){
    c.strokeStyle=color;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke();
  }
  function sprite(name,x,y,w,h,mirror=false){
    c.save();c.translate(x,y);if(mirror)c.scale(-1,1);
    c.drawImage(ssArt.get(name),-w/2,-h,w,h);
    c.restore();
  }
  // Local coordinates of the top surface of buttonBase, in final sprite pixels.
  function clipSurface(){
    c.translate(234,343);c.rotate(Math.atan(.21));
    c.beginPath();c.roundRect(-158,-127,316,254,28);c.clip();
  }
  c.save();clipSurface();
  if(inlaid)pave({c,ground,key,rnd,line,oval,wash,paths});
  else{
    const gradient=c.createLinearGradient(-145,-100,110,128);
    const colors=water?['#205566','#308f8d','#80c0ac','#317380']:
      ground==='plaza'?['#735445','#ae8465','#d3ad82','#88684f']:
      ['#546036','#919640','#abb958','#67783c'];
    colors.forEach((v,i)=>gradient.addColorStop(i/3,v));
    c.fillStyle=gradient;c.fillRect(-160,-130,320,260);
    for(let n=0;n<380;n++){
      const x=rnd()*320-160,y=rnd()*260-130;
      wash(x,y,9+rnd()*29,5+rnd()*17,n%2?'#1f22152b':'#ffe69229');
    }
    for(let n=0;n<4300;n++){
      const x=rnd()*320-160,y=rnd()*260-130;
      if(water)oval(x,y,rnd()*6,.2+rnd()*.7,n%3?'#c9fff339':'#10425943',-.25);
      else line(x,y,x+rnd()*3-1,y-rnd()*4,n%2?'#ffd87244':'#22281730',.5+rnd());
    }
    if(!water&&ground!=='grass'){
      const wood=ground==='wood',plaza=ground==='plaza';
      for(let j=0;j<12;j++){
        const y=24+j*10,x=(key==='gaesim'?-13:11)-(j-5)*.9;
        const count=wood?1:plaza?13:3;
        const w=wood?57:plaza?28:22+j*.5;
        for(let k=0;k<count;k++){
          const u=x+(k-count*.5)*w+(plaza?j%2*11:0);
          c.fillStyle='#5e4636';c.fillRect(u,y,w,10);
          c.fillStyle=(wood?['#9e6440','#bc7e52','#9f6845']:['#cfb38c','#ddc59f','#b9a486'])[Math.floor(rnd()*3)];
          c.fillRect(u+.6,y+.5,w-1.3,8.6);line(u+1,y+1,u+w-2,y+1,'#fff2cb98',1.2);
        }
      }
    }
  }
  c.restore();
  // Project soft occlusion underneath each illustration, not around the sky.
  const scale=(north?[.91,.94,.955,.97,.985]:[.88,.93,.96,1,1.035])[level+1];
  const y=foot+(water?6:14)+(level<0?3:0),w=width*scale;
  const h=Math.min(height*scale*(level<0?.92:1),y-lift-14);
  function onSurface(paint){
    c.save();
    const transform=c.getTransform();
    clipSurface();
    c.setTransform(transform);
    paint();
    c.restore();
  }
  function contact(){
    wash(245,y-54,w*.54,70,water?'#083237b0':'#110f0866');
    wash(243,y-18,w*.43,27,water?'#083237c8':'#31240c4c');
    if(water){
      for(let i=0;i<240;i++){
        const a=Math.PI*rnd(),r=rnd()*19;
        oval(235+(w*.43+r)*Math.cos(a),y-57+(59+r)*Math.sin(a),1+rnd()*5,.5+rnd()*1.1,'#ebfff48a',-.21);
      }
    }
  }
  if(key!=='plot'&&key!=='foundation'){
    if(inlaid)onSurface(contact);
    else contact();
  }
  // Ground-level details on the near edge. Keep the entrance and the relief clear.
  function bank(x,y,size){
    wash(x+6,y+5,size*1.2,size*.49,'#1a1c08be');
    for(let i=0;i<380;i++){
      const a=rnd()*PI*2,r=Math.sqrt(rnd()),u=x+size*r*Math.cos(a),v=y+size*.31*r*Math.sin(a);
      const d=2+rnd()*4;
      oval(u,v,d,d*.72,['#334b24','#557322','#869536','#b2b547'][i%4],a);
      if(i%6===0){
        const k=2+rnd()*1.8;
        oval(u,v-3,k,k*.85,'#7b4625');
        oval(u,v-4,k,k*.8,i%12?bloom:'#fff5ca');
        oval(u,v-4,k*.37,k*.34,'#e2a33d');
      }
    }
  }
  function lantern(x,y){
    wash(x+4,y,24,7,'#321612bd');
    sprite('lantern',x,y,55,63);
    wash(x,y-35,28,27,'#ffc64490');
  }
  draw({c,onSurface,key,tier,level,north,water,y,w,h,sprite,wash,oval,line,bank,lantern,rnd});
  if(!inlaid)return canvas.toDataURL('image/png');
  const final=document.createElement('canvas');
  final.width=468;final.height=576;
  const output=final.getContext('2d');
  output.imageSmoothingQuality='high';
  output.drawImage(canvas,0,0,468,576);
  return final.toDataURL('image/webp',.93);
}

function seosanTile(key,level){
  const north=['haemi','palbong','birdland','ganwol'].includes(key);
  return illustratedTile(key,level,ssLayout[key],north,seosanScenery);
}

function seosanScenery({c,key,tier,north,water,y,w,h,sprite,wash,oval,line,bank,lantern,rnd}){
  if(tier>=1&&!water&&key!=='dongbu'){
    const left=key!=='bowon'&&key!=='gaesim'&&key!=='birdland';
    sprite('pine',left?125:352,(left?314:338)+(north?15:0),139,north?106:141,!left);
  }
  if(tier>=2&&['haemi','gaesim','smile','palbong','bowon'].includes(key)){
    sprite('pine',key==='bowon'||key==='gaesim'?123:346,north?318:304,139,north?104:140,true);
  }
  sprite(key,234,y,w,h);
  if(!water){
    const flowers=key==='gaesim'||key==='daffodil'||key==='pasture';
    if(key!=='dongbu'){
      bank(146,422,31);bank(292,452,32);
    }
    if(tier>=1){
      sprite(flowers?'flowers':'cliff',108,435,99,74);
      sprite(flowers?'flowers':'cliff',323,467,92,69,true);
    }
    if(tier>=2){
      const garden=['palbong','smile','bowon','haemi'].includes(key);
      sprite(garden?'pavilion':flowers?'pine':'flowers',109,418,111,107);
      sprite('flowers',121,444,98,63);
    }
    if(tier===3){
      sprite(flowers?'flowers':'pine',328,450,116,99,true);
      sprite('flowers',312,477,117,67,true);
      lantern(159,443);lantern(269,464);
    }
  }else{
    // Tidal causeway at Ganwolam. Elsewhere the foreground stays open water.
    if(tier>=1&&key==='ganwol'){
      for(let i=0;i<68;i++){
        const x=185+i*.35+rnd()*34,y=401+i*.88;
        oval(x,y,6,3.5,'#234747');oval(x-1,y-2,5,3,i%2?'#bfa889':'#887557');
      }
    }
    if(tier>=1){
      sprite('cliff',109,401,124,96);
      if(key!=='samgilpo')sprite('cliff',337,433,85,61,true);
      for(let i=0;i<3+tier;i++){
        const x=286+i*21,y=(key==='ganwol'?245:141)+Math.sin(i*1.2)*23-i*3;
        const d=9+i%3*3;
        c.beginPath();c.moveTo(x-d,y-5);c.quadraticCurveTo(x-2,y-5,x,y+1);c.quadraticCurveTo(x+3,y-6,x+d,y-6);
        c.strokeStyle='#634c36';c.lineWidth=4;c.stroke();
        c.strokeStyle='#fffae2';c.lineWidth=2.6;c.stroke();
      }
    }
    if(tier>=2){
      // Timber observation walk, with brass-capped pilings.
      c.save();c.translate(88,405);c.rotate(.208);
      for(let j=0;j<12;j++){
        c.fillStyle=j%3?'#9c6141':'#734431';c.fillRect(j*8,-13,8,28);
        line(j*8,-13,j*8,12,'#e2a96d',1);
        line(j*8,11,j*8+8,11,'#3c2b21',3);
      }
      for(let j=0;j<5;j++){
        const u=24*j;line(u,14,u,-10,'#472e1c',5);oval(u,-10,3,2,'#ffd172');
      }
      line(0,-6,96,-6,'#dd9050',2);line(0,3,96,3,'#543820',2);c.restore();
    }
    if(tier===3){
      sprite('pavilion',119,413,102,97);lantern(167,432);
      wash(302,456,55,17,'#143737cf');
      sprite('sail',300,478,118,97);
    }
  }
}
