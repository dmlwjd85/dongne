/** 당진편과 충남편은 그림과 녹음을 먼저 만들고 땅의 자리를 나중에 바꿨다.
 * 지금 칸 번호 → 그림과 녹음에 붙은 예전 칸 번호. 나머지 칸은 그대로다. */
const SEATS: Record<string, Record<number, number>> = {
  dangjin: { 1: 3, 3: 1, 31: 34, 34: 31 },
  chungnam: { 1: 17, 3: 16, 4: 20, 16: 1, 17: 3, 20: 4, 31: 34, 34: 31 },
};

export const oldSeat = (id: string, tile: number): number => SEATS[id]?.[tile] ?? tile;
