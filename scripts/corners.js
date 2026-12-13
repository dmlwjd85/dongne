// Offline only. Model the special tiles on the same gold plinth as a landmark.
function startFlag(){
 const x=-2.55,z=3.22
 pole([x,0,z],[x,3.46,z],.076,bronze);ball(x,3.49,z,.15,.15,.15,gold)
 for(let j=0;j<4;j++)for(let i=0;i<5;i++)
   box(x+.32*(i+.5),3.17-j*.319,z+.16*Math.sin(i*1.2),.334,.33,.15,(i+j)%2?white:ink)
}
function townHall(pack){
 if(pack==='dangjin'){monument(3);details(3,3)}
 else{
  const towers=pack==='chungnam',foyer=pack==='pyeongtaek'
  for(let j=-1;j<=1;j++){
   const x=j*2.21,f=towers?(j?5:2):foyer?(j?3:5):4
   const z=(j?-.79:-.44),h=f*.94
   box(x,h*.5,z,2.22,h,2.73,towers?glass:ivory)
   for(let t=0;t<f;t++){
    windows(x,t*.94+.49,z+1.38,4,.51,.69)
    box(x,t*.94+.91,z,2.29,.15,3.1,cream)
    for(let a=0;a<4;a++)box(x+1.11,t*.94+.49,z+(a-1.5)*.63,.09,.61,.53,glass)
   }
   box(x,h+.14,z,2.4,.22,3.14,stone);box(x,h+.21,z,2.1,.155,2.77,slate)
   if(foyer&&!j)for(let a of [-1,1])box(.99*a,h*.5+.09,1.09,.22,h+.38,.37,ivory)
  }
  for(let a of sides)pole([a*1.27,.31,1.92],[a*1.27,1.61,1.92],.124,stone)
  box(0,1.61,1.5,3.44,.19,1.47,cream)
  for(let j=0;j<5;j++)box(0,.26-.046*j,1.85+j*.25,3.36,.51-.093*j,.39,stone)
 }
 paving(0,3.12,2.5,.54)
 pine(-3.61,-2.55,1.2);pine(3.54,.92,1)
 startFlag()
 borderPlants(-2.45,3.63,.89,pink);borderPlants(3.38,3.67,1.02,pink)
}
function island(pack){
 const bay=pack==='suncheon'
 inlet(-4.64,10,bay?0x587c7b:0x278697)
 for(let j=0;j<16;j++){
  const a=j*.3927,x=2.39*Math.sin(a),z=1.79*Math.cos(a)
  pebble(x,z,.73,.99+random()*.47)
  ball(1.29*x,.11,1.44*z,.54,.064,.28,0xdce6d6)
 }
 ball(0,.53,0,2.81,1.05,2.14,0x7b8343)
 if(bay){
   // Solseom at low tide. Silhouetted maritime pine over warm mud flats.
   ball(-2.02,2.4,-2.94,1.27,1.27,.49,0xf38832)
   pine(.11,-.33,1.68,jade,1.39);pine(1.79,.39,.95,jade,1.08)
   for(let j=0;j<16;j++)ball(-1.87+random()*.56,.122,j*.56-4.03,.32+random()*.51,.037,.095,j%2?gold:0xec964c)
   for(let x of [1.97,2.96,-2.4])reeds(x,3.6)
 }else{
   const stripe=pack==='pyeongtaek'?0xc44728:pack==='chungnam'?indigo:0xe4d9c1
   for(let j=0;j<3;j++)pole([0,1.14+j*1.15,0],[0,2.31+j*1.15,0],1.09-.135*j,j===1?stripe:ivory,.955-.135*j)
   for(let j=0;j<2;j++)box(0,2.06+j*1.65,.96-j*.21,.39,j?.48:1.12,.18,ink)
   for(let h of [4.57,5.04]){
    pole([0,h,0],[0,h+.125,0],1.03,ink)
    ring(0,h+.33,0,1,.047,bronze).rotation.x=PI/2
   }
   pole([0,4.65,0],[0,5.89,0],.66,0xffc33d)
   for(let j=0;j<12;j++){
    const x=Math.sin(j*.5236),z=Math.cos(j*.5236)
    pole([x,4.58,z],[x,5.41,z],.039,ink)
    if(j%2===0)pole([x*.66,4.64,z*.66],[x*.66,6,z*.66],.057,bronze)
   }
   ball(0,5.99,0,.97,.52,.97,red);ball(0,6.58,0,.17,.23,.17,gold)
   pine(-1.75,-.5,.79,jade,1.08)
   if(pack==='dangjin'){
    box(1.49,1.68,.37,1.55,1.45,1.44,ivory)
    roof(1.49,2.34,.37,1.93,1.96,red,.49)
   }
 }
 for(let j=0;j<34;j++){
  const t=j*2.4,r=3.33+.29*Math.sin(3*t),u=r*Math.cos(t),v=.97*r*Math.sin(t)
  ball(u+.18*v,.087,v,.15+random()*.31,.034,.057,j%3?0x85c7be:ivory)
 }
 for(let j=0;j<2;j++)for(let a of sides){
   const x=1.9+j*.96,y=4.19+j*.86
   pole([x,y,-1],[x+.61*a,y+.43,-1],.104,ivory,.044)
   pole([x+.61*a,y+.43,-1],[x+.95*a,y+.29,-1],.064,ink,.011)
 }
}
function garland(){
 for(let a of sides){
   pole([a*3.49,0,-2.03],[a*3.49,4.92,-2.03],.081,bronze)
   ball(a*3.49,4.93,-2.03,.161,.17,.161,gold)
 }
 const pt=x=>[x,3.56+x*x*.1,-2.03]
 for(let i=-5;i<=5;i++){
   const x=i*.63,k=[red,indigo,cream,gold,jade][(i+5)%5]
   pole(pt(x-.315),pt(x+.315),.041,wood)
   pole(pt(x),[x+.09,pt(x)[1]-.77,-2.08],.31,k,.025)
 }
}
function festival(pack){
 garland()
 if(pack==='suncheon'){
   inlet(-.66,5.5,0x618d86)
   for(let j=-4;j<4;j++)for(let a of [-1,1])reeds(j*.79-.27,a<0?-1.01:3.19)
   crane(-.26,.21,1,1.28,true)
 }else if(pack==='dangjin'){
   for(let a of sides)for(let i=0;i<3;i++)for(let j=0;j<56;j++){
     const p=n=>{
       const t=n*PI/28,u=t*11+i*2*PI/3
       return [a*1.95+1.8*Math.cos(t)+.14*Math.sin(u),1.29+.28*Math.sin(t)+.145*Math.cos(u),.32-1.82*Math.sin(t)+.16*Math.sin(u)]
     }
     pole(p(j),p(j+1),.218,[0xe5bc6e,0xb67434,0xdd9848][i])
   }
   for(let j=-2;j<=2;j++)pole([j*.23,1.18,-.34],[j*.23,.98,1.39],.145,gold)
   for(let j=-1;j<2;j++)pole([0,1,.96],[j*1.24,.1,3.77],.16,[red,indigo,gold][j+1],.25)
 }else if(pack==='chungnam'){
   ball(.1,.09,.54,3.94,.22,3.81,0x966347)
   for(let j=0;j<20;j++){
     const z=j*.26-2,y=.49+.009*(19-j)**2
     box(0,y,z,2.94,.54,.41,0xa65d31)
     for(let a of sides)box(a*1.51,y+.23,z,.44,1.24,.48,0xdfad69)
   }
   for(let a of sides)for(let j=0;j<4;j++)pole([a*1.52,0,-2+j*.31],[a*1.52,4.63-j*.31,-2+j*.31],.14,wood)
   for(let j=0;j<18;j++)ball((random()-.5)*4,.47+random()*.49,3.52,.24,.22,.23,0xba8153)
 }else{
   // Pungmul drummer, sangmo ribbon and hourglass drum.
   for(let a of sides){
     pole([a*.44,2.47,0],[a*1.04,1.34,.15],.51,white,.38)
     pole([a*1.04,1.34,.15],[a*1.36,.28,-.28],.36,white,.23)
     ball(a*1.39,.25,-.12,.38,.23,.7,ink)
     pole([a*.59,3.07,0],[a*1.47,3.68-a*.63,.2],.31,white,.24)
     pole([a*1.47,3.68-a*.63,.2],[a*1.88,3.42-a*.71,1.36],.067,wood)
   }
   ball(0,2.69,0,1.01,1.09,.66,indigo)
   pole([-.74,3.57,.41],[.8,2.44,.49],.24,red)
   ball(0,4.43,0,.82,.87,.76,0xffc294)
   for(let a of sides){
     ball(.3*a,4.45,.7,.083,.094,.071,ink)
     pole([0,2.36,1],[a*1.23,2.36,1],.32,red,.86)
     pole([a*1.23,2.36,1],[a*1.39,2.36,1],.89,cream)
     for(let j=0;j<12;j++)pole([0,2.36+.41*Math.cos(j*.524),1+.41*Math.sin(j*.524)],[a*1.23,2.36+.9*Math.cos(j*.524),1+.9*Math.sin(j*.524)],.044,gold)
   }
   pole([0,4.88,0],[0,5.12,0],1.03,ink)
   ball(0,5.16,0,.75,.61,.75,ink)
   const ribbon=t=>[2.73*Math.sin(t),5.73+.52*(1-Math.cos(t)),-1.1+1.1*Math.cos(t)]
   for(let i=0;i<56;i++)pole(ribbon(i*.1),ribbon(i*.1+.1),.098,white)
 }
 for(const a of sides){
  borderPlants(a*3+.51,3.67,.93,0xe28777)
  if(pack==='suncheon'){
   for(let j=0;j<5;j++)reeds(a*3.09-.36,-2.74+j)
  }else pine(3.08*a-.24,-1.91,.83)
 }
}
function station(pack){
 if(pack==='dangjin'){
   inlet(-4.66,10);monument(9);details(9,3);boat(.21,3.3);return
 }
 const warm=pack==='suncheon'
 const line=warm?teal:pack==='chungnam'?red:indigo
 for(let j=-9;j<10;j++)box(j*.418,.16,1.24,.23,.2,2.38,wood)
 for(let s of sides)box(.14,.32,1.25+s*.69,7.89,.14,.118,slate)
 box(-.53,.23,-1.43,7.65,.44,2.36,stone)
 for(let j=-1;j<=1;j++){
   box(j*2.64,.46,-1.51,.36,.31,.32,line)
   pole([j*2.64,.41,-1.51],[j*2.64,3.98,-1.51],.135,line)
   for(let a of sides)pole([j*2.64,2.59,-1.51],[j*2.64,3.81,-1.51+a*1.14],.101,line)
 }
 for(let j=-6;j<=6;j++)box(-.28,4.31-j*j*.021,-1.51+.26*j,7.89,.12,.32,j%3?0x65969b:cream).rotation.x=.15*j
 for(let j=-4;j<=4;j++)for(let i=-4;i<=4;i++){
   box(-.26+j*.91,4.43-i*i*.05,-1.47+i*.39,.056,.088,.48,bronze).rotation.x=i*.24
 }
 pole([-2.48,3.51,.06],[-2.48,3.51,.31],.58,bronze)
 pole([-2.48,3.51,.31],[-2.48,3.51,.39],.48,ivory)
 for(let a of [1.1,-.81])pole([-2.48,3.51,.43],[-2.48+.32*Math.sin(a),3.51+.32*Math.cos(a),.43],.051,ink)
 for(let j=-4;j<=4;j++)box(-.28+j*.92,3.56,.05,.088,.34,.18,gold)
 // Streamlined cab facing the left edge, flush glazing and two headlamps.
 box(1.14,1.43,1.26,5.54,1.97,1.86,white,.33)
 for(let j=0;j<=25;j++){
   const t=j/25,h=1.92-1.09*t*t,d=1.81-.41*t*t
   box(-1.53-j*.08,.49+h*.5,1.26,.16,h,d,white)
   box(-1.53-j*.08,.82,1.26,.16,.18,d+.055,line)
   if(j>1&&j<19)box(-1.53-j*.08,.49+h,1.26,.17,.135,1.32,ink)
 }
 for(let a of sides)ball(-3.57,1.14,1.26+a*.49,.12,.113,.132,gold)
 box(1.14,.82,2.19,5.44,.21,.08,line)
 for(let j=-1;j<=6;j++)box(-.49+j*.62,1.78,2.16,.51,.491,.12,ink,.064)
 for(let j=0;j<4;j++)box(3.13+j*.31,.49,3.51,.36,.89,.81,j%2?wood:line)
 borderPlants(-1.91,3.8,1,pink);borderPlants(3.81,4.38,.63,pink);lamp(1.86,3.92,1.95)
}
function cornerBake(pack,id){
 if(pack==='seosan')return bake(1,3,0,()=>seosanCorner(id),true,false)
 return bake(1,3,0,()=>[townHall,island,festival,station][id](pack),true,false)
}
