// 가운데 지도의 지명. 그림과 함께 있되 이름끼리 겹치지 않게 조금씩 비켜 준다.
// 확대 중심이나 구역의 자리는 바꾸지 않는다.

/** 지명 하나의 자리와 크기. y는 땅은 집 아래, 명소는 그림의 아래쪽이다. 판 아래 끝(up)이면 그림 위에 쓴다 */
export function labelOf(k,region,kind,text,mf) {
  const size=Math.min(26,mf*.88,138/text.length)*(kind==='spot' ? .94 : 1);
  const down=region.up ? (kind==='land' ? -26 : -58) : kind==='land' ? 24 : 46;
  return {k,kind,label:text,size,x:region.c[0],y:region.c[1]+down,width:size*text.length};
}

/** 겹친 두 이름을 덜 움직여도 되는 쪽으로 반씩 밀어낸다. 다 풀릴 때까지 되풀이한다 */
export function spreadLabels(labels,air=8) {
  for(let turn=0;turn<60;turn++){
    let moved=false;
    for(const [i,a] of labels.entries())for(const b of labels.slice(i+1)){
      const dx=(a.width+b.width)/2+air-Math.abs(b.x-a.x),dy=(a.size+b.size)*.55+air*.5-Math.abs(b.y-a.y);
      if(dx<=.01 || dy<=.01)continue;
      moved=true;
      if(dx<=dy*1.5){const s=(b.x>=a.x ? 1 : -1)*(dx/2+.2);a.x-=s;b.x+=s}
      else{const s=(b.y>=a.y ? 1 : -1)*(dy/2+.2);a.y-=s;b.y+=s}
    }
    if(!moved)break;
  }
  return labels;
}
