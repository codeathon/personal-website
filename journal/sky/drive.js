/* Down by car with friends, home alone by bike: pointed at, a car drives the line from Denver to Albuquerque, turns into a bike, and the bike rides back. The line under the shape says the town he has come to.
   `towns` in rides.json: [x, y, name], in the order he rode. */
import { rider } from '/journal/sky/rider.js?v=1';
const NS = 'http://www.w3.org/2000/svg', make = (n, a = {}, ...kids) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); e.append(...kids); return e; };
const line = (d, w, color = '#fff3d8') => make('path', { d, style: `fill:none;stroke:${color};stroke-width:${w};opacity:1;transition:none` }), full = (d, color = '#fff3d8') => make('path', { d, style: `fill:${color};stroke:none;opacity:1;transition:none` }), wheel = (cx, cy, r, w) => make('circle', { cx, cy, r, style: `fill:none;stroke:#fff3d8;stroke-width:${w}` });
const DARK = '#050a20';

// faces right and stands on the point it is at, with his friends in the windows and a bike on the roof
const car = () => { const body = 'M-9 -2.2V-5.1Q-9 -6.2 -7.9 -6.4L-6.6 -9.3Q-6.2 -10.2 -5.2 -10.2H1.6Q2.5 -10.2 3.1 -9.4L5.3 -6.6L8 -6Q9.2 -5.6 9.2 -4.4V-2.2Z', bike = 'M-3.9 -12.6L-2.3 -15H.9L-1 -12.6H-3.9L-1.7 -14.9M.9 -15L2.3 -12.6M.5 -15.8H1.7M-2.9 -15.8H-1.6';
  return make('g', {}, line(body, 2.6, DARK), line(bike, 2, DARK), full(body), full('M-5.5 -6.6L-4.7 -8.9H-1.9V-6.6ZM-.9 -6.6V-8.9H1.5L3.3 -6.6Z', DARK), ...[-3.2, .6].map(x => full(`M${x - 1.3} -6.6Q${x - 1.2} -8.5 ${x} -8.5Q${x + 1.2} -8.5 ${x + 1.3} -6.6Z`, '#ffb45e')), ...[-5, 5].flatMap(x => [make('circle', { cx: x, cy: -1.9, r: 2.5, style: `fill:${DARK}` }), make('circle', { cx: x, cy: -1.9, r: 1.6 })]), line('M-4.8 -11.1H2', .6), line(bike, .55), wheel(-3.9, -12.9, 1.5, .55), wheel(2.3, -12.9, 1.5, .55)); };

export function drive(box, svg, towns, under) {
  const roads = [...svg.querySelectorAll('.road')]; svg.classList.add('trip');
  const lamps = towns.map(([x, y]) => make('circle', { class: 'lamp', cx: x * 100, cy: y * 100, r: 7 }));
  const glow = make('circle', { class: 'halo', r: 7, style: 'opacity:.8' }), dot = make('circle', { r: 2.5, style: 'fill:#fff' }), down = make('g', { class: 'by' }, car()), him = rider(), home = make('g', { class: 'by' }, make('g', { transform: 'translate(0 2) scale(.13)' }, him.node)), beside = make('g', {}, down, home), me = make('g', { class: 'me' }, make('g', {}, glow, dot), beside); svg.append(...lamps, me);
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  // the way there skips the climb he did with them on the first day; the way home is the recording, one day at a time
  const pts = roads.map(r => { const L = r.getTotalLength(), n = Math.ceil(L * 4); return Array.from({ length: n + 1 }, (_, i) => r.getPointAtLength(L * i / n)); });
  const along = P => { const s = [0]; for (let i = 1; i < P.length; i++) s.push(s[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].y - P[i - 1].y)); return { P, s, all: s.at(-1) }; }, there = along([...pts.slice(1).reverse().flatMap(l => [...l].reverse()), pts[0][0]]), days = pts.map(along);
  const at = ({ P, s, all }, k) => { const d = all * k; let a = 0, b = P.length - 1; while (b - a > 1) { const m = a + b >> 1; s[m] <= d ? a = m : b = m; } const u = Math.min(1, Math.max(0, (d - s[a]) / (s[b] - s[a] || 1))); return { x: P[a].x + (P[b].x - P[a].x) * u, y: P[a].y + (P[b].y - P[a].y) * u }; };
  // the dot keeps to the road; the car and the bike go along on its left, clear of it
  const all = pts.flat(), ys = Array.from({ length: 141 }, (_, i) => i - 20), edge = ys.map(y => all.reduce((m, p) => p.y > y - 17 && p.y < y + 14 ? Math.min(m, p.x) : m, 99)).map((v, i, a) => v === 99 ? a.find((w, j) => j > i && w !== 99) ?? a.findLast(w => w !== 99) : v), soft = ys.map((_, i) => { let s = 0, n = 0; for (let j = Math.max(0, i - 7); j <= Math.min(140, i + 7); j++) { s += edge[j]; n++; } return Math.min(s / n, edge[i] + 1.5); }), left = y => { const v = Math.min(139.99, Math.max(0, y + 20)), i = v | 0; return soft[i] + (soft[i + 1] - soft[i]) * (v - i) - 15.5; };
  const DOWN = 6, TURN = 1.1, RIDING = 15, NIGHT = 1.7, REST = 2.4, smooth = k => k * k * (3 - 2 * k), fade = (a, b, v) => smooth(Math.min(1, Math.max(0, (v - a) / (b - a)))), roll = k => k - Math.sin(2 * Math.PI * k) / (2 * Math.PI) * .75;
  // each day rolls out and rolls to a stop; then a night: he is gone for a moment, the name stays lit, and he is back to ride on. The first night is the move from Albuquerque to Santa Fe.
  const whole = days.reduce((a, d) => a + d.all, 0); let T = 0, far = 0; const plan = days.map((d, i) => { const long = Math.max(1.3, d.all / whole * RIDING), o = { d, i, from: T, long, far, leave: i, reach: i ? i + 1 : 0 }; T += long + (i < days.length - 1 ? NIGHT : 0); far += d.all; return o; }), HOME = T, ALL = DOWN + TURN + HOME + REST; let on = false, since, later; const date = under.textContent; let now = date;
  const write = t => { if (t === now) return; now = t; under.style.opacity = 0; clearTimeout(later); later = setTimeout(() => { under.textContent = t; under.classList.toggle('town', t !== date); under.style.opacity = 1; }, 180); };
  const ride = t => {
    if (!on) return; since ??= t; const s = ((t - since) / 1000) % ALL, by = s < DOWN + TURN / 2, h = Math.max(0, s - DOWN - TURN); let p, here = 1, lit = -1, name;
    if (by) { p = at(there, smooth(Math.min(1, s / DOWN))); name = s < DOWN - .5 ? towns.length - 1 : 0; }
    else {
      const day = plan.findLast(q => h >= q.from), u = h - day.from, n = (u - day.long) / NIGHT, last = day.i === plan.length - 1;
      if (n < 0 || last) { const k = roll(Math.min(1, u / day.long)); p = at(day.d, k); him.turn((day.far + k * day.d.all) * .95); if (u < .75 || !day.i) lit = day.leave; if (u > day.long - .45) lit = day.reach; name = u > day.long - .45 ? day.reach : day.leave; }
      else { const next = plan[day.i + 1]; here = 1 - fade(.12, .4, n) + fade(.66, .96, n); p = n < .53 ? at(day.d, 1) : at(next.d, 0); name = lit = n < .53 ? day.reach : next.leave; him.turn((next.far) * .95); }
    }
    me.firstChild.setAttribute('transform', `translate(${p.x.toFixed(2)} ${p.y.toFixed(2)})`); me.firstChild.style.opacity = (.35 + .65 * here).toFixed(3); beside.setAttribute('transform', `translate(${left(p.y).toFixed(2)} ${(p.y + (by ? 7 : 12)).toFixed(2)})`); beside.style.opacity = here.toFixed(3);
    me.style.opacity = s < .3 ? s / .3 : s > ALL - .5 ? (ALL - s) / .5 : 1; down.style.opacity = by ? 1 : 0; home.style.opacity = by ? 0 : 1; if (by || s < DOWN + TURN * .6) lit = -1; write(towns[name][2]); lamps.forEach((l, i) => l.classList.toggle('on', i === lit)); requestAnimationFrame(ride);
  };
  down.firstChild.setAttribute('transform', 'scale(-1.05 1.05)');      // south-west, so the car faces left
  const start = () => { if (on) return; on = true; since = undefined; me.classList.add('on'); requestAnimationFrame(ride); }, end = () => { if (box.matches(':hover') || box.matches(':focus-visible')) return; on = false; me.classList.remove('on'); for (const l of lamps) l.classList.remove('on'); write(date); };
  box.addEventListener('pointerenter', start); box.addEventListener('focus', () => { if (box.matches(':focus-visible')) start(); }); box.addEventListener('pointerleave', end); box.addEventListener('blur', end); if (box.matches(':hover')) start();
}
