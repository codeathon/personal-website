/* Him beside the date: on the bike, hiking or running. Pointed at, he goes when the dot goes and stands when it stands. */
import { rider } from '/journal/sky/rider.js?v=1';
import { hiker, runner } from '/journal/sky/onfoot.js?v=1';
const KINDS = { bike: [rider, '-98 -222 190 225', 7], hike: [hiker, '-58 -220 118 223', 6], run: [runner, '-66 -222 136 225', 10] };

export function me(box, line, shape, by = 'bike') {
  const [draw, view, pace] = KINDS[by], he = draw(), svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('viewBox', view); svg.setAttribute('aria-hidden', 'true'); svg.append(he.node); line.prepend(svg);
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  // where the dot is: its own group, or on the laps of the park the light itself
  const spot = () => { const g = shape.querySelector('.me > g, .dot'); return g ? g.getAttribute('transform') : shape.querySelector('circle')?.getAttribute('cx'); };
  let on = false, was, last, a = .5;
  const go = t => { if (!on) return; const now = spot(), dt = Math.min(.05, (t - (was ?? t)) / 1000); was = t; if (now !== last && !line.textContent.startsWith('By car')) he.turn(a += dt * pace); last = now; requestAnimationFrame(go); };
  const start = () => { if (on) return; on = true; was = undefined; requestAnimationFrame(go); }, stop = () => { if (!box.matches(':hover') && !box.matches(':focus-visible')) on = false; };
  box.addEventListener('pointerenter', start); box.addEventListener('focus', start); box.addEventListener('pointerleave', stop); box.addEventListener('blur', stop); if (box.matches(':hover')) start();
}
