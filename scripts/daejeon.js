// Offline only. Sizes are on the shared 468 × 576 button; foot is the contact Y.
// North-side silhouettes are intentionally lower to leave room for the name rail.
const djLayout={
  dam:      [350,296,398,'#a0d7ed','sea'],
  trail:    [331,340,411,'#ef8918','grass'],
  dongchun: [344,251,431,'#ffbdae','stone'],
  stadium:  [341,253,432,'#ffd04a','grass'],
  bridge:   [353,225,431,'#479cbb','sea'],
  spa:      [321,247,432,'#d16b32','stone'],
  science:  [336,340,408,'#638bbb','plaza'],
  hanbit:   [297,376,410,'#e87aa5','plaza'],
  arboretum:[352,301,410,'#ec5d87','grass'],
  safari:   [334,327,414,'#ef993d','grass'],
  office:   [358,280,404,'#feca42','stone'],
  bakery:   [357,349,406,'#ffb75a','plaza'],
  hall:     [333,308,412,'#f48288','plaza'],
  lake:     [326,290,429,'#ec9fbd','sea'],
  midnight: [326,305,428,'#efbb4c','plaza'],
  station:  [353,291,414,'#f5a05a','plaza']
};

// The bakery changes building and storefront at every stage. Do not obscure
// its fascia, shop window or the line of customers with foreground props.
function daejeonTile(key,level){
  const north=['dongchun','stadium','bridge','spa','lake','midnight'].includes(key);
  const layout=key==='bakery'?[
    [248,214],[266,229],[296,259],[330,311],[356,362]
  ][level+1].concat(djLayout.bakery.slice(2)):djLayout[key];
  return illustratedTile(key,level,layout,north,daejeonScenery);
}

function daejeonScenery({key,tier,water,y,w,h,sprite,wash,bank,lantern,north,oval,line,rnd}){
  function prop(name,x,foot,width,mirror=false){
    const art=ssArt.get(name);
    wash(x,foot-6,width*.62,14,'#211610a8');
    sprite(name,x,foot,width,width*art.height/art.width,mirror);
  }
  const left=(name,width=100)=>prop(name,110,433,width);
  const right=(name,width=101)=>prop(name,317,473,width,true);
  const corner=['hall','lake','midnight','station'].includes(key);
  if(tier>=1 && !water && !corner){
    const tree=['office','hanbit','arboretum','bakery'].includes(key)?'bench':'pine';
    prop(tree,119,326,north?107:133);
    if(tier>=2)prop('pine',349,355,114,true);
  }
  // Keep the line of customers above the front bevel.
  if(key==='bakery'){
    sprite('bakery'+tier,233,y,w,h);
    if(tier===0){ bank(111,408,35);bank(334,454,32); }
    if(tier===1){ left('flowers',79);right('bread',74); }
    if(tier===2){ left('cart',99);right('flowers',75); }
    if(tier===3){ left('cart',115);right('bread',94); }
    return;
  }
  sprite(key,234,y,w,h);
  if(corner){
    if(key==='lake'){ left('cliff',76);right('cliff',72); }
    else if(key==='midnight'){lantern(115,432);lantern(310,462)}
    else{ left('flowers',90);right('flowers',85); }
    return;
  }
  if(water){
    if(tier>0){left('cliff',94);right('cliff',82)}
    if(tier>1)left(key==='bridge'?'bench':'pine',108);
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
      else right('pavilion',106);
      lantern(158,440);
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
    const name={stadium:'cup',science:'satellite',hanbit:'fountain',arboretum:'bench',
      safari:'pine',dongchun:'bench',office:'bench',spa:'pavilion',trail:'pine'}[key];
    left(name,104);
  }
  if(tier===3){
    const name={stadium:'bench',science:'telescope',hanbit:'telescope',arboretum:'cafe',
      safari:'bench',dongchun:'pine',office:'fountain',spa:'bench',trail:'pavilion'}[key];
    right(name,115);
    if(trail||key==='dongchun')prop('footbridge',211,466,102);
    else {lantern(164,442);lantern(267,459)}
  }
}
