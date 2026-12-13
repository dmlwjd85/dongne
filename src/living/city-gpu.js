import {Container, Sprite, Texture, WebGLRenderer} from 'pixi.js';

// No ticker: upload the board only on a change of ownership or season.
// Keep Korean labels, controls and moving pieces in the original DOM above the canvas.
export async function createBoard(base,room,shadow,onLoss) {
  const canvas=document.createElement('canvas');
  const gl=canvas.getContext('webgl2',{stencil:true,alpha:false,antialias:false,preserveDrawingBuffer:true});
  if(!gl)throw new Error('WebGL2 unavailable');
  const renderer=new WebGLRenderer();
  await renderer.init({canvas,context:gl,width:1,height:1,background:0x5b3a22,autoDensity:false});
  canvas.setAttribute('aria-hidden','true');
  canvas.className='city-view';
  const scene=new Container();
  function put(source,x,y,w,h){
    const sprite=new Sprite(Texture.from(source));
    sprite.position.set(x,y);
    sprite.width=w;sprite.height=h;
    scene.addChild(sprite);
    return sprite;
  }
  for(const img of room){
    const pct=(name,size)=>parseFloat(img.style[name])*size/100;
    put(img,pct('left',4720)-1342,pct('top',2655)-313,pct('width',4720),pct('height',2655));
  }
  put(shadow,-240,-226,2560,2560);
  const board=put(base,0,0,2048,2048);
  canvas.addEventListener('webglcontextlost',onLoss,{once:true});
  return {type:'pixi-webgl2',canvas,
    update(){board.texture.source.update()},
    draw([x,y,sx,sy],w,h){
      if(!w||!h)return;
      const ratio=Math.min(devicePixelRatio||1,1920/w,1080/h);
      const W=Math.max(1,Math.round(w*ratio)),H=Math.max(1,Math.round(h*ratio));
      if(W!==canvas.width||H!==canvas.height)renderer.resize(W,H);
      scene.scale.set(sx*W/w,sy*H/h);
      scene.position.set(x*W/w,y*H/h);
      renderer.render(scene);
    }};
}
