// Size and ground contact in sprite pixels. A sea surface is reserved for
// places with an actual waterfront. On-site ponds are part of the painting.
// Optional props at the near corners for the second and final upgrades.
const placeLayout={
  'spot-1':[296,321,415,'stone','lanternStone','bonsai'],
  'spot-2':[310,302,421,'grass','flowers','bonsai'],
  'spot-3':[323,273,422,'stone','bench','cafe'],
  'spot-4':[335,274,432,'stone','pine','flags'],
  'spot-5':[317,272,429,'sea','sail'],
  'spot-6':[314,277,430,'beach','sail'],
  'spot-7':[297,318,418,'stone','flowers','bench'],
  'spot-8':[327,303,433,'grass','flowers','pavilion'],
  'spot-9':[331,327,422,'plaza','cart','flags'],
  'spot-10':[331,308,436,'sea','sail'],
  'spot-11':[317,284,417,'yard','bonsai','gate'],
  'spot-12':[322,306,421,'wood','flowers','bench'],
  steel:[340,283,432,'plaza','sedan','flags'],
  gwanchok:[273,350,423,'stone','lanternStone','bonsai'],
  ecorium:[337,260,422,'grass','flowers','bench'],
  jeongnim:[278,284,428,'stone','lanternStone','pine'],
  muryeong:[332,244,425,'grass','flowers','bonsai'],
  gongsan:[313,280,431,'stone','pine','flags'],
  sudeok:[335,270,420,'yard','lanternStone','bonsai'],
  kkotji:[333,314,424,'beach','sail'],
  daecheon:[337,299,427,'beach','sail'],
  triad:[321,307,422,'stone','bonsai','lanternStone'],
  hyeonchung:[327,285,425,'stone','flowers','pine'],
  independence:[326,316,421,'plaza','flags','bonsai'],
  seohae:[347,255,435,'sea','sail'],
  port:[336,321,430,'sea','sail'],
  marina:[341,288,428,'sea','sail'],
  soriteo:[331,266,431,'plaza','bench','flags'],
  gallery:[315,269,435,'plaza','flowers','fountain'],
  farm:[315,269,429,'grass','flowers','cart'],
  picnic:[326,268,434,'grass','flowers','bench'],
  utdari:[323,287,419,'stone','cart','bench'],
  jinwi:[329,320,418,'grass','flowers','footbridge'],
  school:[309,295,419,'yard','lanternStone','bonsai'],
  sinjang:[327,312,414,'plaza','cart','cafe'],
  market:[330,320,420,'plaza','cart','sedan'],
  baedari:[328,294,420,'wood','flowers','pavilion'],
  songgwang:[319,325,422,'stone','bonsai','lanternStone'],
  juam:[338,291,433,'sea','sail'],
  nagan:[327,276,435,'yard','bonsai','flags'],
  dolmen:[305,264,430,'grass','flowers','pine'],
  seonam:[329,270,431,'stone','lanternStone','pine'],
  wetland:[325,268,435,'wood','flowers','bench'],
  hyanggyo:[324,299,419,'yard','flowers','gate'],
  drama:[322,321,418,'stone','sedan','cart'],
  jukdo:[300,332,420,'stone','flowers','lanternStone'],
  waon:[331,291,429,'beach','sail'],
  fort:[307,312,415,'grass','pine','flags'],
  garden:[339,303,423,'grass','flowers','fountain'],
  elephant:[327,307,428,'sea','sail'],
  samgilpo:[326,323,430,'sea','sail'],
  palbong:[329,270,433,'grass','pine','pavilion'],
  ganwol:[326,270,430,'sea','sail'],
  haemi:[342,267,433,'stone','pine','flags'],
  birdland:[314,282,436,'wood','flowers','bench'],
  smile:[306,308,420,'wood','lanternStone','pine'],
  gaesim:[316,306,417,'stone','flowers','lanternStone'],
  bowon:[313,328,424,'stone','lanternStone','bonsai'],
  pasture:[326,291,421,'grass','flowers','bench'],
  daffodil:[321,297,420,'yard','flowers','gate'],
  dongbu:[329,323,419,'plaza','cart','sedan']
};

const homeLayout=[
  ['hanok',286,220,401,'yard'],['plot',0,0,405,'yard'],
  ['hanok',322,259,413,'yard'],['apt',320,320,402,'street'],
  ['skyline',306,365,421,'glass']
];
// The fixed north name rail leaves less headroom. Keep the base at full
// scale, adjusting only the building so that the name still reads behind it.
const northHomes=[
  ['hanok',301,229,418,'yard'],['apt',271,235,418,'street'],
  ['skyline',244,262,426,'glass']
];
function placeTile(key,level,north){
  let layout=placeLayout[key];
  if(key==='land')[key,...layout]=homeLayout[level+1];
  if(key==='land-north')[key,...layout]=northHomes[level-1];
  if(key==='foundation')layout=[0,0,405,'earth'];
  const [w,h,y,ground]=layout;
  return illustratedTile(key,level,[w,h,y,'#ea9a73',ground],north,placeScenery,true);
}

function placeScenery({key,c,y,w,h,tier,level,north,water,sprite,onSurface,wash,bank,oval,line,lantern}){
  function prop(name,x,foot,width,mirror=false){
    const art=ssArt.get(name);
    onSurface(()=>wash(x+6,foot-5,width*.6,width*.18,'#211610b0'));
    sprite(name,x,foot,width,width*art.height/art.width,mirror);
  }
  function hero(){c.drawImage(djRelief(key,w,h,y),0,0,468,576)}
  if(key==='plot'||key==='foundation'){
    if(key==='plot'){
      prop('bonsai',139,297,105);
      bank(103,412,31);bank(312,459,34);
    }
    const corners=[[141,251],[358,297],[327,438],[110,393]];
    for(let i=0;i<4;i++){
      const [x,v]=corners[i],[x2,v2]=corners[(i+1)%4];
      if(i!==2){
        line(x,v-15,x2,v2-15,'#4d311c',3.5);
        line(x,v-16,x2,v2-16,'#ffe6a3',1.8);
      }
      wash(x+4,v+2,23,12,'#302314d9');
      oval(x,v,12,7,'#675441');oval(x,v-3,12,7,'#cabba4');
      c.fillStyle='#602e1b';c.fillRect(x-5,v-27,10,24);
      c.fillStyle='#c47940';c.fillRect(x-5,v-26,6,22);
      oval(x,v-27,5,3,'#ffde91');
      c.fillStyle='#eedbb4';c.fillRect(x-5,v-22,10,4);
    }
    return;
  }
  if(key==='hanok'){
    hero();
    prop('bonsai',109,415,level===1?105:85);
    if(level===1){prop('lanternStone',322,463,73,true);bank(162,440,23)}
    return;
  }
  if(key==='apt'){
    hero();prop('sedan',149,443,103);bank(323,461,36);
    return;
  }
  if(key==='skyline'){
    hero();prop('palms',118,436,92);prop('palms',323,477,76,true);
    prop('fountain',213,468,94);
    return;
  }
  const [,,,ground,left,right]=placeLayout[key];
  if(water){
    hero();
    if(tier>0)prop('cliff',324,466,79,true);
    if(tier>1)prop(left,116,422,90);
    if(tier===3){
      // Buoys on the water, with reflections below the floats.
      onSurface(()=>{
        for(let i=0;i<4;i++){
          const u=174+i*31,v=430+i*6;
          oval(u,v+5,13,4,'#defefec4');oval(u,v,6,6,i%2?'#ffd759':'#cd4828');
          oval(u-2,v-2,2,2,'#fff9d8');
        }
      });
      for(const [u,v] of [[90,241],[119,218],[138,242]]){
        for(const d of [-1,1]){
          line(u,v,u+d*10,v-7,'#576983',4);
          line(u,v-2,u+d*10,v-9,'#fff9ed',3);
        }
      }
    }
    return;
  }
  if(tier>=1 && ground!=='plaza')prop('pine',129,316,north?92:114);
  if(tier>=2 && ground!=='plaza')prop('pine',350,355,north?91:104,true);
  hero();
  if(tier>=1){
    bank(324,457,34);
    if(tier===1)bank(116,415,33);
  }
  if(tier>=2)prop(left,111,426,left==='sedan'?105:86);
  if(tier===3){
    prop(right,319,472,right==='flags'?72:94,true);
    if(ground==='plaza'||ground==='wood')lantern(264,461);
    else if(ground==='yard'||ground==='stone')bank(159,437,19);
    else prop('flowers',164,445,63);
  }
}
