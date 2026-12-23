// Offline 2× artwork. Extrude a single silhouette vertically, so the lip and
// the wall of a button meet even when the game shears it onto a corner cell.
const inlayCache = new Map();
function drawPlinth(ctx,level,lift=0){
  const depth=level<0?7:43+lift, id=(level<0?'down':level===3?'crown':'raised')+lift;
  if(!inlayCache.has(id)){
    const el=document.createElement('canvas');
    // The caller translates up by lift. Reserve the same amount below the
    // offscreen cache so the lower rounded corner survives that translation.
    el.width=936;el.height=(576+lift)*2;
    const c=el.getContext('2d'),angle=Math.atan(.21);
    c.scale(2,2);
    c.translate(234,343);
    function band(cols){
      const g=c.createLinearGradient(-190,0,190,0);
      cols.forEach((col,i)=>g.addColorStop(i/(cols.length-1),col));
      return g;
    }
    const bronze=band(['#764026','#ffdb84','#fff1ba','#cb8943','#92511e','#e4ae57','#fff1b0','#b56b29','#70452b']);
    const walnut=band(['#43211c','#98603b','#844326','#6d321d','#723a26','#51251a','#68311c','#411b13','#281316']);
    const enamel=band(['#0d2429','#467a71','#184e4c','#1d4946','#153a3b','#102e31','#245451','#0d262b','#101d22']);
    function plate(drop,inset,paint){
      c.save();c.translate(0,drop);c.rotate(angle);
      c.fillStyle=paint;c.beginPath();
      c.roundRect(-175+inset,-141+inset,350-2*inset,282-2*inset,35-inset*.55);
      c.fill();c.restore();
    }
    plate(depth,0,'#32191a');
    if(level>=0){
      // A narrow recessed enamel band above the lower brass bead.
      plate(39+lift,0,walnut);plate(35+lift,0,bronze);plate(32+lift,0,'#301d17');
      if(lift){
        plate(30+lift,0,enamel);
        plate(19+lift,0,bronze);
        plate(16+lift,0,walnut);
        plate(34,0,bronze);
        plate(31,0,'#241b15');
      }
      plate(30,0,enamel);
      c.save();c.translate(0,23);c.rotate(angle);
      for(let i=-6;i<=6;i++){
        const x=i*22,large=i===0||Math.abs(i)===6, size=large?4.9:2.2;
        c.fillStyle=large?'#fee395':'#b68a47';
        c.beginPath();c.moveTo(x-size*1.55,141);c.lineTo(x,141-size);
        c.lineTo(x+size*1.55,141);c.lineTo(x,141+size);c.fill();
        if(large){c.fillStyle='#773f22';c.fillRect(x-1.6,139.5,3.2,3.2)}
      }
      c.restore();
      plate(16,0,'#261f1b');plate(14,0,bronze);plate(12,0,walnut);
      plate(9,0,'#542917');
    }
    plate(5,0,'#6b3a22');plate(3,0,bronze);
    plate(0,0,level<0?'#9a6c46':'#ffedb2');plate(0,2,bronze);
    plate(0,6,'#492719');plate(0,8,level===3?enamel:walnut);
    plate(0,12,bronze);plate(0,14,'#694328');plate(0,16,'#4d432b');
    inlayCache.set(id,el);
  }
  ctx.drawImage(inlayCache.get(id),0,0,468,576+lift);
}

// Local surface coordinates. All ornament stays inside the same rim. Seeded
// flecks and paving keep their registration between construction stages.
function pave({c,ground,rnd,line,oval,wash,paths=true}){
  const sea=ground==='sea'||ground==='beach',city=ground==='plaza'||ground==='glass';
  const colors=sea?['#123c59','#14778c','#51b4b6','#0c5674']:
    ground==='glass'?['#535868','#b8d5d8','#eae8d6','#588189']:
    city?['#58473c','#ad8965','#e5c29b','#896855']:
    ground==='earth'?['#614430','#af7d50','#d8b885','#8c6d4b']:
    ['#32452b','#738243','#abb763','#4e783e'];
  const field=c.createLinearGradient(-142,-115,126,126);
  colors.forEach((col,i)=>field.addColorStop(i/3,col));
  c.fillStyle=field;c.fillRect(-160,-130,320,260);
  for(let i=0;i<145;i++)wash(rnd()*320-160,rnd()*260-130,12+rnd()*36,6+rnd()*18,i%2?'#1c270f38':'#fff69a35');
  function paving(x,y,cols,rows,width,height,palette){
    for(let j=0;j<rows;j++)for(let k=0;k<cols;k++){
      const u=x+k*width+(cols>1?j%2*width*.5:0),v=y+j*height;
      c.fillStyle='#493f37b8';c.fillRect(u,v,width,height);
      c.fillStyle=palette[Math.floor(rnd()*palette.length)];
      c.fillRect(u+.65,v+.45,width-1.25,height-1.5);
      line(u+1,v+1,u+width-1,v+1,'#fff9de9e',1.1);
    }
  }
  if(sea){
    if(ground==='beach'){
      c.fillStyle='#eed099';c.beginPath();c.moveTo(-160,130);
      c.bezierCurveTo(-60,82,95,128,160,29);c.lineTo(160,130);c.fill();
      c.strokeStyle='#fffbe5cb';c.lineWidth=6;c.stroke();
    }
    for(let i=0;i<1100;i++){
      const x=rnd()*320-160,y=rnd()*260-130;
      oval(x,y,1+rnd()*9,.4+rnd(),i%3?'#deffff60':'#06467551',-.22);
    }
  }else if(city){
    const glass=ground==='glass';
    paving(-191,-130,16,19,24,14,glass?['#b5c6c8','#c5d9da','#d2dfdc']:['#c39874','#cca889','#dcc2a1','#d9b68f']);
    c.save();c.scale(1,.68);
    for(const [r,w,col] of [[144,10,'#58463f'],[147,2,'#fff2c1'],[141,2,'#ffdb95'],[122,3,'#fff1c6']]){
      c.beginPath();c.arc(0,0,r,0,Math.PI*2);c.lineWidth=w;c.strokeStyle=col;c.stroke();
    }
    c.restore();
    if(glass){
      for(const x of [-100,100]){
        oval(x,74,61,36,'#776a51');oval(x,72,61,36,'#fff2c2');
        oval(x,72,55,31,'#236d86');oval(x,76,53,27,'#41bace');
        for(let i=0;i<30;i++)oval(x+rnd()*72-36,66+rnd()*25,2+rnd()*6,.9,'#dbffff98');
      }
    }
  }else if(ground==='street'){
    paving(-180,24,19,14,19,8,['#b57965','#d59374','#a26e60']);
    c.fillStyle='#524c49';c.fillRect(-160,73,320,46);
    c.fillStyle='#676565';c.fillRect(-160,78,320,39);
    for(let j=-160;j<160;j+=25)line(j,96,j+14,96,'#ffe9ab',2);
    for(let j=-160;j<160;j+=13)line(j,72,j+12,72,'#e0d4b8',4);
    for(let j=0;j<6;j++)line(51,79+j*7,72,79+j*7,'#eee6cf',4.4);
  }else{
    if(ground==='earth'||ground==='yard'){
      c.fillStyle=ground==='earth'?'#bd8d60':'#d8bf8d';c.beginPath();c.roundRect(-133,-102,266,185,33);c.fill();
      if(ground==='earth'){
        for(let i=-4;i<=4;i++)line(i*27,-91,i*27,72,'#93633e9a',1.4);
        for(let i=-3;i<=3;i++)line(-108,i*24,108,i*24,'#fff2b772',1.5);
      }
    }
    const wood=ground==='wood';
    if(wood)paving(-45,28,1,9,90,11,['#a86a46','#cd915b','#ba7846']);
    else if(paths)for(let i=0;i<7;i++){
      const x=ground==='grass'?Math.sin(i*.9)*14:0,y=37+i*14;
      const width=ground==='grass' ? 29 : 53;
      for(const [offset,color] of [[3,'#544e3d'],[0,i%2?'#d9c8a7':'#efe0c4']]){
        c.fillStyle=color;c.beginPath();c.roundRect(x-width/2,y+offset,width,11,4);c.fill();
      }
    }
  }
  for(let i=0;i<2350;i++){
    const x=rnd()*320-160,y=rnd()*260-130;
    line(x,y,x+rnd()*3-1,y-rnd()*3,i%2?'#fffcd343':'#24211230',.6+rnd());
  }
  c.strokeStyle='#27190455';c.lineWidth=5;c.beginPath();c.roundRect(-158,-127,316,254,28);c.stroke();
}
