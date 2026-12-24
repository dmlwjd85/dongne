// Project the roof, right wall, front and the walls of the hollow pagoda in
// one coordinate system. A horizontal run of 100 drops 21 pixels on the board.
// The visible roof recedes along the board's second axis (1.74 / 7.55).
function gyeongjuTower() {
  const art=document.createElement('canvas');
  art.width=200*3;art.height=361*3;
  const c=art.getContext('2d');
  c.scale(3,3);
  const depth=51,span=182,high=266,dx=1.74/7.55;
  function plane(x,z,h,a,b,d,e,fn) {
    c.save();
    c.transform(a,b,d,e,3+x+dx*z,55+x*.21-z+h);
    fn();
    c.restore();
  }
  const front=(x,z,y,fn)=>plane(x,z,y,1,.21,0,1,fn);
  const top=(x,z,y,fn)=>plane(x,z,y,1,.21,dx,-1,fn);
  const side=(x,z,y,fn)=>plane(x,z,y,dx,-1,0,1,fn);
  function grad(x,y,colors){
    const g=c.createLinearGradient(0,0,x,y);
    colors.forEach((p,i)=>g.addColorStop(i/(colors.length-1),p));
    return g;
  }
  function panel(x,y,w,h,color){
    c.fillStyle=color;c.fillRect(x,y,w,h);
  }
  function trim(path,stroke,w){
    c.strokeStyle=stroke;c.lineWidth=w;c.stroke(path);
  }
  // A single, open nine-storey silhouette in the glazing. Give the reveal
  // just enough depth to keep each eave readable from the high camera.
  const opening=new Path2D();
  opening.moveTo(91,16);
  const eaves=[];
  for(let i=0;i<9;i++){
    const w=31+i*4.25,y=48+i*21;
    eaves.push([w*.32,y-9],[w*.57,y-4],[w*.82,y-2],[w,y-4],
      [w*.91,y],[w*.66,y+4],[w*.60,y+5],[w*.60,y+12]);
  }
  const outline=[[3,29],[5,30],[5,36],...eaves,[43,235],[43,244]];
  for(const [x,y] of outline)opening.lineTo(91+x,y);
  for(const [x,y] of outline.reverse())opening.lineTo(91-x,y);
  opening.closePath();
  // Roof parapet, skylight rows and brushed metal frame.
  top(0,0,0,()=>{
    panel(0,0,span,depth,'#334b5a');
    panel(1,1,span-2,depth-2,grad(0,51,['#c7e1e3','#e6eef0','#8fa8af']));
    panel(4,4,span-8,depth-8,grad(0,51,['#80959e','#b7c6c6','#8c9e9e']));
    for(let x=6;x<178;x+=7)panel(x,5,.5,40,'#e8f4f681');
    for(const x of [13,67,121]){
      panel(x+3,12,49,27,'#526f7c');
      panel(x,11,47,26,'#ebeddd');
      panel(x+1,12,45,24,grad(0,27,['#204557','#5696ab','#9dc0cf']));
      for(let n=1;n<=6;n++)panel(x+6.6*n,12,.75,24,'#e1eff2');
      panel(x,24,47,.7,'#e1eff2');
    }
    panel(0,0,span,2,'#ffedc8');
  });
  side(span,0,0,()=>{
    panel(-1,0,depth+1,high,grad(0,high,['#22587e','#356386','#194269','#4c6c77','#736863']));
    for(let j=0;j<7;j++)panel(j*7.3,0,1.4,high,'#9eb6b9');
    for(let i=0;i<high;i+=7)panel(0,i,depth,1,'#1c3746');
    panel(0,0,depth,2,'#e1d8c8');
    panel(0,high-15,depth,15,'#283d48');
    for(let i=1;i<7;i++)panel(i*7,high-15,1.4,15,'#a19c8a');
  });
  const wall=new Path2D();wall.rect(0,0,span,high);wall.addPath(opening);
  front(0,0,0,()=>{
    c.save();c.clip(opening);
    for(let s=9;s>=0;s-=.5){
      c.save();c.translate(s*.48,-s);
      c.fillStyle=s===9?'#132338':s===0?'#f2d393':'#604b37';c.fill(wall,'evenodd');
      if(s%3===0)trim(opening,'#d3ae7585',.8);
      c.restore();
    }
    c.restore();
    c.save();c.clip(wall,'evenodd');
    panel(0,0,span,high,grad(0,high,['#245880','#589bc7','#89bfd4','#98b5bd','#baa180','#4c5856']));
    // Bands of reflected sky and a darker wooded horizon break up the glass.
    const clouds=new Path2D('M-5 33 L110 0H141L-4 100Z M40 205L176 87L196 105L18 247Z M136 66L200 10V50Z');
    c.fillStyle='#e7f9ff42';c.fill(clouds);
    for(let i=0;i<span;i+=2){
      const crest=217+5*Math.sin(i*.1)+14*Math.sin(i*.034)+2*Math.sin(4*i);
      panel(i,crest,2,245-crest,'#33403270');
    }
    for(let x=0;x<26;x++){
      for(let y=0;y<35;y++){
        const v=Math.cos(3.1*x+.62*y)*Math.sin(x*7.9-y);
        panel(x*7,y*7,7,7,v>0?'#0c30401f':'#ffffff19');
        if(v>.64 && y>28)panel(1+x*7,1+y*7,5,3,'#ffda8b');
      }
      panel(x*7,0,.85,245,'#184260bf');
      panel(x*7+.85,0,.8,245,'#dae9ecbf');
    }
    for(let n=0;n<245;n+=7){
      panel(0,n,182,.7,'#143753bc');panel(0,n+.7,182,.6,'#fffdf991');
    }
    panel(1,0,181,2,'#f9edcf');
    for(const x of [1,19,161,180])panel(x,2,1.6,241,'#eceadbab');
    panel(0,241,182,25,'#273640');
    for(let i=0;i<26;i++){
      panel(7*i,245,5,19,i%3?'#5b8893':'#bd9770');
      panel(7*i,250,5,2,'#fde6af');
    }
    for(const x of [0,17,34,51,127,144,161,178]){
      panel(x,243,4,23,'#8c775d');panel(x,243,2.2,23,'#ead5b3');
    }
    panel(0,242,182,2.5,'#efe0be');
    panel(0,264,182,2,'#c5c5b4');
    c.restore();
    trim(opening,'#243746',3.6);
    trim(opening,'#edcb96',1.8);
    trim(opening,'#fff4cf',.6);
  });
  ssArt.set('gjexpo',art);
}
