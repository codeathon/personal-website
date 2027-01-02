/* Down by car with friends, home alone by bike: pointed at, the dot goes from Denver to Albuquerque and then home again, a day at a time, and the lines under the shape say the day, the miles and the town (`log`).
   `towns` in rides.json: [x, y, name], in the order he rode. `border`: [x, y], where he crossed from New Mexico into Colorado. */
const NS = 'http://www.w3.org/2000/svg', make = (n, a = {}, ...kids) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); e.append(...kids); return e; };

export function drive(box, svg, towns, say, log, outing, [bx, by_]) {
  const roads = [...svg.querySelectorAll('.road')]; svg.classList.add('trip');
  // the state line, faint behind the road and gone at both ends, with the two names
  const ends = make('linearGradient', { id: 'state', gradientUnits: 'userSpaceOnUse', x1: bx - 62, y1: 0, x2: bx + 62, y2: 0 }, ...[[0, 0], [.25, .42], [.75, .42], [1, 0]].map(([offset, a]) => make('stop', { offset, 'stop-color': '#b9c3e6', 'stop-opacity': a }))), word = (t, y) => { const n = make('text', { x: bx + 56, y, 'text-anchor': 'end', class: 'state' }); n.textContent = t; return n; };
  svg.prepend(ends, make('path', { d: `M${bx - 62} ${by_}H${bx + 62}V${by_ + .01}`, class: 'state' }), word('Colorado', by_ - 3.2), word('New Mexico', by_ + 8));
  const lamps = towns.map(([x, y]) => make('circle', { class: 'lamp', cx: x * 100, cy: y * 100, r: 7 }));
  const glow = make('circle', { class: 'halo', r: 7, style: 'opacity:.8' }), dot = make('circle', { r: 2.5, style: 'fill:#fff' }), me = make('g', { class: 'me' }, make('g', {}, glow, dot)); svg.append(...lamps, me);
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  // the way there skips the climb he did with them on the first day; the way home is the recording, one day at a time
  const pts = roads.map(r => { const L = r.getTotalLength(), n = Math.ceil(L * 4); return Array.from({ length: n + 1 }, (_, i) => r.getPointAtLength(L * i / n)); });
  const along = P => { const s = [0]; for (let i = 1; i < P.length; i++) s.push(s[i - 1] + Math.hypot(P[i].x - P[i - 1].x, P[i].y - P[i - 1].y)); return { P, s, all: s.at(-1) }; }, there = along([...pts.slice(1).reverse().flatMap(l => [...l].reverse()), pts[0][0]]), days = pts.map(along);
  const at = ({ P, s, all }, k) => { const d = all * k; let a = 0, b = P.length - 1; while (b - a > 1) { const m = a + b >> 1; s[m] <= d ? a = m : b = m; } const u = Math.min(1, Math.max(0, (d - s[a]) / (s[b] - s[a] || 1))); return { x: P[a].x + (P[b].x - P[a].x) * u, y: P[a].y + (P[b].y - P[a].y) * u }; };
  const DOWN = 6, TURN = 1.1, RIDING = 16, NIGHT = 1.7, REST = 2.4, smooth = k => k * k * (3 - 2 * k), fade = (a, b, v) => smooth(Math.min(1, Math.max(0, (v - a) / (b - a))));
  // each day rolls out and rolls to a stop; then a night: he is gone for a moment, the name stays lit, and he is back to ride on. The first night is the move from Albuquerque to Santa Fe.
  const whole = days.reduce((a, d) => a + d.all, 0); let T = 0, far = 0; const plan = days.map((d, i) => { const out = outing(log.filter(e => e[4] === i), Math.max(1.3, d.all / whole * RIDING)), long = out.total, o = { d, i, out, from: T, long, far, leave: i, reach: i ? i + 1 : 0 }; T += long + (i < days.length - 1 ? NIGHT : 0); far += d.all; return o; }), HOME = T, ALL = DOWN + TURN + HOME + REST; let on = false, since;
  const ride = t => {
    if (!on) return; since ??= t; const s = ((t - since) / 1000) % ALL, by = s < DOWN + TURN / 2, h = Math.max(0, s - DOWN - TURN); let p, here = 1, lit = -1, words;
    if (by) { p = at(there, smooth(Math.min(1, s / DOWN))); words = ['By car, with friends', '', 'Denver to Albuquerque']; }
    else {
      const day = plan.findLast(q => h >= q.from), u = h - day.from, n = (u - day.long) / NIGHT, last = day.i === plan.length - 1;
      if (n < 0 || last) { const go = day.out.at(Math.min(u, day.long)), k = go.k; p = at(day.d, k); if (u < .75 || !day.i) lit = day.leave; if (u > day.long - .45) lit = day.reach; words = go.say; }
      else { const next = plan[day.i + 1]; here = 1 - fade(.12, .4, n) + fade(.66, .96, n); p = n < .53 ? at(day.d, 1) : at(next.d, 0); lit = n < .53 ? day.reach : next.leave; words = n < .53 ? day.out.at(day.long).say : next.out.at(0).say; }
    }
    me.firstChild.setAttribute('transform', `translate(${p.x.toFixed(2)} ${p.y.toFixed(2)})`); me.firstChild.style.opacity = here.toFixed(3);
    me.style.opacity = s < .3 ? s / .3 : s > ALL - .5 ? (ALL - s) / .5 : 1; if (by || s < DOWN + TURN * .6) lit = -1; say(...words); lamps.forEach((l, i) => l.classList.toggle('on', i === lit)); requestAnimationFrame(ride);
  };
  const start = () => { if (on) return; on = true; since = undefined; me.classList.add('on'); requestAnimationFrame(ride); }, end = () => { if (box.matches(':hover') || box.matches(':focus-visible')) return; on = false; me.classList.remove('on'); for (const l of lamps) l.classList.remove('on'); say(); };
  box.addEventListener('pointerenter', start); box.addEventListener('focus', () => { if (box.matches(':focus-visible')) start(); }); box.addEventListener('pointerleave', end); box.addEventListener('blur', end); if (box.matches(':hover')) start();
}
