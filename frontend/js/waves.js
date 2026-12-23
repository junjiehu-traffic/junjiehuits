'use strict';
/* 首屏时空图：用 IDM 跟驰模型实时算出一条车道上的车辆轨迹。
 * 一辆车急刹，停车波沿车队向后传；后方第 7 辆（蓝车）提前减速，波就传不下去。
 * 数字与线条都来自同一次模拟，没有预先画好的曲线。 */
(() => {
  const figure = document.querySelector('#wave');
  if (!figure) return;
  const base = figure.querySelector('.wave-base'), over = figure.querySelector('.wave-over'), plot = figure.querySelector('.wave-plot');
  const buttons = [...figure.querySelectorAll('[data-wave]')], result = figure.querySelector('.wave-result b'), readout = figure.querySelector('.wave-readout');
  const isZh = document.documentElement.lang === 'zh-CN', calm = matchMedia('(prefers-reduced-motion: reduce)');
  // IDM 参数、道路长度（米）与时长（秒）
  const V0 = 22, HEADWAY = 1.1, A = 1.1, B = 1.7, S0 = 2, LEN = 4.7, DT = 0.2, VE = 15, ROAD = 1000, TIME = 180, KEEP = 2, STOPPED = 20 / 3.6;
  const p4 = q => { q *= q; return q * q; };
  const SPACING = (S0 + VE * HEADWAY) / Math.sqrt(1 - p4(VE / V0)) + LEN, N = Math.ceil((ROAD + VE * TIME) / SPACING) + 2, STEPS = Math.round(TIME / DT), COLS = Math.floor(STEPS / KEEP) + 1;
  const BLUE_BEHIND = 7;

  function simulate(brake, ease) {
    const x = new Float64Array(N), v = new Float64Array(N).fill(VE), acc = new Float64Array(N), X = new Float32Array(N * COLS), V = new Float32Array(N * COLS), k2 = 2 * Math.sqrt(A * B), blue = brake.car + BLUE_BEHIND;
    let stopped = 0;
    for (let i = 0; i < N; i++) x[i] = ROAD - i * SPACING;
    for (let k = 0; k <= STEPS; k++) {
      const t = k * DT;
      if (k % KEEP === 0) { const c = k / KEEP * N; for (let i = 0; i < N; i++) { X[c + i] = x[i]; V[c + i] = v[i]; } }
      for (let i = 1; i < N; i++) {
        const want = ease && i === blue && t >= brake.t + 1 && t < brake.t + 11 ? 6 : V0, gap = Math.max(0.1, x[i - 1] - x[i] - LEN), safe = S0 + Math.max(0, v[i] * HEADWAY + v[i] * (v[i] - v[i - 1]) / k2);
        let a = (v[i] > want ? Math.max(-1.2, (want - v[i]) * 0.6) : A * (1 - p4(v[i] / want))) - A * (safe / gap) * (safe / gap);
        if (i === brake.car && t >= brake.t && t < brake.t + 4) a = Math.min(a, v[i] > 0.5 ? -4 : 0);
        acc[i] = Math.max(-7, a);
      }
      for (let i = 0; i < N; i++) { const n = Math.max(0, v[i] + acc[i] * DT); x[i] += (v[i] + n) / 2 * DT; v[i] = n; if (n < STOPPED && x[i] > 0 && x[i] < ROAD) stopped += DT; }
    }
    return {X, V, blue, stopped: Math.round(stopped)};
  }

  const brake = {car: Math.round(570 / SPACING), t: 26};
  const sheet = document.createElement('canvas');   // 整幅先画在这里，再从左到右露出来
  let ease = false, data = simulate(brake, ease), g, w = 0, h = 0, dpr = 1, ready = false, frame = 0, palette = [], ink = '#000', accent = '#000', hover = null;
  const sx = t => t / TIME * w, sy = x => h - x / ROAD * h;

  // 颜色随主题走：畅行为灰蓝，减速转琥珀，停住为红
  function readPalette() {
    const css = getComputedStyle(document.documentElement), hex = name => { const s = css.getPropertyValue(name).trim(); return [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)); };
    const free = hex('--flow'), mid = hex('--slow'), jam = hex('--jam'), mix = (a, b, q) => `rgb(${a.map((c, i) => Math.round(c + (b[i] - c) * q)).join()})`;
    palette = Array.from({length: 12}, (_, i) => { const q = i / 11; return q < 0.42 ? mix(jam, mid, q / 0.42) : mix(mid, free, Math.min(1, (q - 0.42) / 0.4)); });
    ink = css.getPropertyValue('--ink').trim(); accent = css.getPropertyValue('--accent').trim();
  }
  const bucket = v => Math.min(11, Math.floor(v / VE * 11.5));

  function paint() {
    const p = sheet.getContext('2d'); p.clearRect(0, 0, w, h); p.lineWidth = w < 700 ? 0.9 : 1.2; p.lineJoin = 'round';
    const paths = palette.map(() => new Path2D()), blue = new Path2D();
    for (let i = 0; i < N; i++) {
      let open = -1;
      for (let c = 0; c < COLS - 1; c++) {
        const a = c * N + i, b = a + N, xa = data.X[a], xb = data.X[b];
        if (xb < -30 || xa > ROAD + 30) { open = -1; continue; }
        const q = i === data.blue ? 99 : bucket((data.V[a] + data.V[b]) / 2), path = q === 99 ? blue : paths[q];
        if (open !== q) { path.moveTo(sx(c * DT * KEEP), sy(xa)); open = q; }
        path.lineTo(sx((c + 1) * DT * KEEP), sy(xb));
      }
    }
    for (let q = 11; q >= 0; q--) { p.strokeStyle = palette[q]; p.stroke(paths[q]); }
    p.strokeStyle = accent; p.lineWidth = w < 700 ? 2 : 2.6; p.stroke(blue);
  }
  function mark() {
    const c = Math.round(brake.t / (DT * KEEP)), x = sx(brake.t), y = sy(data.X[c * N + brake.car]);
    g.fillStyle = ink; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill();
    g.font = `500 13px ${getComputedStyle(document.body).fontFamily}`; const text = isZh ? '急刹' : 'Hard brake', tw = g.measureText(text).width, left = x + 10 + tw + 8 > w, tx = left ? x - 14 - tw : x + 10, ty = Math.max(20, y - 9);
    g.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--paper').trim(); g.globalAlpha = 0.9; g.fillRect(tx - 4, ty - 13, tw + 8, 18); g.globalAlpha = 1; g.fillStyle = ink; g.fillText(text, tx, ty);
  }
  function run(from, seconds) {
    cancelAnimationFrame(frame); ready = false; paint();
    const x0 = from * w / (COLS - 1), reveal = x => { const px = Math.max(1, Math.round(x * dpr)); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, base.width, base.height); g.drawImage(sheet, 0, 0, px, base.height, 0, 0, px, base.height); g.restore(); };
    if (calm.matches || !seconds) { reveal(w); mark(); ready = true; return; }
    const t0 = performance.now();
    const step = now => {
      const q = Math.min(1, Math.max(0, (now - t0) / (seconds * 1000)));
      reveal(x0 + (w - x0) * (1 - (1 - q) ** 2)); if (q < 1) frame = requestAnimationFrame(step); else { mark(); ready = true; }
    };
    frame = requestAnimationFrame(step);
  }
  function resize() {
    const box = plot.getBoundingClientRect(); if (box.width < 2) return;
    w = box.width; h = box.height; dpr = Math.min(2, devicePixelRatio || 1);
    for (const c of [base, over, sheet]) { c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); c.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0); }
    g = base.getContext('2d'); readPalette();
  }
  function show() { result.textContent = data.stopped.toLocaleString('en-US').replace(/,/g, isZh ? '' : ','); figure.dataset.ease = ease; buttons.forEach(b => b.setAttribute('aria-pressed', String((b.dataset.wave === 'ease') === ease))); }
  function update(from) { data = simulate(brake, ease); show(); clearHover(); run(from, 1.6); }

  // 指针经过：标出最近一辆车的整条轨迹和此刻车速
  function nearest(px, py) {
    const c = Math.max(0, Math.min(COLS - 1, Math.round(px / w * (COLS - 1)))), y = (1 - py / h) * ROAD; let best = 1, d = 1e9;
    for (let i = 1; i < N; i++) { const e = Math.abs(data.X[c * N + i] - y); if (e < d) { d = e; best = i; } }
    return {c, i: best};
  }
  function clearHover() { hover = null; over.getContext('2d').clearRect(0, 0, w, h); readout.hidden = true; }
  function onMove(e) {
    if (!ready) return; const box = plot.getBoundingClientRect(), n = nearest(e.clientX - box.left, e.clientY - box.top);
    if (hover && hover.c === n.c && hover.i === n.i) return; hover = n; const o = over.getContext('2d'); o.clearRect(0, 0, w, h); o.strokeStyle = n.i === data.blue ? accent : ink; o.lineWidth = 2; o.lineJoin = 'round'; o.beginPath(); let on = false;
    for (let c = 0; c < COLS; c++) { const x = data.X[c * N + n.i]; if (x < -20 || x > ROAD + 20) { on = false; continue; } on ? o.lineTo(sx(c * DT * KEEP), sy(x)) : o.moveTo(sx(c * DT * KEEP), sy(x)); on = true; }
    o.stroke(); const x = sx(n.c * DT * KEEP), y = sy(data.X[n.c * N + n.i]); o.fillStyle = o.strokeStyle; o.beginPath(); o.arc(x, y, 4.5, 0, 7); o.fill();
    readout.hidden = false; readout.textContent = `${Math.round(data.V[n.c * N + n.i] * 3.6)} km/h`; const rw = readout.offsetWidth; readout.style.transform = `translate(${Math.round(Math.max(6, Math.min(w - rw - 6, x + 12 + rw > w ? x - rw - 12 : x + 12)))}px, ${Math.round(Math.max(6, Math.min(h - 32, y - 34)))}px)`;
  }
  plot.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') onMove(e); });
  plot.addEventListener('pointerleave', clearHover);
  plot.addEventListener('click', e => {
    const box = plot.getBoundingClientRect(), n = nearest(e.clientX - box.left, e.clientY - box.top);
    brake.car = Math.max(1, Math.min(N - BLUE_BEHIND - 2, n.i)); brake.t = Math.min(TIME - 30, n.c * DT * KEEP); update(Math.max(1, Math.floor(brake.t / (DT * KEEP))));
  });
  buttons.forEach(b => b.addEventListener('click', () => { const next = b.dataset.wave === 'ease'; if (next === ease) return; ease = next; update(Math.max(1, Math.floor(brake.t / (DT * KEEP)))); }));
  document.addEventListener('themechange', () => { readPalette(); clearHover(); run(0, 0); });
  let last = 0;
  new ResizeObserver(() => { const width = Math.round(plot.clientWidth); if (!width || width === last) return; const first = !last; last = width; clearHover(); resize(); run(0, first ? 2.6 : 0); }).observe(plot);
  show();
})();
