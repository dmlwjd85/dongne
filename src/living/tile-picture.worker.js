// 그림을 받아서 푸는 일꾼. 쓰는 법은 tile-pictures.js
import {contourOf} from './tile-contour.js';
import {paintEdge} from './arrival-edge.js';

async function picture(url,options) {
  const res=await fetch(url);
  if(!res.ok)throw Error(String(res.status));
  return createImageBitmap(await res.blob(),options);
}
const sheet=(width,height)=>new OffscreenCanvas(width,height);
// 그래픽 칩을 쓰지 않고 그린다. 칩은 화면을 겹치기에도 바쁘다
const soft=(width,height)=>{const canvas=sheet(width,height);canvas.getContext('2d',{willReadFrequently:true});return canvas};

self.onmessage=async({data:{id,url,width,height,outline,edge}})=>{
  try{
    if(edge){
      const relief=url ? await picture(url).catch(()=>null) : null;
      const image=paintEdge(edge,relief,soft).transferToImageBitmap();
      relief?.close();
      self.postMessage({id,image},[image]);
      return;
    }
    const image=await picture(url,width ? {resizeWidth:width,resizeHeight:height,resizeQuality:'high'} : {});
    let contour;
    if(outline){
      const pen=sheet(78,96).getContext('2d',{willReadFrequently:true});
      pen.drawImage(image,0,0,78,96);
      contour=contourOf(pen.getImageData(0,0,78,96).data);
    }
    self.postMessage({id,image,contour},[image]);
  }catch(error){
    self.postMessage({id,error:String(error)});
  }
};
