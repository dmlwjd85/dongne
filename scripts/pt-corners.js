// Offline ink and gouache miniatures. Board-space pixels, origin at the tile centre.
// The same artwork is used on the rim, in the atlas and on the home screen.
function ptMiniature(c,id){
  const ink='#432e24',cream='#fff1cc',gold='#e3a646',red='#bb4334',navy='#253c4c';
  c.lineJoin=c.lineCap='round';
  const draw=(p,k,b=ink,l=2)=>{if(k){c.fillStyle=k;c.fill(p)}if(b){c.strokeStyle=b;c.lineWidth=l;c.stroke(p)}};
  const path=(d,...opts)=>draw(new Path2D(d),...opts);
  const line=(d,k=ink,l=1.7)=>path(d,null,k,l);
  const oval=(x,y,w,h,...opts)=>{const p=new Path2D();p.ellipse(x,y,w,h,0,0,Math.PI*2);draw(p,...opts)};
  const rect=(x,y,w,h,k,r=0,b=null,l)=>{const p=new Path2D();p.roundRect(x,y,w,h,r);draw(p,k,b,l)};
  const grad=(x,y,u,v,...ks)=>{const g=c.createLinearGradient(x,y,u,v);ks.forEach((k,i)=>g.addColorStop(i/(ks.length-1),k));return g};
  const at=(x,y,angle,s,fn)=>{c.save();c.translate(x,y);c.rotate(angle);c.scale(s,s);fn();c.restore()};
  const shadow=(x,y,w,h)=>oval(x,y,w,h,'#4c2b2055',null);
  const brass=(x,y,w)=>grad(x-w,y-w,x+w,y+w,'#a05c22','#ffdf7e','#fff0ae','#da8c2c','#915019');
  function pine(x,y,s=1){
    at(x,y,0,s,()=>{
      shadow(2,1,11,4);
      line('M-1 0L2 -10L-2 -21M1 -8L-7 -14',ink,5);
      line('M-2 0L1 -10L-3 -21','#bc844b',1.7);
      for(const [a,b,r] of [[-5,-13,7],[5,-16,7],[-1,-23,9]]){
        oval(a,b,r,r*.82,grad(a,b-r,a,b+r,'#9cac50','#526c32','#2e503e'),ink,1.5);
        line('M'+(a-r*.68)+' '+(b-1)+'q2 -4 6 -4','#d3d66d',2.3);
      }
    });
  }
  function stone(x,y,r){
    at(x,y,0,r,()=>{
      path('M-8 1L-5 -5L1 -7L6 -4L9 2L4 5L-6 4Z','#887767',ink,1.4);
      path('M-7 1L-4 -5L1 -6L6 -4L0 1Z','#d8c39b',null);
    });
  }
  function hall(){
    shadow(3,23,60,24);
    pine(-55,-9,1.05);pine(55,-7,1.22);
    // A stepped civic plaza and a glazed administrative building.
    at(0,0,0,1,()=>{
      c.transform(1,.19,0,1,0,0);
      path('M-59 33L-49 -10L59 -10L52 33L44 43H-54Z','#bba980');
      path('M-58 30L-48 -12H60L51 30Z','#eee0bd');
      for(let n=-40;n<=40;n+=10)line('M'+n+' 30l6 -32','#bba789',1);
      for(let n=0;n<=2;n++)line('M-52 '+(11+n*8)+'h101','#bba789',1);
      function wing(x,y,w,h,rows){
        at(x,y,0,1,()=>{
          path('M0 0h'+w+'l14 -19v-'+h+'h-'+w+'L0 -'+h+'Z','#968574');
          rect(0,-h,w,h,'#f3dfbb',0,ink);
          path('M-2 -'+h+'l15 -19h'+(w+3)+'l-15 19Z','#faedcf');
          line('M3 -'+(h+3)+'h'+(w-5)+'l10 -13','#aa997f',2);
          for(let j=0;j<rows;j++){
            const t=-h+4+j*11;
            rect(2,t,w-4,8,grad(1,t,2,t+9,'#305164','#739fab','#b4d9d0'),0,ink,1);
            for(let a=7;a<w-3;a+=7)rect(a,t,1.5,8,'#f5e6c6');
            path('M'+(w+2)+' '+(t-2)+'l10 -14v7l-10 14Z','#374e56',ink,1);
          }
          rect(0,-h,w,2.5,cream);
        });
      }
      wing(-43,5,74,55,4);
      wing(-50,17,29,30,2);
      wing(12,15,25,30,2);
      wing(-13,15,23,74,6);
      rect(-10,-56,17,68,grad(-9,-39,10,-28,navy,'#69959b','#305363'),1,ink,1.4);
      for(let j=-7;j<=6;j+=5)rect(j,-55,1,61,'#a3cdc9');
      oval(-1,-46,6.5,6.5,cream,ink,1.4);line('M-1 -50v4l3 2',ink,1.4);
      for(let j=0;j<4;j++)rect(-20+j*2,24-j*3,37-j*4,4,'#e6d3b5',.5,ink,1);
      rect(-14,-1,26,5,'#856b51',0,ink);
      for(const x of [-12,7])rect(x,3,3,13,cream,0,ink,1);
      path('M-18 -2l6 -9h34l-7 9Z','#47616c');
      line('M-15 -3H14','#87b9b1',2);
      for(let x of [-48,26])rect(x,21,18,6,'#688449',3,ink,1.4);
    });
    pine(44,31,1.04);pine(54,22,.69);pine(-53,7,.86);
    // The chequered departure flag stands in the foreground.
    oval(-51,37,9,4,'#b68954');
    line('M-51 35V-13',ink,4);line('M-52 35V-12',cream,1.2);
    oval(-51,-14,3,3,gold,ink,1.4);
    at(-50,-10,0,1,()=>{
      const p=(x,y)=>x+' '+(y+3*Math.sin(x/5));
      const flag='M0 0Q8 5 16 0T32 0V22Q24 17 16 22T0 22Z';
      path(flag,'#fff8e7');
      for(let j=0;j<3;j++)for(let i=j%2;i<4;i+=2){
        const x=i*8,y=j*7.3;
        path('M'+p(x,y)+'L'+p(x+8,y)+'L'+p(x+8,y+7.3)+'L'+p(x,y+7.3)+'Z','#312825',null);
      }
      line(flag);
    });
  }
  function island(){
    const cliff='M-48 17Q-41 9 -39 -4L-26 -14L-6 -18L22 -17L33 -7L43 2L48 23Q46 31 31 31L20 39L-2 42L-22 36L-39 34L-49 28Z';
    line(cliff,'#daf9ed',10);line(cliff,'#57aeaf',6);
    path(cliff,grad(-38,0,34,31,'#cfad78','#8e6953','#65504b','#ae855c'));
    for(let j=-39;j<=36;j+=14)path('M'+j+' 14l-4 15l8 2l2 -17','#edd5a63d',null);
    path('M-45 11L-36 -6L-21 -16L-1 -20L21 -16L36 -6L43 9Q37 16 28 16L19 23L-5 26L-26 19L-38 19Z',grad(0,-21,0,25,'#53825a','#a4b951','#e0bf71'));
    pine(-32,5,.98);pine(-19,9,.7);pine(31,9,.82);
    shadow(7,10,23,8);
    oval(4,10,19,6,'#a79580');
    path('M-12 8L-6 -50H14L20 8Q5 16 -12 8Z',grad(-11,0,19,0,'#eadbbd','#fffbea','#f9f1d9','#9ba3a1'),ink,2.4);
    path('M-8 -32Q3 -27 16 -32L17 -20Q5 -15 -9 -20Z','#bb4631',ink,1);
    rect(0,-2,7,13,navy,3,ink,1);
    for(const y of [-40,-27,-12])rect(2,y,4,6,navy,2);
    oval(4,-48,19,6,'#c3b29b');
    rect(-7,-66,22,17,brass(3,-59,10),2,ink);
    for(let x=-11;x<=19;x+=5)line('M'+x+' -47v-8',ink,1.3);
    oval(4,-55,18,4,null,ink,1.5);
    for(let x=-6;x<16;x+=7)line('M'+x+' -50v-15');
    path('M-12 -66Q-5 -76 3 -78Q13 -77 20 -66Q9 -60 -12 -66Z',grad(-8,-76,13,-63,'#ffb15d',red,'#772c25'));
    oval(4,-79,3,4,gold,ink,1.4);
    oval(3,-59,2.7,4,'#ffffd8',null);
    for(const [x,y,r] of [[-47,27,.85],[-35,34,.6],[37,31,1],[49,23,.64],[8,24,.68],[-22,15,.56]])stone(x,y,r);
    for(const [x,y,s] of [[-42,-42,1],[39,-33,.93],[48,-51,.6]]){
      at(x,y,-.22,s,()=>{const d='M-11 -4Q-4 -6 0 1Q4 -6 11 -3';line(d,ink,5);line(d,'#fffef2',2.5)});
    }
  }
  function festival(){
    at(0,0,.2,1,()=>shadow(0,25,53,16));
    for(const x of [-57,54]){
      line('M'+x+' -49v65',ink,5);line('M'+(x-1)+' -49v65','#bf793e',2);
      oval(x,-50,3.5,4,brass(x,-50,4),ink,1.3);
    }
    const y=x=>-47+12*(1-(x/56)**2);
    for(let x=-55,n=0;x<48;x+=14,n++){
      path('M'+x+' '+y(x)+'L'+(x+12)+' '+y(x+12)+'L'+(x+6)+' '+(y(x+6)+14)+'Z',[red,gold,'#346a86','#65905e'][n%4],ink,1.5);
    }
    line('M-57 -47Q0 -23 54 -47',ink,2.6);
    // Sangmo and its long looping white streamer.
    const ribbon='M-38 -22C-62 -73 5 -84 25 -64C46 -43 -12 -39 -7 -65C-2 -87 47 -86 58 -58';
    line(ribbon,ink,9);line(ribbon,'#fff9df',5.8);
    path('M-62 -8Q-59 -14 -52 -14Q-53 -31 -37 -31Q-23 -30 -22 -15L-12 -10Q-34 1 -62 -8Z',navy);
    oval(-38,-31,6,5,red);line('M-50 -17L-25 -17',cream,3);
    // Brass gong with braided tassels.
    at(35,4,.27,1,()=>{
      for(let j=0;j<3;j++)line('M'+(j*6-6)+' 16q-7 15 6 28',[red,'#32618b',gold][j],5);
      oval(0,0,23,27,brass(0,0,22),ink,2.5);
      oval(0,0,18,21,null,'#96612c',1.5);oval(0,0,8,10,brass(-4,-3,7),'#976526',1.5);
    });
    at(-10,11,.23,1,()=>{
      // Lacquered janggu with separate leather heads, tension cords and buckles.
      const shell='M-37 -23Q-10 -5 0 -7Q12 -6 35 -23V23Q0 -5 -37 23Z';
      oval(-36,0,13,26,cream);
      path(shell,grad(0,-19,0,19,'#852521','#f48442','#a32e21','#672e24'));
      for(let y=-20;y<21;y+=10){
        const d='M-36 '+y+'L0 '+(y+5)+'L35 '+y;
        line(d,ink,3.5);line(d,'#ffda8e',1.7);rect(-4,y+1,9,7,red,1,ink,1);
      }
      oval(-37,0,12,27,'#c15d30');oval(-40,0,9,26,'#ffe6af');
      oval(32,0,15,28,'#b53229');oval(36,0,15,28,grad(24,-26,47,20,'#fff6cc','#e0ac61'));
      oval(36,0,12,24,null,'#ab703a',1.3);
      for(let j=0;j<14;j++){const a=j*Math.PI/7;oval(36+13*Math.cos(a),25*Math.sin(a),1.2,1.2,ink,null)}
      oval(36,0,7,11,red,null);path('M29 0Q31 -7 36 0T43 0Q42 11 36 11Q30 10 29 0','#2b6381',null);
    });
    line('M-53 38L13 -25',ink,5);line('M-53 38L13 -25','#e6a852',2.4);
    at(13,-25,.74,1,()=>oval(0,0,4,7,'#f0be65'));
    line('M-45 42L-4 24',ink,4);line('M-45 42L-4 24','#efa658',2);
  }
  function express(){
    // Platform, canopy and clock behind a train coming towards the near left.
    at(6,0,-.64,1,()=>shadow(0,14,62,17));
    path('M-63 12L14 -44L41 -37L-33 26L-62 19Z','#8a7560');
    path('M-63 12L14 -44L41 -37L-34 19Z','#e1ceb0');
    line('M-42 16L33 -38','#ffbf48',3);
    for(const [x,y] of [[4,-29],[-49,7]]){
      line('M'+x+' '+y+'v-30',ink,6);line('M'+x+' '+y+'v-30','#7d9ea1',2.8);
    }
    path('M-65 -24L9 -78L34 -72V-65L-40 -10L-65 -17Z','#486776');
    path('M-65 -24L9 -78L34 -72L-40 -17Z',grad(-29,-52,-7,-24,'#afc9c6','#557e91','#99b9ba'));
    for(let i=0;i<9;i++)line('M'+(-62+i*8)+' '+(-25-i*5.9)+'l20 6','#30505d',1);
    line('M-40 -17L33 -71',cream,1.8);
    oval(-51,-13,9,9,cream);line('M-51 -19v6l4 1');
    // Sleepers and rails converge on the far end of the tile.
    for(let j=0;j<=12;j++)line('M'+(-45+7*j)+' '+(35-j*5.65)+'l26 8','#805335',5);
    for(let i of [0,20]){
      const d='M'+(-44+i)+' '+(37+i*.28)+'l90 -73';
      line(d,ink,5);line(d,'#b9bfc0',2.3);
    }
    const nose='M-45 28Q-50 24 -41 11L-30 -7Q-27 -12 -18 -19L38 -61Q44 -65 57 -59Q65 -56 65 -46V-30L-12 32Q-29 40 -45 28Z';
    path(nose,grad(2,-35,26,0,'#fffef3','#f6e8d2','#c3ccd0','#7d91a0'),ink,2.6);
    path('M-43 28Q-26 34 -14 26L64 -37V-30L-12 32Q-28 39 -43 28','#474253',ink,1.3);
    path('M-41 18Q-30 22 -17 16L63 -47V-40L-16 24Q-28 30 -41 24Z','#714673',null);
    line('M-10 16L62 -42','#dba657',1.9);
    path('M-29 -6Q-23 -15 -11 -10L-1 -4L-15 9Q-24 4 -36 6Z',grad(-28,-9,-21,9,'#254051','#6294a1','#182939'),ink,1.6);
    line('M-28 -3l6 -4m-1 7l7 -6','#a0c8c7',1.5);
    path('M3 -5L59 -48L61 -43L2 1Z',navy,ink,1.2);
    for(let i=0;i<7;i++)line('M'+(6+8*i)+' '+(-8-6.2*i)+'l1 6','#e9ddcb',2.2);
    line('M-13 -17L41 -57','#fff',2.5);
    line('M17 -44l8 6v26',ink,2);line('M20 -46l8 6v25',cream,1.5);
    for(const x of [-39,-21])oval(x,14,4,2.2,'#fff7af',ink,1.2);
    line('M-34 22l7 1',gold,2);
    at(34,36,.17,1,()=>{
      for(let j=1;j>=0;j--){
        const x=j*14,y=-j*6;
        rect(x+4,y-12,8,8,null,2,ink,2.5);
        rect(x,y-6,17,21,j?'#489196':'#ce7b39',3,ink);
        for(let a of [4,12])rect(a+x,y-5,2,19,cream);
      }
    });
  }
  ({0:hall,9:island,17:festival,26:express})[id]();
}

function ptSocket(c,id){
  const w=140,h=id===0||id===26?130:119,r=14;
  c.save();c.rotate(.19);
  const layer=(dy,pad,fill,stroke,l=2)=>{
    c.beginPath();c.roundRect(-w/2+pad,dy-h/2+pad,w-2*pad,h-2*pad,r-pad*.5);
    c.fillStyle=fill;c.fill();c.strokeStyle=stroke;c.lineWidth=l;c.stroke();
  };
  c.shadowColor='#57270c77';c.shadowBlur=5;c.shadowOffsetY=4;
  layer(8,0,'#78412d','#48291b',3);
  c.shadowColor='transparent';
  layer(4,0,'#b96b32','#603721');
  layer(0,0,'#eeb55f','#573122',2.5);
  layer(-1,3,'#fff2b9','#8e582d',1.6);
  const g=c.createLinearGradient(-45,-58,39,54);
  const water=id===9;
  [water?'#a8dfd2':'#fff9df',water?'#64bccc':'#f6e0b6',water?'#4187a2':'#e7c293'].forEach((k,i)=>g.addColorStop(i/2,k));
  layer(-1,6,g,'#b4814d',1.5);
  c.clip();
  if(water)for(let i=0;i<46;i++){
    c.beginPath();c.moveTo(-62+(i*31)%121,-47+(i*43)%92);
    const x=-62+(i*31)%121,y=-47+(i*43)%92;
    c.bezierCurveTo(x+6,y+4,x+12,y-3,x+15,y);
    c.strokeStyle='#e9fff1b0';c.lineWidth=1.65;c.stroke();
  }
  c.restore();
}
