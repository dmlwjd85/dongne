// Loaded after dangjin/models.js in the offline renderer. The same camera,
// button and toon shader keep each new diorama aligned to the board.
const cnLandmarks = {gwanchok:12,ecorium:13,jeongnim:14,muryeong:15,gongsan:16,
  sudeok:17,kkotji:18,daecheon:19,triad:20,hyeonchung:21,independence:22,seohae:9};
const waterfront = new Set(['kkotji','daecheon','seohae','port','marina','picnic','jinwi','baedari']);
function regionBake(key,level){
  return bake(waterfront.has(key)?9:1,level,0,(_,l)=>{
    const wet=waterfront.has(key), i=cnLandmarks[key];
    seed=407;
    if(wet){
      for(let n=0;n<52;n++)ball(random()*8-4,.042,random()*6.9-3.45,.09+random()*.32,.026,.045,n%3?0x91c9c8:0x638f99);
      if(['kkotji','daecheon'].includes(key))ball(-.32,.015,-1.2,4.05,.15,2.52,0xe7c68d);
      if(l>=1){
        for(let j=0;j<9;j++)box(2.68,.21,3.43-j*.22,2.31,.3,.205,wood);
        for(let x of [1.67,3.66])for(let z of [1.7,3.38])pole([x,0,z],[x,.79,z],.09,stone);
      }
      if(l>=2){
        boat(-2.13,2.68);lamp(3.58,2.15,1.19);
        for(let n=0;n<10;n++)ball(-3.18+random(),.076,2.54+random()*.54,.15,.04,.068,ivory);
      }
      if(l===3){
        if(key==='kkotji')gardenDetail(18);
        else if(key==='daecheon')wheelSun();
        else lighthouse(-3.12,-2.39);
      }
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
function lighthouse(x,z){
  pole([x,0,z],[x,3.15,z],.71,ivory,.38);
  for(const [y,r,h,k] of [[.3,.72,.28,slate],[2.41,.51,.29,red],[3.12,.72,.19,red],[3.55,.44,.67,gold],[3.99,.66,.22,red]])
    pole([x,y-h/2,z],[x,y+h/2,z],r,k);
  pole([x,4.08,z],[x,4.52,z],.55,red,.08);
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
        if(n===2){box(x,2.04,0,1.5,.81,1.3,glass);pole([x+.49,2.9,0],[x+.49,3.71,0],.21,slate,.32)}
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
  return bake(1,0,0,()=>pyeongtaek(key,0),false);
}
