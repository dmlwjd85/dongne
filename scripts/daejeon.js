// Offline only. Sizes are on the shared 468 × 576 button; foot is the contact Y.
// North-side silhouettes are intentionally lower to leave room for the name rail.
let djRelief;
const djLayout={
  dam:      [332,323,420,'#a0d7ed','sea'],
  trail:    [315,330,425,'#ef8918','grass'],
  dongchun: [327,247,435,'#ffbdae','stone'],
  stadium:  [382,304,446,'#ffd04a','plaza'],
  bridge:   [359,235,434,'#479cbb','sea'],
  spa:      [316,241,437,'#d16b32','stone'],
  science:  [309,319,423,'#638bbb','plaza'],
  hanbit:   [295,374,421,'#e87aa5','plaza'],
  arboretum:[329,306,424,'#ec5d87','grass'],
  safari:   [323,325,426,'#ef993d','grass'],
  office:   [328,322,416,'#feca42','stone'],
  bakery:   [334,374,405,'#ffb75a','plaza'],
  hall:     [310,334,415,'#f48288','plaza'],
  lake:     [312,291,430,'#ec9fbd','sea'],
  midnight: [313,303,428,'#efbb4c','plaza'],
  station:  [323,307,414,'#f5a05a','plaza']
};

// The bakery changes building and storefront at every stage. Do not obscure
// its fascia, shop window or the line of customers with foreground props.
function daejeonTile(key,level){
  const north=['dongchun','stadium','bridge','spa','lake','midnight'].includes(key);
  const layout=key==='bakery'?[
    [245,250],[260,273],[287,303],[306,355],[334,374]
  ][level+1].concat(djLayout.bakery.slice(2)):djLayout[key];
  return illustratedTile(key,level,layout,north,daejeonScenery,true);
}

function daejeonScenery({c,onSurface,key,tier,level,water,y,w,h,sprite,wash,bank,lantern,north,oval,line,rnd}){
  function prop(name,x,foot,width,mirror=false){
    const art=ssArt.get(name);
    onSurface(()=>wash(x+4,foot-6,width*.57,13,'#211610ad'));
    sprite(name,x,foot,width,width*art.height/art.width,mirror);
  }
  const left=(name,width=100)=>prop(name,110,433,width);
  const right=(name,width=101)=>prop(name,317,473,width,true);
  const corner=['hall','lake','midnight','station'].includes(key);
  if(key==='stadium'){
    // An open view through the roof to the pitch. The light banks are
    // registered to the canopy, even when the bowl scales between tiers.
    const k=[.87,.89,.94,.98,1][level+1];
    w*=k;h*=k;
    c.drawImage(djRelief(key,w,h,y),0,0,468,576);
    if(tier>0)prop('flags',334,465,63);
    c.save();c.globalCompositeOperation='screen';
    if(tier>1){
      for(const [u,v] of [[.31,.215],[.425,.197],[.56,.205],[.692,.236]]){
        const x=234+(u-.5)*w,top=y-h*(1-v)+.112*(x-234);
        wash(x,top,w*.105,27,'#a3e0ffdf');
        if(tier===3){
          wash(x,top,39,4,'#eefbffed');
          wash(x,top,4,27,'#ffffffdf');
        }
        for(let j=-1;j<=1;j++){
          const a=x+j*5;
          wash(a,top,8,13,'#fffad7');
          oval(a,top,2.1,2.5,'#ffffff');
        }
      }
    }
    if(tier===3){
      wash(226,398,64,33,'#ffa838bd');
    }
    c.restore();
    if(tier===3)prop('cup',102,422,82);
    return;
  }
  if(tier>=1 && !water && !corner){
    const tree=['office','hanbit','arboretum','bakery'].includes(key)?'bench':'pine';
    prop(tree,133,314,north?104:122);
    if(tier>=2)prop('pine',349,355,114,true);
  }
  const name=key==='bakery'?'bakery'+tier:key;
  c.drawImage(djRelief(name,w,h,y),0,0,468,576);
  // Keep the line of customers above the front bevel.
  if(key==='bakery'){
    if(tier===0){ bank(111,408,35);bank(334,454,32); }
    if(tier===1){ left('flowers',78);right('bread',69); }
    if(tier===2){ prop('cart',121,427,89);right('flowers',75); }
    if(tier===3){ prop('cart',119,427,95);prop('bread',325,475,75,true); }
    return;
  }
  if(corner){
    if(key==='lake'){ left('cliff',76);right('cliff',72); }
    else if(key==='midnight'){lantern(115,432);lantern(310,462)}
    else{ left('flowers',90);right('flowers',85); }
    return;
  }
  if(water){
    // Project a pair of stone landings under the viewing garden and the
    // pavilion. Their front edges follow the same course as the deck.
    if(tier>1)onSurface(()=>{
      function bankStones(x,y,width){
        wash(x,y+5,width*.71,21,'#052434d0');
        c.save();c.translate(x,y);c.rotate(Math.atan(.21));
        for(const [offset,color] of [[7,'#354e4b'],[4,'#82725d'],[0,'#d5bc92']]){
          c.beginPath();c.roundRect(-width/2,offset-25,width,29,7);
          c.fillStyle=color;c.fill();
        }
        for(let i=1;i<5;i++){
          const u=(i/5-.5)*width;
          line(u,3,u,10,'#443326c0',1.5);
        }
        line(6-width/2,3,width/2-6,3,'#fff3cd',1.6);
        c.restore();
      }
      bankStones(122,429,109);
      if(key==='dam'&&tier===3)bankStones(315,468,91);
    });
    if(tier>0){left('cliff',94);right('cliff',82)}
    if(tier>1)prop(key==='bridge'?'bench':'pine',111,427,101);
    if(tier===3){
      if(key==='bridge'){
        // Low lit water jets echo the two Expo arches, leaving the deck clear.
        for(let j=0;j<7;j++){
          const x=184+j*20, foot=426+j*3, height=26+Math.sin(j*Math.PI/6)*42;
          wash(x,foot,23,11,j<3?'#ff887696':'#6ebeffb8');
          oval(x,foot,12,3,'#ceffffb0');
          for(let k=0;k<45;k++){
            const t=rnd(), dx=(rnd()-.5)*(4+t*t*16), top=foot-t*height;
            line(x+dx,top,x+dx*.9,top+4,k%3?'#eafcffbb':'#94edffff',1.4);
          }
        }
      }
      else prop('pavilion',315,468,101,true);
      lantern(158,433);
    }
    return;
  }
  const trail=key==='trail';
  bank(126,421,38);bank(316,456,37);
  if(tier>0){
    left(trail||key==='safari'?'cliff':'flowers',85);
    right('flowers',88);
  }
  if(tier>1){
    const name={science:'satellite',hanbit:'fountain',arboretum:'bench',
      safari:'pine',dongchun:'bench',office:'bench',spa:'pavilion',trail:'pine'}[key];
    left(name,104);
  }
  if(tier===3){
    const name={science:'telescope',hanbit:'telescope',arboretum:'cafe',
      safari:'bench',dongchun:'pine',office:'fountain',spa:'bench',trail:'pavilion'}[key];
    right(name,name==='telescope'?95:105);
    if(trail||key==='dongchun')prop('footbridge',211,466,102);
    else {lantern(164,442);lantern(267,459)}
  }
}
