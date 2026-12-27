/* One adventure's page: the route and its hills, tied together. Point at either one, or drag along it, and the rider goes there on both,
   with the sky as it was at that hour. Under it come the words and photos in story.txt, once there are any (see README.md).
   ride.json, all the same length: mile, ft (elevation), min (minutes after midnight on the day it began), up (feet climbed so far),
   lat, lon, and temp if it was recorded. legs = where each day or part begins, sun = its sunrise and sunset, parts = their names. */
{
  const css = document.createElement('style'); css.textContent = `
*{box-sizing:border-box}html{--bar:#0b1024;background:#0c1020}
body{margin:0;position:relative;color:#f6efe4;font:22px/1.62 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif}a{color:inherit}
#ride{position:relative;height:100vh;height:100svh;min-height:600px;overflow:hidden;user-select:none;-webkit-user-select:none}
#ride canvas{position:absolute;inset:0;width:100%;height:100%;touch-action:pan-y;outline:none;-webkit-tap-highlight-color:transparent}
#ride canvas:focus-visible{box-shadow:inset 0 0 0 2px rgb(255 214 150/.7)}
#about{position:absolute;left:max(22px,5vw);top:13vh;width:min(400px,30vw);pointer-events:none;text-shadow:0 1px 10px rgb(6 10 28/.55)}#about a{pointer-events:auto}
h1{margin:0 0 12px;font-weight:400;font-size:clamp(38px,4.3vw,66px);line-height:1.04;text-wrap:balance}
#about p{margin:0;font-size:19px;line-height:1.45}#about .hint{margin-top:16px;color:#ffe3b8;transition:opacity .8s}#about .back{margin-top:12px;font-size:17px}
#unit{display:inline-grid;grid-template-columns:repeat(3,auto);gap:9px 24px;margin-top:22px;padding:12px 20px 13px;border-radius:14px;background:#0d0f12;box-shadow:0 0 0 2px #2b2e33,0 10px 30px rgb(0 0 0/.35);font-family:system-ui,sans-serif;font-variant-numeric:tabular-nums;text-shadow:none}
#unit div{font-size:23px;line-height:1.15;color:#f4f6f2;white-space:nowrap}#unit small{display:block;font-size:13px;line-height:1.35;color:#a9b0ad}#unit .part{grid-column:1/-1;font-size:17px}#unit.four{grid-template-columns:repeat(2,auto)}
#unit span{display:inline-block;transition:opacity .25s}#unit.dead span,#unit.dead small{opacity:0}
main{padding:clamp(56px,11vh,120px) 0 14vh}main:empty{display:none}main>p,main>h2,main>figure{width:min(680px,100% - 44px);margin:0 auto 1.15em;text-wrap:pretty}
main>h2{font-weight:400;font-size:34px;line-height:1.2;margin-top:1.6em;margin-bottom:.5em}
main>figure{width:min(1080px,100%);margin:3.2em auto}main>figure.tall{width:min(560px,100% - 44px)}main img{display:block;width:100%;height:auto;background:#1b2030}
figcaption{margin-top:10px;font-size:17px;line-height:1.4;color:#c3bdc4}html #mark{position:absolute}
@media(max-width:1124px){figure:not(.tall) figcaption{padding:0 22px}}
@media(max-width:820px){body{font-size:20px}#about{top:62px;left:20px;right:20px;width:auto}h1{font-size:36px;margin-bottom:4px}#about p{font-size:16.5px;line-height:1.35}#about .where,#about .size,#about .when{display:inline}#about :is(.where,.size)::after{content:", "}#unit{display:grid;grid-template-columns:repeat(5,auto);justify-content:space-between;gap:5px 8px;margin-top:12px;padding:8px 13px 9px}#unit.four{grid-template-columns:repeat(4,auto)}#unit div{font-size:15.5px}#unit small{font-size:12px}#unit .part{font-size:14px}#about .hint{margin-top:8px}#about .back{position:absolute;right:0;top:-4px;margin:0;font-size:15px}h1{padding-top:22px}}`; document.head.append(css);
  const el = (t, c, text) => { const e = document.createElement(t); if (c) e.className = c; if (text) e.textContent = text; return e; }, slug = location.pathname.split('/').filter(s => s && s !== 'index.html').pop(), get = (u, how) => fetch(u, { cache: 'no-cache' }).then(r => { if (!r.ok) throw r.status; return r[how](); });
  const main = document.querySelector('main'), ride = el('section'), cv = el('canvas'), about = el('div'), unit = el('div'), hint = el('p', 'hint', matchMedia('(hover:hover)').matches ? 'Follow the route or the hills with your cursor.' : 'Drag along the route or the hills.'); ride.id = 'ride'; about.id = 'about'; unit.id = 'unit'; ride.append(cv, about); main.before(ride);
  const g = cv.getContext('2d'), calm = matchMedia('(prefers-reduced-motion:reduce)').matches, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k), css3 = (c, o = 1) => `rgba(${c.map(Math.round).join(',')},${o})`, hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  let R, W, H, D, small, end, last, pts, under, labels, X, Y, P, band, pos = 0, goal = 0, see = null, intro = null, hold = null, old = ''; let seed = 5; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647, STARS = Array.from({ length: 260 }, () => [rnd(), rnd() * .72, .4 + rnd() ** 4 * 1.2, .3 + rnd() * .7]);
  // the sky by the clock of one June day (sunrise 347, sunset 1238); every other day is stretched to fit: [minute, overhead, at the horizon]
  const RISE = 347, SET = 1238, SKY = [[300, '#070c24', '#1f2348'], [325, '#101a40', '#54406a'], [347, '#2c4a78', '#c07a62'], [385, '#2f6288', '#8fa3a8'], [480, '#24638f', '#6f9db3'], [800, '#1f5f8e', '#7aa3b0'], [1080, '#265f88', '#8fa0a0'], [1190, '#344f78', '#b98a66'], [1238, '#2c3764', '#c0654a'], [1262, '#161d45', '#5b3a5c'], [1295, '#080d25', '#1a1c3c'], [1400, '#050818', '#0e1128']].map(([t, a, b]) => [t, hex(a), hex(b)]);
  const sky = t => { let i = 1; while (i < SKY.length - 1 && SKY[i][0] < t) i++; const a = SKY[i - 1], b = SKY[i], k = clamp((t - a[0]) / (b[0] - a[0]), 0, 1); return [mix(a[1], b[1], k), mix(a[2], b[2], k)]; };
  const find = m => { const M = R.mile; let a = 0, b = M.length - 1; while (b - a > 1) { const c = a + b >> 1; if (M[c] <= m) a = c; else b = c; } return a; }, leg = i => { let k = 0; while (k < R.legs.length - 1 && R.legs[k + 1] <= i) k++; return k; };
  const at = (key, m) => { const M = R.mile, V = R[key], i = find(m), n = R.legs.includes(i + 1) ? i : i + 1, k = n === i ? 0 : clamp((m - M[i]) / (M[n] - M[i] || 1), 0, 1); return V[i] + (V[n] - V[i]) * k; };
  const lost = m => R.lost && m > last ? clamp((m - last) / (R.lost[0] - last), 0, 1) : 0;      // past where the recording stops: a straight line to the finish
  const spot = m => { const k = lost(m); return k ? mix(P(R.lat.at(-1), R.lon.at(-1)), P(R.lost[1], R.lost[2]), k) : P(at('lat', m), at('lon', m)); }, height = m => { const k = lost(m); return k ? R.ft.at(-1) + (R.ft[0] - R.ft.at(-1)) * k : at('ft', m); };

  function lay() {
    D = Math.min(devicePixelRatio, 2); W = ride.clientWidth; H = ride.clientHeight; small = W < 821; cv.width = W * D; cv.height = H * D; const lo = Math.min(...R.ft), hi = Math.max(...R.ft), span = Math.max(1300, hi - lo), base = small ? 40 : 34, tall = H * (small ? .17 : .23), M0 = R.mile[0];
    band = H - base - tall - (small ? 14 : 24); X = m => W * .03 + W * .94 * (m - M0) / (end - M0); Y = ft => H - base - (ft - lo) / span * tall;
    // the map: north up, as large as fits
    const top = small ? about.getBoundingClientRect().bottom - ride.getBoundingClientRect().top + 22 : H * .11, box = small ? [58, top, W - 58, band - 16] : [W * .42, top, W * .93, band - 34], a = Math.min(...R.lat), b = Math.max(...R.lat), c = Math.min(...R.lon), d = Math.max(...R.lon), q = Math.cos((a + b) / 2 * Math.PI / 180), s = Math.min((box[2] - box[0]) / ((d - c) * q || 1e-6), (box[3] - box[1]) / (b - a || 1e-6)), ox = (box[0] + box[2] - (d - c) * q * s) / 2, oy = (box[1] + box[3] - (b - a) * s) / 2;
    P = (la, lo) => [ox + (lo - c) * q * s, oy + (b - la) * s]; pts = R.lat.map((v, i) => P(v, R.lon[i]));
    under = document.createElement('canvas'); under.width = cv.width; under.height = cv.height; const u = under.getContext('2d'); u.scale(D, D);
    if (R.land) { u.fillStyle = 'rgba(8,12,26,.32)'; u.beginPath(); for (const r of R.land) { r.forEach(([lo, la], j) => u[j ? 'lineTo' : 'moveTo'](...P(la, lo))); u.closePath(); } u.fill(); }
    if (R.border) { const [p, r] = R.border.line.map(v => P(...v)); u.setLineDash([9, 7]); u.lineWidth = 1.5; u.strokeStyle = 'rgba(255,255,255,.45)'; u.beginPath(); u.moveTo(...p); u.lineTo(...r); u.stroke(); }
    if (R.land || R.border) { u.globalCompositeOperation = 'destination-in'; const pad = small ? 58 : W * .1, x0 = box[0] - pad, x1 = small ? W + 60 : W, y0 = box[1] - 60, y1 = band; for (const [f, e0, e1] of [[u.createLinearGradient(x0, 0, x1, 0), .16, small ? 1 : .9], [u.createLinearGradient(0, y0, 0, y1), .14, .86]]) { f.addColorStop(0, 'transparent'); f.addColorStop(e0, '#000'); f.addColorStop(e1, '#000'); f.addColorStop(1, e1 === 1 ? '#000' : 'transparent'); u.fillStyle = f; u.fillRect(0, 0, W, H); } u.globalCompositeOperation = 'source-over'; }
    // names of places, each on the side where it covers the least
    g.font = `${small ? 14 : 16}px "Iowan Old Style",Palatino,Georgia,serif`; labels = []; const taken = [], hit = (p, r) => p[0] < r[2] && p[2] > r[0] && p[1] < r[3] && p[3] > r[1], h2 = small ? 9 : 10;
    if (R.border) for (const [k, n] of R.border.names.entries()) { const y = P(...R.border.line[0])[1] + (k ? 16 : -14), w = g.measureText(n).width, x = small ? W - 12 - w : Math.max(...pts.map(p => p[0])) + 70; labels.push([n, x, y, 'left', null]); taken.push([x - 4, y - 10, x + w + 4, y + 10]); }
    for (const [n, la, lo] of R.places) {
      const [x, y] = P(la, lo), w = g.measureText(n).width; let best = null; for (const [i, [bx, by, al]] of [[x + 12, y, 'left'], [x - 12, y, 'right'], [x + 8, y - 17, 'left'], [x + 8, y + 17, 'left'], [x - 8, y - 17, 'right'], [x - 8, y + 17, 'right']].entries()) { const r = al === 'left' ? [bx, by - h2, bx + w, by + h2] : [bx - w, by - h2, bx, by + h2]; let cost = i * .4 + (r[0] < 6 || r[2] > W - 6 ? 500 : 0) + (r[3] > band ? 60 : 0); for (const t of taken) if (hit(r, t)) cost += 200; for (const p of pts) if (p[0] > r[0] - 3 && p[0] < r[2] + 3 && p[1] > r[1] && p[1] < r[3]) cost += 1; if (!best || cost < best[0]) best = [cost, bx, by, al, r]; }
      if (best[0] < 200) { labels.push([n, best[1], best[2], best[3], [x, y]]); taken.push(best[4]); }
    }
    old = '';
  }
  function trace(to, xy) { g.beginPath(); for (let k = 0; k < R.legs.length; k++) { const a = R.legs[k], b = (R.legs[k + 1] ?? R.mile.length) - 1; if (R.mile[a] > to) break; g.moveTo(...xy(a)); for (let i = a + 1; i <= b && R.mile[i] <= to; i++) g.lineTo(...xy(i)); if (find(to) >= a && R.mile[b] > to) g.lineTo(...(xy === road ? spot(to) : [X(to), Y(height(to))])); } }
  const road = i => pts[i], hill = i => [X(R.mile[i]), Y(R.ft[i])];
  function ball(x, y, r) { const f = g.createRadialGradient(x, y, 0, x, y, 32); f.addColorStop(0, 'rgba(255,220,160,.75)'); f.addColorStop(1, 'rgba(255,220,160,0)'); g.fillStyle = f; g.fillRect(x - 32, y - 32, 64, 64); g.fillStyle = '#fff7e6'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  function paint() {
    const m = pos, k = lost(m), i = find(m), L = leg(i), [rise, set] = R.sun[L], raw = k ? 1439 : at('min', m), t = raw % 1440, c = t < rise ? RISE + t - rise : t > set ? SET + t - set : RISE + (t - rise) / (set - rise) * (SET - RISE), p = (c - RISE) / (SET - RISE), want = [...sky(c)[0], ...sky(c)[1], clamp(Math.max((338 - c) / 30, (c - 1250) / 40), 0, 1), p > 0 && p < 1 ? 1 : 0, clamp(p, 0, 1)];
    see = see && !calm ? see.map((v, j) => Math.abs(want[j] - v) < .002 ? want[j] : v + (want[j] - v) * .14) : want; const state = [m.toFixed(3), ...see.map(v => v.toFixed(2))].join(); if (state === old) return; old = state;
    const top = see.slice(0, 3), low = see.slice(3, 6), [, , , , , , dark, shine, day] = see; g.setTransform(D, 0, 0, D, 0, 0); const s = g.createLinearGradient(0, 0, 0, H * .9); s.addColorStop(0, css3(top)); s.addColorStop(.45, css3(mix(top, low, .32))); s.addColorStop(1, css3(low)); g.fillStyle = s; g.fillRect(0, 0, W, H);
    if (dark > .01) { g.fillStyle = '#eef1ff'; for (const [x, y, r, o] of STARS) { g.globalAlpha = o * dark; g.beginPath(); g.arc(x * W, y * H, r, 0, 7); g.fill(); } g.globalAlpha = 1; }
    const rx = X(m), ry = Y(height(m)); if (shine > .01) { const alt = Math.sin(Math.PI * day), sy = H * .84 - alt * H * (small ? .36 : .46), col = mix([255, 244, 214], [255, 176, 104], 1 - clamp(alt * 2.2, 0, 1)), q = small ? 120 : 190, f = g.createRadialGradient(rx, sy, 0, rx, sy, q); f.addColorStop(0, css3(col, .5 * shine)); f.addColorStop(1, css3(col, 0)); g.fillStyle = f; g.fillRect(rx - q, sy - q, 2 * q, 2 * q); g.fillStyle = css3(col, .92 * shine); g.beginPath(); g.arc(rx, sy, small ? 13 : 19, 0, 7); g.fill(); }
    // the map
    g.drawImage(under, 0, 0, W, H); g.lineJoin = g.lineCap = 'round'; g.lineWidth = 5; g.strokeStyle = 'rgba(6,10,28,.22)'; trace(1e9, road); g.stroke(); g.lineWidth = 1.8; g.strokeStyle = 'rgba(255,255,255,.55)'; g.stroke(); if (R.lost) { g.setLineDash([2, 6]); g.beginPath(); g.moveTo(...pts.at(-1)); g.lineTo(...P(R.lost[1], R.lost[2])); g.stroke(); g.setLineDash([]); } g.lineWidth = 3.2; g.strokeStyle = '#ffd696'; trace(m, road); g.stroke();
    g.font = `${small ? 14 : 16}px "Iowan Old Style",Palatino,Georgia,serif`; g.textBaseline = 'middle'; for (const [n, x, y, al, dotAt] of labels) { g.textAlign = al; g.shadowColor = 'rgba(6,10,28,.85)'; g.shadowBlur = 6; g.fillStyle = dotAt ? '#f6efe4' : 'rgba(255,255,255,.65)'; if (dotAt) { g.beginPath(); g.arc(...dotAt, 3, 0, 7); g.fill(); } g.fillText(n, x, y); g.fillText(n, x, y); g.shadowBlur = 0; }
    // the hills
    const ground = mix([18, 14, 16], low, .16 - .12 * dark); g.fillStyle = css3(ground); g.beginPath(); g.moveTo(0, H); g.lineTo(0, Y(R.ft[0])); R.mile.forEach((_, j) => g.lineTo(...hill(j))); if (R.lost) g.lineTo(X(end), Y(R.ft[0])); g.lineTo(W, Y(R.lost ? R.ft[0] : R.ft.at(-1))); g.lineTo(W, H); g.fill();
    if (R.legs.length > 1) { g.fillStyle = 'rgba(255,255,255,.16)'; for (const j of R.legs.slice(1)) g.fillRect(X(R.mile[j]) - .5, Math.min(Y(R.ft[j]), Y(R.ft[j - 1])), 1, H); }
    g.lineWidth = 2.2; g.strokeStyle = 'rgba(255,214,150,.95)'; trace(m, hill); g.stroke();
    if (k) { g.setLineDash([2, 7]); g.strokeStyle = 'rgba(255,214,150,.8)'; const e = [pts.at(-1), hill(R.mile.length - 1)], n = [spot(m), [rx, ry]]; for (const j of [0, 1]) { g.beginPath(); g.moveTo(...e[j]); g.lineTo(...n[j]); g.stroke(); } g.setLineDash([]); }
    ball(...spot(m), 5); ball(rx, ry, 5);
    unit.classList.toggle('dead', k > 0); const h = Math.floor(t / 60), climbed = at('up', m), put = { time: `${(h + 11) % 12 + 1}:${String(Math.floor(t % 60)).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`, miles: m.toFixed(1), ft: `${Math.round(at('ft', m)).toLocaleString('en-US')} ft`, up: `${Math.round(climbed).toLocaleString('en-US')} ft`, temp: R.temp ? Math.round(at('temp', m)) + '°' : '', part: R.parts?.[L] || '' };
    for (const n in out) if (out[n].textContent !== put[n]) out[n].textContent = put[n]; cv.setAttribute('aria-valuenow', Math.round(m)); cv.setAttribute('aria-valuetext', `Mile ${Math.round(m)}, ${put.time}, ${put.ft}`);
  }
  function frame(now) {
    requestAnimationFrame(frame); if (intro !== null) { const k = clamp((now - intro) / 6000, 0, 1); goal = pos = R.mile[0] + (end - R.mile[0]) * (k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2); if (k === 1) intro = null; }
    else pos = calm || Math.abs(goal - pos) < (end - R.mile[0]) * 2e-4 ? goal : pos + (goal - pos) * .32; paint();
  }
  const go = m => { intro = null; goal = clamp(m, R.mile[0], end); hint.style.opacity = 0; }, xy = e => { const b = cv.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
  const near = ([x, y]) => {               // the closest bit of road; where it runs over itself, the bit closest to where the rider is
    let least = 1e9; const d = pts.map(p => { const v = Math.hypot(p[0] - x, p[1] - y); if (v < least) least = v; return v; }); let m = 0, by = 1e9; d.forEach((v, i) => { if (v < least + 5) { const w = Math.abs(R.mile[i] - goal) + (v - least) * (end / 400); if (w < by) { by = w; m = R.mile[i]; } } });
    if (R.lost) { const a = pts.at(-1), b = P(R.lost[1], R.lost[2]), k = clamp(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2), 0, 1), v = Math.hypot(a[0] + (b[0] - a[0]) * k - x, a[1] + (b[1] - a[1]) * k - y); if (k > 0 && v < least - 1) { least = v; m = last + (end - last) * k; } } return [least, m];
  };
  const hills = x => R.mile[0] + (x - W * .03) / (W * .94) * (end - R.mile[0]);
  function move(e) { if (!R) return; const p = xy(e); if (hold === 'hills' || (!hold && p[1] > band)) { cv.style.cursor = 'ew-resize'; if (e.pointerType === 'mouse' || hold) go(hills(p[0])); return; } const [d, m] = near(p), ok = hold === 'road' || (e.pointerType === 'mouse' && d < 46); cv.style.cursor = hold ? 'grabbing' : ok ? 'grab' : ''; if (ok) go(m); }
  cv.addEventListener('pointermove', move); cv.addEventListener('pointerdown', e => { if (!R || e.button) return; const p = xy(e); hold = p[1] > band ? 'hills' : near(p)[0] < (e.pointerType === 'mouse' ? 1e9 : 44) ? 'road' : null; if (hold) { cv.setPointerCapture(e.pointerId); move(e); } });
  for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, () => { hold = null; cv.style.cursor = ''; });
  cv.addEventListener('touchstart', e => { if (R && e.touches.length === 1) { const p = xy(e.touches[0]); if (p[1] < band && near(p)[0] < 44) e.preventDefault(); } }, { passive: false });      // a finger on the road follows it; anywhere else the page scrolls
  cv.addEventListener('keydown', e => { const s = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1, PageUp: 10, PageDown: -10 }[e.key]; if (s) go(goal + s * end / 200); else if (e.key === 'Home') go(0); else if (e.key === 'End') go(end); else return; e.preventDefault(); });
  const out = {}; Promise.all([get('../rides.json', 'json'), get('ride.json', 'json')]).then(([all, r]) => {
    const q = all.find(a => a.url === slug + '/'); R = r; last = R.mile.at(-1); end = R.lost ? R.lost[0] : last; about.append(el('h1', '', q.name), el('p', 'where', q.where), el('p', 'size', q.size), el('p', 'when', q.when));
    const cell = (n, label) => { const d = el('div', n === 'part' ? 'part' : ''); if (label) d.append(el('small', '', label)); d.append(out[n] = el('span')); unit.append(d); }; if (R.parts) cell('part'); cell('time', 'Time'); cell('miles', 'Miles'); if (R.temp) cell('temp', 'Temp'); else unit.className = 'four'; cell('ft', 'Elevation'); cell('up', 'Climbed');
    const back = el('p', 'back'), a = el('a', '', 'Pick another adventure'); a.href = '/journal/sky/'; back.append(a); about.append(unit, back, hint); Object.entries({ role: 'slider', tabindex: 0, 'aria-label': `Move along ${q.name}`, 'aria-valuemin': Math.round(R.mile[0]), 'aria-valuemax': Math.round(end) }).forEach(([k, v]) => cv.setAttribute(k, v));
    // hold the readout at its widest, so it doesn't twitch
    out.time.textContent = '12:58 pm'; out.miles.textContent = end.toFixed(1); out.ft.textContent = `${Math.max(...R.ft).toLocaleString('en-US')} ft`; out.up.textContent = `${Math.max(...R.up).toLocaleString('en-US')} ft`; if (R.temp) out.temp.textContent = '100°'; for (const n in out) if (n !== 'part') out[n].style.minWidth = Math.ceil(out[n].getBoundingClientRect().width) + 'px';
    pos = goal = R.mile[0]; lay(); if (calm) { goal = pos = R.mile[R.ft.indexOf(Math.max(...R.ft))]; } else intro = performance.now() + 500; new ResizeObserver(() => { if (ride.clientWidth !== W || ride.clientHeight !== H) lay(); }).observe(ride); requestAnimationFrame(frame);
  }).catch(() => about.append(el('p', '', 'The route didn’t load. Reload the page to try again.')));
  get('story.txt', 'text').then(text => {
    for (const part of text.replace(/\r/g, '').split('\n').filter(l => !l.trim().startsWith('//')).join('\n').split(/\n\s*\n/)) {
      const s = part.trim(), p = /^\[photo ([^\s:\]]+)(?::\s*([^\]]*))?\]$/i.exec(s); if (!s) continue;
      if (p) { const f = el('figure'), i = el('img'); i.src = `/photos/journal/${slug}/${p[1]}-1600.jpg`; i.alt = p[2] || ''; i.loading = 'lazy'; i.onerror = () => f.remove(); i.onload = () => { if (i.naturalHeight > i.naturalWidth) f.className = 'tall'; }; f.append(i); if (p[2]) f.append(el('figcaption', '', p[2])); main.append(f); }
      else if (s.startsWith('# ')) main.append(el('h2', '', s.slice(2))); else main.append(el('p', '', s.replace(/\s*\n\s*/g, ' ')));
    }
  }).catch(() => {});
}
