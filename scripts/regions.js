// Loaded after dangjin/models.js in the offline renderer. The same camera,
// button and toon shader keep each new diorama aligned to the board.
const cnLandmarks = {gwanchok:12,ecorium:13,jeongnim:14,muryeong:15,gongsan:16,
  sudeok:17,kkotji:18,daecheon:19,triad:20,hyeonchung:21,independence:22,seohae:9};
const waterfront = new Set(['kkotji','daecheon','seohae','port','marina','picnic','jinwi','baedari']);
function regionBake(key,level){
  if(typeof ssSites!=='undefined' && ssSites.has(key))return bake(1,level,0,(_,l)=>seosan(key,l),true,false);
  if(scSites.has(key))return bake(1,level,0,(_,l)=>suncheon(key,l),true,false);
  return bake(cnLandmarks[key]??1,level,0,(_,l)=>{
    const wet=waterfront.has(key), i=cnLandmarks[key];
    seed=407;
    if(wet){
      if(key==='port'){
        inlet(-1.18,7); // cargo ship moored against the quay
        for(let j=-2;j<=2;j++)box(j*1.42-.36,.27,-3.51,1.21,.54,.74,[brick,teal,indigo][(j+2)%3]);
        if(l>=2)boat(-1.68,3.61);
      }else if(key==='marina'){
        inlet(-2.18,8);reeds(-3.52,-2.9);
        if(l>0)pine(2.42,-3.2,1.1);
        if(l>=2)bed(-3.3,-3.77,.83);
      }else if(key==='seohae'){
        inlet(-4.73,12);for(let x of [-3.4,3.42])box(x,.57,0,.77,1.14,1.76,stone);
        if(l>0)boat(-1.64,3.38);
        if(l>=2)boat(1.95,-3.24);
      }else if(key==='daecheon'||key==='kkotji'){
        inlet(key==='kkotji'?-1.17:1.32,7);
        if(l>=1)pine(-3.14,-3.02,1.18);
        if(l>=2)pine(2.43,-3.39,.91);
        if(l===3){if(key==='kkotji')gardenDetail(18);else wheelSun()}
      }else{
        // Riverside park, rail bikes and library stand on the bank above the waterline.
        inlet(key==='baedari'?.31:2.05,3.69,0x588e81);
        for(let x of [-2.77,2.38])reeds(x,key==='baedari'?-.19:1.62);
        if(l>0)bed(-3.26,-3.04,.9);
        if(l>1){pine(-3.17,-3.22,1.2);pine(2.46,-3.13,.91)}
        if(l===3)for(let j=0;j<6;j++)shrub(-2.02+j*.81,-3.52,.47);
      }
      if(l>=1&&['seohae','port','marina'].includes(key)){
        for(let j=0;j<6;j++)ball(-2.38+j*.55,.064,4.25,.21,.035,.061,cream);
      }
      if(l===3&&key==='marina')lamp(-1.98,-2.83,1.31);
    }else{
      box(0,.03,-.28,6.37,.13,3.66,0xb7af91);
      paving(0,1.57,1.93,.54);
      if(l>=1){
        bed(-3.2,2.58,.96);bed(3.14,-2.57,.94);
        pine(-3.43,-2.46,1.02);flower(2.76,2.79,0xb26369);
      }
      if(l>=2){
        pine(3.6,-2.62,1.22,0x99602f);
        bed(-3.48,-2.58,.87);shrub(3.55,2.4,.56);
        if([12,14,17,21].includes(i))gardenDetail(i);
        else for(const s of sides)lamp(s*1.62,2.72,1.16);
      }
      if(l===3){
        for(let j=-4;j<=4;j++){
          box(j*.81,.37,-3.23,.82,.62,.35,ivory);
          box(j*.81,.73,-3.23,.85,.16,.52,ink);
          if(j%2===0)box(j*.81,.47,-3.23,.16,.86,.45,wood);
        }
        for(const s of sides){
          pine(s*2.39,-2.98,1.42,s<0?0x9e4832:jade);
          for(let j=0;j<5;j++)shrub(s*(1.22+j*.58),3.29,.32,j%2?lime:jade);
        }
        for(let j=0;j<23;j++)ball((j%2?1:-1)*(1.42+random()*2.32),.39,3.24+random()*.26,.1,.11,.09,j%3?cream:pink);
      }
    }
    if(i!=null){
      monument(i);
      // Keep the water and path details inside the rounded footprint.
      if(!wet){
        const first=group.children.length;
        details(i,l);
        for(const m of group.children.slice(first))if(Math.abs(m.position.z)>3.4||Math.abs(m.position.x)>4.2)group.remove(m);
      }
      if(i===9){
        for(let s of sides){
          box(s*1.86,4.02,0,.32,.35,1.67,white);
          box(s*1.86,.34,0,.98,.68,2.05,stone);
          for(let j=0;j<4;j++)box(s*(.62+j*.82),1.46,0,.49,.06,.095,gold);
        }
      }
      if(i===22){
        for(let j=0;j<4;j++)box(0,.11+j*.18,2.25-j*.36,4.36,.17+j*.35,.37,stone);
        if(l>=2)hall(0,0,-2.32,4.12,1.25,ink,1.18);
      }
      if(i===16)box(0,1,-.13,1.65,2.03,.48,0x3b2925);
      if(i===12)for(const s of sides)for(const t of sides)pole([s*1.21,6.28,t*.91],[s*1.21,6.73,t*.91],.05,bronze);
    }else pyeongtaek(key,l);
  });
}
function wheelSun(){
  for(let x of [-2.7,-1.4]){
    pole([x,0,-2],[x,1.8,-2],.05,wood);
    pole([x,1.78,-2],[x,2.31,-2],.87,x<-2?red:cream,.1);
  }
}

// Pyeongtaek. Details are built in world units, y up, z towards the player.
const glass=0x427a88, brick=0xa4523c, indigo=0x304659;
function windows(x,y,z,n,w,h){
  for(let j=0;j<n;j++){
    const u=x+(j-(n-1)/2)*w;
    box(u,y,z,w*.95,h,.09,indigo);
    box(u,y+.035,z+.05,w*.79,h*.83,.065,glass);
    box(u,y,z+.09,.055,h,.04,cream);
    box(u,y+h*.21,z+.09,w*.91,.055,.04,ivory);
  }
}
function reeds(x,z){
  for(let i=0;i<13;i++){
    const y=.49+random()*.6, a=x+random()*.91, b=z+random()*.47;
    pole([a,0,b],[a+.13,y,b],.035,lime);
    ball(a+.13,y,b,.064,.18,.064,i%2?gold:wood);
  }
}
function sail(x,z,h){
  box(x,.29,z,2.58,.48,.91,ivory,.24);
  box(x,.54,z,2.27,.12,.78,wood);
  pole([x,.49,z],[x,h,z],.045,slate);
  for(let i=0;i<30;i++){
    const t=(30-i)/30, y=.83+i*(h-.79)/30;
    for(let s of sides){
      const w=t*(s===1?1.16:.87);
      box(x+s*(.09+w/2),y,z+.125*Math.sin(t*3),w,h/30,.089,s===1?(i<4?brick:ivory):glass);
    }
  }
  box(x+.28,h,z,.57,.33,.08,red);
}
function pyeongtaek(key,l){
  switch(key){
    case 'port':
      box(.14,.41,.06,6.09,.82,1.92,indigo,.38);
      box(.14,.76,.06,6.13,.24,1.91,brick);
      box(2.41,1.39,0,1.05,1.07,1.67,ivory);
      windows(2.43,1.68,.85,3,.32,.41);
      box(2.36,1.98,0,1.28,.14,1.84,teal);
      for(let j=0;j<4;j++)for(let n=0;n<2;n++)for(let y=0;y<=1+(l>0 && j<2);y++){
        const x=-2.21+j*1.1, z=n*.82-.41;
        box(x,1.17+y*.57,z,1.07,.55,.8,[brick,glass,gold,teal][(n+y+j)%4]);
        for(let a=-2;a<=2;a++)box(x+.17*a,1.17+y*.57,z+.404,.03,.43,.04,slate);
      }
      box(.12,.24,-2.19,7,.5,1.82,stone);
      for(let x of [-1.42,1.64]){
        for(let s of sides){
          pole([x+s*.89,.43,-1.68],[x+s*.42,4.05,-1.68],.105,brick);
          pole([x+s*.42,4.05,-1.68],[x,5.75,-1.68],.082,brick);
        }
        box(x,3.99,-.64,.43,.26,4.8,gold);
        pole([x,5.75,-1.68],[x,4,1.68],.045,ink);
        pole([x,5.75,-1.68],[x,4,-2.98],.045,ink);
        for(let s of sides)pole([x+s*.17,4,.95],[x+s*.17,3,.95],.036,ink);
        box(x,3,.95,.74,.17,.32,gold);
        box(x,3.7,-.68,.68,.55,.82,cream);
      }
      break;
    case 'marina':
      sail(-1.43,-.47,5.75);sail(1.72,.03,3.95);
      for(let j=0;j<9;j++)box(-.23+j*.47,.28,-2.71,.43,.36,.95,wood);
      if(l>=2)reeds(.34,-2.85);
      break;
    case 'soriteo':
      hall(0,.38,-1.15,5.24,2.12,slate,1.73);
      box(0,.33,-.47,6.48,.66,3.3,wood);
      for(let s of sides){
        const x=s*1.64;
        for(let d of sides)pole([x+d*.53,.66,.39],[x-d*.49,1.67,.39],.058,wood);
        pole([x,1.65,.14],[x,1.65,.84],.66,red);
        pole([x,1.65,.82],[x,1.65,.88],.57,cream);
        ring(x,1.65,.91,.53,.042,gold);
        ball(x,1.65,.91,.28,.28,.042,red);ball(x,1.54,.95,.22,.15,.03,indigo);
      }
      for(let n=0;n<3;n++)box(0,.12+n*.23,1.86-n*.32,1.95,.23+n*.46,.39,stone);
      break;
    case 'gallery':
      box(0,.42,0,5.9,.87,4.16,ivory);
      windows(0,.42,2.09,7,.7,.68);
      for(let j=0;j<40;j++){
        const t=1-j/40;
        box(0,.88+j*.113,0,6.32*t,.135,4.39*t,j%5===0?ivory:glass,.02);
      }
      for(let n=-5;n<=5;n++)for(let s of sides)pole([n*.626,.87,s*2.19],[0,5.39,0],.041,ivory);
      break;
    case 'farm':
      pole([0,0,-.36],[0,3.65,-.36],1.48,ivory,.95);
      pole([0,3.61,-.36],[0,5.08,-.36],1.33,brick,.12);
      box(0,.87,1.04,.74,1.42,.21,teal);
      for(let j=0;j<4;j++){
        const a=j*PI/2+.49;
        const p=(r,b)=>[r*Math.cos(a)-b*Math.sin(a),3.73+r*Math.sin(a)+b*Math.cos(a),1.32];
        for(let b of [0,.41])pole(p(.52,b),p(2.87,b),.065,wood);
        for(let n=0;n<10;n++)pole(p(.63+n*.24,0),p(.63+n*.24,.41),.055,cream);
      }
      ball(0,3.73,1.35,.32,.32,.21,gold);
      for(let n=0;n<32;n++){
        const x=(n%8-3.5)*.5,z=1.67+Math.floor(n/8)*.37;
        pole([x,0,z],[x,.47,z],.053,jade);
        ball(x,.54,z,.16,.21,.16,[gold,brick,pink,cream][Math.floor(n/8)]);
      }
      break;
    case 'picnic':
      for(let j=0;j<4;j++){
        const x=-2.61+1.68*j,y=2.96+1.04*Math.sin(j*1.2),k=[brick,gold,teal,glass][j];
        for(const s of sides)box(x+s*.68,y/2,-.33,.18,y,1.86,k);
        box(x,y,-.33,1.54,.22,1.86,k);
        for(let n=0;n<6;n++)box(x-.56+n*.22,y+.12,-.33,.09,.1,2.23,ivory);
      }
      for(let n=0;n<24;n++)box(-3.52+n*.31,.24,-.1,.29,.34,3.27,wood);
      reeds(-3.41,1.34);reeds(1.07,-2.53);
      break;
    case 'utdari':
      box(0,1.11,-.45,6.8,2.26,2.42,0xe3c58b);
      for(let s of sides){
        box(s*1.98,2.42,-.45,3.13,.23,2.82,slate);
        windows(s*1.99,1.25,.81,4,.64,1.44);
      }
      box(0,1.48,-.12,1.66,2.98,2.62,brick);
      box(0,3.1,-.12,2.01,.26,3.03,cream);
      windows(0,.98,1.24,2,.61,1.86);
      box(0,2.03,1.4,2.13,.19,1.14,teal);
      pole([0,2.61,1.23],[0,2.61,1.31],.3,ivory);
      pole([0,2.61,1.33],[.17,2.53,1.33],.037,ink);
      pole([0,2.61,1.33],[0,2.8,1.33],.034,ink);
      for(let x of [-2.4,2.4])flower(x,1.39,x<0?pink:gold);
      break;
    case 'jinwi':
      for(let s of sides)box(0,.76,s*.61,7.96,.16,.16,slate);
      for(let i=-11;i<=11;i++)box(i*.35,.62,0,.24,.17,1.63,wood);
      for(let x of [-3,-1,1,3])box(x,.29,0,.38,.68,1.45,stone);
      for(let n=0;n<3;n++){
        const x=-2.24+n*2.21;
        box(x,1.31,0,1.96,.74,1.61,n===2?brick:teal);
        for(let s of sides){
          pole([x+s*.58,1.09,.75],[x+s*.58,1.09,.91],.34,ink);
          pole([x+s*.58,1.09,.91],[x+s*.58,1.09,.95],.17,gold);
          for(let z of [-.63,.63])box(x+s*.68,2.16,z,.1,1.37,.1,cream);
        }
        box(x,2.89,0,2.18,.33,1.87,red,.14);
        box(x,1.89,-.23,1.58,.5,.38,brick);pole([x,.82,.77],[x,1.88,.83],.053,slate);
      }
      reeds(-2.54,-2.05);reeds(.51,1.52);break;
    case 'school':
      hall(0,.39,-1.53,4.88,1.78,ink,1.89);
      box(0,.23,-1.53,6,.48,2.91,stone);
      for(let s of sides)box(2.42*s,.73,1.15,2.04,1.46,.35,ivory);
      for(let x of [-2.43,2.43])box(x,1.53,1.15,2.31,.29,.7,slate);
      for(let x of [-1.23,0,1.23])box(x,1.03,1.15,1.16,2.06,.34,red);
      roof(0,2.1,1.14,4.18,1.32,slate,.52);break;
    case 'sinjang':
      for(let s of sides){
        const x=s*2.73;
        box(x,1.74,-.75,1.67,3.48,2.35,brick);
        windows(x,2.43,.47,2,.69,1.13);
        box(x,1.63,.61,1.96,.27,.96,teal);
        box(s*2.22,1.9,1.1,.52,3.8,.64,slate);
        ball(s*2.22,4.04,1.1,.37,.41,.37,gold);
      }
      for(let j=-9;j<=9;j++){
        const x=j*.24,y=4.52-.181*x*x;
        box(x,y,1.11,.28,.71,.34,indigo);
        ball(x,y+.34,1.11,.105,.105,.23,cream);
        if(j%2===0)ball(x,y,1.34,.086,.13,.05,gold);
      }
      for(let j=-5;j<=5;j++)ball(j*.39,2.81+j*j*.017,.19,.15,.26,.15,[gold,red,glass][(j+6)%3]);
      break;
    case 'market':
      for(let s of sides){
        box(s*2.12,1.28,-.28,1.93,2.56,3.69,brick);
        for(let j=0;j<7;j++)box(s*2.11+(j-3)*.32,1.87,1.83,.32,.18,1.24,j%2?cream:teal).rotation.x=.24;
        box(2.1*s,.53,1.93,1.87,.97,.95,wood);
        for(let j=0;j<15;j++)ball(s*2.09+(j%5-2)*.31,1.12,1.57+.32*Math.floor(j/5),.17,.19,.17,j%2?gold:red);
      }
      for(let j=-10;j<=10;j++){
        let x=j*.334,y=4.19-.144*x*x;
        box(x,y,-.11,.39,.19,4.07,j%4===0?ivory:glass).rotation.z=-.26*x;
      }
      box(0,3.24,1.93,4.93,.85,.22,indigo);
      for(let j=-2;j<=2;j++)ball(j*.82,3.24,2.06,.21,.24,.06,gold);
      break;
    case 'baedari':
      ball(.36,.06,-1.63,3.72,.23,1.69,moss);
      box(.66,1.42,-1.59,4.67,2.63,2.04,ivory);
      for(let j=0;j<2;j++)windows(.64,.97+j*1.17,-.54,8,.53,.86);
      box(.61,2.81,-1.59,5.11,.22,2.53,wood);
      for(let n=-10;n<=10;n++){
        const x=n*.34,z=1.21+.4*Math.sin(n*.38);
        box(x,.48,z,.32,.19,1.07,wood);
        if(n%2===0)pole([x,0,z-.46],[x,1.1,z-.46],.055,ivory);
      }
      reeds(-3.5,-.09);reeds(.15,1.46);pine(-2.62,-1.42,1.21);
      break;
    default: throw Error('Unknown diorama '+key);
  }
}

// Unmounted miniatures for the illustrated map.
function mapIcon(key){
  if(typeof ssSites!=='undefined' && ssSites.has(key))return bake(1,0,0,()=>seosan(key,0),false);
  return bake(1,0,0,()=>scSites.has(key)?suncheon(key,0):pyeongtaek(key,0),false);
}

// Suncheon. Locations are baked at each development level. Water occupies
// just the stream, reservoir or foreshore, leaving structures on solid land.
const scSites=new Set(['songgwang','juam','nagan','dolmen','seonam','wetland','hyanggyo','drama','jukdo','waon','fort','garden']);
function suncheon(key,l){
 const slope=(x,z,r,h,k)=>ball(x,.03,z,r,h,r*.82,k);
 const pinePair=()=>{pine(-3.43,-2.73,1.24);pine(2.83,-3.12,1.07,0x9b5a31)};
 function stoneBridge(){
   for(let i=0;i<25;i++){
     const a=(i+.5)*PI/25;
     box(2.43*Math.cos(a),2.43*Math.sin(a),.34,.68,.35,1.95,i%3?0xb2a994:0x998e7d).rotation.z=a;
   }
   for(let s of sides){
     for(let i=0;i<5;i++){
       const inner=Math.sqrt(2.75**2-((i+.5)*.44)**2);
       const n=i<3?2:3,w=(3.9-inner)/n;
       for(let j=0;j<n;j++)box(s*(inner+w*(j+.5)),.22+i*.44,.34,w-.018,.44,1.78,(i+j)%3?0x988c79:0xb4a995,.055);
     }
     for(let i=0;i<6;i++)pebble(s*(2.61+random()*.78)+.18*i,1.46+.49*i,.41+random()*.31,.56+random()*.75)
   }
   for(let j=-10;j<=10;j++)box(j*.36,2.73-j*j*.005,.34,.37,.23,2.05,0xc4b194).rotation.z=-j*.028;
   for(let j=0;j<12;j++)ball(random()*2.38-1.14,.09,1.46+random()*3.32,.31,.028,.049,0x9dcfc5);
 }
 switch(key){
   case 'songgwang':
     inlet(-1.16,4.44);stoneBridge();
     box(0,2.65,.33,6.1,.26,1.61,stone);
     for(let s of sides)for(let j=-2;j<=2;j++)pole([j*1.32,2.74,.36+s*.65],[j*1.32,4.49,.36+s*.65],.115,wood);
     roof(0,4.53,.33,6.73,2.28,ink,1.02);
     for(let s of sides){
       box(0,3.36,.37+s*.74,5.9,.14,.13,red);
       for(let j=-13;j<=13;j++)box(j*.208,3.06,.37+s*.74,.064,.58,.077,wood)
     }
     box(0,4.23,1.18,1.17,.43,.11,ink);
     for(let j=-1;j<2;j++)box(j*.28,4.23,1.25,.13,.21,.04,gold);
     break;
   case 'juam':
     inlet(-3.25,8,0x48838b);
     for(let j=-2;j<=2;j++)slope(j*1.56-.5,-2.74,1.42,2.14+.67*Math.cos(j*2),j%2?jade:leaf);
     for(let j=-12;j<=12;j++)box(j*.29,1.04,.11+j*j*.003,.32,2.09,1.09,0xadab9e);
     for(let j=-3;j<=3;j++){box(j*.71,1.75,.64,.49,1.03,.14,slate);box(j*.71,2.34,.16,.16,.65,1.16,cream)}
     box(0,2.72,.22,5.12,.21,1.14,stone);box(-2.93,2.75,.05,.98,1.38,1.31,ivory);
     break;
   case 'nagan':
     for(const [x,z,r] of [[-2.36,-2.61,1.05],[.13,-2.9,.85],[2.21,-2.23,.85],[-2.12,-.24,.97],[1.42,-.16,1.21]]){
       box(x,.73*r,z,2.05*r,1.45*r,1.52*r,cream);
       for(let i=-1;i<2;i++){
         box(x+i*.61*r,.69*r,z+.77*r,.54*r,1.14*r,.08,wood);
         box(x+i*.61*r,.83*r,z+.82*r,.39*r,.69*r,.03,0x50392c);
       }
       ball(x,1.51*r,z,1.47*r,.79*r,1.13*r,0xcf9348);
       for(let i=-6;i<=6;i++){
         const u=i/7,v=Math.sqrt(1-u*u);
         ball(x+u*1.46*r,1.55*r,z,.176*r,v*.79*r,v*1.13*r,i%3?0xd8a155:0xe6b569);
         if(i%3===0)for(let j=0;j<9;j++){
           const p=n=>[x+u*1.46*r,(1.55+v*.81*Math.sin(n*.35))*r,z+v*1.16*r*Math.cos(n*.35)]
           pole(p(j),p(j+1),.032,0x996535)
         }
       }
     }
     for(let j=-5;j<=5;j++)if(j)for(let n=0;n<3;n++)box(j*.65,.22+n*.4,1.79,.63,.41,.94,stone);
     hall(0,1.26,1.77,2.43,1.32,ink,.96);break;
   case 'dolmen':
     for(let [x,z,h] of [[-1,-.69,1],[1.91,1.78,.51]]){
       for(let s of sides){
        const support=add(geo.rock??=new T.DodecahedronGeometry(1,0),x+1.32*s*h,1.11*h,z,0x948879);
        support.scale.set(.71*h,1.68*h,1.23*h);support.rotation.z=s*.17;
       }
       const cap=add(geo.rock,x,2.53*h,z,0x817e74);
       cap.scale.set(3.16*h,.88*h,2.09*h);cap.rotation.set(.074,.12,-.11)
       for(let n=0;n<8;n++)ball(x+Math.sin(n*4)*1.81*h,3.26*h,z+Math.cos(n*2)*h,.33*h,.11,.19,moss)
     }break;
   case 'seonam':
     inlet(-.86,5.58);
     // Gangseonru seen through the wooded ravine, behind Seungseongyo.
     hall(.15,1.39,-2.8,3.64,1.61,ink,1.72);
     for(let x of [-1.42,0,1.42])pole([x,0,-2],[x,1.62,-2],.14,red);
     for(let j=-4;j<=4;j++)box(.17+j*.44,2,-1.84,.07,.72,.09,red);
     box(.14,2.32,-1.84,3.81,.09,.12,wood);
     stoneBridge();for(let s of sides)pebble(3.23*s,1.71,.96,1.27);break;
   case 'wetland':
     inlet(-2.89,6.92,0x598b83);
     for(let j=-3;j<=3;j++)for(let n=0;n<4;n++)reeds(j-.71,n*.34-2.47);
     for(let j=-10;j<=10;j++)box(j*.35,.27,2.31+.56*Math.sin(j*.27),.34,.44,1.06,wood);
     crane(-.89,.47,.24,1.01,true);
     crane(1.89,.18,1.12,.68,false);
     for(let j=-5;j<=5;j++){
       const x=j*.68,z=2.76+.56*Math.sin(j*.54);
       pole([x,0,z],[x,1.03,z],.066,wood);
       if(j<5)pole([x,.99,z],[x+.68,.99,2.76+.56*Math.sin((j+1)*.54)],.046,bronze);
     }
     break;
   case 'hyanggyo':
     hall(0,0,-1.26,5.59,2.33,slate,2.39);
     for(let s of sides)hall(s*2.49,0,1.73,1.58,1.32,ink,1.21);
     paving(0,1.93,1.54,.68);break;
   case 'drama':
     for(let j=0;j<3;j++)for(let i of [-3,-1,1,3]){
       const x=i*.88,z=1.62-j*1.83,y=1+j*1.14+.25*Math.sin(j*4+i);
       box(x+.45,y+.51,z-.36,.22,.66,.27,brick);
       box(x,y*.5,z,1.72,y,1.94,[stone,brick,cream][Math.abs(i+j)%3]);
       windows(x,y-.42,z+.98,3,.37,.55);
       for(let s of sides)box(x+s*.46,y+.26,z,1.12,.14,1.96,[teal,red,slate][j]).rotation.z=-s*.33;
     }break;
   case 'jukdo':
     slope(0,-.47,3.66,1.42,leaf);
     for(let i=0;i<3;i++){
       const y=1.24+i*1.57;
       box(0,y+.49,1.18,3.51,.11,.14,red);
       for(let j=-5;j<6;j++)box(j*.32,y+.26,1.18,.081,.46,.091,wood);
       for(let x of sides)for(let z of sides)pole([x*1.32,y,z*.96],[x*1.32,y+1.33,z*.96],.13,wood);
       box(0,y,0,3.65,.19,2.97,stone);roof(0,y+1.28,0,4.57-i*.36,3.62-i*.24,ink,i===2?1.04:.35)
     }break;
   case 'waon':
     inlet(-2.27,5.42,0x9a8671);ball(-.4,.05,-1.47,2.29,1.51,1.23,jade);
     for(let i=-1;i<=1;i++)pine(i-.44,-1.46,.64+.19*(i===0),jade,1.13);
     ball(1.56,3.05,-3,1.33,1.33,.39,0xe98943);
     for(let j=0;j<10;j++)ball(1.67,.1,-.64+j*.42,.22+j*.073,.041,.115,0xffbf67);
     break;
   case 'fort':
     for(let j=0;j<7;j++)for(let i=-5;i<=5;i++){
       const w=.69-j*.041;box(i*w,.26+j*.51,1.56-j*.24,w-.018,.52,2.33,[0x988977,stone,0xa69b88][Math.abs(i+j)%3])
     }
     for(let j=-4;j<=4;j++)shrub(j*.46,-.06,.42,j%2?moss:jade,3.61);
     for(let j=0;j<5;j++){
       box(0,.38+j*.52,-1.34,6.86-j*.42,.86,3.28,0x747d3e);
       for(let a of sides)box(a*(3.48-j*.205),.29+j*.52,-1.23,.36,.52,3.57,0x877c63)
     }
     pine(1.8,-1.57,.92,jade,2.88);
     for(let j=0;j<8;j++)box(-2.6+j*.49,.1,4.6-j*.29,.9,.17,.37,stone);
     break;
   case 'garden':
     inlet(-3.72,9,0x529ea2);
     for(let [x,z,r,h] of [[-1.08,-1.04,2.32,3.55],[2.01,1.92,1.34,1.73]]){
       // One continuous sloping walkway follows the conical grass mound.
       const scale=r/2.32
       const radius=v=>r*(1-.83*v);
       for(let j=0;j<18;j++){
         const t=j/18
         pole([x,.09+h*t,z],[x,.09+h*(t+1/18),z],radius(t),0x7b9e36,radius(t+1/18))
       }
       const pos=[],idx=[]
       for(let i=0;i<=180;i++){
         const v=i/180,a=v*PI*5.22+1.36
         for(const f of [-.8,1]){
           const R=radius(v)+.23*f*scale
           pos.push(x+R*Math.cos(a),.13+h*v,z+R*Math.sin(a))
         }
         const n=i*2
         if(i)idx.push(n-2,n,n+1,n-2,n+1,n-1)
         const edge=j=>[x+(radius(j/180)+.231*scale)*Math.cos(j/180*PI*5.22+1.36),.12+h*j/180,z+(radius(j/180)+.231*scale)*Math.sin(j/180*PI*5.22+1.36)]
         if(i)pole(edge(i-1),edge(i),.059*scale,0xd9b384)
       }
       const g=new T.BufferGeometry()
       g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals()
       add(g,0,0,0,cream).material.side=T.DoubleSide;
       ball(x,h+.09,z,.51*scale,.072,.51*scale,lime)
     }
     for(let j=-7;j<=7;j++)box(j*.49,.14,3.28,.53,.23,.57,wood);
     break;
   default: throw Error('Unknown Suncheon model '+key);
 }
 const water=['waon','juam','garden','wetland'].includes(key)
 const stream=['songgwang','seonam'].includes(key)
 if(water){
   for(let j=0;j<21;j++){
     const x=random()*6.47-2.51,z=3.66+random()*1.1
     ball(x,.082,z,.11+random()*.26,.026,.043,j%2?ivory:0x9cb8aa)
   }
   for(let a of sides)for(let j=0;j<=l;j++)reeds(a*(3.36-j*.36)+.13,3.86+.23*random())
 }else{
   pine(-3.56,-2.87,.99)
   if(l>=1)pine(2.96,-2.63,1.16,0xb44a26)
   if(l>=2){pine(-2.44,-3.75,1.32);bed(3.42,3.66,.95)}
   if(!stream && key!=='fort')paving(.45,2.61,1.38,.59)
 }
 if(!water||l>=1)borderPlants(-2.38,3.81,.92,0xd87986)
 if(!water||l>=2)borderPlants(3.6,4.08,.9,0xf1bd55)
 if(l>=2&&!water)lamp(-1.66,3.6,1.37)
 if(l===3){
   if(!water){lamp(2.35,3.92,1.48);pine(-.7,-4.12,1.03,0xab7026)}
   else if(key==='juam')boat(-.48,2.78)
   else if(key==='wetland')for(let x of [-3.8,2.4])reeds(x,.42)
   else if(key==='garden')for(let i=0;i<5;i++)shrub(-2.74+i*.5,-3.64,.59,i%2?0xbf6362:jade)
   else bench(.48,4.01)
 }
}

function crane(x,y,z,s,spread){
 const p=(a,b,c)=>[x+s*a,y+s*b,z+s*c]
 const oval=(a,b,c,w,h,d,k)=>ball(...p(a,b,c),w*s,h*s,d*s,k)
 const dark=0x25303b
 for(let a of sides)pole(p(a*.19,-.27,0),p(a*.13,1.44,0),.054*s,dark)
 oval(0,1.53,0,.84,.62,.56,slate)
 const neck=[p(.49,1.54,0),p(.9,2.37,0),p(.72,3.45,.09),p(1.1,3.94,.12)]
 add(new T.TubeGeometry(new T.CatmullRomCurve3(neck.map(a=>V(...a))),26,.17*s,10,false),0,0,0,ivory)
 oval(1.15,3.96,.12,.36,.29,.27,white)
 oval(1.16,4.18,.14,.19,.12,.17,red)
 oval(1.29,4.01,.34,.07,.067,.05,ink)
 pole(p(1.37,3.98,.12),p(2.24,3.87,.12),.13*s,bronze,.016*s)
 if(spread)for(let a of sides)for(let j=0;j<13;j++){
   const t=j/12
   const A=p(0,1.58,-a*.23),B=p(a*(1.21+.78*t),2.42+1.31*t,-a*.63+1.12-1.25*t)
   const C=p(a*(1.84+1.11*t),1.94+2.23*t,-a*.91+1.41-1.43*t)
   pole(A,B,.26*s,j%3?slate:dark,.152*s)
   pole(B,C,.158*s,j%3?ivory:white,.032*s)
 }
}
