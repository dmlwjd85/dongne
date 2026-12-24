// Orthographic overhead artwork. Height here includes the visible roofs and
// courtyards, so keep them low enough to retain their depth in the relief pass.
const gjLayout={
  yangnam:  [304,259,414,'#a3dbca','sea'],
  munmu:    [303,243,416,'#92e5e4','sea'],
  gampo:    [279,281,386,'#9de0ed','sea'],
  yangdong: [312,289,417,'#efbd84','grass'],
  gjexpo:   [200,361,392,'#eff1ff','plaza'],
  grotto:   [297,282,411,'#f5d685','stone'],
  cheom:    [213,315,394,'#f8b4c1','grass'],
  bellgj:   [292,281,402,'#f6ce75','stone'],
  wolji:    [322,269,405,'#ffb75a','sea'],
  hwangri:  [318,311,431,'#f7a5ba','plaza'],
  daereung: [313,253,414,'#fff7e9','grass'],
  bulguk:   [310,301,421,'#ffaba6','grass'],
  gjhall:   [307,249,416,'#efc577','plaza'],
  bomun:    [306,264,418,'#ffa5c3','sea'],
  sillafest:[310,289,419,'#ff9841','plaza'],
  gjrail:   [321,270,429,'#94c99d','stone']
};
function gyeongjuTile(key,level){
  const north=['gampo','yangdong','gjexpo','grotto','bomun','sillafest'].includes(key);
  return illustratedTile(key,level,gjLayout[key],north,gyeongjuScenery,true,
    ['gjhall','bomun','sillafest','gjrail'].includes(key));
}

// All prop positions below refer to the contact with a path, garden, quay or
// water line. The rim clips ground paint only. The scene is baked once.
function gyeongjuScenery({c,key,tier,w,h,y,sprite,onSurface,wash,bank,line,oval,rnd}){
  function prop(name,x,foot,width,mirror=false){
    const img=ssArt.get(name),height=width*img.height/img.width;
    onSurface(()=>{
      wash(x+width*.12,foot-5,width*.53,12,'#110e08e0');
      wash(x+width*.28,foot-9,width*.54,height*.2,'#16162680');
    });
    sprite(name,x,foot,width,height,mirror);
  }
  function main(){
    if(['gjexpo','gampo','daereung','wolji','cheom','bellgj','bulguk'].includes(key)){
      // A card-shaped shadow cuts across neighbouring paths. Cast a soft
      // contact patch, matched to the actual footprint, on these sites.
      if(key!=='wolji')onSurface(()=>{
        wash(240,y-23,w*.54,42,'#19180fb3');
        wash(271,y-37,w*.46,52,'#30291b69');
      });
      c.drawImage(djRelief(key,w,h,y,false),0,0,468,576);
    }else c.drawImage(djRelief(key,w,h,y),0,0,468,576);
  }
  function glow(x,v,r,color){
    c.save();c.globalCompositeOperation='screen';
    const g=c.createRadialGradient(x,v,0,x,v,r);
    g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');
    c.fillStyle=g;c.fillRect(x-r,v-r,2*r,2*r);c.restore();
  }
  function route(path,colors){
    onSurface(()=>{
      c.lineCap='round';c.lineJoin='round';
      for(const [width,ink] of colors){
        c.strokeStyle=ink;c.lineWidth=width;c.stroke(new Path2D(path));
      }
    });
  }
  const trail=path=>route(path,[[39,'#33230e5e'],[32,'#a17149'],[28,'#d6ac71'],[21,'#eac88d']]);
  function plane(x,v,draw){
    c.save();c.transform(1,.21,-.23,1,x,v);draw();c.restore();
  }
  function groundRect(x,v,width,depth,r,ink){
    c.fillStyle=ink;c.beginPath();c.roundRect(x,v,width,depth,r);c.fill();
  }
  function terrace(x,v,width,depth,steps=3){
    onSurface(()=>{
      plane(x,v,()=>{
        for(let i=steps;i>=0;i--){
          const a=width/2+i*3;
          groundRect(-a,-depth,2*a,depth+i*6+4,2,'#665647');
          groundRect(-a,-depth,2*a,depth+i*6+2,2,i%2?'#c3af8e':'#d6c6a9');
          line(-a,i*6,a,i*6,'#f4e5bf',1.6);
        }
        for(let i=-width/2+12;i<width/2;i+=16)line(i,0,i,-depth,'#836d584e',1);
      });
    });
  }
  function bed(x,v,r,color='#f9afb0'){
    onSurface(()=>{
      wash(x+4,v+2,r*1.35,r*.58,'#100c07d2');
      oval(x,v,r,r*.42,'#514533',.2);oval(x,v-3,r,r*.42,'#b8a17d',.2);
      oval(x,v-4,r*.93,r*.36,'#334628',.2);
      for(let i=0;i<r*6;i++){
        const angle=rnd()*6.28,d=r*.88*Math.sqrt(rnd());
        const off=d*Math.cos(angle),u=x+off,t=v-7+d*.35*Math.sin(angle)+off*.21;
        oval(u,t,2+rnd()*3,3,['#364f28','#6e8c38','#a0b764'][i%3]);
        if(i%4===0)oval(u,t-2,2.2,1.9,i%12?color:'#fff3cc');
      }
    });
  }
  function waves(x,v,spread,tint='#e7ffff'){
    for(let j=0;j<88;j++){
      const u=x+(rnd()-.5)*spread;
      const z=v+rnd()*11+4*Math.sin(u*.09);
      line(u,z,u+1+rnd()*8,z+.4,tint,.55+rnd()*1.4);
    }
  }
  function rockBank(path,rocks){
    onSurface(()=>{
      c.strokeStyle='#beede6';c.lineWidth=9;c.stroke(new Path2D(path));
      c.fillStyle='#53493c';c.fill(new Path2D(path));
      c.save();c.clip(new Path2D(path));
      for(let n=0;n<400;n++){
        const u=44+rnd()*340,v=306+rnd()*185;
        oval(u,v,6+rnd()*12,4+rnd()*7,['#464034','#585645','#838369','#a79266'][n%4],-.32);
      }
      c.restore();
      for(const [u,v,r] of rocks)prop('cliff',u,v,r);
    });
  }
  function lamp(x,v,size){
    prop('gjlamp',x,v,size);
    glow(x,v-size*.71,size*.38,'#ffc756c7');
  }

  if(key==='gjexpo'){
    // The door and the aisle share the same centreline. Inset lights follow
    // the paths through the lawn, leaving an open view through the tower.
    onSurface(()=>{
      c.fillStyle='#647638';c.fillRect(0,0,468,550);
      for(let i=0;i<1250;i++)oval(60+rnd()*350,170+rnd()*336,rnd()*6,2,i%2?'#cec9695c':'#063d2845');
      plane(235,350,()=>{
        for(let j=-6;j<=9;j++)for(let i=-10;i<=10;i++){
          const a=i*18+(j%2)*9,b=j*14;
          if(Math.abs(a+9)>47&&Math.abs(b-38)>34)continue;
          groundRect(a,b,17.7,13.5,1,['#d3c1a0','#e1d6bf','#bcae9b'][Math.abs(i+j)%3]);
        }
        for(const side of [-1,1]){
          const x=side*57;
          for(let i=0;i<3;i++){
            const z=side*(76+24*i);
            groundRect(z-10,78,19,50-i*9,6,'#d0bf93');
            groundRect(z-8,80,15,45-i*9,6,'#284b32');
            for(let j=0;j<34;j++)oval(z-6+rnd()*12,81+rnd()*(42-i*9),2,3,
              ['#557431','#a8a84e',tier>0?'#f0a280':'#799740'][j%3]);
          }
          if(tier>=2){
            groundRect(x-6,59,12,81,3,'#514232');
            groundRect(x-4,62,8,79,3,'#327d84');
            for(let j=65;j<140;j+=8){
              oval(x,j,2.5,2,'#b0fcff');glow(x,j,7,'#92ecff');
            }
          }
        }
      });
    });
    // The lawn recedes behind the open pagoda, beyond the entrance.
    onSurface(()=>{
      for(let i=0;i<6;i++){
        const u=140+i*33,v=244+7*i;
        bed(u,v,30,i%2?'#e99874':'#eed695');
      }
      route('M155 260 Q214 229 269 213',[[17,'#ccad80'],[14,'#e1c396']]);
    });
    terrace(228,389,199,67,1);terrace(225,397,69,18,4);
    if(tier>=1){
      prop('blossomgj',126,327,127);prop('gjpine',332,340,111,true);
      bed(115,385,34);bed(347,430,36);
    }
    if(tier>=2){
      for(const [u,v] of [[134,340],[327,374],[115,360],[346,405]])glow(u,v,31,'#ffaf59a1');
    }
    main();
    if(tier===3){
      // Architectural light follows the actual eave corners of the cut-out.
      for(let i=0;i<9;i++)for(const side of [-1,1]){
        const r=side*(31+i*4.25);
        const u=234+(-6+r)*w/200,v=y-h+(55+(91+r)*.21+44+i*21)*h/361;
        glow(u,v,14,'#ffac46ef');oval(u,v,2,1.6,'#ffeb92');
      }
      for(const [u,v] of [[143,364],[309,399],[205,379],[252,390]])glow(u,v,43,'#ffc56dd5');
      for(const [u,v] of [[152,422],[274,448]])glow(u,v,32,'#8efff6c7');
    }
    return;
  }

  if(key==='yangnam'){
    // The observation walk grows out from the headland. Every bearer runs
    // down to bedrock. Planks and handrails continue to the landward edge.
    main();
    if(tier>=1){
      rockBank('M24 274 Q120 308 118 354 Q203 379 189 423 Q171 448 136 478 L18 467Z',
        [[92,398,86],[148,431,94],[92,453,105]]);
    }
    if(tier>=2)onSurface(()=>{
      plane(84,377,()=>{
        const width=tier===3?95:63;
        for(const i of [0,29,width-4]){
          for(const k of [-10,14]){
            line(i,k,i,k+27,'#39211b',7);
            line(i-1,k,i-1,k+26,'#896240',2);
          }
        }
        const end=tier===3?24:13;
        groundRect(-25,-13,width+25,35,2,'#44291a');
        groundRect(width-31,-end,33,2*end+8,2,'#40241a');
        for(let i=-25;i<width;i+=5){
          const v=i<width-31?13:end;
          groundRect(i,-v,4.5,2*v,0,i%2?'#a86536':'#c78c53');
          line(i,-v,i,v,'#ffdb91',.8);
        }
        const rail=(x1,y1,x2,y2,n)=>{
          for(let j=0;j<=n;j++){
            const t=j/n,u=x1+(x2-x1)*t,v=y1+(y2-y1)*t;
            line(u,v,u-4,v-16,'#492516',3.6);line(u-1,v,u-5,v-16,'#e3a254',1.1);
          }
          for(const s of [8,16])line(x1-s*.24,y1-s,x2-s*.24,y2-s,'#683723',s===8?1.8:3.5);
          line(x1-4,y1-17,x2-4,y2-17,'#fbe0b0',1.3);
        };
        for(const sign of [-1,1]){
          rail(-25,sign*12,width-31,sign*12,5);
          if(tier===3)rail(width-31,sign*12,width-31,sign*end,1);
          rail(width-31,sign*end,width,sign*end,2);
        }
        rail(width,-end,width,end,3);
      });
    });
    if(tier===3){
      prop('gjpine',104,355,86);
      onSurface(()=>waves(211,423,64,'#fffcecbd'));
    }
    return;
  }
  if(key==='munmu'){
    main();
    if(tier)onSurface(()=>{
      waves(197,414,150,'#e3ffff99');waves(327,378,110,'#ffffffbc');
      if(tier>=2)for(let i=0;i<60;i++){
        const x=155+rnd()*178;
        line(x,391+rnd()*62,x+6,401+rnd()*48,'#ffd8951f',1);
      }
      if(tier===3){
        glow(227,414,101,'#ff8b337a');
        for(let i=0;i<122;i++){
          const v=408+rnd()*91,u=229+(rnd()-.5)*(36+(v-408)*.63)-(v-408)*.18;
          line(u,v,u+2+rnd()*11,v+.5,i%4?'#faa141dc':'#fff5b4f0',.7+rnd()*1.4);
        }
      }
    });
    if(tier>=2){
      c.save();c.globalCompositeOperation='source-atop';
      const g=c.createLinearGradient(0,120,0,457);
      g.addColorStop(0,tier===3?'#ffae5a60':'#fb866332');g.addColorStop(1,'#ff938000');
      c.fillStyle=g;c.fillRect(0,0,468,455);c.restore();
    }
    return;
  }
  if(key==='gampo'){
    // The breakwater meets the existing quay behind the lighthouse. Mooring
    // rings and warm lamps follow its seaward wall instead of a loose deck.
    if(tier)onSurface(()=>{
      const quay='M64 289 L335 346 L318 440';
      route(quay,[[37,'#162730'],[34,'#65513e'],[29,'#4b4943'],[25,'#b5aa97'],[21,'#d1bfa7']]);
      for(let i=0;i<7;i++){
        const u=335-i*2.8,v=346+i*15;
        line(u-13,v-3,u+12,v+2,'#6d5743',1.5);
        oval(u-10,v,4,3,'#282427');oval(u-10,v,2,1,'#927753');
      }
    });
    main();
    if(tier>=2){
      onSurface(()=>{
        wash(258,441,48,14,'#10222cba');
        waves(251,442,71,'#aff7fcac');
        line(291,431,312,422,'#4b3827',1.7);line(226,431,307,404,'#433629',1.3);
      });
      prop('gjboat',259,445,78);
    }
    if(tier===3){
      const u=234+w*.255,v=y-h*.93;
      glow(u,v,30,'#ff9c4baf');glow(u,v,12,'#fff8af');
      for(let j=0;j<3;j++){
        const x=333-j*4,v=392+j*22;
        line(x,v,x,v-22,'#403630',3.4);line(x-1,v,x-1,v-22,'#dca675',1.2);
        oval(x,v-22,3.2,3.8,'#fff4c2');glow(x,v-22,16,'#ffd978e6');
        onSurface(()=>waves(x-15,v+8,21,'#ffc766a1'));
      }
    }
    return;
  }
  if(key==='wolji'){
    // Curving banks continue around the pavilion. No pedestal in the water.
    onSurface(()=>{
      const g=c.createLinearGradient(210,314,190,489);
      g.addColorStop(0,'#101e24');g.addColorStop(1,'#0b494a');
      c.fillStyle=g;c.fillRect(0,0,468,535);
      for(let j=0;j<400;j++){
        const u=62+rnd()*345,v=344+rnd()*150;
        line(u,v,u+rnd()*14,v+.4,'#aad4be32',.4+rnd());
      }
      rockBank('M22 310 Q60 363 131 316 L280 256 Q350 326 439 303 L436 121 L4 141Z',
        [[375,326,119],[109,332,98]]);
    });
    if(tier)prop('gjpine',154,300,168);
    main();
    onSurface(()=>{
      for(const x of [185,234,280]){
        wash(x,408,23,75,'#ffa12b55');
        for(let i=0;i<55;i++){
          const v=385+rnd()*90,u=x+(rnd()-.5)*29-(v-397)*.18;
          line(u,v,u+2+rnd()*10,v+.5,i%4?'#f598206c':'#ffdb73c0',.55+rnd()*1.5);
        }
      }
    });
    if(tier>=1)rockBank('M34 302 Q92 337 94 374 Q150 382 139 427 Q137 445 184 473 L17 473Z',
      [[88,386,75],[104,432,99],[125,463,110]]);
    if(tier>=2){
      lamp(100,414,55);
      for(const x of [139,241,314])glow(x,318,56,'#ff922ba3');
    }
    if(tier===3){
      rockBank('M400 394 Q339 449 329 448 Q276 464 302 510 L434 505Z',[[350,471,95],[316,491,69]]);
      onSurface(()=>{
        for(const [x,v] of [[255,444],[280,424],[294,448],[269,461]]){
          oval(x,v+3,12,6,'#06212a');oval(x,v,12,6,'#549870');
          for(let i=-2;i<=2;i++)oval(x+i*2,v-5,2,6,i%2?'#ffc9c4':'#fc86aa',i*.45);
          oval(x,v-6,2,2,'#ffda63');
        }
      });
    }
    return;
  }

  if(key==='hwangri'){
    // Carry the existing alley right up to the edge. The café stands on a
    // cobbled side terrace, sheltered under the canopy and clear of the lane.
    onSurface(()=>{
      plane(219,426,()=>{
        for(let i=-9;i<9;i++)for(let j=-19;j<9;j++){
          groundRect(i*20+(j%2)*10,j*11,19.6,10.4,1,['#906f57','#b39571','#c5aa89'][(i+j+60)%3]);
        }
      });
    });
    trail('M206 399 Q214 426 192 491');
    main();
    if(tier){
      terrace(140,423,94,58,1);
      prop('blossomgj',120,398,141);
      bed(99,414,23);
    }
    if(tier>=2){
      terrace(148,426,72,21,1);
      prop('gjcafe',151,429,81);
    }
    if(tier===3){
      bed(315,455,44);prop('blossomgj',305,450,127,true);
      for(const [x,v] of [[175,363],[253,245],[315,344],[142,398]])glow(x,v,44,'#ff9b46c4');
      for(let j=0;j<9;j++){
        const x=165+rnd()*95,v=432+rnd()*31;
        oval(x,v,2,1.3,'#f9a3a0',j*.53);
      }
    }
    return;
  }
  if(['cheom','daereung','yangdong'].includes(key)){
    const lane={
      cheom:'M53 305 C124 451 361 320 334 403 Q310 435 206 480',
      daereung:'M171 489 C176 433 353 443 336 377 Q334 342 417 289',
      yangdong:'M178 484 Q248 446 177 408 Q121 386 142 351'
    }[key];
    trail(lane);
    if(tier){
      if(key==='cheom')prop('gjpine',318,321,133,true);
      if(key==='daereung')prop('gjpine',145,315,157);
      if(key==='yangdong')prop('blossomgj',323,303,122,true);
    }
    main();
    if(key==='yangdong'){
      if(tier)bed(114,412,41);
      if(tier>=2){
        prop('cosmos',116,426,106);
        bed(308,457,56,'#f7c750');
      }
      if(tier===3)prop('gjpine',313,445,110,true);
    }
    if(key==='daereung'){
      if(tier)bed(124,421,43,'#fbde8e');
      if(tier>=2){
        prop('flowers',123,421,91);
        bed(334,445,41);bed(290,466,31);
      }
      if(tier===3)prop('blossomgj',328,444,114,true);
    }
    if(key==='cheom'){
      if(tier)bed(125,411,45);
      if(tier>=2){
        prop('cosmos',124,425,115);
        bed(331,443,41);
      }
      if(tier===3){
        prop('cosmos',304,461,119,true);
        for(const [u,v] of [[155,179],[330,221],[113,237]]){
          glow(u,v,22,'#fffab9d8');line(u-7,v,u+7,v,'#fff8bd',2);line(u,v-9,u,v+9,'white',2);
        }
      }
    }
    return;
  }
  if(key==='grotto'){
    // A masonry approach joins the open cross-section at its threshold.
    terrace(235,419,197,58,2);terrace(231,434,85,17,5);
    if(tier){
      prop('gjpine',143,312,161);prop('pine',339,336,114,true);
    }
    main();
    if(tier){
      prop('pine',340,400,83,true);
    }
    if(tier>=2){
      terrace(139,415,51,23,1);lamp(140,411,57);
      terrace(309,450,53,25,1);lamp(310,446,60);
    }
    if(tier===3){
      glow(246,242,103,'#ffc56cba');
      glow(198,292,71,'#ffce85b4');
      bank(103,422,30);bank(266,461,22);
    }
    return;
  }
  if(key==='bellgj'){
    terrace(230,405,241,84,2);
    terrace(220,424,76,19,3);
    if(tier)prop('gjpine',157,302,159);
    main();
    if(tier)prop('bonsai',339,399,78);
    if(tier>=2){
      prop('flowers',115,413,91);
      terrace(302,450,69,32,1);
    }
    if(tier===3){
      // Museum display case, with its own stone footing below the glass.
      plane(304,447,()=>{
        groundRect(-31,-18,62,19,3,'#443d34');
        groundRect(-31,-27,62,18,2,'#e4cc95');
        groundRect(-26,-24,52,11,1,'#353024');
      });
      prop('gjcrown',307,435,54);
      c.save();c.fillStyle='#b9ffff1f';
      c.fill(new Path2D('M276 370 L344 384 L344 437 L276 423Z'));
      for(const x of [276,344]){
        const v=370+(x-276)*.21;
        line(x,v,x,v+55,'#fefffcbd',2);
      }
      line(276,370,344,384,'#f4ffffbe',2);c.restore();
      glow(301,397,42,'#ffd36388');
    }
    return;
  }
  if(key==='bulguk'){
    // Keep the temple's own stairs unobstructed. Leave a continuous stone
    // apron linking the lantern and pagoda with the two flights of stairs.
    terrace(223,433,245,88,1);
    trail('M238 488 L250 422');
    if(tier)prop('gjpine',144,302,166);
    if(tier>=2)prop('pine',341,336,105,true);
    main();
    if(tier){
      bank(108,416,35);prop('pine',346,409,75,true);
    }
    if(tier>=2){
      terrace(129,418,51,24,1);lamp(127,412,65);
      bank(303,457,35);
    }
    if(tier===3){
      terrace(311,451,87,49,1);
      prop('dabo',310,448,98);
    }
    return;
  }
  // The four action corners stay active even before the first purchase.
  const rear={
    gjhall:['gjpine',123,304,115],bomun:['cliff',310,326,111],
    sillafest:['flags',110,331,114],gjrail:['pine',112,338,109]
  }[key];
  if(tier)prop(...rear);
  main();
  if(tier && key!=='bomun')bank(323,448,32);
  if(tier>=2)prop(...{
    gjhall:['flowers',124,421,94],bomun:['lotusca',115,422,85],
    sillafest:['flags',334,371,96],gjrail:['bench',126,430,93]
  }[key]);
}
