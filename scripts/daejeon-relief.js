// Offline only. The building faces, their roof and the shadow receiver are
// reconstructed in the same world space as the houses in dangjin/models.js.
// Anchors on each cutout: front-right corner U, cornice V, ground V (0..1),
// then the rise/run of the front and receding edges in the *source* pixels.
// The four shops have different dimensions. Never rotate the sign or lean
// the verticals to fit the board. Change the depth of the return wall instead.
const djAnchors = {
  samgeori:  [.81,.55,.91,.035,1.47],
  yugwan:    [.83,.37,.88,.025,1.36],
  walnut:    [.78,.39,.95,.055,1.41],
  shopca:    [.75,.42,.93,.115,1.26],
  cartca:    [.73,.34,.88,.155,1.18],
  cach:      [.87,.43,.89,.03,1.40],
  bakery0:   [.78,.48,.96,.134,1.42],
  bakery1:   [.76,.43,.94,.155,1.33],
  bakery2:   [.80,.34,.95,.171,1.46],
  bakery3:   [.80,.39,.95,.155,1.40],
  office:    [.88,.51,.91,.198,2.12],
  dongchun:  [.77,.64,.955,.295,1.64],
  dam:       [.84,.47,.90,.325,1.37],
  bridge:    [.79,.84,.92,.422,1.34],
  palace:    [.84,.52,.95,.053,1.81],
  assembly:  [.81,.42,.94,.145,1.24],
  museum:    [.87,.29,.81,.109,1.20],
  rail:      [.86,.51,.92,.143,1.40],
  cityhall:  [.72,.59,.93,.16,1.22],
  banpo:     [.95,.62,.94,.445,1.4],
  hanok:     [.73,.58,.93,.147,1.45],
  apt:       [.80,.26,.94,.126,1.26],
  'spot-2':  [.69,.55,.89,.226,1.24],
  'spot-3':  [.62,.37,.89,.185,1.48],
  'spot-4':  [.74,.54,.95,.132,1.52],
  'spot-11': [.67,.55,.89,.248,1.27],
  school:    [.67,.53,.90,.212,1.34],
  haemi:     [.79,.54,.9,.26,1.41],
  hyanggyo:  [.74,.51,.94,.174,1.49],
  hyeonchung:[.81,.50,.91,.135,1.24],
  utdari:    [.82,.41,.91,.094,1.44],
  sudeok:    [.7,.55,.91,.126,1.60],
  independence:[.75,.43,.95,.135,1.39],
  daffodil:  [.77,.52,.91,.193,1.61],
  market:    [.63,.62,.94,.222,1.53],
  dongbu:    [.68,.62,.94,.227,1.57],
  soriteo:   [.68,.48,.93,.219,1.32],
  arboretum: [.60,.68,.92,.191,1.05],
  hall:      [.77,.34,.95,.258,1.47],
  station:   [.74,.51,.77,.226,1.00]
};

// Trim translucent matte left around the authored textures before filtering.
// Keep fine, opaque details such as railings, antennae and the cables on bridges.
function reliefTexture(image){
  const el=document.createElement('canvas');
  el.width=image.width;el.height=image.height;
  const ctx=el.getContext('2d');
  ctx.drawImage(image,0,0);
  const pixels=ctx.getImageData(0,0,el.width,el.height), d=pixels.data;
  const stride=4*el.width, alpha=new Uint8Array(d.length/4);
  for(let j=0;j<alpha.length;j++)alpha[j]=d[j*4+3];
  for(let j=0;j<alpha.length;j++){
    const a=alpha[j];
    if(!a)continue;
    const i=j*4;
    if(a<44){d[i+3]=0;continue}
    let best=a,source=i;
    for(const off of [-4,4,-stride,stride]){
      const n=alpha[j+off/4];
      if(n>best){best=n;source=i+off}
    }
    // Draw edge colours from the subject, never from the old backdrop.
    if(a<220 && best>230)for(let k=0;k<3;k++)d[i+k]=d[source+k];
    d[i+3]=Math.min(255,(a-44)*1.32);
  }
  ctx.putImageData(pixels,0,0);
  return el;
}
function daejeonProjector(){
  // loadSeosan has already called bake, including the shared camera.lookAt.
  const axis = (x,y,z)=>{
    const v=V(x,y,z).project(camera).sub(V(0,0,0).project(camera));
    return {x:234*v.x,y:-288*v.y};
  };
  const across=axis(1,0,0),up=axis(0,1,0),near=axis(0,0,1);
  // Keep a change in the shared view from silently misaligning all four rails.
  if(Math.abs(across.y/across.x-.21)>.002 || Math.abs(up.x)>.001 || near.x>=0){
    throw Error('Daejeon camera no longer matches the board');
  }
  const floor=(x,y)=>{
    const d=across.x*near.y-across.y*near.x;
    return V((x*near.y-y*near.x)/d,0,(y*across.x-x*across.y)/d);
  };
  const stage=new T.Scene();
  const light=sun.clone();
  light.position.set(-8,20,6);
  light.shadow.normalBias=.018;
  light.shadow.bias=-.00018;
  stage.add(light,light.target);
  // Clip the cast shadow in 3D at the rounded inner lip of the shared plinth.
  const outline=new T.Shape(),a=4.35,b=3.67,r=.78;
  outline.moveTo(-a+r,-b);
  for(const [x,z,u,v] of [[a,-b,-r,r],[a,b,-r,-r],[-a,b,r,-r],[-a,-b,r,r]]){
    if(x*z<0){outline.lineTo(x+u,z);outline.quadraticCurveTo(x,z,x,z+v);}
    else{outline.lineTo(x,z+v);outline.quadraticCurveTo(x,z,x+u,z);}
  }
  const ground=new T.ShapeGeometry(outline);
  ground.rotateX(-PI/2);
  ground.applyMatrix4(new T.Matrix4().set(1,0,.248,0, 0,1,0,0, 0,0,1.42,0, 0,0,0,1));
  const shadow=new T.ShadowMaterial({color:0x22162a,opacity:.32,depthWrite:false});
  const receiver=new T.Mesh(ground,shadow);
  receiver.receiveShadow=true;
  stage.add(receiver);

  const materials=new Map();
  return function relief(name,width,height,foot,withShadow=true){
    const image=ssArt.get(name);
    if(!materials.has(name)){
      const texture=new T.CanvasTexture(reliefTexture(image));
      texture.colorSpace=T.SRGBColorSpace;
      texture.needsUpdate=true;
      const material=new T.MeshBasicMaterial({map:texture,side:T.DoubleSide,transparent:true,alphaTest:.18});
      materials.set(name,material);
    }
    const geo=new T.PlaneGeometry(1,1,56,64);
    const {position,uv}=geo.attributes, anchors=djAnchors[name];
    const aspect=(height/width)/(image.height/image.width);
    const [corner,eave,base,run,returnRun]=anchors || [.5,.46,.95,0,0];
    const m=run*aspect,s=returnRun*aspect;
    for(let i=0;i<position.count;i++){
      const u=uv.getX(i),v=1-uv.getY(i);
      let point;
      if(anchors){
        // Recover the three planes meeting at the front-right roof corner.
        // q is the source distance behind the front. Once unfolded, every
        // horizontal course follows the camera's actual projected X axis.
        const x=(u-corner)*width,y=(v-eave)*height;
        // The span and spillway have uprights above the deck. Folding
        // them back at the cornice would make the suspension rods lean.
        const roof=name==='bridge'||name==='dam'||name==='banpo'?0:(m*x-y)/(m+s);
        const q=Math.max(0,x,roof);
        const elevation=((base-v)*height+m*(x-q)-s*q)/-up.y;
        point=V((x-q)/across.x,elevation,-s*q/near.y);
        // Plants, steps, queues and overhangs in front of the shop sit on
        // the pavement. Extend the ground here instead of sinking them.
        if(elevation<0){
          point.add(floor(0,elevation*up.y));
          point.y=0;
        }
      }else{
        // Trees and round towers have no rectangular facade. Preserve the
        // circular rims, lifting their silhouette above a curved footprint.
        const h=Math.max(0,height*(base-v-.49*(u-.5)**2));
        // Align the long axis of the oval pitch with the near lip.
        // The open bowl has no fold line across its grass or canopy.
        const x=(u-.5)*width;
        point=floor(x,v*height+h+((name==='stadium'||name==='casport') ? .112*x : 0));
        point.y=h/-up.y;
      }
      position.setXYZ(i,point.x,point.y,point.z);
    }
    geo.computeVertexNormals();
    const model=new T.Mesh(geo,materials.get(name));
    // The facade rises off the original floor while its footprint stays fixed.
    // Respect the upper rail and the floodlights registered to the stadium.
    const home=['apt','hanok','skyline'].includes(name);
    if(withShadow && name!=='stadium' && name!=='bakery3'){
      const room=Math.max(0,foot-height-47);
      model.scale.y+=Math.min(home ? .085 : .19,room/height);
    }
    model.castShadow=true;
    // Compensate for the visible width gained/lost when the return
    // wall was moved into the common view. This keeps the model centered.
    const side=anchors?(1-corner)*width:0;
    const center=anchors?(corner-.5)*width+side*(1+s*near.x/near.y)/2:0;
    model.position.copy(floor(center,foot-343-(anchors?(1-base)*height:height)));
    stage.add(model);
    receiver.visible=withShadow;
    receiver.renderOrder=-1;
    renderer.render(stage,camera);
    stage.remove(model);
    geo.dispose();
    return renderer.domElement;
  };
}
