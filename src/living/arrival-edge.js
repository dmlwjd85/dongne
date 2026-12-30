// 도착한 고장의 금빛 테두리 그림. 화면과 따로 도는 일꾼(tile-picture.worker.js)과 화면 쪽(arrival.js)이 함께 쓴다.
// 해안선은 점이 수천 개라 굵은 선으로 세 번 두르는 일이 무겁다. 말이 걷는 동안 일꾼이 미리 그려 둔다.

/** 테두리가 들어가는 네모. box는 구역 밖으로 솟은 명소(제철소, 등대)의 자리 */
export function edgeFrame(zone,box) {
  const points=[...zone.matchAll(/([\d.]+),([\d.]+)/g)];
  if(!points.length)return null;
  const xs=points.map(p=>+p[1]),ys=points.map(p=>+p[2]);
  if(box){
    xs.push(box[0],box[0]+box[2]);
    ys.push(box[1],box[1]+box[3]);
  }
  const x=Math.min(...xs)-14,y=Math.min(...ys)-14;
  return {x,y,w:Math.max(...xs)+14-x,h:Math.max(...ys)+14-y};
}

/** frame 네모를 한 눈금에 scale 화소로 그린 종이. make(너비,높이)는 빈 종이를 만드는 함수, free는 다 쓴 종이를 치우는 함수 */
export function paintEdge({zone,box,frame:{x,y,w,h},scale},image,make,free=()=>{}) {
  const path=new Path2D(zone);
  function surface(){
    const canvas=make(Math.ceil(w*scale),Math.ceil(h*scale)),pen=canvas.getContext('2d');
    if(!pen)return null;
    pen.scale(canvas.width/w,canvas.height/h);
    pen.translate(-x,-y);
    return pen;
  }
  const edge=surface();
  if(!edge)return null;
  // Extend the perimeter around artwork that projects beyond the zone
  // (steelworks, lighthouse). Stamp its alpha at a few offsets only once.
  const gold=edge.createLinearGradient(x,y,x+w,y+h);
  gold.addColorStop(0,'#fff9c5');
  gold.addColorStop(.36,'#ffb82a');
  gold.addColorStop(.66,'#fff5a0');
  gold.addColorStop(1,'#f4a52b');
  const mask=image && box && surface();
  function outline(radius,ink){
    const pen=mask || edge;
    if(mask){
      pen.clearRect(x,y,w,h);
      for(let i=0;i<12;i++){
        const angle=i*Math.PI/6;
        pen.drawImage(image,box[0]+radius*Math.cos(angle),box[1]+radius*Math.sin(angle),box[2],box[3]);
      }
    }
    pen.lineJoin='round';
    pen.strokeStyle=ink;
    pen.lineWidth=radius*2;
    pen.stroke(path);
    if(mask){
      pen.globalCompositeOperation='source-in';
      pen.fillStyle=ink;
      pen.fillRect(x,y,w,h);
      pen.globalCompositeOperation='source-over';
      edge.drawImage(pen.canvas,x,y,w,h);
    }
  }
  outline(9,'#48260b');
  outline(7,gold);
  outline(2,'#fff9d8');
  if(mask)free(mask.canvas);
  edge.globalCompositeOperation='destination-out';
  // Punch out the interior instead of repainting it. Only ownership changes
  // the map's colour, including on parts of a landmark outside its boundary.
  edge.fill(path,'evenodd');
  if(image && box)edge.drawImage(image,...box);
  return edge.canvas;
}
