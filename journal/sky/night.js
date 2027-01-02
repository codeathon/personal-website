/* Unbound XL, two nights on the bike: pointed at, the route goes dark and all there is to see by is the light on his bike, a beam ahead of the dot and the piece of road it reaches. */
const NS = 'http://www.w3.org/2000/svg', make = (n, a = {}, ...kids) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); e.append(...kids); return e; };
const stop = (offset, color, o = 1) => make('stop', { offset, 'stop-color': color, 'stop-opacity': o });

export function night(box, svg, day, say) {
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  const road = svg.querySelector('.road'), L = road.getTotalLength(), REST = 2.5;
  const pool = make('circle', { r: 15, style: 'fill:url(#reach);opacity:1' }), ahead = make('path', { class: 'ahead', d: road.getAttribute('d'), mask: 'url(#lit)' }), cone = make('path', { class: 'cone', d: 'M0 0L26 -9Q30 0 26 9Z' });
  const dot = make('g', { class: 'dot' }, cone, make('circle', { class: 'halo', r: 9 }), make('circle', { r: 2.6 }));
  svg.append(make('defs', {}, make('radialGradient', { id: 'beam', gradientUnits: 'userSpaceOnUse', cx: 0, cy: 0, r: 25 }, stop(0, '#ffedc4', .8), stop(.5, '#ffe2a8', .24), stop(1, '#ffe2a8', 0)), make('radialGradient', { id: 'reach' }, stop(0, '#fff'), stop(.35, '#999'), stop(1, '#000')), make('mask', { id: 'lit', maskUnits: 'userSpaceOnUse', x: -60, y: -60, width: 260, height: 260 }, pool)), ahead, dot);
  let on = false, since, was, face;
  const ride = t => {
    if (!on) return; since ??= was = t; const now = day.at(Math.min(day.total, (t - since) / 1000 % (day.total + REST))), d = L * now.k, at = k => road.getPointAtLength(Math.min(L, d + k)), p = at(0), lit = at(9), q = at(12);
    dot.setAttribute('transform', `translate(${p.x.toFixed(2)} ${p.y.toFixed(2)})`); pool.setAttribute('cx', lit.x); pool.setAttribute('cy', lit.y);
    if (Math.hypot(q.x - p.x, q.y - p.y) > .5) { const e = Math.atan2(q.y - p.y, q.x - p.x); face ??= e; face += Math.atan2(Math.sin(e - face), Math.cos(e - face)) * (1 - Math.exp(-(t - was) / 60)); }
    was = t; cone.setAttribute('transform', `rotate(${((face || 0) * 180 / Math.PI).toFixed(1)})`); say(...now.say); requestAnimationFrame(ride);
  };
  const start = () => { if (on) return; on = true; since = face = undefined; box.classList.add('dark'); dot.classList.add('on'); requestAnimationFrame(ride); }, end = () => { if (box.matches(':hover') || box.matches(':focus-visible')) return; on = false; box.classList.remove('dark'); say(); dot.classList.remove('on'); };
  box.addEventListener('pointerenter', start); box.addEventListener('focus', () => { if (box.matches(':focus-visible')) start(); }); box.addEventListener('pointerleave', end); box.addEventListener('blur', end); if (box.matches(':hover')) start();
}
