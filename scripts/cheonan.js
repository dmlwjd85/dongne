// Dimensions are in the shared 468 × 576 physical tile camera. The west
// side of the frame is crowded, so leave room by the railway and the lake.
const caLayout={
  gwangdeok:[316,314,417,'#edad65','yard'],
  taehak:   [312,303,423,'#de682f','grass'],
  kyore:    [320,327,422,'#ffebd0','stone'],
  sundae:   [322,275,427,'#f28c63','plaza'],
  yugwan:   [320,284,426,'#f5b3c8','stone'],
  hongdae:  [312,292,423,'#96cbff','plaza'],
  gakwon:   [318,334,418,'#ffadce','yard'],
  seongseong:[325,283,430,'#88b7af','sea'],
  casport:  [347,264,428,'#db9261','plaza'],
  oven:     [314,318,422,'#ffabc6','grass'],
  samgeori: [335,279,424,'#bdc66a','yard'],
  walnut:   [305,347,419,'#f4aa5b','plaza'],
  cach:     [315,261,419,'#d1a4c4','stone'],
  cheonho:  [323,280,427,'#62c8ae','sea'],
  danceca:  [331,296,432,'#ffba55','plaza'],
  railca:   [318,267,422,'#ff9451','stone']
};
function cheonanTile(key,level){
  const north=['kyore','sundae','yugwan','hongdae','cheonho','danceca'].includes(key);
  return illustratedTile(key,level,caLayout[key],north,cheonanScenery,true);
}

function cheonanScenery({c,key,tier,w,h,y,sprite,onSurface,wash,bank,lantern,oval,rnd}){
  const decor={
    gwangdeok:['pine','lanternStone','gate'],taehak:['pine','cliff','deckca'],
    kyore:['bonsai','flowers','springseat'],sundae:['cart','bench','cauldron'],
    yugwan:['pine','flowers','wreath'],hongdae:['pine','satellite','telescope'],
    gakwon:['springseat','lanternStone','lotusca'],seongseong:['pine','cliff','egretca'],
    casport:['flags','cup','flags'],oven:['pine','bread','cafe'],
    samgeori:['willow','waypost','springseat'],walnut:['flowers','cartca','hodubox'],
    cach:['pine','flowers'],cheonho:['cliff','cliff'],danceca:['flags','flowers'],railca:['pine','bench']
  }[key];
  function add(name,x,foot,width,mirror=false){
    const art=ssArt.get(name);
    onSurface(()=>wash(x,foot-7,width*.59,14,'#281b11aa'));
    sprite(name,x,foot,width,width*art.height/art.width,mirror);
  }
  // Keep the first upgrade in view even on the lowest, wide buildings.
  const accent=key==='samgeori'||key==='gakwon';
  if(tier) add(decor[0],accent?340:108,accent?318:310,accent?154:119,accent);
  if(tier>=2&&!accent) add(key==='danceca'?'flags':'pine',350,346,111,true);
  // The road forks in front of Yeongnamnu. Leave the dirt tracks clear.
  if(key==='samgeori')onSurface(()=>{
    const path=new Path2D('M216 413 Q136 400 54 353 M216 413 Q311 398 413 366 M216 413 Q207 455 189 502');
    c.save();
    c.lineCap='round';
    for(const [weight,ink] of [[48,'#83502218'],[41,'#aa703c3c'],[36,'#d9ae6e'],[30,'#ebc890']]){
      c.lineWidth=weight;c.strokeStyle=ink;c.stroke(path);
    }
    for(let i=0;i<130;i++){
      const x=193+rnd()*32,v=417+rnd()*63;
      oval(x-(v-417)*.28,v,1+rnd()*2,.5+rnd(),i%2?'#975e2e55':'#ffebbc66',.2);
    }
    c.restore();
  });
  // Follow the railway trade from a handcart to a shop and a gift house.
  if(key==='walnut'&&tier<2){
    const k=tier?'shopca':'cartca';
    c.drawImage(djRelief(k,w*(tier?.99:.79),h*(tier?.76:.73),y),0,0,468,576);
  }else c.drawImage(djRelief(key,w,h,y),0,0,468,576);
  if(tier===1 && !['danceca','cheonho','seongseong'].includes(key))bank(109,415,36);
  if(tier>0 && !['seongseong','cheonho'].includes(key))bank(310,454,31);
  if(tier>=2)add(decor[1],114,425,key==='hongdae'?104:key==='samgeori'?92:87);
  if(tier===3){
    const width={walnut:143,samgeori:121,hongdae:113,kyore:122,taehak:118,gakwon:78,yugwan:78}[key]??97;
    add(decor[2],key==='walnut'?307:321,465,width,true);
    if(['gwangdeok','gakwon','samgeori','sundae'].includes(key))lantern(166,438);
    c.save();c.globalCompositeOperation='screen';
    if(key==='casport')for(const x of [99,331,388])wash(x,211,34,39,'#d3f6ffec');
    if(key==='hongdae')wash(269,175,76,71,'#84caff85');
    if(key==='walnut')wash(227,124,81,77,'#ffd369a8');
    if(key==='oven')wash(152,358,46,43,'#ffa60bcf');
    if(key==='seongseong')for(let n=0;n<16;n++){
      wash(94+n*17,323-32*Math.sin(n*.164),22,37,['#fd80b2','#8ad9ff','#ffd886'][n%3]);
    }
    c.restore();
  }
}
