// 고장마다 다른 판의 겉모습. 여기에 적지 않은 고장은 원래 모습(거실 탁자, 단청 테두리, 나무 상자)이다.
// 규칙과 칸 자리는 바꾸지 않는다. 판을 펼칠 때 한 번 그리는 그림만 바꾸므로 움직일 때 드는 값은 같다.
//
//   room    탁자 대신 까는 그림 조각의 앞이름 (2720×1530을 4×2로 나눈 room-00 … room-13.webp)
//   land    동네 칸 그림의 이름. 생활권(tile.group)마다 다른 그림을 쓸 수 있다
//   lights  생활권마다 작은 불빛의 자리(117×144 좌표). door 한옥 창, flat 아파트 창 가운데, tops 신도시 옥상
//   baked   판 바탕 그림에 칸 자리가 이미 그려져 있으면 true. 상아색 칸 바탕을 덧칠하지 않는다
//   action  찬스·세금 칸 그림(chance.webp, tax.webp)이 있는 폴더. 받침 색을 그 고장에 맞춘 그림이다
//   box     가운데 상자: apron 입구 둘레, floor 빈 바닥, wall 벽(위→아래), band 띠, trim 띠 아래 줄,
//           motif 띠 무늬 [바깥, 안], seam 널 이음새, rim 입구 테 [바깥, 가운데, 안]
const skins = {
  busan: {
    room: 'img/bs/tiles/room',
    land: tile => 'busan/home' + tile.group,
    lights: [
      {door:[60,78],flat:[59,61],tops:[[65,28],[44,38]]},
      {door:[59,78],flat:[48,52],tops:[[63,30],[43,39]]},
      {door:[60,78],flat:[59,58],tops:[[60,28],[40,43]]},
      {door:[60,78],flat:[60,60],tops:[[73,33],[46,38]]},
      {door:[60,78],flat:[59,60],tops:[[64,28],[46,37]]},
    ],
    baked: true,
    action: 'busan/',
    box: {
      apron: '#a5e0df', floor: '#0a3f6b',
      wall: [[38,132,176],[20,92,142],[7,44,86]], band: [11,35,80], trim: [246,248,244],
      motif: [[238,84,56],[246,248,244]], seam: 'rgb(4 26 58 / .5)', rim: ['#0b2350','#f6f8f4','#8fdcdc'],
    },
  },
};

export const citySkin = id => skins[id];
