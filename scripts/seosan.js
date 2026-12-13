// Offline miniatures. Same projection and plinth as the other illustrated boards.
const ssSites=new Set(['elephant','samgilpo','palbong','ganwol','haemi','birdland','smile','gaesim','bowon','pasture','daffodil','dongbu']);
const ssRock=0x8a7963, ssRose=0xdd977e, ssPale=0xf7cfab;
function ssFlag(x,z,h,k){
  pole([x,0,z],[x,h,z],.052,bronze);
  for(let i=0;i<7;i++)box(x+.06+i*.12,h-.45, z+Math.sin(i*.87)*.1,.14,.85,.09,k);
  ball(x,h+.09,z,.1,.1,.1,gold);
}
function ssBlossom(x,z,s){
  tree(x,z,s,0xc58384);
  for(let j=0;j<17;j++){
    const t=j*2.4;
    ball(x+s*.78*Math.sin(t),s*(1.86+.38*Math.cos(3*t)),z+s*.72*Math.cos(t),s*.44,s*.34,s*.4,j%3?0xe6a5a1:0xffdfcc);
  }
}
function ssPetals(x,z,w,d,n,k){
  for(let j=0;j<n;j++){
    const a=x+w*(random()-.5),b=z+d*(random()-.5),y=.2+.26*random();
    ball(a,.15,b,.15,y*.68,.13,j%3?lime:moss);
    ball(a,y,b,.135,.108,.132,j%4?k:cream);
    ball(a,y+.067,b+.058,.064,.058,.06,0xc58927);
  }
}
function ssCattle(x,z,s){
  const fur=0xa35128;
  function body(a,b,c,r,h,d,k){return ball(x+s*a,s*b,z+s*c,r*s,h*s,d*s,k)}
  body(.12,1.15,0,1.05,.62,.51,fur);
  body(-.83,1.41,.25,.55,.53,.51,0xba6936);
  body(-1.02,1.22,.67,.42,.24,.23,ssPale);
  for(let a of sides){
    body(-1.01+a*.18,1.25,.86,.053,.05,.03,ink);
    body(-.88+a*.27,1.56,.641,.053,.057,.05,ink);
    body(-.81+a*.52,1.67,.28,.27,.115,.14,fur).rotation.z=a*.34;
    pole([x+(-.83+a*.3)*s,s*1.71,z+.24*s],[x+(-.83+a*.46)*s,s*2.03,z+.21*s],.11*s,cream,.013*s);
    for(let j of sides){
      const u=x+(.19+.66*a)*s,v=z+j*.235*s;
      pole([u,.12*s,v],[u,1.15*s,v],.115*s,fur,.21*s);
      body(.19+.66*a,.125,j*.235,.16,.13,.144,ink);
    }
  }
}
function ssPier(x,z,w){
  for(let j=0;j<14;j++)box(x-w/2+w*(j+.5)/14,.32,z,w/14-.024,.19,.96,wood);
  for(let j=0;j<6;j++)for(let a of sides){
    const u=x+w*(j/5-.5),v=z+a*.45;
    pole([u,0,v],[u,.82,v],.066,bronze);
    if(j<5)pole([u,.75,v],[u+w/5,.75,v],.041,cream);
  }
}
function ssGate(){
  // Jinnammun. A semicircular entrance interrupts the stone courses.
  const block=[0x928879,0xb5ad98,0xd6cbb0,0xb3a187];
  box(0,.68,.09,1.58,1.37,1.8,0x432e25);
  ball(0,1.28,.09,.8,.8,.9,0x432e25);
  for(const a of sides){
    for(let j=0;j<6;j++)for(let i=0;i<5;i++){
      const x=.82+.608*(i+.5);
      box(a*x,.219+j*.424,0,.594,.413,2.07,block[(i+3*j)%4],.042);
    }
    for(let j=0;j<8;j++){
      const x=a*(.24+j*.47);
      box(x,2.7,1,.465,.36,.29,stone);
      if(j%2)box(x,2.96,1,.46,.21,.29,stone);
    }
    for(let i=0;i<5;i++)box(a*(.078+i*.155),.69,1,.146,1.36,.1,wood);
    ssFlag(3.14*a,.11,4.22,a>0?red:indigo);
  }
  for(let j=0;j<15;j++){
    const a=(j+.5)*PI/15;
    box(.935*Math.cos(a),1.22+.935*Math.sin(a),1.07,.36,.196,.18,j%2?0xb8aa93:0xdecdb1).rotation.z=a;
  }
  box(0,2.36,0,1.75,.4,2.08,stone);
  hall(0,2.51,-.36,4.64,1.93,ink,1.36);
  box(0,3.87,.75,1.32,.44,.17,ink);
  for(let i=-1;i<2;i++)box(i*.37,3.9,.85,.19,.21,.05,gold);
  paving(.1,1.3,1.6,.78);
}
function seosan(key,l){
  seed=963;
  switch(key){
    case 'elephant': {
      inlet(0,5.4,0x397e8b);
      rock(-1.72,-.55,1.83,3.93,ssRock);
      for(let j=0;j<23;j++){
        const a=j/22*1.89;
        const x=.31+2.18*Math.sin(a),y=3.71*Math.cos(a),z=.43+.96*Math.sin(a);
        ball(x,y,z,1.25-j*.036,.86,1.09-j*.026,j%3?0x99836a:0xab9277);
        for(let b=0;b<3;b++)ball(x+random()*.72-.44,y+.2*random(),z+.74-j*.018,.33,.18,.25,ssRock);
      }
      for(let i=0;i<15;i++)pebble(-2.45+random()*1.68,1+random()*2,.34+random()*.35,.51);
      pine(-2,-.78,.8,jade,3.43);
      if(l>0)pine(-3.5,-2.81,1.17);
      if(l>1)boat(1.28,3.74);
      if(l>2){ssPier(-1.74,3.27,2.7);pine(1.2,-2.5,1.07)}
      return;
    }
    case 'samgilpo':
      inlet(-2.93,8,0x3d879a);
      box(-.9,.39,-1.21,5.9,.78,1.8,stone);
      for(let j=0;j<19;j++)pebble(-3.4+j*.31,-.16+random()*.44,.39,.85);
      pole([1.24,.66,-1.21],[1.24,4.68,-1.21],.98,0xb02f21,.58);
      for(const [y,r,k] of [[.86,1.14,cream],[4.3,.87,red],[4.58,1,brick],[5.27,.8,red]])
        pole([1.24,y,-1.21],[1.24,y+.18,-1.21],r,k);
      pole([1.24,4.72,-1.21],[1.24,5.36,-1.21],.55,0xffce65);
      pole([1.24,5.36,-1.21],[1.24,5.96,-1.21],.8,red,.11);
      for(let i=0;i<12;i++)pole([1.24+.94*Math.sin(i*PI/6),4.59,-1.21+.94*Math.cos(i*PI/6)],[1.24+.94*Math.sin(i*PI/6),5.03,-1.21+.94*Math.cos(i*PI/6)],.035,cream);
      ring(1.24,5.02,-1.21,.94,.04,cream).rotation.x=PI/2;
      boat(-1.38,2);
      if(l>0)boat(2.36,3.19);
      if(l>1)ssPier(-.71,3.8,3.82);
      if(l>2){ssFlag(-2.33,-1,3.2,indigo);ssFlag(-3.23,-1,2.74,red)}
      return;
    case 'palbong':
      for(let i=0;i<8;i++){
        const x=(i-3.5)*.91,z=Math.cos(i*1.41)*.88-.7,h=[2.32,3.8,5.34,4.73,3.47,3.93,2.88,1.91][i];
        ball(x,.13,z,1.25,h*.54,1.39,jade);
        for(let j=0;j<4;j++)ball(x+.19*Math.sin(j),h*(.4+.14*j),z+.15*Math.cos(j),.84-j*.123,h*.185,.74-j*.1,j%2?0x9d907d:stone);
        pine(x,z+1.32,.49+.1*(i%3),green,h*.21);
      }
      if(l>1)for(let j=0;j<11;j++)box(.54*Math.sin(j*.49),.08+.13*j,3.62-j*.27,.94,.16,.33,wood);
      break;
    case 'ganwol':
      inlet(-4.62,10,0x428f91);
      for(let j=0;j<34;j++){
        const t=j*PI/17,x=3.17*Math.sin(t),z=2.47*Math.cos(t);
        pebble(x,z,.74+random()*.34,.94+random()*.44,ssRock);
        ball(x*1.23,.09,z*1.3,.49,.058,.24,0xcde7da);
      }
      ball(0,.49,0,3.69,.89,2.78,moss);
      hall(-.41,1.16,-.59,3.36,1.67,ink,1.54);
      hall(1.29,1.13,1.13,1.84,1.07,slate,.87);
      pine(-2.42,-.36,1.1,jade,.98);
      if(l>0)pine(2.25,-1.02,1.23,green,1.01);
      if(l>1)for(let j=0;j<10;j++)pebble(-1+j*.29,2.76+j*.218,.36,.58,stone);
      if(l>2){pine(-1.08,1.59,.64,moss,.99);boat(3.16,3.4)}
      return;
    case 'haemi':
      ssGate();
      if(l>1)hall(-1.3,0,-2.74,2.74,1.17,ink,1.54);
      if(l>2)tree(2.06,-2.63,1.9);
      break;
    case 'birdland': {
      // Open wicker basket of the nest observatory, above a tapering support.
      const x=.38,z=-.93;
      pole([x,0,z],[x,3.84,z],1.18,ivory,.68);
      for(let j=0;j<12;j++){
        const p=(a,r,y)=>[x+Math.sin(a)*r,y,z+Math.cos(a)*r],a=j*PI/6;
        pole(p(a,1.17,.18),p(a,.81,3.69),.125,j%2?slate:cream);
      }
      pole([x,3.12,z],[x,4.94,z],1.37,glass,2.33);
      for(let j=0;j<15;j++){
        const m=ring(x,3.59+.095*j,z,1.64+.063*j,.082,j%3?bronze:0xdec298);
        m.rotation.x=PI/2+Math.sin(j*5)*.17;m.rotation.y=.182*Math.cos(j*4);
      }
      pole([x,4.93,z],[x,5,z],2.13,indigo);
      reeds(-3.52,1.91);reeds(2.74,2.26);
      if(l>0)crane(-1.43,.1,1.76,.64,true);
      if(l>1)ssPier(.34,3.15,4.69);
      if(l>2)crane(2.5,.1,.68,.52,false);
      break;
    }
    case 'smile':
      rock(-.26,-1.54,3.49,5.28,0xbba485);
      for(const j of [-1,0,1]){
        const x=j*1.91,y=j?.9:.55,s=j?.61:.86;
        ball(x,2.49,.35,1.06*s,2.64*s,.48,0xa48767);
        ring(x,y+4.26*s,.67,s*.95,.095,0xe7d5a9);
        buddha(x,.66,s,false,y);
      }
      if(l>1)ssPier(.11,2.41,4.04);
      break;
    case 'gaesim':
      hall(.36,.17,-1.18,4.31,2.32,ink,1.82);
      inlet(1.25,2.08,0x638e7b);
      box(.23,.36,2.38,.65,.38,3.03,wood);
      for(let j=0;j<5;j++)pebble(-2.89+.55*j,1.4,.34,.45);
      ssBlossom(-2.96,.03,1.14);
      if(l>0)ssBlossom(3.15,-.09,.98);
      if(l>1)hall(-1.37,0,-3.23,2.73,1.17,slate,1.13);
      if(l>2){lamp(1.07,1.07,1.24);lamp(-.67,1.01,1.24)}
      break;
    case 'bowon':
      for(let j=0;j<4;j++)box(-.69,.195+j*.32,.13,3.84-j*.37,.37,3.84-j*.37,j%2?stone:0x988e7d);
      for(let j=0;j<5;j++){
        const w=1.86-j*.24,h=1.34+j*.77;
        box(-.69,h+.22,.13,w,.54,w,stone);
        for(let n=0;n<4;n++)box(-.69,h+.5+.069*n,.13,w+.84-.16*n,.105,w+.84-.16*n,n?0xbeb198:slate);
      }
      ball(-.69,5.41,.13,.38,.34,.38,stone);
      if(l>0)for(let x of [1.86,2.89])pole([x,0,-1],[x,3.46,-1],.31,stone,.24);
      break;
    case 'pasture':
      for(let i=0;i<3;i++)ball(-2.5+i*2.19,.01,-1.62,2.25,2.24+.8*Math.sin(i*2.63),1.93,i%2?0x789d46:0x8ca859);
      ssCattle(.04,.77,1.34);
      if(l>0)ssCattle(2.36,.08,.76);
      if(l>1)for(let j=0;j<9;j++){
        const x=-2.8+j*.77;
        pole([x,0,2.73],[x,1.07,2.73],.073,cream);
        if(j<8)for(let y of [.43,.89])box(x+.38,y,2.73,.78,.097,.12,ivory);
      }
      if(l>2)ssBlossom(-2.83,-.5,1.22);
      break;
    case 'daffodil':
      hall(-.56,0,-1.49,4.42,2.27,slate,1.84);
      hall(2.05,0,.61,1.6,2.16,ink,1.21);
      ssPetals(-.44,2.2,5.36,2.71,76,0xffcc21);
      if(l>0)pine(-3.3,-.91,1.42);
      if(l>1)ssPetals(2.19,3.22,2.42,1.4,43,0xedb816);
      break;
    case 'dongbu':
      for(let a of sides){
        box(a*2.13,1.07,-.37,2.12,2.14,5.09,ivory);
        for(let j=0;j<12;j++){
          const x=a*(1.19+.17*j);
          box(x,2.21,0,.183,.14,5.94,j%2?cream:a>0?teal:red).rotation.z=-a*.17;
          box(x,1.97,2.95,.19,.39,.11,j%2?cream:a>0?teal:red);
        }
        windows(a*2.16,1.29,2.23,4,.43,.75);
        box(a*2.16,.46,2.66,1.89,.79,1.09,wood);
        for(let j=0;j<12;j++)ball(a*2.16+random()*1.46,.86+random()*.16,2.65+random()*.44,.143,.14,.13,j%2?gold:maple);
      }
      for(let j=0;j<14;j++){
        const t=PI*j/13;
        box(1.44*Math.cos(t),2.38+1.35*Math.sin(t),-.31,.36,.14,5.63,j%2?glass:teal).rotation.z=t-PI/2;
      }
      box(0,2.42,2.56,3.03,.81,.23,indigo);
      for(let i=-2;i<=2;i++)ball(.56*i,2.43,2.69,.18,.21,.043,cream);
      if(l>0)ssFlag(-3.33,1.31,3.73,red);
      if(l>1)ssFlag(3.42,1.31,3.73,indigo);
      break;
  }
  if(l>=1){bed(-2.92,3.41,.83);bed(3.42,3.67,.81)}
  if(l>=2){pine(-3.48,-2.86,1.02);shrub(2.14,4,.48)}
  if(l>=3){
    pine(2.76,-3.22,1.2,key==='gaesim'?pink:jade);
    borderPlants(-1.68,3.69,.69,ssRose);
    lamp(1.58,3.73,1.1);
  }
}

// The historic government gate in front of city hall, the seals of Garorim,
// the Gobuk flower display and the working quay at Daesan.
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
