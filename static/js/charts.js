// Minimal vanilla JS chart drawer (bar only) to avoid CDNs.
function drawBarChart(canvasId, labels, values, title) {
  const c = document.getElementById(canvasId);
  const ctx = c.getContext('2d');
  const W = c.width, H = c.height;
  ctx.clearRect(0,0,W,H);
  // bg
  ctx.fillStyle = '#0b1223'; ctx.fillRect(0,0,W,H);
  // title
  ctx.fillStyle = '#e5e7eb'; ctx.font = 'bold 16px system-ui'; ctx.fillText(title || '', 12, 22);
  const maxV = Math.max(1, ...values);
  const left = 40, right = 10, top = 30, bottom = 30;
  const w = W - left - right;
  const h = H - top - bottom;
  const barW = w / (values.length || 1) * 0.7;
  values.forEach((v, i) => {
    const x = left + i * (w / (values.length || 1)) + (w / (values.length || 1) - barW)/2;
    const bh = (v / maxV) * h;
    const y = top + (h - bh);
    ctx.fillStyle = '#38bdf8';
    ctx.fillRect(x, y, barW, bh);
    ctx.fillStyle = '#cbd5e1'; ctx.font='12px system-ui';
    const label = (labels[i] || '').toString();
    ctx.save();
    ctx.translate(x + barW/2, H - 8);
    ctx.rotate(-Math.PI/6);
    ctx.fillText(label, 0, 0);
    ctx.restore();
  });
  // y-axis
  ctx.strokeStyle = '#1f2937'; ctx.beginPath(); ctx.moveTo(left, top); ctx.lineTo(left, top+h); ctx.stroke();
  // ticks
  ctx.fillStyle = '#94a3b8'; ctx.font='12px system-ui';
  for (let t=0; t<=5; t++) {
    const tv = Math.round(maxV * t / 5);
    const y = top + h - (t/5)*h;
    ctx.fillText(tv.toString(), 6, y+4);
    ctx.strokeStyle = '#0f1a33'; ctx.beginPath(); ctx.moveTo(left, y); ctx.lineTo(W-right, y); ctx.stroke();
  }
}
