// Orthographic overhead artwork. Height here includes the visible roofs and
// courtyards, so keep them low enough to retain their depth in the relief pass.
const gjLayout={
  yangnam:  [304,259,414,'#a3dbca','sea'],
  munmu:    [303,243,416,'#92e5e4','sea'],
  gampo:    [310,304,418,'#9de0ed','sea'],
  yangdong: [312,289,417,'#efbd84','yard'],
  gjexpo:   [193,354,408,'#eff1ff','plaza'],
  grotto:   [297,282,411,'#f5d685','stone'],
  cheom:    [213,315,394,'#f8b4c1','grass'],
  bellgj:   [292,281,402,'#f6ce75','stone'],
  wolji:    [322,269,405,'#ffb75a','sea'],
  hwangri:  [318,311,431,'#f7a5ba','plaza'],
  daereung: [325,253,420,'#fff7e9','grass'],
  bulguk:   [312,303,427,'#ffaba6','yard'],
  gjhall:   [307,249,416,'#efc577','plaza'],
  bomun:    [306,264,418,'#ffa5c3','sea'],
  sillafest:[310,289,419,'#ff9841','plaza'],
  gjrail:   [321,270,429,'#94c99d','stone']
};
function gyeongjuTile(key,level){
  const north=['gampo','yangdong','gjexpo','grotto','bomun','sillafest'].includes(key);
  return illustratedTile(key,level,gjLayout[key],north,gyeongjuScenery,true);
}

function gyeongjuScenery({c,key,tier,w,h,y,sprite,onSurface,wash,bank,line,oval,rnd}){
  // Each added prop has its own contact point, rather than sharing the
  // shadow at the centre. Order back trees before the landmark, then foreground.
  function prop(name,x,foot,width,mirror=false){
    const img=ssArt.get(name),height=width*img.height/img.width;
    onSurface(()=>{
      wash(x+width*.14,foot-8,width*.62,17,'#120f0bc7');
      wash(x+width*.30,foot-3,width*.61,height*.18,'#1a162271');
    });
    sprite(name,x,foot,width,height,mirror);
  }
  function light(x,v,size,color){
    c.save();c.globalCompositeOperation='screen';
    wash(x,v,size,size,color);c.restore();
  }
  const pond=key==='wolji';
  const sea=['yangnam','munmu','gampo'].includes(key);
  onSurface(()=>{
    if(pond){
      // Dark water runs under the palace all the way to the gilt rim.
      const g=c.createLinearGradient(210,334,190,480);
      g.addColorStop(0,'#0b1c1d');g.addColorStop(1,'#0e4a46');
      c.fillStyle=g;c.fillRect(0,0,468,535);
      for(let j=0;j<480;j++){
        const u=62+rnd()*345,v=344+rnd()*150;
        line(u,v,u+rnd()*14,v+.4,'#aad4be32',.4+rnd());
      }
    }else if(sea && tier){
      for(let k=0;k<tier;k++) for(let j=0;j<130;j++){
        const a=rnd()*Math.PI,u=230+(145+k*10)*Math.cos(a),v=333+(89+k*13)*Math.sin(a);
        oval(u+rnd()*9,v+rnd()*11,1+rnd()*6,.6+rnd()*1.6,'#dbfffcbe',-.16);
      }
    }else if(['cheom','daereung','yangdong'].includes(key)){
      c.save();c.lineCap='round';
      const path=new Path2D('M192 480 C178 421 345 444 330 379 S305 325 397 280');
      for(const [size,color] of [[36,'#76522e88'],[32,'#ca985f'],[28,'#f3d393']]){
        c.strokeStyle=color;c.lineWidth=size;c.stroke(path);
      }
      c.restore();
    }
  });
  const rear={
    bulguk:['gjpine',158,294,182],cheom:['gjpine',315,320,139,true],
    wolji:['gjpine',160,282,175],
    daereung:['gjpine',152,299,164],yangdong:['blossomgj',343,310,123,true],
    bellgj:['gjpine',152,305,160],grotto:['gjpine',156,310,164],
    gjexpo:['blossomgj',141,334,131],gampo:['cliff',119,321,122],
    yangnam:['cliff',315,304,128],gjhall:['gjpine',123,304,115],
    bomun:['cliff',310,326,111],sillafest:['flags',110,331,114],gjrail:['pine',112,338,109]
  }[key];
  if(tier&&rear)prop(...rear);
  if(tier>=2 && ['bulguk','cheom','grotto','gjexpo','daereung'].includes(key))
    prop(key==='cheom'?'cosmos':'pine',key==='cheom'?133:352,342,116,true);
  if(key==='munmu' && tier>=1)prop('cliff',121,316,95);
  if(key==='cheom'||key==='gjexpo')onSurface(()=>{
    // Long shadows read against the garden when looking down the open tower.
    wash(301,377,127,55,'#251824b7');
    wash(335,367,71,41,'#291d2b79');
  });
  c.drawImage(djRelief(key,w,h,y),0,0,468,576);
  if(pond)onSurface(()=>{
    for(const x of [185,234,280]){
      wash(x,408,23,75,'#ffa12b55');
      for(let i=0;i<53;i++){
        const v=385+rnd()*90,u=x+(rnd()-.5)*29-(v-397)*.18;
        line(u,v,u+2+rnd()*10,v+.5,i%4?'#f598206c':'#ffdb73c0',.55+rnd()*1.5);
      }
    }
  });
  if(pond && tier>=2)prop('cliff',114,433,112);
  // Small additions behind low buildings were hidden when viewed at game
  // size. Put a second feature on the near bank as the site grows.
  if(tier){
    const near={
      yangnam:['cliff',335,403,74],munmu:['cliff',333,426,84],
      gampo:['cliff',105,412,79],yangdong:['flowers',306,451,78],
      grotto:['pine',345,418,106],bellgj:['bonsai',330,400,84],
      hwangri:['blossomgj',129,410,163],bulguk:['pine',339,425,95]
    }[key];
    if(near)prop(...near);
  }
  if(tier && !sea && !pond && key!=='bomun')bank(323,448,32);
  if(tier>=2){
    const side={
      yangnam:['gjdeck',120,421,95],munmu:['sail',357,319,88],
      gampo:['gjboat',112,439,95],yangdong:['cosmos',114,434,113],
      gjexpo:['fountain',111,424,103],grotto:['lanternStone',117,413,78],
      cheom:['cosmos',114,439,128],bellgj:['flowers',117,417,110],
      wolji:['gjlamp',108,418,72],hwangri:['gjcafe',116,432,108],
      daereung:['flowers',120,428,100],bulguk:['gjlamp',109,421,75],
      gjhall:['flowers',124,421,94],bomun:['lotusca',115,422,85],
      sillafest:['flags',334,371,96],gjrail:['bench',126,430,93]
    }[key];
    prop(...side);
  }
  if(tier===3){
    const end={
      yangnam:['sail',295,457,85],munmu:['gjboat',138,441,100],
      gampo:['gjdeck',320,464,93],yangdong:['gjpine',308,455,114,true],
      gjexpo:['flags',326,442,101],grotto:['gjlamp',324,448,72],
      cheom:['cosmos',309,471,145,true],bellgj:['gjcrown',316,449,116],
      wolji:['cliff',320,466,79],hwangri:['blossomgj',292,453,145,true],
      daereung:['springseat',322,456,117],bulguk:['dabo',325,450,119]
    }[key];
    prop(...end);
    if(['bulguk','hwangri','cheom'].includes(key))prop('gjsteps',key==='bulguk'?236:204,488,76);
    if(pond)onSurface(()=>{
      for(const [x,v] of [[242,441],[274,422],[294,445],[258,456]]){
        oval(x,v+3,14,7,'#06212a');oval(x,v,14,7,'#549870');
        for(let i=-2;i<=2;i++)oval(x+i*2,v-5,2,6,i%2?'#ffc9c4':'#fc86aa',i*.45);
        oval(x,v-6,2,2,'#ffda63');
      }
    });
    if(key==='wolji'||key==='hwangri')for(const x of [139,241,314])light(x,318,56,'#ff922ba3');
    if(key==='gjexpo')for(const x of [150,304])light(x,321,59,'#7cd5ffd5');
    if(key==='cheom')for(const [x,v] of [[155,179],[330,221],[113,237]]){
      light(x,v,22,'#fffab9d8');line(x-7,v,x+7,v,'#fff8bd',2);line(x,v-9,x,v+9,'white',2);
    }
    if(key==='munmu'){
      // Paint dawn onto the waves, never into the transparent margin.
      onSurface(()=>{
        light(248,367,108,'#ffa33d9c');
        for(let i=0;i<80;i++){
          const x=204+rnd()*68,v=351+rnd()*91;
          line(x,v,x+rnd()*17,v+1,'#ffda8caf',1.3);
        }
      });
    }
    if(key==='grotto')light(246,252,88,'#ffc56c9c');
    if(key==='gampo')light(302,144,32,'#ffc461');
  }
}

// The void in the glass facade is the landmark. Use nine measured roof
// courses rather than letting detail disappear into a solid blue tower.
function gyeongjuTower(){
  const raw=ssArt.get('gjexpo'), out=document.createElement('canvas');
  out.width=raw.width;out.height=raw.height;
  const c=out.getContext('2d');
  c.drawImage(raw,0,0);
  c.scale(raw.width/211,raw.height/411);
  c.save();c.transform(1,-.1,0,1,0,9);
  const facade=c.createLinearGradient(0,39,0,363);
  for(const [stop,col] of [[0,'#346896'],[.48,'#6898bd'],[.8,'#85a0b5'],[1,'#e5b992']])
    facade.addColorStop(stop,col);
  c.fillStyle=facade;c.fillRect(17,41,145,311);
  for(let x=17;x<=161;x+=8){
    c.fillStyle=x%3?'#18416662':'#f0e0da75';c.fillRect(x,41,1.3,311);
  }
  for(let y=42;y<=350;y+=11){
    c.fillStyle='#1f3c5b83';c.fillRect(17,y,145,1);
  }
  const shape=new Path2D();
  shape.moveTo(88,45);
  for(let side of [1,-1]){
    const half=new Path2D();
    half.moveTo(88,45);half.lineTo(88+side*5,72);
    for(let i=0;i<9;i++){
      const w=36+i*3.7,y=82+i*28;
      half.quadraticCurveTo(88+side*w*.72,y+4,88+side*w,y);
      half.lineTo(88+side*w*.64,y+13);
      half.lineTo(88+side*w*.64,y+21);
    }
    half.lineTo(88+side*44,351);half.lineTo(88,351);half.closePath();
    shape.addPath(half);
  }
  c.lineWidth=4;c.strokeStyle='#ffe5b3';c.stroke(shape);
  c.lineWidth=2.6;c.strokeStyle='#422b25';c.stroke(shape);
  c.globalCompositeOperation='destination-out';c.fillStyle='#000';
  c.fill(shape);c.fillRect(86,73,4,277);
  c.restore();
  ssArt.set('gjexpo',out);
}
