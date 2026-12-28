import { expect, it } from 'vitest';
import { cityHome, eok, realPrice } from './estate';

it('만 원 단위를 억과 만으로 읽는다', () => {
  expect(eok(24500)).toBe('2억 4,500만 원');
  expect(eok(30000)).toBe('3억 원');
  expect(eok(21772.8)).toBe('2억 1,800만 원');
  expect(eok(1260.6)).toBe('1,300만 원');
  expect(eok(574)).toBe('570만 원');
});
it('아파트 칸은 84㎡, 대지로 환산한 칸은 집터 100평으로 말한다', () => {
  expect(realPrice({ median: 259.2, sales: 73, price: 34 })).toContain('84㎡ 아파트가 약 <b>2억 1,800만 원</b>');
  expect(realPrice({ median: 3.82, sales: 6, landFactor: 6.054, price: 3 })).toContain('집터 100평에 약 <b>1,300만 원</b>');
});
it('서울은 전국 가운데 값보다 비싸고 없는 도시는 비워 둔다', () => {
  expect(cityHome('seoul')!.times).toBeGreaterThan(2);
  expect(cityHome('boryeong')!.times).toBeLessThan(.6);
  expect(cityHome('nowhere')).toBeNull();
});
