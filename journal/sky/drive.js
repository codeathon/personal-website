/* Down by car with friends, home alone by bike: pointed at, a car drives the line from Denver to Albuquerque, turns into a bike, and the bike rides back. Each town he stopped in says its name as he passes.
   `towns` in rides.json: [x, y, name, side, stay], in the order he rode; `stay` is always there. */
const NS = 'http://www.w3.org/2000/svg', make = (n, a = {}, ...kids) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); e.append(...kids); return e; };
const line = (d, w, color = '#fff3d8') => make('path', { d, style: `fill:none;stroke:${color};stroke-width:${w};opacity:1;transition:none` }), full = (d, color = '#fff3d8') => make('path', { d, style: `fill:${color};stroke:none;opacity:1;transition:none` }), wheel = (cx, cy, r, w) => make('circle', { cx, cy, r, style: `fill:none;stroke:#fff3d8;stroke-width:${w}` });
const DARK = '#050a20';

// both face right and stand on the point they are at
const car = () => { const body = 'M-9 -2.2V-5.1Q-9 -6.2 -7.9 -6.4L-6.6 -9.3Q-6.2 -10.2 -5.2 -10.2H1.6Q2.5 -10.2 3.1 -9.4L5.3 -6.6L8 -6Q9.2 -5.6 9.2 -4.4V-2.2Z', bike = 'M-3.9 -12.6L-2.3 -15H.9L-1 -12.6H-3.9L-1.7 -14.9M.9 -15L2.3 -12.6M.5 -15.8H1.7M-2.9 -15.8H-1.6';
  return make('g', {}, line(body, 2.6, DARK), line(bike, 2, DARK), full(body), full('M-5.5 -6.6L-4.7 -8.9H-1.9V-6.6ZM-.9 -6.6V-8.9H1.5L3.3 -6.6Z', DARK), ...[-5, 5].flatMap(x => [make('circle', { cx: x, cy: -1.9, r: 2.5, style: `fill:${DARK}` }), make('circle', { cx: x, cy: -1.9, r: 1.6 })]), line('M-4.8 -11.1H2', .6), line(bike, .55), wheel(-3.9, -12.9, 1.5, .55), wheel(2.3, -12.9, 1.5, .55)); };
const bike = () => { const frame = 'M-4.4 -3L-1.6 -7.4L3.1 -7.6L-.4 -3H-4.4M-1.9 -8L-.4 -3M2.8 -8.6L4.6 -3M2.8 -8.6H4.6', him = 'M-2 -8.6L1 -12.6L4.2 -8.9M-1.8 -8.6L1 -6.4L-.3 -3';
  return make('g', {}, line(frame + him, 2.8, DARK), make('circle', { cx: 2.4, cy: -14.3, r: 2.5, style: `fill:${DARK}` }), ...[-4.4, 4.6].map(x => make('circle', { cx: x, cy: -3, r: 3, style: `fill:none;stroke:${DARK};stroke-width:2.4` })), wheel(-4.4, -3, 2.8, .75), wheel(4.6, -3, 2.8, .75), line(frame, .75), line(him, 1.5), make('circle', { cx: 2.4, cy: -14.3, r: 1.7 })); };

export function drive(box, svg, towns) {
  const roads = [...svg.querySelectorAll('path')], text = towns.map(([x, y, name, side = 'start', stay = '']) => { const n = make('text', { x: x * 100 + (side === 'end' ? -10 : 10), y: y * 100 + 3, class: 'top ' + (stay && 'stay'), 'text-anchor': side }); n.textContent = name; return n; }); svg.classList.add('trip');
  const lamps = towns.map(([x, y]) => make('circle', { class: 'lamp', cx: x * 100, cy: y * 100, r: 7 }));
  const glow = make('circle', { class: 'halo', r: 11, cy: -5, style: 'opacity:1' }), down = make('g', { class: 'by' }, car()), home = make('g', { class: 'by' }, make('g', { transform: 'scale(.92)' }, bike())), me = make('g', { class: 'me' }, glow, down, home); svg.append(...lamps, me, ...text);
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  // the way there skips the climb he did with them on the first day; the way home is the recording, and where it has a gap he fades out and in
  const pts = roads.map(r => { const L = r.getTotalLength(), n = Math.ceil(L * 4); return Array.from({ length: n + 1 }, (_, i) => r.getPointAtLength(L * i / n)); }), path = legs => { const P = [], s = []; let d = 0; for (const leg of legs) leg.forEach((p, i) => { const q = P.at(-1), gap = q && !i ? Math.hypot(p.x - q.x, p.y - q.y) : 0; if (q) d += i ? Math.hypot(p.x - q.x, p.y - q.y) : Math.min(gap, 3); P.push(p); s.push([d, gap > 3]); }); return { P, s, all: d }; };
  const there = (() => { const P = [...pts.slice(1).reverse().flatMap(l => [...l].reverse()), pts[0][0]], s = [[0]]; let d = 0; for (let i = 1; i < P.length; i++) s.push([d += Math.hypot(P[i].x - P[i - 1].x, P[i].y - P[i - 1].y)]); return { P, s, all: d }; })(), back = path(pts);
  const at = ({ P, s, all }, k) => { const d = all * k; let a = 0, b = P.length - 1; while (b - a > 1) { const m = a + b >> 1; s[m][0] <= d ? a = m : b = m; } const u = Math.min(1, Math.max(0, (d - s[a][0]) / (s[b][0] - s[a][0] || 1))); return { x: P[a].x + (P[b].x - P[a].x) * u, y: P[a].y + (P[b].y - P[a].y) * u, hop: s[b][1] }; };
  const when = towns.map(([x, y], i) => { let best = 1e9, k = 0; back.P.forEach((p, j) => { const v = Math.hypot(p.x - x * 100, p.y - y * 100); if (v <= best - .01) { best = v; k = back.s[j][0] / back.all; } }); return i === 0 ? 0 : i === towns.length - 1 ? 1 : k; });
  const DOWN = 6, TURN = 1.1, HOME = 17, REST = 2.4, ease = k => k * k * (3 - 2 * k); let on = false, since;
  const ride = t => {
    if (!on) return; since ??= t; const s = ((t - since) / 1000) % (DOWN + TURN + HOME + REST), by = s < DOWN + TURN / 2, k = by ? ease(Math.min(1, s / DOWN)) : Math.min(1, Math.max(0, (s - DOWN - TURN) / HOME)), p = at(by ? there : back, k);
    me.setAttribute('transform', `translate(${p.x.toFixed(2)} ${p.y.toFixed(2)})`); me.style.opacity = s < .3 ? s / .3 : s > DOWN + TURN + HOME + REST - .5 ? (DOWN + TURN + HOME + REST - s) / .5 : p.hop ? 0 : 1;
    down.style.opacity = by ? 1 : 0; home.style.opacity = by ? 0 : 1; text.forEach((n, i) => { const lit = !by && s > DOWN + TURN * .6 && k > when[i] - .03 && k < when[i] + .035; n.classList.toggle('on', lit); lamps[i].classList.toggle('on', lit); }); requestAnimationFrame(ride);
  };
  down.firstChild.setAttribute('transform', 'scale(-.9 .9)');      // south-west, so the car faces left
  const start = () => { if (on) return; on = true; since = undefined; me.classList.add('on'); requestAnimationFrame(ride); }, end = () => { if (box.matches(':hover') || box.matches(':focus-visible')) return; on = false; me.classList.remove('on'); for (const n of [...text, ...lamps]) n.classList.remove('on'); };
  box.addEventListener('pointerenter', start); box.addEventListener('focus', () => { if (box.matches(':focus-visible')) start(); }); box.addEventListener('pointerleave', end); box.addEventListener('blur', end); if (box.matches(':hover')) start();
}
