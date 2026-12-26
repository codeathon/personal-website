/* The two instruments' stories, each written on the back wall of its alcove, behind the instrument. Pointing at an alcove shows the name;
   a click takes the view up to it and the rest appears around the instrument.
   room/alcove*.webp is each alcove in close-up, from the same seat as base.jpg, and room/tanpura.webp and swarmandal.webp the instruments
   alone, cut out: the words go between the two (made by tools/blender/music_room.py with ONLY=alcove). All sizes below are in the pixels
   of those pictures, three to one pixel of base.jpg, except on the wall, which is 1080 x 1790 of its own units. */
const SIZE = [1114, 1923], UW = 1080, UH = 1790, FRAME = { y: 1010, h: 1560, w: 1180 };      // the close-ups' size, the wall's own units, and what fills the window when up close
export const TANPURA = { crop: [.745, .215], wall: [[211.7, 484.8], [984.8, 383.9], [984.8, 1738.3], [211.7, 1677.9]], mid: 575,      // the close-up's top left corner in the room picture (0-1); the back wall: top left, top right, bottom right, bottom left
  images: ['alcove.webp', 'tanpura.webp'], cols: [[30, [492, 900, -20]], [[638, 740, 16], 994]], name: [530, 520], top: 414, largest: 42,
  title: ['Tanpura', 'तानपूरा', 'taan-POO-raa'],
  text: [['This is my tanpura, handcrafted by skilled artisans in Miraj, Maharashtra, India where this craft thrives.', 'The round base is made from gourd and the neck is made from red cedar.', 'It has four strings.'],
    ['The first is tuned to Pa, Ma or Ni, depending on the raga. The middle two are almost always Sa and the last is Sa again, an octave lower.', 'Together, their resonance creates an atmosphere that gives the artist and the listener an anchor.']] };
export const SWARMANDAL = { crop: [.11, .215], wall: [[129.2, 383.9], [902.3, 484.8], [902.3, 1677.9], [129.2, 1738.3]], mid: 539,
  images: ['alcove-left.webp', 'swarmandal.webp'], cols: [[96, 1040]], name: 568, top: 324, largest: 42, line: 56, low: 662,      // low: the text has to end above this, over the instrument
  title: ['Swarmandal', 'स्वरमंडल', 'swar-MUN-dal'],
  text: [['This is my swarmandal. The name comes from swara, a note, and mandal, a circle. It is an autoharp with 36 strings, made by Samick in Korea. I tune the strings to the notes of the raga and brush across them as I sing. They ring on, so the raga stays in the air around the voice.']] };

export function alcove(def, { box, zoom, back, homography, onclose }) {
  const M = homography(UW, UH, def.wall), inverse = new DOMMatrix(M).inverse(), body = document.body.classList;
  const x = q => { if (!Array.isArray(q)) return q; const p = inverse.transformPoint(new DOMPoint(q[0], q[1], 0, 1)); return p.x / p.w + (q[2] || 0); };      // across the wall: a number is there already, a list is a point of the picture (and a margin)
  const dir = new URL('./room/', import.meta.url), cols = def.cols.map(c => c.map(x));
  const col = ([a, b], text) => `<div class="col" style="left:${a}px;width:${b - a}px;top:${def.top}px${def.line ? `;line-height:${def.line}px` : ''}">${text.map(p => `<p>${p}</p>`).join('')}</div>`;
  box.innerHTML = `<img class="wall" alt=""><div class="words" lang="en">
    <div class="name" style="left:${x(def.name)}px"><h2>${def.title[0]}</h2><div class="hi" lang="hi">${def.title[1]}</div><div class="say">${def.title[2]}</div><div class="say more">Click for more</div></div>
    ${cols.map((c, i) => col(c, def.text[i])).join('')}
  </div><img class="cut" alt="">`;
  const [wall, cut] = box.querySelectorAll('img'), words = box.querySelector('.words'), [A, B] = box.querySelectorAll('.col');
  words.style.transform = M; words.setAttribute('aria-hidden', true);
  let fitted = false, ready = false, open = false, at = null;
  // whatever the font: the largest letters at which the text ends above def.low and, with two columns (the tanpura's neck is between them),
  // both end on the same line, the second one a little wider if need be
  function fit() {
    if (!B) { for (let f = def.largest; f > 30; f--) { A.style.fontSize = f + 'px'; if (def.top + A.offsetHeight <= def.low) break; } fitted = true; return; }
    const w = cols[1][1] - cols[1][0]; let best = null;
    const set = (f, d) => { A.style.fontSize = B.style.fontSize = f + 'px'; B.style.width = w + d + 'px'; return Math.abs(A.offsetHeight - B.offsetHeight); };
    for (let f = def.largest; f >= def.largest - 8 && !(best && best[0] === 0); f--) for (const d of [0, 8, 16]) { const e = set(f, d); if (!best || e < best[0]) best = [e, f, d]; if (!e) break; }
    set(best[1], best[2]); fitted = true;
  }
  function move() {
    if (!open || !at) return;
    const k = Math.min(innerHeight * .97 / FRAME.h, innerWidth * .97 / FRAME.w) / at.k, cx = at.x + def.mid * at.k, cy = at.y + FRAME.y * at.k;
    zoom.style.transform = `translate(${innerWidth / 2 - cx * k}px,${innerHeight / 2 - cy * k}px) scale(${k})`;
  }
  const api = {
    // place: where the room picture is ({ W, H, s, ox, oy }), or null where there is no room
    layout(place) {
      at = place && { k: place.s * place.W / 2560 / 3, x: place.ox + def.crop[0] * place.W * place.s, y: place.oy + def.crop[1] * place.H * place.s };
      if (!at) { api.close(true); return; }
      box.style.transform = `translate(${at.x}px,${at.y}px) scale(${at.k})`; if (!fitted) fit(); move();
      if (!wall.src) { wall.src = new URL(def.images[0], dir); cut.src = new URL(def.images[1], dir); Promise.all([wall.decode(), cut.decode()]).then(() => { ready = true; }).catch(e => console.warn('alcove', e)); }
    },
    get ready() { return ready && !!at; }, get opened() { return open; },
    name(on) { box.classList.toggle('on', on && ready); body.toggle('named', on && ready); },
    open(byKey) { if (!ready || !at || open) return; open = true; box.classList.add('on'); body.add('named', 'near'); words.removeAttribute('aria-hidden'); move(); if (byKey) back.focus({ preventScroll: true }); },
    close(now) { if (!open) return; open = false; box.classList.remove('on'); body.remove('near', 'named'); words.setAttribute('aria-hidden', true); zoom.style.transform = ''; onclose?.(now); },
  };
  // up close, a click anywhere but on the alcove goes back, and does nothing else
  addEventListener('click', e => { if (!open) return; const b = back.contains(e.target), r = box.getBoundingClientRect(); e.stopPropagation(); e.preventDefault();
    if (b || e.clientX < r.left + r.width * .1 || e.clientX > r.right - r.width * .1) api.close(); }, true);
  addEventListener('keydown', e => { if (open && e.key === 'Escape') { e.stopPropagation(); api.close(); } }, true);
  return api;
}
