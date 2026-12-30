// 더블마다 광선·고리·별을 따로 회전시키지 않고, 한 번 그린 작은 그림을 함께 펼친다.
let burst;
export function prepareDouble() {
  if (burst) return;
  const el = document.createElement('canvas');
  el.className = 'dburst';
  el.width = el.height = 512;
  // 한 번 그려 두고 계속 쓰므로 그래픽 장치가 끊겨도 남도록 일반 메모리에 둔다
  const ctx = el.getContext('2d', { willReadFrequently: true });
  if (!ctx) return;
  ctx.translate(256, 256);
  const gold = ctx.createRadialGradient(0, 0, 38, 0, 0, 256);
  gold.addColorStop(0, '#ffdc78aa');
  gold.addColorStop(.55, '#ffd06378');
  gold.addColorStop(1, '#ffca4d00');
  ctx.fillStyle = gold;
  for (let k = 0; k < 24; k++) {
    ctx.rotate(Math.PI / 12);
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(256, -14);
    ctx.lineTo(256, 14);
    ctx.fill();
  }
  for (const radius of [173, 181]) {
    ctx.beginPath();
    ctx.arc(0, 0, radius, 0, Math.PI * 2);
    ctx.lineWidth = radius === 173 ? 2.5 : 1;
    ctx.strokeStyle = '#ffe8a1d9';
    ctx.stroke();
  }
  ctx.shadowColor = '#ffb124';
  ctx.shadowBlur = 9;
  for (let k = 0; k < 22; k++) {
    ctx.rotate(Math.PI / 11);
    ctx.save();
    ctx.translate(148 + k % 3 * 34, 0);
    const r = 5 + k % 4 * 2;
    ctx.fillStyle = k % 2 ? '#fff9d5' : '#ffda66';
    ctx.beginPath();
    ctx.moveTo(0, -r);
    for (let i = 0; i < 4; i++) {
      ctx.quadraticCurveTo(r * .12, -r * .12, r, 0);
      ctx.rotate(Math.PI / 2);
    }
    ctx.fill();
    ctx.restore();
  }
  burst = el;
}

export function burstDouble(dt, size, ms) {
  if (!burst) return;
  burst.style.width = size + 'px';
  dt.prepend(burst);
  burst.animate([
    { transform: 'scale(.47)', opacity: 0 },
    { transform: 'scale(.78)', opacity: 1, offset: .28 },
    { transform: 'scale(1)', opacity: 0 }
  ], { duration: ms, easing: 'cubic-bezier(.25,.45,.4,1)' });
}
