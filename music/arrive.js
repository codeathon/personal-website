/* Arriving in the music room: the view starts high up at the left, sweeps over the back of the room and down into the seat, and hands over to the
   finished picture, which is the same view. The floor and the curtain are drawn from their flat pictures (floor.jpg, curtain.jpg, see
   tools/blender/music_room.py); the side walls with the alcoves take theirs straight from the finished picture, as seen from the seat, with the lamps in the alcoves
   still off (unlit.jpg): only the screen's light reaches them (spill.jpg, in the video's colour, as on the page).
   Plain WebGL; the page's own <video> is moved along with it as a 3D-transformed element. */
const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), clamp = t => Math.min(1, Math.max(0, t));
const ease = t => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
// a smooth curve through three points, measured along its length, so that the speed is the easing's alone
function through(a, b, c) {
  const end = (p, q) => p.map((v, i) => 2 * v - q[i]), P = [end(a, b), a, b, c, end(c, b)], K = [0]; for (let i = 1; i < 5; i++) K.push(K[i - 1] + Math.sqrt(Math.hypot(...sub(P[i], P[i - 1]))));
  const at = u => { const i = u < K[2] ? 0 : 1, l = (m, n) => mix(P[m], P[n], (u - K[m]) / (K[n] - K[m])), m2 = (x, y, m, n) => mix(x, y, (u - K[m]) / (K[n] - K[m]));
    const A = l(i, i + 1), B = l(i + 1, i + 2), C = l(i + 2, i + 3); return m2(m2(A, B, i, i + 2), m2(B, C, i + 1, i + 3), i + 1, i + 2); };
  const N = 200, S = [[0, K[1]]]; let last = a; for (let k = 1; k <= N; k++) { const u = K[1] + (K[3] - K[1]) * k / N, p = at(u); S.push([S[k - 1][0] + Math.hypot(...sub(p, last)), u]); last = p; }
  return t => { const d = clamp(t) * S[N][0]; let k = 1; while (k < N && S[k][0] < d) k++; const [d0, u0] = S[k - 1], [d1, u1] = S[k]; return at(u0 + (u1 - u0) * (d - d0) / (d1 - d0 || 1)); };
}
const glide = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(2 - 2 * t, 3) / 2;          // the gallery's easing
const image = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = src; });

const VERT = `attribute vec3 p; attribute vec2 q; uniform vec3 eye, right, up, fwd; uniform vec4 lens; varying vec2 uv; varying vec3 at;
void main(){ vec3 d = p - eye; float w = dot(d, fwd); uv = q; at = p; gl_Position = vec4(lens.x * w + lens.z * dot(d, right), lens.y * w + lens.w * dot(d, up), w - .1, w); }`;
const FRAG = `precision highp float; varying vec2 uv; varying vec3 at; uniform sampler2D t, spill; uniform vec3 glow; uniform float gain; uniform bool fromSeat; uniform vec3 sEye, sRight, sUp, sFwd; uniform vec2 sLens;
void main(){ vec2 q = uv; float on = 1.;
  if (fromSeat) { vec3 d = at - sEye; float w = dot(d, sFwd); q = .5 + sLens * vec2(dot(d, sRight), dot(d, sUp)) / max(w, .01); vec2 e = smoothstep(vec2(0.), vec2(.03), q) * smoothstep(vec2(0.), vec2(.03), 1. - q); on = w > .01 ? e.x * e.y : 0.; }
  vec3 c = texture2D(t, q).rgb * gain; if (fromSeat) c = 1. - (1. - c) * (1. - texture2D(spill, q).rgb * glow); gl_FragColor = vec4(c * on, 1.); }`;

/* room: the `room` part of room.json; place(): where the page has put the picture, {W, H, s, ox, oy}; glow(): the video's colour, 0..1; resolves when seated */
export async function arrive({ canvas, video, room, src, place, glow, seconds = 5.2, hold = .5 }) {
  const gl = canvas.getContext('webgl2', { alpha: false, antialias: true, powerPreference: 'high-performance' });
  if (!gl) return null;
  const pics = await Promise.all(['floor.jpg', 'curtain.jpg', 'unlit.jpg', 'spill.jpg'].map(n => image(src(n))));
  const compile = (type, s) => { const o = gl.createShader(type); gl.shaderSource(o, s); gl.compileShader(o); return o; };
  const prog = gl.createProgram(); gl.attachShader(prog, compile(gl.VERTEX_SHADER, VERT)); gl.attachShader(prog, compile(gl.FRAGMENT_SHADER, FRAG)); gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
  gl.useProgram(prog); const U = n => gl.getUniformLocation(prog, n), u = Object.fromEntries(['eye', 'right', 'up', 'fwd', 'lens', 'gain', 'fromSeat', 'sEye', 'sRight', 'sUp', 'sFwd', 'sLens', 'spill', 'glow'].map(n => [n, U(n)]));
  const aniso = gl.getExtension('EXT_texture_filter_anisotropic');
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  const tex = pics.map(i => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, i); gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(16, gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT))); return t; });
  gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tex[3]); gl.uniform1i(u.spill, 1); gl.activeTexture(gl.TEXTURE0);
  const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.enableVertexAttribArray(gl.getAttribLocation(prog, 'p')); gl.vertexAttribPointer(gl.getAttribLocation(prog, 'p'), 3, gl.FLOAT, false, 20, 0);
  gl.enableVertexAttribArray(gl.getAttribLocation(prog, 'q')); gl.vertexAttribPointer(gl.getAttribLocation(prog, 'q'), 2, gl.FLOAT, false, 20, 12);
  const quad = (a, b, c, d) => [...a, 0, 0, ...b, 1, 0, ...c, 1, 1, ...a, 0, 0, ...c, 1, 1, ...d, 0, 1];      // corners from the bottom left, going round
  const [fx0, fx1, fy0, fy1] = room.floor, [cx0, cx1, cz0, cz1, cy] = room.curtain, [BL, BR, TR, TL] = room.quad, e = room.frame, y = BL[1] + .01;
  const still = [...quad([fx0, fy0, 0], [fx1, fy0, 0], [fx1, fy1, 0], [fx0, fy1, 0]), ...quad([cx0, cy, cz0], [cx1, cy, cz0], [cx1, cy, cz1], [cx0, cy, cz1]),
    ...quad([BL[0] - e, y, BL[2] - e], [BR[0] + e, y, BR[2] - e], [TR[0] + e, y, TR[2] + e], [TL[0] - e, y, TL[2] + e]), ...room.walls.flatMap(w => quad(...w))];

  // the way in, as in the gallery (fly() there): from high up at the left, over the top at the back of the room, and down into the
  // seat, while the eye moves from the carpet to the screen. Three points each, on a centripetal Catmull-Rom curve
  const path = through([-3.5, -1.2, 4.5], [-1.5, -4.3, 3.7], room.seat), aim = through([.5, 2.6, .5], [.1, 3, .95], room.look);
  const frame = (eye, look) => {
    const f = sub(look, eye), n = Math.hypot(...f), fwd = f.map(v => v / n);
    const h = Math.hypot(fwd[0], fwd[1]), right = [fwd[1] / h, -fwd[0] / h, 0];
    return { eye, fwd, right, up: [right[1] * fwd[2], -right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0]] };
  };
  const view = t => frame(path(glide(t)), aim(glide(t))), seat = frame(room.seat, room.look), P0 = place();
  gl.uniform3fv(u.sEye, seat.eye); gl.uniform3fv(u.sRight, seat.right); gl.uniform3fv(u.sUp, seat.up); gl.uniform3fv(u.sFwd, seat.fwd); gl.uniform2f(u.sLens, room.lens, room.lens * P0.W / P0.H);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(still), gl.STATIC_DRAW);
  function draw(t) {
    const v = view(t), { W, H, s, ox, oy } = place(), k = room.lens * W * s, mx = ox + W * s / 2, my = oy + H * s / 2, w = innerWidth, h = innerHeight;
    const dpr = Math.min(2, devicePixelRatio || 1), cw = Math.round(w * dpr), ch = Math.round(h * dpr);
    if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; }
    gl.viewport(0, 0, cw, ch); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    for (const n of ['eye', 'right', 'up', 'fwd']) gl.uniform3fv(u[n], v[n]);
    gl.uniform4f(u.lens, 2 * mx / w - 1, 1 - 2 * my / h, 2 * k / w, 2 * k / h);
    gl.uniform3fv(u.glow, glow());
    const show = (i, first, count, gain, fromSeat = false) => { gl.bindTexture(gl.TEXTURE_2D, tex[i]); gl.uniform1f(u.gain, gain); gl.uniform1i(u.fromSeat, fromSeat); gl.drawArrays(gl.TRIANGLES, first, count); };
    show(0, 0, 6, 1.9 - .9 * ease(t * 1.15)); show(2, 18, 6 * room.walls.length, 1, true); show(1, 6, 6, 1); show(1, 12, 6, 0);
    // the same view for the video element: its pixels -> the screen in the room -> the page
    const row = d => { const f = dot(d, v.fwd); return [mx * f + k * dot(d, v.right), my * f - k * dot(d, v.up), 0, f]; };
    const X = row(sub(TR, TL).map(q => q / 1920)), Y = row(sub(BL, TL).map(q => q / 1080)), O = row(sub(TL, v.eye)), z = O[3];
    video.style.transform = `matrix3d(${[...X, ...Y, 0, 0, 1, 0, ...O].map(q => +(q / z).toFixed(9)).join(',')})`;
  }
  draw(0);
  let stop; const over = new Promise(r => { stop = r; });
  return {
    draw, skip: () => stop(),
    run() {
      let t0 = null; const step = now => { t0 ??= now; const t = Math.max(0, (now - t0) / 1000 - hold) / seconds; if (t >= 1) return stop(); if (!finished) { draw(t); requestAnimationFrame(step); } };
      let finished = false; over.then(() => { finished = true; }); requestAnimationFrame(step); return over;
    },
    free() { gl.getExtension('WEBGL_lose_context')?.loseContext(); canvas.remove(); },
  };
}
