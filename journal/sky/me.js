/* Him beside the date: on the bike, hiking or running. Pointed at, he goes when the dot goes and stands when it stands. */
import { rider } from '/journal/sky/rider.js?v=1';
import { hiker, runner } from '/journal/sky/onfoot.js?v=1';
const NS = 'http://www.w3.org/2000/svg', make = (n, a = {}, ...kids) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); e.append(...kids); return e; };
const line = (d, w, color = '#fff3d8') => make('path', { d, style: `fill:none;stroke:${color};stroke-width:${w};opacity:1;transition:none` }), full = (d, color = '#fff3d8') => make('path', { d, style: `fill:${color};stroke:none;opacity:1;transition:none` }), wheel = (cx, cy, r, w) => make('circle', { cx, cy, r, style: `fill:none;stroke:#fff3d8;stroke-width:${w}` });
const DARK = '#050a20';
// the car down to Albuquerque, with his friends in the windows and a bike on the roof
const car = () => { const body = 'M-9 -2.2V-5.1Q-9 -6.2 -7.9 -6.4L-6.6 -9.3Q-6.2 -10.2 -5.2 -10.2H1.6Q2.5 -10.2 3.1 -9.4L5.3 -6.6L8 -6Q9.2 -5.6 9.2 -4.4V-2.2Z', bike = 'M-3.9 -12.6L-2.3 -15H.9L-1 -12.6H-3.9L-1.7 -14.9M.9 -15L2.3 -12.6M.5 -15.8H1.7M-2.9 -15.8H-1.6';
  return make('g', {}, line(body, 2.6, DARK), line(bike, 2, DARK), full(body), full('M-5.5 -6.6L-4.7 -8.9H-1.9V-6.6ZM-.9 -6.6V-8.9H1.5L3.3 -6.6Z', DARK), ...[-3.2, .6].map(x => full(`M${x - 1.3} -6.6Q${x - 1.2} -8.5 ${x} -8.5Q${x + 1.2} -8.5 ${x + 1.3} -6.6Z`, '#ffb45e')), ...[-5, 5].flatMap(x => [make('circle', { cx: x, cy: -1.9, r: 2.5, style: `fill:${DARK}` }), make('circle', { cx: x, cy: -1.9, r: 1.6 })]), line('M-4.8 -11.1H2', .6), line(bike, .55), wheel(-3.9, -12.9, 1.5, .55), wheel(2.3, -12.9, 1.5, .55)); };
const KINDS = { bike: [rider, '-98 -222 190 225', 7], hike: [hiker, '-58 -220 118 223', 6], run: [runner, '-66 -222 136 225', 10] };

export function me(box, line, shape, by = 'bike', drove) {
  const [draw, view, pace] = KINDS[by], he = draw(), svg = make('svg', { viewBox: view, 'aria-hidden': 'true' }, he.node); line.prepend(svg);
  let ride; if (drove) { ride = make('svg', { viewBox: '-10.5 -17 21 18', class: 'car', 'aria-hidden': 'true' }, make('g', { transform: 'scale(-1 1)' }, car())); line.prepend(ride); }      // he faced south-west on the way down
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  // where the dot is: its own group, or on the laps of the park the light itself
  const spot = () => { const g = shape.querySelector('.me > g, .dot'); return g ? g.getAttribute('transform') : shape.querySelector('circle')?.getAttribute('cx'); };
  let on = false, was, last, a = .5;
  const go = t => { if (!on) return; const now = spot(), dt = Math.min(.05, (t - (was ?? t)) / 1000); was = t; const byCar = line.textContent.startsWith('By car'); if (ride) line.classList.toggle('driving', byCar); if (now !== last && !byCar) he.turn(a += dt * pace); last = now; requestAnimationFrame(go); };
  const start = () => { if (on) return; on = true; was = undefined; requestAnimationFrame(go); }, stop = () => { if (!box.matches(':hover') && !box.matches(':focus-visible')) on = false; };
  box.addEventListener('pointerenter', start); box.addEventListener('focus', start); box.addEventListener('pointerleave', stop); box.addEventListener('blur', stop); if (box.matches(':hover')) start();
}
