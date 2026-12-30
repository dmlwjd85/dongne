// 칸 그림의 겉모양(칸 그림의 13×16 좌표). 확대하는 동안 지붕 뒤의 표시를 이 모양으로 가린다.
// data는 78×96으로 줄인 그림의 화소다.
export function contourOf(data) {
  const top=[],bottom=[];
  for(let x=0;x<78;x++){
    let y=0,z=95;
    while(y<96 && data[4*(78*y+x)+3]<120)y++;
    if(y===96)continue;
    while(z>y && data[4*(78*z+x)+3]<120)z--;
    top.push([(x+.5)/6,y/6]);
    bottom.push([(x+.5)/6,(z+1)/6]);
  }
  const contour=top.concat(bottom.reverse());
  // Keep silhouette corners only. This also bounds the CSS path on a full board.
  return contour.filter(([x,y],i)=>{
    const prev=contour[i-1],next=contour[i+1];
    return !prev || !next || (x-prev[0])*(next[1]-y)!==(y-prev[1])*(next[0]-x);
  });
}
