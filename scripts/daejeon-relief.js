// Offline only. The building faces, their roof and the shadow receiver are
// reconstructed in the same world space as the houses in dangjin/models.js.
// Anchors on each cutout: front-right corner U, cornice V, ground V (0..1),
// then the rise/run of the front and receding edges in the *source* pixels.
// The four shops have different dimensions. Never rotate the sign or lean
// the verticals to fit the board. Change the depth of the return wall instead.
const djAnchors = {
  bakery0:   [.78,.48,.96,.134,1.42],
  bakery1:   [.76,.43,.94,.155,1.33],
  bakery2:   [.80,.34,.95,.171,1.46],
  bakery3:   [.80,.39,.95,.155,1.40],
  office:    [.88,.51,.91,.198,2.12],
  dongchun:  [.77,.64,.955,.295,1.64],
  dam:       [.84,.47,.90,.325,1.37],
  bridge:    [.79,.84,.92,.422,1.34],
  stadium:   [.61,.79,.97,.274,1.45],
  arboretum: [.60,.68,.92,.191,1.05],
  hall:      [.77,.34,.95,.258,1.47],
  station:   [.74,.51,.77,.226,1.00]
};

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
      const texture=new T.Texture(image);
      texture.colorSpace=T.SRGBColorSpace;
      texture.needsUpdate=true;
      const material=new T.MeshBasicMaterial({map:texture,side:T.DoubleSide,transparent:true,alphaTest:.065});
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
        const roof=name==='bridge'||name==='dam'?0:(m*x-y)/(m+s);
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
        point=floor((u-.5)*width,v*height+h);
        point.y=h/-up.y;
      }
      position.setXYZ(i,point.x,point.y,point.z);
    }
    geo.computeVertexNormals();
    const model=new T.Mesh(geo,materials.get(name));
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
