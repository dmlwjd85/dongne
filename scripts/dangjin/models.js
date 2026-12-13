// Offline rendering only. Load after THREE r160.
const T=THREE, V=(...a)=>new T.Vector3(...a), PI=Math.PI
const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
renderer.localClippingEnabled=true;renderer.setSize(520,560);renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
const camera=new T.OrthographicCamera(-6.5,6.5,7,-7,.1,90)
const scene=new T.Scene(),sun=new T.DirectionalLight(0xffefd3,3.35)
sun.position.set(-11,13,4);sun.castShadow=true;Object.assign(sun.shadow.camera,{left:-9,right:9,top:10,bottom:-9,near:.5,far:45})
sun.shadow.mapSize.set(1024,1024);sun.shadow.normalBias=.022;sun.shadow.bias=-.0002
const rim=new T.DirectionalLight(0xffe4bc,2.09);rim.position.set(4,6,-8)
scene.add(sun,rim,new T.HemisphereLight(0xe0eeff,0xdec7b8,1.06))
const mats={},geo={},sand=0xedca88,cream=0xffe9bd,red=0x984736,wood=0x995336,ink=0x263d54,gold=0xd4a657,teal=0x39665c,leaf=0x788755,pink=0xb66f7d,sea=0x40c4ce,stone=0xc7baa1,white=0xfffaf0
let group
// Cast resin, warm directional key and a cool, weak reflected sky.
// AO and the fingertip-sized edge highlights are baked, never run on the device.
function finish(k){
 const brass=[0xffda91,0xe6a353,0xbf9254,gold].includes(k)
 const glassy=[sea,0x458d97,0x427a88,0x48838b,0x529ea2,0x598b83].includes(k)
 const mat=new T.MeshPhongMaterial({color:k,specular:brass?0xe6af55:glassy?0x669b9d:0x343130,
  shininess:brass?19:glassy?36:12})
 mat.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec3 worldP;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
    #include <begin_vertex>
    worldP=(modelMatrix*vec4(position,1.)).xyz;
  `)
  shader.fragmentShader=`varying vec3 worldP;
    float hash12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
    float n2(vec2 p){
      vec2 s=floor(p),f=fract(p);f=f*f*(3.-2.*f);
      return mix(mix(hash12(s),hash12(s+vec2(1,0)),f.x),mix(hash12(s+vec2(0,1)),hash12(s+vec2(1,1)),f.x),f.y);
    }
  `+shader.fragmentShader.replace('#include <opaque_fragment>',`
    vec2 p=worldP.xz+worldP.y*vec2(.35,.86);
    float pat=n2(p*3.)*.54+n2(p*10.)*.28+n2(p*25.)*.18;
    float ground=1.-smoothstep(.04,.13,abs(worldP.y));
    outgoingLight*=1.+(pat-.5)*(.28+ground*.6);
    outgoingLight*=1.-.31*ground*smoothstep(.5,1.,length(worldP.xz/vec2(5.,6.)));
    float fresnel=pow(1.-abs(dot(normal,normalize(vViewPosition))),3.);
    outgoingLight+=vec3(.12,.09,.051)*fresnel;
    #include <opaque_fragment>`)
 }
 return mat
}
function add(shape,x,y,z,k){
 shape.userData.shared=shape.type!=='TorusGeometry' && shape.type!=='ShapeGeometry' && shape.type!=='BufferGeometry'
 let m=new T.Mesh(shape,mats[k]??=finish(k))
 m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;group.add(m);return m
}
function box(x,y,z,w,h,d,k,r=.065){
 let key=[w,h,d,r].join()
 if(!geo[key]){
 r=Math.min(r,w*.47,h*.47,d*.47)
 let g=new T.BoxGeometry(1,1,1,5,5,5),a=g.attributes.position,n=g.attributes.normal
 for(let i=0;i<a.count;i++){
 let v=V().fromBufferAttribute(a,i),dir=v.clone().clampScalar(-.1,.1),u=v.clone().sub(dir).normalize()
 let q=dir.multiplyScalar(10).multiply(V(w/2-r,h/2-r,d/2-r)).addScaledVector(u,r)
 a.setXYZ(i,q.x,q.y,q.z);n.setXYZ(i,u.x,u.y,u.z)
 }geo[key]=g}
 return add(geo[key],x,y,z,k)
}
function ball(x,y,z,w,h,d,k){let m=add(geo.s??=new T.SphereGeometry(1,16,12),x,y,z,k);m.scale.set(w,h,d);return m}
function pole(a,b,r,k,r2=r){
 let v=V(...b).sub(V(...a)),key='c'+r2/r
 let m=add(geo[key]??=new T.CylinderGeometry(r2/r,1,1,16),...V(...a).addScaledVector(v,.5).toArray(),k)
 m.scale.set(r,v.length(),r);m.quaternion.setFromUnitVectors(V(0,1,0),v.normalize());return m
}
function ring(x,y,z,r,d,k){let m=add(new T.TorusGeometry(r,d,10,80),x,y,z,k);return m}
const sides=[-1,1]
function tree(x,z,s,k=leaf,y=0){
 ball(x,y+.05,z,.64*s,.085,.5*s,0x679143)
 pole([x,y,z],[x,y+1.55*s,z],.14*s,wood,.085*s)
 for(let [a,b,r] of [[0,1.8,.78],[-.47,1.45,.5],[.42,1.44,.57],[.11,2.21,.51]])ball(x+a*s,y+b*s,z,s*r,s*r*1.08,s*r,k)
}
// Continuous tiled roof with swept eaves and a short, raised ridge.
function roof(x,y,z,w,d,k=ink,h=1.05){
 box(x,y-.11,z,w*.86,.27,d*.79,wood)
 box(x,y+.005,z,w*.92,.124,d*.89,teal)
 const n=Math.ceil(w*4.55),dark=k===ink?0x192d41:k
 for(const s of sides){
  const pt=(u,v)=>[x+u*w*(.5-.154*v),y+.11+h*v*v+.31*u**6*(1-v)+.135*v*u**4,z+s*d*.5*(1-v)]
  const pos=[],idx=[],cols=n+1
  for(let j=0;j<=6;j++)for(let i=0;i<=n;i++){
   const a=j*cols+i
   pos.push(...pt(2*i/n-1,j/6))
   if(i*j)idx.push(a-cols-1,a-cols,a,a-cols-1,a,a-1)
  }
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals()
  const tile=add(g,0,0,0,dark)
  tile.material.side=T.DoubleSide
  for(let i=0;i<=n;i++){
   const u=2*i/n-1,r=(i===0||i===n)?.115:.048
   for(let j=0;j<5;j++)pole(pt(u,j/5),pt(u,(j+1)/5),r,k===ink?0x42576a:k)
   const [X,Y,Z]=pt(u,0)
   pole([X,Y-.07,Z],[X,Y-.07,Z-s*.48],.094,k)
   if(s===1){
    ball(X,Y-.07,Z+.022,.065,.065,.047,0x77858c)
    box(X,Y-.216,Z-.32,.105,.11,.32,i%3?red:gold)
   }
  }
  for(const u of sides){
    const [X,Y,Z]=pt(u,0)
    pole([X,Y,Z],[X+u*.071,Y+.187,Z],.107,k,.033)
  }
 }
 for(let i=-8;i<8;i++){
  const p=j=>[x+j*w*.047,y+.15+h+.25*(j/8)**6,z]
  pole(p(i),p(i+1),.154,k)
 }
}
function hall(x,y,z,w,d,k=ink,tall=2.1){
 box(x,y+.16,z,w+.38,.36,d+.42,stone);box(x,y+tall/2+.23,z,w,tall-.18,d,cream)
 for(let j=0;j<=5;j++){
 let u=x-w*.5+w*j/5
 box(u,y+tall/2+.2,z+d*.5,.16,tall,.19,wood)
 if(j<5){box(u+w/10,y+tall*.51+.21,z+d*.5,w*.153,tall*.7,.08,k===sand?wood:teal)
 for(let b of [-1,0,1])box(u+w/10+b*w*.041,y+tall*.51+.21,z+d*.5+.052,.035,tall*.69,.035,cream)}
 }
 roof(x,y+tall+.31,z,w+.98,d+.97,k,k===sand?1.35:.95)
}
function buddha(x,z,s,hat=true,y=0){
 let k=0xe0cfad
 const B=(a,b,c,w,h,d,col=k)=>ball(x+a*s,y+b*s,z+c*s,w*s,h*s,d*s,col)
 const Q=(b,w,h,d,col=k)=>box(x,y+b*s,z,w*s,h*s,d*s,col,.18)
 Q(.22,2.25,.44,1.8,stone);B(0,1.97,0,.97,2,.73);B(0,4.25,0,.86,1.07,.76)
 for(let a of sides){B(.82*a,4.06,0,.17,.44,.2);B(a*.31,4.28,.7,.16,.038,.05,wood);B(.72*a,2.28,.44,.26,1,.3).rotation.z=a*-.35;B(.33*a,2.34+a*.38,.74,.19,.38,.15)}
 B(0,4.1,.77,.1,.14,.09);B(0,3.9,.72,.16,.038,.055,wood)
 if(hat){Q(5.26,2.85,.23,2.35,stone);Q(5.53,1.21,.38,1.1)}
 else B(0,5,0,.81,.46,.72,stone)
}
function rock(x,z,w,h,k=0x877661){
 for(let j=0;j<4;j++){
 let top=h*[.59,1,.87,.51][j],u=x+(j-1.5)*w*.4
 let m=pole([u,0,z],[u+(1.5-j)*.145,top,z+Math.sin(j*5)*.15],w*.64,k,w*.34)
 ball(u+(1.5-j)*.145,top,z+Math.sin(j*5)*.15,w*.34,.18,w*.34,k)
 for(let n=0;n<3;n++)ball(u,top*(.15+n*.23),z+w*.39,w*.29,top*.17,w*.24,0x9d886d)
}
}
function wheel(){
 for(let z of [-.45,.45]){
 for(let s of sides)pole([s*1.85,0,z*1.7],[0,3.72,z],.17,red)
 for(let r of [2.68,2.96])ring(0,3.72,z,r,.086,r>2.8?red:cream)
 for(let j=0;j<16;j++){let a=j*PI/8,x=2.93*Math.cos(a),y=3.72+2.93*Math.sin(a)
 pole([0,3.72,z],[x,y,z],.047,cream)
 if(z>0){let k=[red,gold,teal,0x567493][j%4]
 box(x,y-.21,0,.64,.7,1.05,k,.18);box(x,y-.13,0,.67,.33,1.07,0x34516a,.09);box(x,y+.1,0,.73,.16,1.11,k)
 }}}
 pole([0,3.72,-.7],[0,3.72,.72],.52,gold);ball(0,3.72,.71,.32,.32,.11,red)
}
function bridge(cable){
 for(let i=-15;i<=15;i++){
 let x=i*.25,y=cable?1.32:.83+.068*x*x
 box(x,y,0,.255,.23,1.46,cable?cream:wood)
 for(let z of [-.66,.66]){
 pole([x,y+.6,z],[x+.25,y+.6+.034*x*!cable,z],.055,cable?ink:wood)
 if(!(i%2))pole([x,y,z],[x,y+.61,z],.04,cream)
 }}
 for(let a of sides)for(let z of [-.66,.66]){
 let x=a*(cable?1.86:3)
 box(x,2,z,.28,4.23,.28,cable?white:wood)
 if(cable)for(let j=-3;j<=3;j++)pole([x,3.95,z],[x+j*.57,1.4,z],.028,cream)
 else for(let j=0;j<6;j++){let p=t=>[a*t,2.14+.21*t*t,z];pole(p(j*.5),p(j*.5+.5),.065,ink);pole(p(j*.5),[j*.5*a,1.1+.068*(j*.5)**2,z],.034,ink)}
 }
}
function monument(i){

 switch(i){
 case 0:buddha(0,-.2,1.09);for(let s of sides)buddha(2.05*s,.3,.57,false);break
 case 1:hall(0,0,0,5.4,2.8);box(-2,1.32,1.68,.15,1.53,.15,cream);box(-2,1.69,1.68,.91,.15,.15,cream);break
 case 2:box(0,1.4,0,6.5,2.8,2.7,white);box(0,2.82,0,6.95,.27,3.16,0xc86b46)
 for(let j=-3;j<=3;j++){box(j,1.42,1.36,.83,1.8,.12,wood);box(j,1.45,1.45,.63,1.5,.1,0x477c83);box(j,1.45,1.52,.055,1.5,.06,cream)}
 for(let j=0;j<22;j++)ball(3*Math.sin(j*4.37),2.56-Math.sin(j*1.62)*.4,1.55,.36,.37,.22,j%2?leaf:teal);break
 case 3:case 16:
 for(let j=0;j<6;j++)for(let t=-5;t<=5;t++){let x=t*.64+(j%2)*.23;if(Math.abs(x)>(j<4?.91:j===4?.52:0))box(x,.24+j*.46,0,.635,.47,2.45,[stone,0xb2a18c,0xc6b799][(j+t+6)%3])}
 for(let t=-5;t<=5;t++)box(t*.65,2.85,1.04,.43,.37,.38,stone)
 hall(0,2.73,0,4.06,2,ink,1.28)
 if(i===16)for(let s of sides)for(let j=0;j<3;j++){box(s*(3.4+j*.27),1.28+j*.28,-j*.8,.93,2.6+j*.52,1,stone);pole([3.6*s,2,-1],[3.6*s,5,-1],.05,wood);box(3.6*s+.4,4.68,-1,.78,.57,.08,gold)}
 break
 case 4:rock(-1.68,0,1.66,3.8);rock(1.94,.19,.65,4.7,0xb89872);break
 case 5:
 for(let j=0;j<26;j++){let f=j/25;ball(-1+1.91*f*f,4.7*f,0,.72-.53*f,.39,.36,0xbeced3)}
 for(let a of sides)for(let j=0;j<20;j++){let f=j/20;ball(.56+a*2.75*f,4.55+1.33*f*f,-f*.5,.31,.55-.42*f,.4,white)}
 ball(1.26,4.7,.17,.87,.21,.29,white);break
 case 6:for(let x of sides)box(.88*x,2.46,0,.37,4.92,1.94,stone)
 box(0,1.61,0,1.65,3.22,1.85,cream);box(0,5,0,2.27,.3,2.21,stone);ball(0,4,0,.45,.54,.45,wood)
 box(0,5.86,0,.15,1.65,.15,wood);box(0,6.16,0,1.1,.15,.15,wood);break
 case 7:
 for(let j=0;j<3;j++)for(let t=0;t<9;t++){let a=t*PI*2/9+j*.45,r=1.54-j*.46
 let m=ball(r*Math.cos(a),.85+j*.52,r*Math.sin(a),.48,1.46,.57,[pink,0xd599a7,0xffd7d1][j]);m.rotation.order='YXZ';m.rotation.y=PI/2-a;m.rotateX(.93-j*.28)}
 ball(0,2.65,0,.55,.45,.55,gold);break
 case 8:wheel();break
 case 9:case 11:bridge(i===9);break
 case 10:hall(0,0,0,4.77,2.54,sand,1.68);break
 case 12:buddha(0,0,1.18);box(0,6.78,0,2.42,.29,2,stone);ball(0,7.07,0,.21,.25,.21,gold);break
 case 13:for(let j=-1;j<=1;j++){let r=j?1.76:2.3,x=j*2.33
 ball(x,0,0,1.84,r,2.07,0x57b9c1)
 for(let n=-3;n<=3;n++){let f=Math.sqrt(1-(n/3.4)**2),m=ring(x+n*.54,0,0,1,.035,white);m.rotation.y=PI/2;m.scale.set(2.14*f,(r+.06)*f,1)}
 }break
 case 14:box(0,.34,0,3.6,.68,3.35,stone);for(let j=0;j<5;j++){let w=3.47-j*.42,y=.7+j*1.07
 box(0,y+.41,0,w*.55,.87,w*.53,0xe3d2b2);box(0,y+.81,0,w*.88,.19,w*.88,stone);box(0,y+.98,0,w,.18,w,0xd8c9a8);for(let a of sides)for(let b of sides)box(w*.46*a,y+1.04,w*.46*b,.23,.19,.23,stone)}
 pole([0,6,0],[0,6.68,0],.29,stone,.15);break
 case 15:ball(0,0,-.37,3.24,3.23,3.14,leaf);box(0,.98,2.1,2.4,1.96,1.48,stone);box(0,.91,2.88,1.41,1.82,.16,0x693e33);break
 case 17:hall(0,0,0,5.3,3.01,ink,2.59);box(0,2.45,1.64,1.5,.55,.12,wood);break
 case 18:rock(-1.76,-.35,1.52,4);rock(1.77,.51,1.23,2.43);tree(-1.65,-.37,.53,teal,3.5);break
 case 19:for(let s of sides){for(let z of [-.65,.65]){box(2.67*s,1.27,z,.27,2.54,.27,stone);box(0,2.46,z,8.17,.29,.28,ink)}box(s*2.67,2.14,0,.55,.34,2.2,cream)}
 for(let s of sides)for(let z of [-.67,.67]){pole([s*1.37,2.96,z-.17],[s*1.37,2.96,z+.17],.41,ink);pole([s*1.37,3,z],[s*1.37,5.29,z],.075,white)}
 box(0,3.51,0,4.02,.93,1.87,gold,.4);box(0,5.4,0,4.24,.38,2.31,red,.19);for(let s of sides){box(s*.88,4.08,0,.32,.97,1.51,teal);ball(s*1.85,3.59,.58,.19,.19,.19,white)}break
 case 20:rock(0,-1.1,3.41,5.15,0xbb9974);for(let a of [-1,0,1])buddha(a*1.78,.68,a?.61:.89,false);break
 case 21:hall(0,.92,-.49,5.21,2.87,teal);box(0,.49,-.49,6.3,1,3.65,stone);for(let j=0;j<6;j++)box(0,.1*j,2.83-j*.26,2.49,.2+j*.2,.33,stone);break
 case 22:for(let a of sides){for(let j=0;j<40;j++){let f=j/40;box(a*(.42+.45*f),.2+j*.169,0,.29+.64*(1-f)**3,.22,1.55-f*.94,white)}
 box(a*1.08,.37,0,1.31,.74,1.9,stone)}ball(0,1,0,.51,.51,.51,ink);break
 }
}
function boat(x,z){
 box(x,.33,z,1.98,.53,.86,red,.25);box(x,.61,z,1.92,.18,.9,cream);box(x+.14,1,z,.86,.72,.7,white);box(x+.14,1.1,z,.89,.3,.72,ink);box(x+.14,1.45,z,1.09,.13,.86,teal);pole([x-.54,.58,z],[x-.54,1.89,z],.042,wood)
}
function lamp(x,z,h=1.46){
 pole([x,0,z],[x,h,z],.089,ink);box(x,.16,z,.54,.32,.54,stone)
 box(x,h,z,.46,.62,.46,0xe7c78c);box(x,h+.38,z,.69,.16,.69,ink);ball(x,h+.55,z,.11,.16,.11,gold)
}
function flower(x,z,k){ball(x,.29,z,.67,.39,.53,leaf);for(let j=0;j<7;j++)ball(x+.4*Math.cos(j*2.4),.55+j%2*.13,z+.31*Math.sin(j*2.4),.16,.17,.16,k)}
function gardenDetail(i){
 if(i===8){for(let j=0;j<12;j++){let x=-3.8+j*.67,y=2.6+.07*(j-5.5)**2
 ball(x,y,-2.74,.145,.19,.145,[red,gold,teal][j%3])
 if(j)pole([x-.67,2.6+.07*(j-6.5)**2,-2.74],[x,y,-2.74],.033,ink)}
 for(let x of [-3.8,3.6])pole([x,0,-2.74],[x,4.87,-2.74],.066,wood)}
 if([0,12,14,17,21].includes(i)){for(let x of [-3,3]){box(x,.45,1.24,.67,.88,.69,stone);box(x,.95,1.24,.93,.18,.92,stone);box(x,1.34,1.24,.56,.67,.56,gold);box(x,1.78,1.24,1,.24,1,stone);ball(x,2,1.24,.2,.25,.2,stone)}}
 if(i===5||i===18)ball(1,1.44,-2.97,1.07,1.07,.53,0xff7528)
 if(i===4||i===9)for(let j=0;j<5;j++)ball(-2.5+j,0,-2.63,.73,.46,.53,stone)
}
const W=624,H=768
renderer.setSize(W,H)
const rt=new T.WebGLRenderTarget(W,H,{depthTexture:new T.DepthTexture(W,H),samples:4})
rt.texture.colorSpace=T.SRGBColorSpace
const quad=new T.Scene(),ortho=new T.OrthographicCamera(-1,1,1,-1,0,1)
quad.add(new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
 uniforms:{relief:{value:0},col:{value:rt.texture},dep:{value:rt.depthTexture}},
 vertexShader:'varying vec2 v; void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
 fragmentShader:`varying vec2 v;
 uniform sampler2D col,dep;
 uniform float relief;
 void main(){
 vec2 pixel=vec2(1./624.,1./768.);
 vec4 c=texture2D(col,v);
 float d=texture2D(dep,v).r;
 // Orthographic depth is linear. Reject the far bank of a silhouette
 // when accumulating contact shadows, especially around open arches.
 float line=0.,ao=0.;
 for(int j=0;j<12;j++){
   float a=float(j)*2.39996;vec2 u=pixel*vec2(cos(a),sin(a));
   float m=(texture2D(dep,v+u*1.25).r-d)*89.9;
   line=max(line,smoothstep(.11,.43,m));
   for(int i=0;i<3;i++){
     float r=(i==0?4.:i==1?12.:29.)*(.85+.14*sin(a*3.));
     float z=(d-texture2D(dep,v+u*r).r)*89.9;
     ao+=smoothstep(.013,.034,z/r)*(1.-smoothstep(.8,3.5,z));
   }
 }
 if(c.a<.01)discard;
 vec3 rgb=c.rgb/max(.01,c.a);
 float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));
 rgb*=exp(-ao*.080)*(.956+.088*grain);
 if(relief>.5){
   // A cool, wider contact penumbra and a narrow warm bevel on lit edges.
   vec2 key=pixel*vec2(-.78,.63);
   float shade=0.,glint=0.;
   for(int i=1;i<=6;i++){
     float r=float(i)*3.;
     float dz=(d-texture2D(dep,v+key*r).r)*89.9;
     shade+=smoothstep(.02,.065,dz/r)*(1.-smoothstep(1.3,4.,dz));
     float drop=(texture2D(dep,v+key*r*.45).r-d)*89.9;
     glint+=smoothstep(.09,.42,drop)*(1.-smoothstep(2.,6.,drop));
   }
   rgb*=exp(-shade*vec3(.070,.056,.038));
   rgb+=vec3(.24,.177,.086)*glint/6.;
   rgb=mix(rgb,vec3(.018,.015,.021),line*.37);
 }else rgb=mix(rgb,vec3(.034,.016,.012),line*.49);
 rgb=pow(rgb/(.79+.27*rgb),vec3(1.07));
 gl_FragColor=vec4(rgb,c.a);
 #include <colorspace_fragment>
 }`
})))
let seed=42
function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function slab(y,w,h,d,r,k){
 const key='slab'+[w,h,d,r]
 if(!geo[key]){
 let s=new T.Shape(),a=w/2,b=d/2
 s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b)
 let bevel=Math.min(.088,h*.38),g=new T.ExtrudeGeometry(s,{depth:h-2*bevel,bevelThickness:bevel,bevelSize:bevel,bevelSegments:4,curveSegments:8})
 g.rotateX(-PI/2);g.translate(0,-h/2+bevel,0);g.applyMatrix4(new T.Matrix4().set(1,0,.248,0,0,1,0,0,0,0,1.42,0,0,0,0,1));geo[key]=g
 }
 return add(geo[key],0,y,0,k)
}
const waterSet=[4,5,7,8,9,18,19]
function buttonBase(i,l){
 let rim=l===3?0xbf9254:l>=1?0x597363:0xab734a
 slab(-1.34,9.45,.4,8,.93,0x4c251e)
 slab(-1.16,9.58,.09,8.1,.98,0xbf9254)
 slab(-.87,9.59,.84,8.12,1.01,0x955030)
 slab(-.85,9.62,.105,8.16,1.02,0xe6a353)
 slab(-.43,9.7,.29,8.19,1.05,rim)
 slab(-.23,9.56,.22,8.08,1,0xffda91)
 slab(-.14,9.24,.17,7.84,.88,0x75432b)
 let surface=[5,18,19].includes(i)?0xe1c289:i===12?0x899080:i===2?0x85926b:l?0x839450:0xa7ad74
 slab(-.066,9.02,.14,7.64,.74,surface)
}
function details(i,l){
 seed=i+201
 if(i===8){
 for(let j=0;j<16;j++){
 let a=j*PI/8,x=2.93*Math.cos(a),y=3.72+2.93*Math.sin(a)
 for(let side of sides){
 let z=side*.55
 for(let t of [-1,1])box(x+t*.21,y-.13,z,.042,.34,.044,cream)
 pole([x,y,z],[2.68*Math.cos(a+.19),3.72+2.68*Math.sin(a+.19),z],.04,red)
 ball(2.66*Math.cos(a+.11),3.72+2.66*Math.sin(a+.11),z,.09,.09,.09,gold)
 }
 box(x,y-.57,0,.48,.09,.77,ink)
 }
 for(let s of sides){
 box(s*1.85,.17,0,.62,.34,2.14,stone)
 pole([0,3.55,.74],[s*1.85,.23,.78],.068,cream)
 }
 ring(0,3.72,.784,.41,.06,cream)
 for(let j=0;j<8;j++)ball(.33*Math.cos(j*PI/4),3.72+.33*Math.sin(j*PI/4),.83,.055,.055,.055,gold)
 }
 if(i===14){
 for(let j=0;j<5;j++){
 let w=3.47-j*.42
 for(let a of sides)for(let b of sides){
 let m=box(w*.445*a,1.71+j*1.07,w*.455*b,w*.19,.123,.26,0xc6bb9e);m.rotation.z=a*.24
 }}

 for(let j=0;j<5;j++){let w=3.47-j*.42,y=.7+j*1.07
 for(let a of sides)for(let b of sides)box(w*.251*a,y+.4,w*.244*b,.16,.8,.16,stone)
 box(0,y+.69,0,w*.76,.155,w*.76,0xb0a496)
 box(0,y+.09,0,w*.63,.14,w*.63,cream)}
 box(0,.18,0,3.94,.36,3.66,stone)
 }
 if([3,16].includes(i)){for(let j=0;j<11;j++){
 let a=j*PI/10
 box(.96*Math.cos(a),1.31+Math.sin(a),1.26,.54,.32,.31,0xe1caa5).rotation.z=a}
 for(let s of sides)box(s*.95,.72,1.28,.51,1.44,.32,stone)
 box(0,4.09,1.16,1.62,.49,.15,ink)
 for(let j=-1;j<=1;j++)box(j*.39,4.09,1.27,.21,.2,.045,gold)}
 if([0,12,20].includes(i)){
 let s=i===0?1.09:i===12?1.18:.89,z=i===0?-.2:i===12?0:.68
 for(let j=0;j<4;j++){
 let r=ring(0,(1.27+.32*j)*s,z,.81*s,.045,0xbdab90);r.rotation.x=1.35}
 for(let j=0;j<12;j++){let a=j*PI/6
 ball(1.12*s*Math.sin(a),.34,z+.96*s*Math.cos(a),.23,.24,.24,0xe8d6b9)}
 }
 if(i===13){for(let j=-1;j<=1;j++)for(let y of [.33,.85,1.32]){
 let r=j?1.76:2.3,f=Math.sqrt(1-(y/r)**2)
 let a=ring(j*2.33,y,0,1,.027,white);a.rotation.x=PI/2;a.scale.set(1.87*f,2.1*f,1)}}
 if(i===5){for(let s of sides)for(let j=0;j<7;j++)pole([.58+s*.2,4.61,.08],[.58+s*(1.31+j*.24),4.41+j*.21,-.48],.074,0xb2cfd8)}
 if(i===9||i===11){for(let j=-14;j<=14;j++)box(j*.25,i===9?1.46:.98+.068*(j*.25)**2,0,.135,.035,.063,gold)}
 if(i===15){for(let s of sides)for(let j=0;j<5;j++)box(s*1.02,.22+j*.41,2.87,.59,.39,.35,0xcab8a1)
 for(let j=-2;j<=2;j++)box(j*.28,.89,2.991,.21,1.63,.09,wood)}
 if(i===19)for(let x of [-1.4,1.4]){for(let z of [-.83,.83])pole([x,3.36,z],[x,4.12,z],.056,ink);box(x,4,0,.14,.12,1.96,cream)}
 if(i===22)for(let j=0;j<4;j++)box(0,.06+j*.107,2.7-j*.41,4.62,.13+j*.21,.46,stone)
 if(i===6){for(let j=0;j<5;j++)box(0,.48+.51*j,.96,1.08,.11,.09,stone);box(0,1.1,1,.56,1.85,.14,wood)}
 if([4,18].includes(i))for(let j=0;j<27;j++){let a=random()*PI*2,r=1+random()*.52;ball((j%2?-1.74:1.75)+Math.sin(a)*r,.07,Math.cos(a)*r,.16+random()*.25,.09,.15,white)}
 if(!waterSet.includes(i)){
 for(let j=0;j<55;j++){
 let z=(random()-.5)*9.9,x=(random()-.5)*8.14+z*.175
 ball(x,.014,z,.05+random()*.093,.016,.04+random()*.07,l?0x7fa047:0xcba66e)}
 }
}
const jade=0x24624d, moss=0x578443, lime=0x8d995b, maple=0xd3522c
function shrub(x,z,r,k=moss,y=0){
 ball(x,y+r*.44,z,r,r*.69,r*.87,k)
 for(let j=0;j<6;j++){let a=j*1.047
 ball(x+r*.53*Math.cos(a),y+r*(.54+j%2*.19),z+r*.48*Math.sin(a),r*.47,r*.4,r*.41,j%3?k:k===moss?lime:k)}
}
function pebble(x,z,w,h,k=0x8e9290){
 let m=add(geo.rock??=new T.DodecahedronGeometry(1,0),x,h*.32,z,k)
 m.scale.set(w,h*.71,w*.71);m.rotation.set(.18,x*.82,.12)
}
function bed(x,z,s=1,k=jade){
 ball(x,.055,z,1.02*s,.081,.68*s,0x73824c)
 pebble(x-.22*s,z,.53*s,.8*s,0x727b80)
 pebble(x+.27*s,z+.24*s,.39*s,.38*s,0xb7b2a0)
 pebble(x-.52*s,z+.33*s,.24*s,.26*s,0x9e9b89)
 shrub(x+.47*s,z-.21*s,.47*s,k)
 shrub(x-.68*s,z-.12*s,.27*s,lime)
 for(let j=0;j<5;j++)ball(x+(.13*j-.07)*s,.19,z+.46*s,.085*s,.08,.102*s,j%2?cream:stone)
}
// Uneven branches and fine silhouettes remain visible at game zoom.
function crown(x,y,z,r,k){
 const pal=k===jade?[0x184638,0x286042,0x3f7041,0x699241,0x90aa48]:
   [k,new T.Color(k).multiplyScalar(.71).getHex(),k,new T.Color(k).multiplyScalar(1.36).getHex(),0xe4a451]
 ball(x,y,z,r*.83,r*.41,r*.72,pal[0])
 for(let j=0;j<23;j++){
  const a=j*2.4,f=Math.sqrt(j/23),u=x+r*.82*f*Math.cos(a),v=z+r*.67*f*Math.sin(a)
  const b=r*(.23+.21*random()),h=y+r*(.23-.21*f+.17*random())
  ball(u,h,v,b,b*.74,b*.8,pal[j%3])
  ball(u-.036,h+.14*r,v+.04,b*.69,b*.54,b*.74,pal[j%6?2:3])
  if(j%3===0)ball(u-.11*r,h+.31*r,v,b*.42,b*.32,b*.53,pal[j%2?3:4])
 }
}
function pine(x,z,s=1,k=jade,base=0){
 const p=(a,b,d)=>[x+a*s,base+b*s,z+d*s]
 const trunk=[p(0,0,0),p(.18,.92,.04),p(-.19,1.65,0),p(.22,2.51,0)]
 for(let i=0;i<3;i++)pole(trunk[i],trunk[i+1],(.145-i*.032)*s,0x553825,(.117-i*.032)*s)
 for(let [a,b,d,r] of [[-.61,1.28,.21,.55],[.62,1.73,-.12,.64],[-.44,2.03,-.03,.59],[.1,2.56,.09,.76]]){
  const q=p(a*.84,b-.21,d)
  pole(p(b<1.8?.14:-.12,b-.58,0),q,.074*s,0x654330,.046*s)
  for(let u of sides)pole(q,p(a+u*r*.57,b,d),.045*s,wood,.022*s)
  crown(...p(a,b,d),r*s,k)
 }
}
function steel(stage){
 const iron=0x38506a,silver=0x94adbb,ochre=0xf89929,rust=0xb64c32,blue=0x287398;
 const stack=(x,z,h,r,k)=>pole([x,0,z],[x,h,z],r,k)
 const pipe=(x,y,z,X,Y,Z,r=.1,k=silver)=>pole([x,y,z],[X,Y,Z],r,k)
 box(0,.07,-.12,7.8,.18,5.14,0x8c9290)
 for(let x of [-3.04,2.42]){
  let h=x<0?6.65:5.55
  for(let j=0;j<8;j++)pole([x,j*h/8,-1.94],[x,(j+1)*h/8,-1.94],.397-.023*j,j%2?red:0xffefdb,.374-.023*j)
  stack(x,-1.94,.87,.5,iron)
  pole([x,h,-1.94],[x,h+.045,-1.94],.177,ink)
 }
 for(let x of [.67,1.5,2.33]){
  stack(x,-.43,3.26,.397,rust)
  ball(x,3.26,-.43,.4,.39,.4,0xd97941)
  for(let y of [.52,1.68,3.15]) stackBand(x,y,-.43,.424,silver)
  pipe(x,3.4,-.43,x,3.96,-.43)
  pipe(x,3.96,-.43,-.7,3.96,-.43)
 }
 function stackBand(x,y,z,r,k){pole([x,y,z],[x,y+.09,z],r,k)}
 let x=-1.05
 pole([x,.2,0],[x,2.23,0],.81,rust,1.04)
 pole([x,2.23,0],[x,4.58,0],1.04,iron,.53)
 for(let y of [1,2.15,3.32,4.58]){
  let w=2.41-(y>3?.34:0)
  box(x,y,0,w,.16,w,iron)
  for(let a of [-1,1]){
   box(x,y+.23,a*w/2,w,.068,.067,ochre)
   for(let b of [-1,0,1])box(x+b*w/2,y+.13,a*w/2,.06,.29,.06,ochre)
  }
 }
 for(let a of [-1,1])for(let b of [-1,1])pipe(x+a,0,b,x+a,4.61,b,.074,silver)
 stack(x,0,5.18,.45,rust)
 for(let a of [-1,1]){
  pipe(x+a*.84,3.4,.36,x+a*.42,5.63,.36,.165,silver)
  pipe(x+a*.42,5.63,.36,x,5.86,.36,.16)
 }
 pipe(x,5.86,.36,1.24,5.86,.36,.18)
 pipe(1.24,5.86,.36,1.24,3.71,.36,.18)
 pipe(-2.98,.6,1.39,2.6,.6,1.39,.17,ochre)
 function shed(x,z,w,y){
  box(x,y/2,z,w,y,1.42,0xf5d5a6)
  for(let a of [-1,1])box(x,y+.13,z+a*.39,w+.15,.13,.87,blue).rotation.x=a*.35
  for(let i=0;i<w-.22;i+=.41)box(x-w/2+.26+i,y*.66,z+.72,.27,.28,.06,ink)
  box(x,.34,z+.722,.61,.65,.06,rust)
 }
 if(stage>=1){shed(1.49,1.76,3.34,1.42);shed(-1.9,1.98,2.7,1.06);bed(-3.43,2.8,.65);pine(-3.62,2.1,.63)}
 if(stage>=2){
  box(.3,.11,3.22,6.25,.18,1.13,0x2b9bbb)
  for(let i=0;i<6;i++)box(-2.41+i*.86,.212,3.29+i%2*.24,.42,.027,.067,cream)
  box(2.1,.33,3,2.63,.24,.65,iron)
  for(let i=0;i<4;i++)box(1.23+i*.53,.65,3,.47,.48,.57,[red,blue,gold,teal][i])
 }
 if(stage===3){
  for(let z of [1.34,2.93])for(let a of [-1,1])pipe(3.51,.16,z,3.51+a*.52,3.48,2.12,.087,ochre)
  box(3.17,3.51,2.12,2.31,.3,.47,gold)
  box(3.83,3.15,2.12,.71,.6,.67,rust)
  pipe(2.17,3.51,2.12,2.17,2.68,2.12,.034,ink)
  box(2.17,2.58,2.12,.63,.34,.48,red)
  for(let j=0;j<4;j++)ball(-3.07-j*.32,6.77+j*.31,-1.94,.26+j*.09,.3,.27,0xe3e8e4)
 }
}
// Muted foliage, aged bronze, lime plaster and timber. Units match the button frame.
const bronze=0x90653e,slate=0x40505a,ivory=0xe6dec9,green=0x385843;
function vine(x,y,z,r){
 const hues=[0x385541,0x566c40,0x798346,0x93a464,0x486347];
 for(let j=0;j<6;j++){
  const u=random()-.5,v=random()-.5;
  ball(x+u*r*1.7,y+v*r*1.8,z+random()*.12,r*.61,r*.48,r*.49,hues[j%5]);
 }
}
function hydrangea(x,z,r,tint){
 shrub(x,z,r,green);
 for(let j=0;j<8;j++){
  const a=j*2.4;
  ball(x+r*.75*Math.cos(a),r*(.8+random()*.45),z+r*.62*Math.sin(a),r*.29,r*.27,r*.29,j%3?tint:ivory);
 }
}
function paving(x,z,w,d){
 for(let j=0;j<4;j++)for(let b of sides)
  box(x+b*w/4,.08,z+j*d,w*.47,.12,d*.91,j%2?0xc0b298:0xd1c4ab)
}
function bench(x,z){
 for(let s of sides)box(x+s*.62,.29,z,.1,.53,.56,slate)
 for(let j=0;j<3;j++)box(x,.56,z-.21+j*.2,1.74,.088,.17,wood)
 for(let s of sides)box(x+s*.63,.82,z-.25,.09,.71,.09,slate)
 for(let j of [0,1])box(x,.87+j*.2,z-.25,1.75,.16,.1,wood)
}
function ami(l){
 // Converted country school. Recessed sash windows, ivy over lintels, weathered zinc roof.
 const wall=0xede6d3,frame=0xeee6cb,glass=0x38585a;
 box(0,.26,-.7,7.46,.46,3.13,0x948775);
 box(0,1.88,-.7,7.29,2.91,3.01,wall);
 for(let j=0;j<14;j++)box(-3.34+j*.51,.43,.86,.49,.19,.18,0xb9a991)
 for(let i=-3;i<=3;i++){
  const x=i*1.02,door=i===0;
  box(x,1.77,.85,.94,door?2.65:1.99,.21,door?wood:0xb5ab8f)
  box(x,1.79,.98,.81,door?2.48:1.78,.1,door?0x77523a:glass)
  for(let a of sides){
   box(x+a*.43,1.79,1.04,.068,door?2.51:1.85,.105,frame)
   box(x+a*.192,2.25,1.043,.31,.66,.031,i%3===0?0xe4ba79:0x819692)
  }
  box(x,1.78,1.08,.053,door?2.49:1.78,.07,frame)
  for(let y of [1.86,2.67])box(x,y,1.08,.88,.064,.071,frame)
  if(!door)box(x,.889,1.061,1.02,.13,.33,wall)
  else for(let a of sides)box(a*.103,1.39,1.105,.06,.33,.06,gold)
 }
 for(let j=0;j<3;j++)box(0,.12+j*.135,1.88-j*.25,1.92-j*.12,.24+j*.12,.42,ivory)
 for(let s of sides){
  box(0,3.76,-.7+s*.86,7.85,.17,2.02,slate).rotation.x=s*.49;
  for(let n=-12;n<=12;n++)box(n*.314,3.856,-.7+s*.86,.046,.06,2.03,0x687571).rotation.x=s*.49;
  for(let j=0;j<9;j++)box(s*3.57,3.32+j*.093,-.7,.15,.11,3-j*.327,wall)
  box(3.68*s,1.81,-.52,.11,1.68,1.19,glass)
  for(let k of [-1,0,1])box(3.75*s,1.81,-.52+k*.57,.085,1.78,.055,frame)
 }
 box(0,4.29,-.7,7.96,.18,.21,0x374449)
 box(0,3.28,1.09,7.82,.21,.27,0x837358)
 box(-2.42,4.19,-1.35,.51,1.48,.54,0x99634d);box(-2.42,4.97,-1.35,.64,.14,.67,slate)
 for(let j=-13;j<=13;j++){
  const x=j*.28;
  if(Math.abs(x)>.85)vine(x,3.22+.19*Math.sin(j*1.62),1.17,.3+random()*.18)
  if(j%4===0||Math.abs(j)>11){
   for(let a=0;a<(Math.abs(j)>10?10:4);a++)if(Math.abs(x)>.89)vine(x+.12*Math.sin(a),3.26-.26*a,1.16,.23)
  }
 }
 for(let j=0;j<22;j++)vine(-3.68,1+random()*2.36,random()*2.35-1.6,.37)
 box(0,3.04,1.36,1.64,.49,.17,0x31443a)
 const stroke=(x,y,u,v)=>pole([x,y,1.47],[u,v,1.47],.032,ivory)
 stroke(-.56,2.88,-.41,3.2);stroke(-.41,3.2,-.27,2.88);stroke(-.5,3,-.32,3)
 for(let s of sides){stroke(.05+s*.16,2.88,.05+s*.16,3.2);stroke(.05+s*.16,3.2,.05,3)}
 stroke(.47,2.88,.47,3.2);
 paving(0,2.24,1.51,.65)
 for(let s of sides)hydrangea(s*2.72,1.65,.68,s>0?0xb39caa:0x8798b2)
 if(l>=1){
  pine(-3.8,-3.3,.94,green);bed(-3.49,3.44,.79);bench(-2.05,3.2)
  for(let j=0;j<4;j++)hydrangea(3.6-j*.46,3.93+.16*Math.sin(j),.42,0x9baaba)
 }
 if(l>=2){
  box(2.3,.38,2.97,.98,.73,.94,ivory)
  ring(2.3,1.61,2.97,.85,.13,bronze).rotation.y=-.4
  ring(2.3,1.61,2.97,.68,.09,0x628175).rotation.y=.91
  for(let s of sides)lamp(s*1.06,4.24,.89)
 }
 if(l>=3){
  for(let j=0;j<3;j++){
   const x=2.74+j*.61,h=2.7+j*.65;
   pole([x,0,-3.53],[x,h,-3.53],.33,green,.08)
   ball(x,h*.81,-3.53,.41,1.31,.46,0x435d42)
  }
  for(let j=0;j<7;j++)vine(-3.15+j*.34,3.78+j*.04,.57-j*.14,.34)
  for(let j=0;j<7;j++)hydrangea(-3.65+j*.42,4.37,.36,0xcca5a1)
 }
}
function grounds(i,l){
 const wet=waterSet.includes(i)
 if(i===2)return ami(l)
 if(i===12)return steel(l)
 if(wet)return coastalGround(i,l)
 {
  box(0,.06,0,6.77,.13,3.57,0xb6a88b)
  paving(0,1.94,1.67,.74)
  if(i===6){
   for(let s of sides){box(s*2.1,1,-.71,2,1.92,1.82,ivory);box(s*2.1,2.06,-.71,2.19,.18,2.05,0x857461)
    for(let j=0;j<4;j++)box(s*(1.42+j*.45),1,.216,.154,1.25,.09,slate)}
  }
  if(i===10)for(let j=0;j<13;j++)pole([-3.05+j*.52,0,-2.27],[-3.05+j*.52,1.01,-2.27],.11,wood)
  if(i===11)for(let j=0;j<11;j++){const z=Math.sin(j)*.4;ball(j*.67-3.35,.075,z,.53,.07,.81,0x557878)}
  if(l>=1){bed(-2.94,3.09,.98);bed(3.46,3.55,.83);pine(-3.48,-3.19,i===11?1.52:.95)}
  if(l>=2){pine(2.89,-3.34,1.13,i===11?0xa7502e:jade);hydrangea(2.05,3.35,.51,0xb89684);lamp(-1.47,3.92,1.22)}
  if(l>=3){
   if(i===0)gardenDetail(0)
   if(i===1||i===6||i===11)for(let x of [-2,-.58,1.35])pine(x,-3.68,1.33+.26*Math.cos(x),i===11?0x776e39:green)
   if(i===3)for(let s of sides){pole([s*3.67,0,1.61],[s*3.67,4.25,1.61],.074,wood);box(s*3.67,3.41,1.61,.71,1.33,.09,red)}
   if(i===10){bench(2.48,2.21);pine(3.81,-1.69,1.12,0xa26c35)}
   for(let j=0;j<3;j++)shrub(-3.44+j*.71,4.14,.46)
  }
 }
 monument(i);details(i,l);
}
// Only the landmark pass changes the light rig. Keep the board, plinth and
// pressed button in the original projection, even on tall monuments.
let relief=false
function landmarkLighting(){
 relief=true
 sun.position.set(-12,14,8);sun.intensity=4.05
 rim.position.set(6,6,-10);rim.color.set(0xffedc9);rim.intensity=2.55
 scene.children.find(m=>m.isHemisphereLight).intensity=.92
 quad.children[0].material.uniforms.relief.value=1
}
function liftLandmark(start,amount){
 // Limit vertical extrusion using projected bounding boxes, leaving a 6 px gutter.
 camera.updateMatrixWorld()
 const projection=new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse)
 const pieces=group.children.slice(start)
 for(const m of pieces){
  m.updateMatrix()
  const g=m.geometry
  if(!g)continue
  if(!g.boundingBox)g.computeBoundingBox()
  const b=g.boundingBox.clone().applyMatrix4(m.matrix)
  const top=V(b.min.x,b.max.y,b.min.z).applyMatrix4(projection).y
  if(b.max.y>0)amount=Math.min(amount,(.984-top)/(projection.elements[5]*b.max.y))
 }
 const stretch=new T.Matrix4().makeScale(1,1+Math.max(0,amount),1)
 for(const m of pieces){m.matrix.premultiply(stretch);m.matrixAutoUpdate=false}
}
function bake(i,l,progress=0,build=grounds,base=true,landscape=true){
 if(group)scene.remove(group);group=new T.Group;scene.add(group)
 let elevation=.695,az=Math.atan(.21/Math.sin(elevation))
 camera.top=8.65;camera.bottom=-7.35;camera.updateProjectionMatrix()
 camera.position.set(34*Math.sin(az)*Math.cos(elevation),34*Math.sin(elevation)+1.14,34*Math.cos(az)*Math.cos(elevation))
 camera.lookAt(0,1.14,0)
 let pressed=l===-1;l=Math.max(l,0)
 seed=42
 if(base)buttonBase(i,l)
 let baseEnd=group.children.length
 build(i,l)
 if(base && landscape)frameGarden(i,l,build===grounds)
 if(relief && !pressed)liftLandmark(baseEnd,.105+.038*l)
 if(pressed){
 for(let [j,m] of group.children.entries()){
 m.updateMatrix()
 if(j<baseEnd)m.matrix.premultiply(new T.Matrix4().makeScale(1,.19+.81*progress,1))
 else {let t=1-progress;m.matrix.premultiply(new T.Matrix4().set(1-.035*t,0,0,0,0,1-.16*t,0,0,0,0,1-.055*t,.26*t,0,0,0,1))};m.matrixAutoUpdate=false
 }}
 renderer.setRenderTarget(rt);renderer.render(scene,camera)
 renderer.setRenderTarget(null);renderer.render(quad,ortho)
 let result=renderer.domElement.toDataURL('image/webp',.94)
 group.traverse(m=>{if(m.geometry && !m.geometry.userData.shared)m.geometry.dispose()})
 return result
}

// Bank follows the projection of the button. Water is a local inlet, not the entire pedestal.
function inlet(z,depth,k=0x458d97){
 const bank=x=>z+.28*Math.sin(x*1.33)+.12*Math.cos(3*x);
 const shape=new T.Shape();
 const pt=(x,v)=>[x+.175*v,-v];
 shape.moveTo(...pt(-4.18,bank(-4.18)));
 for(let j=1;j<=48;j++){const x=-4.18+j*8.36/48;shape.lineTo(...pt(x,bank(x)))}
 for(let j=48;j>=0;j--){const x=-4.18+j*8.36/48;shape.lineTo(...pt(x,Math.min(5.05,bank(x)+depth)))}
 shape.closePath();
 const mesh=add(new T.ShapeGeometry(shape),0,.04,0,k);mesh.rotation.x=-PI/2;
 for(let j=0;j<32;j++){
   const x=random()*7.6-3.8,v=bank(x)+.12+random()*(Math.min(4.94,bank(x)+depth)-bank(x)-.21);
   ball(x+.175*v,.065,v,.08+random()*.21,.019,.036,j%3?0x9ccac5:0x76aeb3)
 }
 for(let j=-10;j<=10;j++){
   const x=j*.39,v=bank(x);
   ball(x+.175*v,.055,v,.27,.043,.076,0xefe4bd)
 }
}
function shoreRocks(z){
 for(let j=0;j<9;j++){
   let x=-3.28+j*.82;
   pebble(x+.175*z,z+.19*Math.sin(x),.34+random()*.31,.3+random()*.36,j%2?0x90877e:0xaca79b)
 }
}
function coastalGround(i,l){
 seed=721+i;
 if(i===7){
   ball(0,.04,0,3.9,.12,4.23,0x548f87);
   for(let j=0;j<23;j++){
     let t=j*2.4,x=3.15*Math.cos(t),z=3.43*Math.sin(t);
     ball(x,.16,z,.45,.074,.41,j%2?0x5e864d:0x779936);
     if(j%4===0)ball(x,.36,z,.22,.25,.22,pink)
   }
   if(l>0)for(let j=-5;j<=5;j++)box(j*.54,.25,4.37,.52,.23,.81,wood);
   if(l>1){bed(-3.38,-3.25,.89);pine(-3.38,-3.25,1.28)}
   if(l===3){pine(2.69,-3.33,1.09);lamp(-2.69,4.03,1.09);lamp(2.65,4.03,1.09)}
 }else if(i===9){
   // Hanjin fishing quay, not a second Seohae bridge.
   inlet(-1.09,8);
   box(-.34,.19,-1.67,7.92,.39,1.62,stone);
   boat(-1.42,.58);boat(1.81,1.83);
   for(let j=-2;j<=2;j++)pole([j*1.4,0,-1],[j*1.4,.67,-1],.085,ink);
   if(l>0)hall(-1.46,0,-3,3.21,1.69,slate,1.42);
   if(l>1)for(let j=0;j<10;j++)box(3,.25,-1.13+j*.42,.91,.32,.39,wood);
   if(l===3){lamp(3,2.57);pine(1.51,-3.15,1.29)}
   return;
 }else if(i===4){
   inlet(-1.15,7);shoreRocks(-1.55);
   if(l>0)for(let x of [-3,2.7])pine(x,-3.36,.87);
   if(l>1)boat(-1.2,3.4);
   if(l===3){pole([2.8,0,-2.55],[2.8,3.2,-2.55],.51,ivory,.34);box(2.8,3.38,-2.55,.72,.51,.72,gold);box(2.8,3.74,-2.55,.94,.18,.94,red)}
 }else{
   inlet(i===5?1.05:2.99,5);
   if(i===5){
     box(-.92,.13,0,1.75,.3,1.11,stone);
     if(l>0)shoreRocks(-2.15);
     if(l>1)pine(-3.33,-3.02,1.08);
     if(l===3)ball(1.62,1.74,-3,1.24,1.24,.45,0xd37b44)
   }else{
     box(0,.08,0,5.32,.17,2.3,stone);
     if(l>0)for(let j=-5;j<=5;j++)box(j*.67,.1,2.06,.65,.19,.83,0xd3b285);
     if(l>1){lamp(-2.9,2.26);lamp(3,2.26)}
     if(l===3){pine(-3.39,-2.42,1.23);pine(2.8,-3.11,1.46)}
   }
 }
 monument(i);details(i,l)
}

// Landscape at ground level so a building still reads clearly in its unowned state.
function frameGarden(i,l,dj){
 if(dj&&[2,12].includes(i))return
 const shore = group.children.some(m=>m.geometry.type==='ShapeGeometry') || (dj && i===7)
 if(l===0 && !shore){pine(-3.54,-3.09,.94);shrub(2.31,-3.14,.59);pebble(2.95,-3.33,.57,.76)}
 if(shore){
  for(let j=0;j<19;j++){
   let x=-2.9+random()*6.95,z=3.34+random()*1.37
   ball(x,.081,z,.088+random()*.29,.021,.037,j%4?0x97cdbe:cream)
  }
  return
 }
 if(!dj || i!==11){
  for(let j=0;j<4;j++)for(let a of sides)
    box(.17+a*.48+.14*j,.064,3.48+.43*j,.91,.087,.39,j%2?0xd8c5a2:0xc0aa89)
 }

 for(const side of sides){
   const x=side*3.04,z=side===1?3.88:3.26
   borderPlants(x+.175*z,z,.76+.09*l,side>0?0xd07772:0xefc882)
 }
}
function borderPlants(x,z,s,tint){
 ball(x,.05,z,s*1.08,.11,s*.68,0x566635)
 pebble(x-s*.45,z,s*.53,.64*s,0x848177)
 for(let j=0;j<15;j++){
  const a=j*2.4,r=Math.sqrt(j/15),b=.15+.19*random()
  const u=x+s*(.23+.72*r*Math.sin(a)),v=z+s*.59*r*Math.cos(a),h=s*(.22+.21*(1-r))
  ball(u,h,v,b*s,b*s*.95,b*s,[jade,0x718335,0x638139,0x315e32][j%4])
  if(j%3===0)for(let p=0;p<4;p++)ball(u+.11*Math.sin(p*2),h+b*s,v+.09*Math.cos(p*2),.09,.099,.092,p===3?cream:tint)
 }
}
