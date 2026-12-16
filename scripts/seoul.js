// Foot positions use the same camera and physical button as the other cities.
const seoulLayout={
  lotte:    [261,384,420,'#f3b0bc','plaza'],
  forest:   [317,330,419,'#ffd64b','grass'],
  ddp:      [338,255,438,'#fcf8e6','plaza'],
  bukchon:  [319,277,434,'#ef9cbb','stone'],
  palace:   [323,281,437,'#f3a0a6','yard'],
  bukhansan:[314,280,432,'#ec7029','stone'],
  sangam:   [360,282,440,'#e47378','plaza'],
  botanic:  [327,276,422,'#e68dcc','grass'],
  assembly: [343,258,411,'#ffbcbc','stone'],
  banpo:    [330,259,433,'#469fb0','sea'],
  museum:   [342,253,416,'#ffc838','grass'],
  namsan:   [304,378,423,'#eb8491','stone'],
  cityhall: [322,297,422,'#efbe95','plaza'],
  bam:      [314,254,432,'#efd388','sea'],
  fireworks:[314,292,436,'#faaf25','sea'],
  rail:     [323,320,423,'#ff9474','plaza']
};
function seoulTile(key,level){
  return illustratedTile(key,level,seoulLayout[key],
    ['ddp','bukchon','palace','bukhansan','bam','fireworks'].includes(key),seoulScenery,true);
}
function seoulScenery({c,key,tier,w,h,y,sprite,onSurface,wash,bank,lantern,oval,rnd}){
  function prop(name,x,foot,width,mirror=false){
    const art=ssArt.get(name);
    onSurface(()=>wash(x+3,foot-5,width*.59,14,'#23140fb7'));
    sprite(name,x,foot,width,width*art.height/art.width,mirror);
  }
  const decor={
    lotte:['bench','fountain','cafe'],forest:['pine','flowers','bench'],
    ddp:['flowers','cafe','fountain'],bukchon:['pine','lanternStone','gate'],
    palace:['pine','lanternStone','bonsai'],bukhansan:['pine','bonsai','pavilion'],
    sangam:['flags','cup','flags'],botanic:['flowers','bench','fountain'],
    assembly:['bonsai','flowers','lanternStone'],museum:['pine','lanternStone','bench'],
    namsan:['pine','heart','cable']
  }[key];
  if(decor&&tier>0)prop(decor[0],127,321,key==='namsan'?125:92);
  if(tier>1&&['lotte','forest','botanic','namsan'].includes(key))prop('pine',350,352,107,true);
  c.drawImage(djRelief(key,w,h,y),0,0,468,576);
  if(!decor){
    if(key==='banpo'){
      if(tier>0)prop('cliff',315,465,72);
      if(tier>1)prop('sail',118,419,90);
      if(tier===3)onSurface(()=>{
        c.globalCompositeOperation='screen';
        for(let j=0;j<7;j++){
          const u=143+j*30,v=356+j*13;
          wash(u,v,31,34,['#df75ee','#739dff','#30e9ef','#60eda1','#ffe86c','#ffa35e','#ff6060'][j]);
          for(let n=0;n<28;n++)oval(u+rnd()*29-13,v+rnd()*23-12,rnd()*3,.9,'#fffad9b5');
        }
      });
    }else if(key==='cityhall'||key==='rail'){
      prop(key==='rail'?'sedan':'flowers',114,425,88);
      prop(key==='rail'?'bench':'fountain',314,469,90,true);
    }else if(key==='bam')prop('cliff',325,471,73);
    else prop('sail',118,424,69);
    return;
  }
  if(tier>0){bank(317,456,32);if(tier===1)bank(116,420,31)}
  if(tier>1)prop(decor[1],112,427,key==='namsan'?108:85);
  if(tier===3){
    prop(decor[2],318,469,key==='namsan'?125:89,true);
    if(['palace','bukchon','museum'].includes(key))lantern(163,440);
    if(key==='ddp'||key==='lotte'||key==='sangam'||key==='namsan'){
      c.save();c.globalCompositeOperation='screen';
      if(key==='namsan')wash(234,y-h*.58,56,48,'#be97ffbd');
      if(key==='lotte')wash(236,y-h*.89,36,67,'#fee497bb');
      if(key==='sangam')for(const u of [.35,.49,.65])wash(234+w*(u-.5),y-h*(.855-u*.19),33,21,'#f2fdffef');
      for(let i=0;i<8;i++)wash(131+i*29,390+i*5,10,12,i%2?'#ffe499bc':'#a6d6ffb4');
      c.restore();
    }
  }
}
