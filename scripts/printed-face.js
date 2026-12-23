// Printed directly in the board plane. Use the inverse of city.js placement,
// with no pedestal, extruded edge, cast shadow or pixels above the tile.
// Bake grayscale here so joining a room does not transcode 27 caps at runtime.
function printedFace(key,ground) {
  const art=ssArt.get(key==='bakery'?'bakery0':key);
  if(!art)throw Error('Missing picture for '+key);
  const out=document.createElement('canvas');
  out.width=468;out.height=576;
  const c=out.getContext('2d');
  const water=ground==='sea'||ground==='beach';
  let seed=[...key].reduce((n,s)=>n*17+s.charCodeAt(0)|0,33);
  const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  c.setTransform(9.25*36/340,1.94*36/340,-1.74*36/270,7.55*36/270,234,9.528*36);
  function card(inset,ink){
    c.beginPath();c.roundRect(-168+inset,-133+inset,336-2*inset,266-2*inset,24-inset*.6);
    c.fillStyle=ink;c.fill();
  }
  card(0,'#494949');card(3,'#b2b2b2');card(6,'#fcfcfc');card(11,'#858585');
  const sky=c.createLinearGradient(0,-122,0,126);
  for(const [p,tint] of [[0,'#b8b8b8'],[.42,'#f4f4f4'],[.64,'#c8c8c8'],[1,water?'#585858':'#969696']])sky.addColorStop(p,tint);
  card(13,sky);c.clip();
  // Distant ridges and light on the water extend to the edge of the print.
  c.fillStyle='#fff9';c.beginPath();c.arc(-101,-69,23,0,Math.PI*2);c.fill();
  for(let i=0;i<3;i++){
    c.beginPath();c.moveTo(-160,130);
    let v=rand()*25;
    for(let x=-160;x<=165;x+=4){
      v=(v+rand()*10-4.5)*.945;
      c.lineTo(x, -24+23*i+13*Math.sin(x*.033+i*2)+v);
    }
    c.lineTo(165,130);c.fillStyle=['#c1c1c1','#aaa','#939393'][i];c.fill();
  }
  const floor=c.createLinearGradient(0,28,0,116);
  floor.addColorStop(0,water?'#858585':'#aaa');floor.addColorStop(1,water?'#666':'#d8d8d8');
  c.fillStyle=floor;c.fillRect(-160,25,320,110);
  for(let i=0;i<600;i++){
    c.fillStyle=i%3?'#fff3':'#2222';
    c.fillRect(rand()*320-160,25+rand()*95,1+rand()*(water?22:7),.5+rand()*1.1);
  }
  const k=Math.min(284/art.width,211/art.height);
  const w=art.width*k, h=art.height*k;
  c.imageSmoothingQuality='high';
  c.filter='grayscale(1) contrast(1.12)';
  c.drawImage(art,-w/2,Math.min(99-h,-h*.53),w,h);
  c.filter='none';
  const shade=c.createLinearGradient(0,-120,0,120);
  shade.addColorStop(0,'#ffffff21');shade.addColorStop(.7,'#ffffff08');shade.addColorStop(1,'#15151550');
  c.fillStyle=shade;c.fillRect(-160,-125,320,250);
  return out.toDataURL('image/webp',.92);
}
