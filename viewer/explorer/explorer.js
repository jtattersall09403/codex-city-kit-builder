// A review scene to walk in. One export:
//   const x = await open(element, 'work/explore/<city>/<scene>/', sceneId, {onSpot, bare})
//   x.goTo(spot) stands a visitor where a note was left (or at a view, by its name); x.snapshot() is a JPEG of what is seen; x.close().
// Files come from tools/explore.py. Metres, z up; a heading is counter-clockwise from north, in radians.
import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.min.js';

const EYE = 1.72, STEP = .45, R = .28, LIVE = 6, SHADOWED = 4;
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(/return color;\s*}\s*(?=vec3 NeutralToneMapping)/, `color = max(color, 0.); float l = dot(color, vec3(.2126, .7152, .0722)); color = max(mix(vec3(l), color, 1.22), 0.); color = pow(color, vec3(1.14))*1.10; return clamp(color, 0., 1.); }\n`);      // AgX by itself is pale: more colour and a deeper foot
const V3 = THREE.Vector3, clamp = (v, a, b) => Math.min(b, Math.max(a, v)), mix = (a, b, t) => a + (b - a) * t;
const HOURS = {
  day: { label: 'Day', sun: [-.52, -.46, .80], sunC: [6.4, 5.5, 4.1], zenith: [.10, .27, .58], horizon: [.58, .72, .80], sky: [1.18, 1.42, 1.72], earth: [.78, .66, .46], haze: .0016, lamps: .55, pane: .10, day: 1, dayC: [1, 1, 1], exposure: 1.0, stars: 0 },
  dusk: { label: 'Dusk', sun: [-.90, .36, .165], sunC: [6.6, 2.9, 1.05], zenith: [.085, .145, .32], horizon: [.74, .46, .32], sky: [.62, .68, .92], earth: [.40, .31, .24], haze: .0015, lamps: 1, pane: .85, day: .42, dayC: [1.15, .82, .60], exposure: 1.18, stars: 0 },
  night: { label: 'Night', sun: [.45, -.50, .74], sunC: [.42, .57, .88], zenith: [.012, .023, .050], horizon: [.030, .046, .074], sky: [.15, .20, .32], earth: [.085, .095, .115], haze: .0026, lamps: 5.2, pane: 2.8, day: .055, dayC: [.55, .75, 1.2], exposure: 1.42, stars: 1 },
};
const hourOf = h => typeof h === 'number' ? (h >= 7 && h < 17.5 ? 'day' : h >= 5 && h < 20.5 ? 'dusk' : 'night') : /night|midnight|moon/i.test(h || '') ? 'night' : /dusk|dawn|early|evening|sunset|sunrise|even/i.test(h || '') ? 'dusk' : 'day';

const SKY = `
uniform vec3 uSun, uSunC, uZenith, uHorizon; uniform float uStars, uTime;
float h21(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for(int i = 0; i < 5; i++){ s += a*vn(p); p = p*2.03+17.1; a *= .5; } return s; }
vec3 skyAt(vec3 d, float clouds){
  float up = max(d.z, 0.), s = max(dot(d, uSun), 0.); float low = pow(1.-up, 5.);
  vec3 c = mix(uZenith, uHorizon, low*.92+.08*(1.-up)); float g = pow(s, 6.)*.22+pow(s, 60.)*.35; c += uSunC*g*mix(.16, .34, low);
  if(clouds > 0. && d.z > .015){ vec2 p = d.xy/(d.z+.16)*1.25; float n = fbm(p+uTime*.004), m = smoothstep(.46, .84, n+.10*low); float lit = clamp(.55+1.6*(n-fbm(p+uSun.xy*.16+uTime*.004)), 0., 1.); vec3 cl = mix(uHorizon*.62+uZenith*.22, uHorizon*.72+uSunC*.13, lit); c = mix(c, cl, m*smoothstep(.015, .16, d.z)*.80*clouds); 
    if(uStars > 0.){ vec2 q = d.xy/(d.z+.35)*150.; float r = h21(floor(q)); c += uStars*(1.-m)*step(.9965, r)*smoothstep(.45, .0, length(fract(q)-.5))*vec3(.5, .58, .7)*fract(r*917.); } }
  return c; }
// the marsh's far edge: two dim lines of trees and hills, where the land drawn here ends
vec3 rim(vec3 c, vec3 d){ vec2 a = d.xy/max(length(d.xy), 1e-4); for(int i = 0; i < 2; i++){ float s = i == 0 ? 7. : 15., h = (i == 0 ? .050 : .022)*(.35+fbm(a*s+float(i)*9.+40.)+.13*vn(a*s*9.+90.)+.10*vn(a*s*47.+500.)+.05*vn(a*s*130.+1500.))-.010; vec3 far = mix(uHorizon, vec3(.10, .15, .12)*(uSunC*.10+uZenith*1.6), (i == 0 ? .26 : .50)*smoothstep(-.012, h, d.z)); c = mix(far, c, smoothstep(h-.0016, h+.0016, d.z)); } return c; }
vec3 disc(vec3 d){ float s = dot(d, uSun); return uSunC*(smoothstep(.99986, .99998, s)*(uStars > .5 ? 2.2 : 4.)+pow(max(s, 0.), 2600.)*.9+pow(max(s, 0.), 420.)*.22+pow(max(s, 0.), 60.)*.10); }
`;
const HAZE = `uniform float uHaze, uIn; uniform vec3 uCave, uEye;
vec3 hazed(vec3 c, vec3 p){ vec3 v = p-uEye; float d = length(v); if(uIn > .5){ return mix(c, uCave, (1.-exp(-d*uHaze))*.8); }
  vec3 n = v/max(d, .001); float mist = exp(-max(p.z, 0.)*.16)*.9; float a = 1.-exp(-d*uHaze*(.55+mist)); vec3 air = skyAt(normalize(vec3(n.xy, max(n.z, .02)+.03)), 0.); return mix(c, air, clamp(a, 0., .97)); }
`;
const VOLUME = `uniform highp sampler3D uVol; uniform vec3 uLo, uDim, uSkyC, uEarthC, uDayC, uLeast; uniform float uStep, uTop, uDay, uLamps;
vec3 around(vec3 p, vec3 n){ vec3 q = (p+n*uStep*.62-uLo)/uStep; vec3 t = (q+.5)/uDim; vec4 v = texture(uVol, clamp(t, .5/uDim, 1.-.5/uDim)); v *= v; vec3 e = v.rgb*uTop*uLamps;
  if(uIn > .5) return e*(.86+.14*n.z)+v.a*uDay*uDayC+uLeast*(.75+.25*n.z);
  float edge = max(max(-t.x, t.x-1.), max(-t.y, t.y-1.)); float open = mix(clamp(v.a*1.35, .10, 1.), 1., smoothstep(-.02, .03, max(edge, t.z-1.))); 
  return e*step(edge, 0.)+mix(uEarthC, uSkyC, n.z*.5+.5)*mix(.10, 1., open); }
`;

function noise(n = 256) {                                     // a picture of soft noise that repeats: three scales in red, green and blue
  const D = new Uint8Array(n * n * 4); let seed = 9; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let c = 0; c < 4; c++) {
    const F = new Float32Array(n * n); let amp = 1, lo = 1e9, hi = -1e9;
    for (let g = [4, 8, 16, 32][c]; g <= n / 2; g *= 2, amp *= .58) { const G = Float32Array.from({ length: g * g }, rnd); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * g, v = y / n * g, i = u | 0, j = v | 0, a = u - i, b = v - j, s = a * a * (3 - 2 * a), t = b * b * (3 - 2 * b), k = (p, q) => G[(q % g) * g + p % g]; F[y * n + x] += amp * mix(mix(k(i, j), k(i + 1, j), s), mix(k(i, j + 1), k(i + 1, j + 1), s), t); } }
    for (const v of F) { lo = Math.min(lo, v); hi = Math.max(hi, v); } F.forEach((v, i) => D[i * 4 + c] = (v - lo) / (hi - lo) * 255);
  }
  const T = new THREE.DataTexture(D, n, n); T.wrapS = T.wrapT = THREE.RepeatWrapping; T.magFilter = THREE.LinearFilter; T.minFilter = THREE.LinearMipmapLinearFilter; T.generateMipmaps = true; T.anisotropy = 4; T.needsUpdate = true; return T;
}

const gunzip = async b => new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();

class Solids {                                                 // what a walker meets: triangles in a lattice of one metre
  constructor(q, buf, land) {
    this.land = land; this.n = 0; if (!q) return; const P = new Float32Array(buf, q.v, q.nv * 3), I = new Uint32Array(buf, q.i, q.ni); this.P = P; this.I = I; this.n = q.ni / 3;
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (let i = 0; i < P.length; i += 3) { x0 = Math.min(x0, P[i]); x1 = Math.max(x1, P[i]); y0 = Math.min(y0, P[i + 1]); y1 = Math.max(y1, P[i + 1]); }
    this.x0 = x0; this.y0 = y0; this.w = Math.ceil(x1 - x0) + 1; this.h = Math.ceil(y1 - y0) + 1; const N = new Uint32Array(this.w * this.h + 1), each = f => { for (let t = 0; t < this.n; t++) { const [a, b, c] = [I[t * 3] * 3, I[t * 3 + 1] * 3, I[t * 3 + 2] * 3], X = [P[a], P[b], P[c]], Y = [P[a + 1], P[b + 1], P[c + 1]]; for (let j = Math.floor(Math.min(...Y) - y0); j <= Math.floor(Math.max(...Y) - y0); j++) for (let i = Math.floor(Math.min(...X) - x0); i <= Math.floor(Math.max(...X) - x0); i++) f(j * this.w + i, t); } };
    each(c => N[c + 1]++); for (let i = 1; i < N.length; i++) N[i] += N[i - 1]; this.at = N.slice(); const L = this.list = new Uint32Array(N[N.length - 1]), k = N.slice(); each((c, t) => L[k[c]++] = t); this.seen = new Uint32Array(this.n); this.turn = 0;
  }
  *near(x, y, r) { if (!this.n) return; this.turn++; for (let j = Math.max(0, Math.floor(y - r - this.y0)); j <= Math.min(this.h - 1, Math.floor(y + r - this.y0)); j++) for (let i = Math.max(0, Math.floor(x - r - this.x0)); i <= Math.min(this.w - 1, Math.floor(x + r - this.x0)); i++) { const c = j * this.w + i; for (let k = this.at[c]; k < this.at[c + 1]; k++) { const t = this.list[k]; if (this.seen[t] !== this.turn) { this.seen[t] = this.turn; yield t; } } } }
  earth(x, y) { const L = this.land; if (!L) return -1e9; const u = clamp((x - L.x0) / L.step, 0, L.n - 1.001), v = clamp((y - L.y0) / L.step, 0, L.n - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, z = L.Z, k = j * L.n + i; return mix(mix(z[k], z[k + 1], a), mix(z[k + L.n], z[k + L.n + 1], a), b); }
  floor(x, y, top) {                                           // the highest thing to stand on at or under `top`
    let best = this.earth(x, y); if (best > top) best = best < top + 1.2 ? best : -1e9; const P = this.P, I = this.I;
    for (const t of this.near(x, y, 0)) { const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, c = I[t * 3 + 2] * 3, bx = P[b] - P[a], by = P[b + 1] - P[a + 1], cx = P[c] - P[a], cy = P[c + 1] - P[a + 1], d = bx * cy - by * cx; if (Math.abs(d) < 1e-6) continue; const px = x - P[a], py = y - P[a + 1], u = (px * cy - py * cx) / d, v = (bx * py - by * px) / d; if (u < -1e-4 || v < -1e-4 || u + v > 1.0001) continue; const z = P[a + 2] + u * (P[b + 2] - P[a + 2]) + v * (P[c + 2] - P[a + 2]); if (z <= top && z > best) best = z; }
    return best;
  }
  push(p, z, r) {                                              // moves p out of what a ball of radius r at that height meets, sideways only
    let hit = false; const P = this.P, I = this.I, q = [0, 0, 0];
    for (const t of this.near(p.x, p.y, r)) { closest(p.x, p.y, z, P, I[t * 3] * 3, I[t * 3 + 1] * 3, I[t * 3 + 2] * 3, q); const dx = p.x - q[0], dy = p.y - q[1], dz = z - q[2], d2 = dx * dx + dy * dy + dz * dz; if (d2 >= r * r) continue; const h = Math.hypot(dx, dy), want = Math.sqrt(Math.max(0, r * r - dz * dz)); if (h < 1e-5) continue; const k = (want - h) / h; p.x += dx * k; p.y += dy * k; hit = true; }
    return hit;
  }
}
function closest(x, y, z, P, a, b, c, o) {                     // the point of a triangle nearest to another (Ericson)
  const ax = P[a], ay = P[a + 1], az = P[a + 2], abx = P[b] - ax, aby = P[b + 1] - ay, abz = P[b + 2] - az, acx = P[c] - ax, acy = P[c + 1] - ay, acz = P[c + 2] - az, set = (v, w) => { o[0] = ax + abx * v + acx * w; o[1] = ay + aby * v + acy * w; o[2] = az + abz * v + acz * w; };
  let px = x - ax, py = y - ay, pz = z - az; const d1 = abx * px + aby * py + abz * pz, d2 = acx * px + acy * py + acz * pz; if (d1 <= 0 && d2 <= 0) return set(0, 0);
  px = x - P[b]; py = y - P[b + 1]; pz = z - P[b + 2]; const d3 = abx * px + aby * py + abz * pz, d4 = acx * px + acy * py + acz * pz; if (d3 >= 0 && d4 <= d3) return set(1, 0);
  const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return set(d1 / (d1 - d3), 0);
  px = x - P[c]; py = y - P[c + 1]; pz = z - P[c + 2]; const d5 = abx * px + aby * py + abz * pz, d6 = acx * px + acy * py + acz * pz; if (d6 >= 0 && d5 <= d6) return set(0, 1);
  const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return set(0, d2 / (d2 - d6)); const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { const w = (d4 - d3) / (d4 - d3 + d5 - d6); return set(1 - w, w); }
  const d = 1 / (va + vb + vc); set(vb * d, vc * d);
}

const CSS = `.xp{position:relative;width:100%;height:100%;overflow:hidden;background:#0d1210;color:#efe9da;font:14px/1.4 ui-sans-serif,system-ui,"Segoe UI",sans-serif;touch-action:none;user-select:none;-webkit-user-select:none;outline:none}
.xp canvas{display:block;position:absolute;inset:0;width:100%;height:100%}.xp button{font:inherit;color:inherit;background:rgba(16,22,19,.62);border:1px solid rgba(239,233,218,.20);border-radius:7px;padding:7px 11px;cursor:pointer;backdrop-filter:blur(6px)}
.xp button:hover{background:rgba(42,54,46,.82)}.xp button:focus-visible{outline:2px solid #e2b566;outline-offset:2px}.xp button[aria-pressed=true]{background:#d9a750;color:#1b1710;border-color:#d9a750}
.xp .t{position:absolute;left:18px;top:14px;max-width:min(46ch,60%);text-shadow:0 1px 6px rgba(0,0,0,.75);pointer-events:none}.xp .t b{display:block;font:600 19px/1.25 ui-serif,Georgia,serif;letter-spacing:.01em}.xp .t span{opacity:.9}
.xp .r{position:absolute;right:14px;top:14px;display:flex;flex-direction:column;gap:7px;align-items:flex-end;max-width:44%}.xp .h{display:flex}.xp .h button{border-radius:0;border-left-width:0}.xp .h button:first-child{border-radius:7px 0 0 7px;border-left-width:1px}.xp .h button:last-child{border-radius:0 7px 7px 0}
.xp .v{display:none;flex-direction:column;gap:4px;align-items:stretch;max-height:58vh;overflow:auto;touch-action:pan-y}.xp .v.on{display:flex}.xp .v button{text-align:left}
.xp .d{position:absolute;left:50%;bottom:17%;transform:translateX(-50%);display:none;font-size:16px;padding:10px 18px}.xp .k{position:absolute;left:18px;bottom:14px;max-width:calc(100% - 36px);opacity:.86;text-shadow:0 1px 5px rgba(0,0,0,.8);pointer-events:none;transition:opacity 1s}
.xp .k kbd{font:inherit;border:1px solid rgba(239,233,218,.4);border-radius:4px;padding:0 5px;background:rgba(0,0,0,.3)}.xp .f{position:absolute;inset:0;background:#070a08;opacity:0;pointer-events:none;transition:opacity .22s}
.xp .l{position:absolute;inset:0;display:grid;place-content:center;text-align:center;background:#0d1210;transition:opacity .6s}.xp .l i{display:block;width:220px;height:3px;background:rgba(239,233,218,.16);margin:14px auto 0}.xp .l i u{display:block;height:100%;width:0;background:#d9a750}
.xp .s{position:absolute;left:22px;bottom:26px;width:118px;height:118px;border-radius:50%;background:rgba(16,22,19,.36);border:1px solid rgba(239,233,218,.25);display:none}.xp .s i{position:absolute;left:36px;top:36px;width:46px;height:46px;border-radius:50%;background:rgba(239,233,218,.5)}
.xp.touch .s{display:block}.xp.touch .k{display:none}.xp.bare>*:not(canvas):not(.l){display:none!important}@media(max-width:640px){.xp .t span{display:none}.xp .t b{font-size:16px}.xp button{padding:9px 11px}}`;

export async function open(element, baseUrl, sceneId, options = {}) {
  const base = baseUrl.replace(/\/?$/, '/'), box = document.createElement('div'); box.className = 'xp' + (options.bare ? ' bare' : ''); box.tabIndex = 0;
  box.innerHTML = `<style>${CSS}</style><div class="t"><b></b><span></span></div><button class="d"></button><div class="k"></div><div class="s"><i></i></div><div class="r"><div class="h" role="group" aria-label="Hour of day"></div><button class="nb">Leave a note here</button><button class="fb" aria-pressed="false">Fly</button><button class="vb" aria-expanded="false">Views</button><div class="v"></div></div><div class="f"></div><div class="l" role="status"><div><span>Opening the scene</span><i><u></u></i></div></div>`; element.replaceChildren(box);
  const $ = s => box.querySelector(s), fail = m => { $('.l').style.opacity = 1; $('.l').style.display = 'grid'; $('.l span').textContent = m; throw new Error(m); }; let done = 0, total = 1;
  const get = async (f, kind) => { const r = await fetch(base + f); if (!r.ok) fail(`${f} could not be loaded (${r.status}).`); if (kind) return r.json(); const S = r.body.getReader(), P = []; let n = 0; for (; ;) { const { done: e, value } = await S.read(); if (e) break; P.push(value); n += value.length; done += value.length; $('.l u').style.width = `${Math.min(100, done / total * 100)}%`; } const o = new Uint8Array(n); n = 0; for (const p of P) { o.set(p, n); n += p.length; } return o; };
  const J = await get('scene.json', true), files = {}; for (const r of [J.world, ...Object.values(J.rooms)]) files[r.file] = Math.max(files[r.file] || 0, r.at + r.bytes); for (const g of Object.values(J.sheets)) for (const [f, a, b] of Object.values(g)) files[f] = Math.max(files[f] || 0, a + b); total = Object.values(files).reduce((a, b) => a + b, 0);
  const bins = Object.fromEntries(Object.keys(files).map(f => [f, get(f)])), touch = matchMedia('(pointer:coarse)').matches; if (touch) box.classList.add('touch');

  let G; try { G = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!options.bare }); } catch { fail('This browser has no WebGL, so the scene cannot be drawn here.'); }
  box.prepend(G.domElement); G.toneMapping = THREE.AgXToneMapping; G.shadowMap.enabled = true; G.shadowMap.type = THREE.PCFSoftShadowMap; let ratio = options.bare ? 1 : Math.min(devicePixelRatio || 1, touch ? 1.25 : 1.5); G.setPixelRatio(ratio);
  const cam = new THREE.PerspectiveCamera(62, 1, .06, 900), rough = noise(), U = { uSun: { value: new V3(0, 0, 1) }, uSunC: { value: new V3() }, uZenith: { value: new V3() }, uHorizon: { value: new V3() }, uSkyC: { value: new V3() }, uEarthC: { value: new V3() }, uDayC: { value: new V3() }, uStars: { value: 0 }, uTime: { value: 0 }, uEye: { value: new V3() }, uLamps: { value: 1 }, uPane: { value: 1 }, uNoise: { value: rough } };

  // ---- sheets ----
  const sheets = {}, anis = Math.min(8, G.capabilities.getMaxAnisotropy()), picture = async ([f, a, n, type], srgb) => { const b = await bins[f], im = await createImageBitmap(new Blob([b.subarray(a, a + n)], { type }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), T = new THREE.Texture(im); T.flipY = false; T.wrapS = T.wrapT = THREE.RepeatWrapping; T.anisotropy = anis; if (srgb) T.colorSpace = THREE.SRGBColorSpace; T.needsUpdate = true; return T; };
  await Promise.all(Object.entries(J.sheets).map(async ([k, g]) => { sheets[k] = { c: await picture(g.c, true), n: await picture(g.n), g: g.g && await picture(g.g, true) }; }));

  function patch(m, own, more = {}) {
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, U, own); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform float uTime;`).replace('#include <project_vertex>', `${more.sway ? `{ vec4 q0 = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n q0 = instanceMatrix*q0;\n#endif\n q0 = modelMatrix*q0; float a = (transformed.z+1.)*.5; transformed.xy += a*a*${more.sway}*vec2(sin(uTime*1.3+q0.x*.7+q0.y*.3), cos(uTime*1.1+q0.y*.8)); }` : ''}\n#include <project_vertex>\n{ vec4 q = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n q = instanceMatrix*q;\n#endif\n vW = (modelMatrix*q).xyz; }`);
      let f = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW; uniform float uPane; uniform sampler2D uNoise;\n${SKY}${HAZE}${VOLUME}\nvec3 wN; float gR; ${more.head || ''}`)
        .replace('#include <lights_fragment_begin>', `wN = inverseTransformDirection(normal, viewMatrix);\n#include <lights_fragment_begin>\nirradiance += around(vW, wN);`)
        .replace('#include <fog_fragment>', '').replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.rgb = hazed(gl_FragColor.rgb, vW);');
      if (more.dull) f = f.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.specularColor *= '+more.dull+'; material.specularF90 = '+more.dull+'*.7;'); if (more.map) f = f.replace('#include <map_fragment>', more.map); if (more.normal) f = f.replace('#include <normal_fragment_maps>', more.normal); if (more.rough) f = f.replace('#include <roughnessmap_fragment>', more.rough); if (more.glow) f = f.replace('#include <emissivemap_fragment>', more.glow); s.fragmentShader = f;
    }; m.customProgramCacheKey = () => JSON.stringify([more, own.uIn.value]); return m;
  }
  const NORMAL = `{ vec3 q = texture2D(normalMap, vNormalMapUv).xyz; vec2 e = q.xy*2.-1.; normal = normalize(tbn*vec3(e*normalScale, sqrt(max(.04, 1.-dot(e, e))))); }`, LEAFY = NORMAL.replace('normal = normalize(', 'normal = faceDirection*normalize(');
  const materials = own => J.materials.map(k => {
    const s = sheets[k.sheet], leafy = k.sheet === 'explorer\\leaves', m = new THREE.MeshStandardMaterial({ vertexColors: true, map: s ? s.c : null, normalMap: s ? s.n : null, side: k.two ? THREE.DoubleSide : THREE.FrontSide, shadowSide: k.two ? THREE.DoubleSide : THREE.FrontSide, metalness: 0, roughness: 1, color: s ? 0xffffff : 0x8a8272 }); if (k.cut) m.alphaTest = leafy ? .42 : .5; if (k.glow && s && s.g) { m.emissiveMap = s.g; m.emissive.set(0xffffff); }
    const r0 = clamp(1.02 - .16 * Math.log2(Math.max(k.gloss, 8) / 8) - .10 * k.spec, .30, .98).toFixed(3);
    return patch(m, own, { normal: s ? (leafy ? LEAFY : NORMAL) : '', rough: s ? `float roughnessFactor = clamp(${r0}*(.30+.78*texture2D(normalMap, vNormalMapUv).z), .27, 1.);` : '', glow: m.emissiveMap ? `totalEmissiveRadiance = texture2D(emissiveMap, vEmissiveMapUv).rgb*1.9*uPane;` : '', sway: leafy ? '.035' : '', dull: leafy ? '.25' : clamp(.30 + .7 * k.spec, .3, 1).toFixed(2) });
  });

  // ---- one space: the outside or a room ----
  const spaces = {};
  async function space(name) {
    if (spaces[name]) return spaces[name]; return spaces[name] = (async () => {
      const J0 = name === 'world' ? J.world : J.rooms[name], inside = name !== 'world', raw = await bins[J0.file], buf = await gunzip(raw.subarray(J0.at, J0.at + J0.bytes)), S = new THREE.Scene(), Q = { name, J: J0, S, inside, flames: [], src: J0.lights.map(l => ({ ...l, p: new V3(...l.at), seed: Math.random() * 99 })) }, vol = J0.volume;
      let T3; if (vol) { T3 = new THREE.Data3DTexture(new Uint8Array(buf, vol.at, vol.n[0] * vol.n[1] * vol.n[2] * 4), ...vol.n); T3.format = THREE.RGBAFormat; T3.minFilter = T3.magFilter = THREE.LinearFilter; T3.unpackAlignment = 1; } else { T3 = new THREE.Data3DTexture(new Uint8Array([0, 0, 0, inside ? 90 : 255]), 1, 1, 1); } T3.needsUpdate = true;
      const fog = J0.fog, own = Q.own = { uVol: { value: T3 }, uLo: { value: new V3(...(vol ? vol.lo : [0, 0, 0])) }, uDim: { value: new V3(...(vol ? vol.n : [1, 1, 1])) }, uStep: { value: vol ? vol.step : 1 }, uTop: { value: vol ? vol.top[0] : 0 }, uDay: { value: vol ? vol.top[1] : 0 }, uIn: { value: inside ? 1 : 0 }, uHaze: { value: inside ? (fog ? 1.2 / Math.max(fog.far, 10) * (fog.most || .35) : .004) : .004 }, uCave: { value: new V3(...(fog && fog.colour || [.05, .055, .05])).multiplyScalar(.55) }, uLeast: { value: new V3(...(J0.ambient ? J0.ambient.sides : [.050, .048, .044])).multiplyScalar(J0.ambient ? .85 : 1) } };
      const M = Q.M = materials(own), V = { p: 0, n: 8, c: 12, u: 16 };
      for (const r of J0.meshes) {
        const g = new THREE.BufferGeometry(), ab = (T, o) => new THREE.InterleavedBuffer(new T(buf, r.v, r.nv * 24 / T.BYTES_PER_ELEMENT), 24 / T.BYTES_PER_ELEMENT), i16 = ab(Int16Array), i8 = ab(Int8Array), u8 = ab(Uint8Array), f32 = ab(Float32Array);
        g.setAttribute('position', new THREE.InterleavedBufferAttribute(i16, 3, 0, true)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(i8, 3, 8, true)); g.setAttribute('color', new THREE.InterleavedBufferAttribute(u8, 3, 12, true)); g.setAttribute('uv', new THREE.InterleavedBufferAttribute(f32, 2, 4)); g.setIndex(new THREE.BufferAttribute(r.w ? new Uint32Array(buf, r.i, r.ni) : new Uint16Array(buf, r.i, r.ni), 1)); g.boundingSphere = new THREE.Sphere(new V3(), 1.733); g.boundingBox = new THREE.Box3(new V3(-1, -1, -1), new V3(1, 1, 1));
        const k = new THREE.Matrix4().makeScale(r.s, r.s, r.s).setPosition(...r.c); let o;
        if (r.x !== undefined) { const X = new Float32Array(buf, r.x, r.nx * 12), m = new THREE.Matrix4(); o = new THREE.InstancedMesh(g, M[r.m], r.nx); for (let i = 0; i < r.nx; i++) { const a = X.subarray(i * 12, i * 12 + 12); m.set(...a, 0, 0, 0, 1).multiply(k); o.setMatrixAt(i, m); } o.computeBoundingSphere(); } else { o = new THREE.Mesh(g, M[r.m]); o.applyMatrix4(k); }
        o.matrixAutoUpdate = false; o.updateMatrix(); o.castShadow = J.materials[r.m].sheet !== 'explorer\\leaves' || r.nx === undefined || r.nx < 260; o.receiveShadow = true; S.add(o); if (r.nx > 400) (Q.grass ||= []).push(o);
      }
      if (J0.land) S.add(landMesh(Q, J0.land, buf, own)); Q.solid = new Solids(J0.solid, buf, J0.land && { ...J0.land, Z: new Float32Array(buf, J0.land.z, J0.land.n ** 2) });
      if (!inside) { const d = new THREE.Mesh(new THREE.SphereGeometry(800, 40, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: U, vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix*viewMatrix*vec4(position+cameraPosition, 1.); gl_Position.z = gl_Position.w*.99999; }', fragmentShader: `varying vec3 d; ${SKY} void main(){ vec3 n = normalize(d); vec3 c = skyAt(normalize(vec3(n.xy, max(n.z, .02))), 1.); if(n.z > 0.) c += disc(n); c = rim(c, n); gl_FragColor = vec4(c, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); d.frustumCulled = false; d.renderOrder = -1; S.add(d); const s = Q.sun = new THREE.DirectionalLight(0xffffff, 1); s.castShadow = true; s.shadow.mapSize.set(touch ? 2048 : 4096, touch ? 2048 : 4096); s.shadow.bias = -.0004; s.shadow.normalBias = .035; s.shadow.radius = 2.2; s.shadow.autoUpdate = false; const w = s.shadow.camera; w.near = 1; w.far = 420; S.add(s, s.target); }
      Q.waters = (J0.water || []).map(w => waterMesh(Q, w, own)); Q.waters.forEach(w => S.add(w)); fires(Q); Q.slots = Array.from({ length: LIVE }, (_, i) => { const l = new THREE.PointLight(0xffffff, 0, 5, 2); if (inside && i < SHADOWED) { l.castShadow = true; l.shadow.mapSize.set(512, 512); l.shadow.camera.near = .12; l.shadow.bias = -.004; l.shadow.normalBias = .03; l.shadow.radius = 3; l.shadow.autoUpdate = false; } S.add(l); return { l, src: null, w: 0 }; });
      return Q;
    })();
  }

  function landMesh(Q, L, buf, own) {
    const n = L.n, Z = new Float32Array(buf, L.z, n * n), K = new Uint8Array(buf, L.paint, n * n * 2), P = new Float32Array(n * n * 3), N = new Float32Array(n * n * 3), C = new Float32Array(n * n * 3), I = new Uint32Array((n - 1) ** 2 * 6); let k = 0;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * n + i, z = (x, y) => Z[clamp(y, 0, n - 1) * n + clamp(x, 0, n - 1)], dx = (z(i + 1, j) - z(i - 1, j)) / 2 / L.step, dy = (z(i, j + 1) - z(i, j - 1)) / 2 / L.step, d = Math.hypot(dx, dy, 1); P.set([L.x0 + i * L.step, L.y0 + j * L.step, Z[a]], a * 3); N.set([-dx / d, -dy / d, 1 / d], a * 3); C.set([K[a * 2] / 255, K[a * 2 + 1] / 255, 0], a * 3); if (i < n - 1 && j < n - 1) { I.set([a, a + 1, a + n + 1, a, a + n + 1, a + n], k); k += 6; } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('paint', new THREE.BufferAttribute(C, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); const H = new Uint16Array(n * n); Z.forEach((z, i) => H[i] = THREE.DataUtils.toHalfFloat(z)); const T = Q.deep = new THREE.DataTexture(H, n, n, THREE.RedFormat, THREE.HalfFloatType); T.magFilter = T.minFilter = THREE.LinearFilter; T.needsUpdate = true;
    const ft = L.foot, FT = new THREE.DataTexture(ft ? new Uint8Array(buf, ft.at, ft.n * ft.n * 2) : new Uint8Array(2), ft ? ft.n : 1, ft ? ft.n : 1, THREE.RGFormat); FT.magFilter = THREE.LinearFilter; FT.minFilter = THREE.LinearMipmapLinearFilter; FT.generateMipmaps = true; FT.needsUpdate = true;
    const m = patch(new THREE.MeshStandardMaterial({ roughness: 1 }), { ...own, uFoot: { value: FT }, uHalf: { value: ft ? ft.half : 1 } }, {
      head: `varying vec3 vPaint; float gH; uniform sampler2D uFoot; uniform float uHalf; vec4 n4(vec2 p){ return texture2D(uNoise, p); }`, map: `vec4 a4 = n4(vW.xy*.035), b4 = n4(vW.yx*.21+.3), c4 = n4(vW.xy*.93); vec2 f2 = texture2D(uFoot, clamp((vW.xy+uHalf)/(2.*uHalf), 0., 1.)).rg*step(max(abs(vW.x), abs(vW.y)), uHalf); float gn = vPaint.r+(b4.g-.5)*.75+(c4.r-.5)*.35; float g = max(smoothstep(.18, .72, gn*(max(abs(vW.x), abs(vW.y)) < uHalf*.96 ? .72 : 1.)), f2.g*.92), w = clamp(vPaint.g+(b4.r-.5)*.3, 0., 1.);
        vec3 earth = mix(vec3(.105, .074, .044), vec3(.215, .160, .098), b4.b*.6+c4.g*.5)*(.72+.5*a4.r); vec3 grass = mix(vec3(.062, .080, .024), vec3(.168, .176, .062), c4.b*.7+b4.r*.45)*(.70+.6*a4.g); grass = mix(grass, vec3(.19, .15, .07), smoothstep(.62, .9, a4.b)*.5); diffuseColor.rgb = mix(mix(earth, grass, g), mix(earth, vec3(.05, .042, .028), .75), w*(1.-g*.4)); diffuseColor.rgb *= 1.-.58*f2.r; vec4 e4 = n4(vW.xy*2.7), h4 = n4(vW.yx*1.7+.4); diffuseColor.rgb *= .60+.80*mix(e4.g, e4.b, .5); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30, .26, .20)*(.6+.6*e4.r), smoothstep(.70, .76, h4.a)*(1.-g)*.75); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb*.45, smoothstep(.74, .80, n4(vW.xy*1.13+.7).a)*(1.-g)*.6); gH = c4.g*.6+b4.b*.6+g*c4.b*.8;`,
      rough: `float roughnessFactor = mix(.97, .42, w*(1.-.5*c4.r));`, normal: `{ float s = .52; vec2 e = 1.4/vec2(256.)/.93; vec2 q = vW.xy; vec2 d = vec2(n4((q+vec2(e.x, 0.)).xy*.93).g-n4(q*.93).g, n4((q+vec2(0., e.y))*.93).g-n4(q*.93).g)*s*1.3; vec2 d2 = vec2(n4((q.yx+vec2(0., .03))*.21+.3).b-b4.b, n4((q.yx+vec2(.03, 0.))*.21+.3).b-b4.b)*1.1; vec3 wn = inverseTransformDirection(normal, viewMatrix); wn = normalize(wn-vec3((d+d2)*(1.-.6*w), 0.)); normal = normalize((viewMatrix*vec4(wn, 0.)).xyz); }`
    }), was = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { was(s, r); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 paint; varying vec3 vPaint;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPaint = paint;'); };
    const o = new THREE.Mesh(g, m); o.receiveShadow = true; o.castShadow = true; o.frustumCulled = false; return o;
  }

  let mirror; const flat = { uRef: { value: null }, uRefOn: { value: 0 }, uSize: { value: new THREE.Vector2(1, 1) } };
  function waterMesh(Q, w, own) {
    const g = new THREE.BufferGeometry(), n = w.v.length / 2, P = new Float32Array(n * 3); for (let i = 0; i < n; i++) P.set([w.v[i * 2], w.v[i * 2 + 1], w.z], i * 3); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); let I = w.i; { const [a, b, c] = I, s = (P[b * 3] - P[a * 3]) * (P[c * 3 + 1] - P[a * 3 + 1]) - (P[b * 3 + 1] - P[a * 3 + 1]) * (P[c * 3] - P[a * 3]); if (s < 0) I = I.slice().reverse(); } g.setIndex(I); const L = Q.J.land;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...U, ...own, ...flat, uC: { value: new V3(...w.colour) }, uDeep: { value: Q.deep || null }, uLand: { value: new THREE.Vector4(L ? L.x0 : 0, L ? L.y0 : 0, L ? 1 / (L.step * L.n) : 0, w.z) }, uStill: { value: w.kind === 'marsh' ? 1 : .45 }, uHas: { value: L ? 1 : 0 } },
      vertexShader: 'varying vec3 vW; void main(){ vW = position; gl_Position = projectionMatrix*viewMatrix*vec4(position, 1.); }', fragmentShader: `varying vec3 vW; uniform sampler2D uNoise, uDeep, uRef; uniform vec4 uLand; uniform vec3 uC; uniform vec2 uSize; uniform float uStill, uHas, uRefOn; ${SKY}${HAZE}${VOLUME}
        void main(){ vec3 v = normalize(uEye-vW); float dist = length(uEye-vW); float depth = uHas > .5 ? uLand.w-texture2D(uDeep, (vW.xy-uLand.xy)*uLand.z).r : 1.; vec2 a = texture2D(uNoise, vW.xy*.11+uTime*vec2(.006, .004)).rg-.5, b = texture2D(uNoise, vW.yx*.37-uTime*vec2(.011, .007)).gb-.5; vec3 n = normalize(vec3((a*.34+b*.24)*uStill/(1.+dist*.010), 1.));
          float f = .025+.975*pow(1.-max(dot(n, v), 0.), 5.); vec3 r = reflect(-v, n); r.z = abs(r.z); vec3 env; if(uIn > .5) env = around(vW+r*1.5, r)*.30; else { env = skyAt(r, .8); if(uRefOn > .5){ vec4 q = texture2D(uRef, vec2(gl_FragCoord.x, uSize.y-gl_FragCoord.y)/uSize+n.xy*vec2(.10, .22)*min(1., 6./dist+.3)); env = mix(env, q.rgb, q.a); } }
          vec3 lit = around(vW, vec3(0., 0., 1.))*.32+(uIn > .5 ? vec3(0.) : uSunC*max(uSun.z, 0.)*.10); vec3 body = uC*lit; float murk = 1.-exp(-max(depth, 0.)*(1.5+1.2*uStill)); vec3 c = mix(body, env, f); if(uIn < .5) c += uSunC*pow(max(dot(r, uSun), 0.), 420.)*1.6; float al = clamp(max(mix(.22, .96, murk), f), 0., 1.)*smoothstep(.0, .26, depth+(a.x+b.y)*.10); gl_FragColor = vec4(hazed(c, vW), al);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` });
    const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 2; o.userData = w; return o;
  }
  function reflect(Q) {                                          // the scene seen from under the water, once for the largest sheet of it
    const w = Q.waters.find(w => w.userData.kind === 'marsh') || Q.waters[0]; flat.uRefOn.value = 0; if (Q.inside || !w || !mirrored || cam.position.z < w.userData.z + .05) return; const z = w.userData.z, W = Math.max(2, G.domElement.width >> 1), H = Math.max(2, G.domElement.height >> 1); if (!mirror || mirror.width !== W || mirror.height !== H) { mirror && mirror.dispose(); mirror = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: options.bare ? 4 : 0 }); }
    const c = reflect.c || (reflect.c = new THREE.PerspectiveCamera()); c.copy(cam); c.matrixAutoUpdate = false; const F = new THREE.Matrix4().set(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 2 * z, 0, 0, 0, 1); c.matrixWorld.multiplyMatrices(F, cam.matrixWorld).multiply(new THREE.Matrix4().makeScale(1, -1, 1)); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.matrixWorldAutoUpdate = false; c.position.set(cam.position.x, cam.position.y, 2 * z - cam.position.z);
    [...Q.waters, ...Q.grass || []].forEach(w => w.visible = false); G.clippingPlanes = [new THREE.Plane(new V3(0, 0, 1), -z + .04)]; const e = U.uEye.value.clone(), t = G.toneMapping; U.uEye.value.copy(c.position); G.toneMapping = THREE.NoToneMapping; G.setRenderTarget(mirror); G.setClearColor(0, 0); G.clear(); G.render(Q.S, c); G.setRenderTarget(null); G.clippingPlanes = []; G.toneMapping = t; U.uEye.value.copy(e); [...Q.waters, ...Q.grass || []].forEach(w => w.visible = true); flat.uRef.value = mirror.texture; flat.uSize.value.set(G.domElement.width, G.domElement.height); flat.uRefOn.value = 1;
  }

  function fires(Q) {                                            // flames, their halo and smoke: cards that turn to the eye, drawn by arithmetic
    const make = (rows, vs, fs, add) => { if (!rows.length) return; const g = new THREE.InstancedBufferGeometry(); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setAttribute('a', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(0, 4))), 4)); g.setAttribute('b', new THREE.InstancedBufferAttribute(new Float32Array(rows.flatMap(r => r.slice(4, 8))), 4)); g.instanceCount = rows.length; const o = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { ...U, ...Q.own }, vertexShader: `attribute vec4 a, b; varying vec2 p; varying vec4 vb; varying vec3 vW; uniform float uTime; uniform vec3 uEye; void main(){ p = position.xy; vb = b; ${vs} gl_Position = projectionMatrix*viewMatrix*vec4(vW, 1.); }`, fragmentShader: `varying vec2 p; varying vec4 vb; varying vec3 vW; uniform float uLamps; ${SKY}${HAZE} void main(){ ${fs} \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); o.frustumCulled = false; o.renderOrder = 4; Q.S.add(o); };
    const lit = Q.J.fires.filter(f => f.kind !== 'smoke'), s = () => Math.random() * 50, side = 'vec3 f = uEye-a.xyz; vec3 r = normalize(vec3(-f.y, f.x, 0.));';
    make(lit.filter(f => f.high > .02).flatMap(f => { const k = f.kind === 'candle' ? 1 : f.width > .7 ? 3 : 2; return Array.from({ length: k }, (_, i) => [f.at[0] + (i ? (i - 1.5) * .3 * f.width : 0), f.at[1] + (i ? .12 * f.width * (i === 1 ? 1 : -1) : 0), f.at[2] + .01, f.kind === 'candle' ? .032 : f.width * (i ? .26 : .38), f.kind === 'candle' ? .085 : f.high * (i ? .72 : 1), s(), f.kind === 'candle' ? 0 : 1, 0]); }), `${side} vW = a.xyz+r*p.x*a.w+vec3(0., 0., p.y*b.x);`, `float t = uTime*(vb.z > .5 ? 1.7 : .8)+vb.y; vec2 q = p; q.x += (fbm(vec2(p.x*1.2+vb.y, p.y*2.2-t))-.5)*p.y*1.1*(vb.z*.8+.2); float w = vb.z > .5 ? (1.-p.y)*.78*pow(p.y+.08, .28)*(.62+.75*fbm(vec2(p.x*2.2+vb.y, p.y*2.6-t*1.4))) : .62*sqrt(max(p.y, 0.))*(1.-p.y)*1.7; float d = smoothstep(w, w*.25, abs(q.x))*smoothstep(0., .06, p.y); vec3 c = mix(vec3(1.9, .42, .06), vec3(3.4, 1.9, .55), smoothstep(.75, .0, abs(q.x)/max(w, .01)*.8+p.y*.55)); gl_FragColor = vec4(c*d*1.25, 1.);`, true);
    make(lit.map(f => { const big = f.high > .3 || f.width > .4; return [f.at[0], f.at[1], f.at[2] + (f.high || .1) * .4, big ? .95 : .30, f.kind === 'lantern' ? .5 : .9, s(), big ? 1 : 0, 0]; }), `${side} vec3 n = normalize(f); vec3 u = cross(n, r); vW = a.xyz+n*.12+(r*p.x+u*(p.y*2.-1.))*a.w; p.y = p.y*2.-1.;`, `float d = max(0., 1.-length(p)); gl_FragColor = vec4(vec3(1., .52, .20)*d*d*d*d*vb.x*.30*(.92+.08*sin(uTime*7.+vb.y))*uLamps, 1.);`, true);
    make(Q.J.fires.filter(f => f.kind === 'smoke').flatMap(f => Array.from({ length: 9 }, (_, i) => [...f.at, .5, i / 9, s(), 0, 0])), `${side} float t = fract(uTime*.045+b.x); vb.x = t; vW = a.xyz+r*p.x*(.22+t*1.5)+vec3(t*t*2.6, t*t*1.1, t*5.5+(p.y-.5)*2.*(.22+t*1.5)); p.y = p.y*2.-1.;`, `float d = smoothstep(1., .1, length(p)); float n = fbm(p*1.6+vb.y); vec3 c = (uHorizon*.8+uZenith*.4+uSunC*.05); gl_FragColor = vec4(c, d*n*.34*smoothstep(0., .12, vb.x)*(1.-vb.x));`, false);
  }

  // ---- the eye: opens in the dark and closes in the light, by the middle brightness of what is seen ----
  let eye = 1, wide = 1, asking = false; const small = new THREE.WebGLRenderTarget(48, 27, { type: THREE.FloatType }), dots = new Float32Array(48 * 27 * 4);
  function judge() { let a = 0, n = 0; for (let i = 0; i < dots.length; i += 4) { const l = dots[i] * .21 + dots[i + 1] * .72 + dots[i + 2] * .07; if (l === l) { a += Math.log(clamp(l, .002, 3)); n++; } } const l = Math.exp(a / Math.max(n, 1)), base = here.inside ? 1.32 : H.exposure, want = here.inside ? .095 : hour === 'night' ? .055 : hour === 'dusk' ? .16 : .22; wide = clamp(Math.pow(want / (l * base), .72), here.inside ? .7 : .75, here.inside ? 3.6 : 1.7); }
  function look(now) { if (asking && !now) return; const t = G.toneMapping, a = flat.uRefOn.value; flat.uRefOn.value = 0; G.toneMapping = THREE.NoToneMapping; G.setRenderTarget(small); G.render(here.S, cam); G.setRenderTarget(null); G.toneMapping = t; flat.uRefOn.value = a; if (now) { G.readRenderTargetPixels(small, 0, 0, 48, 27, dots); judge(); eye = wide; applyHour(); } else { asking = true; G.readRenderTargetPixelsAsync(small, 0, 0, 48, 27, dots).then(() => { asking = false; if (!closed) judge(); }, () => { asking = false; }); } }

  // ---- the hour ----
  let hour = hourOf(J.hour), H = { ...HOURS[hour] }, from = null, turn = 1, mirrored = !touch; const lerpH = (a, b, t) => Object.fromEntries(Object.keys(b).map(k => [k, Array.isArray(b[k]) ? b[k].map((v, i) => mix(a[k][i], v, t)) : typeof b[k] === 'number' ? mix(a[k], b[k], t) : b[k]]));
  function applyHour() {
    U.uSun.value.set(...H.sun).normalize(); U.uSunC.value.set(...H.sunC); U.uZenith.value.set(...H.zenith); U.uHorizon.value.set(...H.horizon); U.uSkyC.value.set(...H.sky); U.uEarthC.value.set(...H.earth); U.uDayC.value.set(...H.dayC).multiplyScalar(H.day); U.uStars.value = H.stars; U.uLamps.value = here && here.inside ? 1 : H.lamps; U.uPane.value = here && here.inside ? .95 : H.pane; G.toneMappingExposure = (here && here.inside ? 1.32 : H.exposure)*eye; if (here && !here.inside) { here.own.uHaze.value = H.haze; const s = here.sun, c = Math.max(...H.sunC); s.color.setRGB(...H.sunC.map(v => v / c)); s.intensity = c; shade(true); }
  }
  function setHour(h, now) { hour = h; from = H; turn = now ? 1 : 0; if (now) H = { ...HOURS[h] }; applyHour(); [...$('.h').children].forEach(b => b.setAttribute('aria-pressed', b.dataset.h === h)); }
  let shadeAt = new V3(1e9, 0, 0);
  function shade(force) { const s = here && here.sun; if (!s) return; const half = options.bare ? Math.min(75, J.radius + 6) : 42; if (!force && shadeAt.distanceTo(cam.position) < 9) return; shadeAt.copy(cam.position); const c = options.bare ? new V3(0, 0, cam.position.z - 4) : cam.position.clone().add(new V3(...ahead()).multiplyScalar(14)); s.target.position.copy(c); s.position.copy(c).addScaledVector(U.uSun.value, 200); const w = s.shadow.camera; w.left = w.bottom = -half; w.right = w.top = half; w.updateProjectionMatrix(); s.target.updateMatrixWorld(); s.updateMatrixWorld(); s.shadow.needsUpdate = true; }

  // ---- the visitor ----
  let here = null, room = 'world', yaw = 0, pitch = 0, flying = false, vz = 0, onFloor = true, last = 0, closed = false, busy = false; const at = new V3(), safe = new V3(), keys = new Set(), stick = { x: 0, y: 0 };
  const ahead = () => [-Math.sin(yaw) * Math.cos(pitch), Math.cos(yaw) * Math.cos(pitch), Math.sin(pitch)];
  function aim() { cam.position.set(at.x, at.y, at.z + EYE); cam.quaternion.setFromAxisAngle(new V3(0, 0, 1), yaw).multiply(new THREE.Quaternion().setFromAxisAngle(new V3(1, 0, 0), Math.PI / 2 + pitch)); cam.updateMatrixWorld(); U.uEye.value.copy(cam.position); }
  function under(x, y, z) { let b = -1e9; for (const [a, c] of [[0, 0], [.16, 0], [-.16, 0], [0, .16], [0, -.16]]) b = Math.max(b, here.solid.floor(x + a, y + c, z)); return b; }
  function walk(dt) {
    const f = (keys.has('KeyW') || keys.has('ArrowUp') ? 1 : 0) - (keys.has('KeyS') || keys.has('ArrowDown') ? 1 : 0) - stick.y, s = (keys.has('KeyD') || keys.has('ArrowRight') ? 1 : 0) - (keys.has('KeyA') || keys.has('ArrowLeft') ? 1 : 0) + stick.x, n = Math.hypot(f, s), fast = keys.has('ShiftLeft') || keys.has('ShiftRight');
    if (flying) { const v = (fast ? 22 : 9) * dt / Math.max(1, n), d = ahead(); at.x += (d[0] * f + Math.cos(yaw) * s) * v; at.y += (d[1] * f + Math.sin(yaw) * s) * v; at.z += d[2] * f * v + ((keys.has('Space') || keys.has('KeyE') ? 1 : 0) - (keys.has('KeyQ') ? 1 : 0)) * (fast ? 14 : 6) * dt; at.z = Math.max(at.z, here.solid.earth(at.x, at.y) - 1.2); return; }
    const v = (fast ? 5.4 : 2.7) * Math.min(1, n) / Math.max(n, 1e-6), steps = Math.max(1, Math.ceil(dt / .012)), h = dt / steps, wet = here.waters.find(w => w.userData.kind === 'marsh' || w.userData.kind === 'cave');
    for (let i = 0; i < steps; i++) {
      at.x += (-Math.sin(yaw) * f + Math.cos(yaw) * s) * v * h; at.y += (Math.cos(yaw) * f + Math.sin(yaw) * s) * v * h; for (let k = 0; k < 3; k++) { let hit = false; for (const z of [.76, 1.15, 1.5]) hit = here.solid.push(at, at.z + z, R) || hit; if (!hit) break; }
      let z = under(at.x, at.y, at.z + STEP); if (wet) {
        const surface = wet.userData.z - 1.15;
        if (here.J.dive && at.z <= surface + .04 && z < surface) {
          // Q dives. Release to float, without pulling the eye through a submerged lintel.
          const up = !keys.has('KeyQ');
          const next = clamp(at.z + (up ? 2.6 : -2.9) * h, z, surface);
          if (!up || under(at.x, at.y, next + EYE + .10) < at.z + EYE) at.z = next;
          vz = 0; onFloor = false;
          continue;
        }
        z = Math.max(z, surface);
      }
      vz -= 16 * h; if (onFloor && z > at.z - STEP && vz <= 0) { at.z += clamp(z - at.z, -5 * h, 5 * h); vz = 0; if (Math.abs(z - at.z) < .02) at.z = z; } else { at.z += vz * h; onFloor = false; if (at.z <= z) { at.z = z; vz = 0; onFloor = true; } }
    }
    if (onFloor && at.distanceTo(safe) > .5) safe.copy(at); if (at.z < safe.z - 25) { at.copy(safe); vz = 0; onFloor = true; }
  }
  async function enter(name, p, y, t = 0, instantly) {
    if (busy) return; busy = true; try { const F = $('.f'); if (!instantly) { F.style.opacity = 1; await new Promise(r => setTimeout(r, 230)); } here = await space(name); room = name; at.set(...p); yaw = y; pitch = t; vz = 0; onFloor = true; if (!flying) { const z = under(at.x, at.y, at.z + .6); if (z > at.z - 1.5) at.z = z; } safe.copy(at); aim(); applyHour(); settle(); if (!instantly) requestAnimationFrame(() => requestAnimationFrame(() => F.style.opacity = 0)); } finally { busy = false; }
  }
  const doorsHere = () => here.J.doors || [];
  function doorAhead() { let best = null, b = 3; const d = ahead(); for (const q of doorsHere()) { const x = q.at[0] - at.x, y = q.at[1] - at.y, l = Math.hypot(x, y); if (Math.abs(q.at[2] - at.z) > (l < 1.6 ? 3.4 : 1.6) || l > 2.8) continue; const c = (x * d[0] + y * d[1]) / Math.max(l, .01); if (c > .35 || l < .8) if (l - c < b) { b = l - c; best = q; } } return best; }
  function beyond(d) { const list = d.to === 'world' ? J.world.doors : J.rooms[d.to].doors; return list.find(q => q.slot === (d.theirs || d.slot) && (d.to !== 'world' || q.to === room)) || list[0]; }
  async function through(d) { if (!d || busy) return false; const o = beyond(d); await enter(d.to, o.arrive, o.face, 0, options.bare); return true; }

  // ---- lamps: the nearest are real, the rest reach the walls through the light volume ----
  function choose(now) {
    const S = here.slots, k = here.inside ? 1 : H.lamps, dayK = H.day; let need = here.src.map(s => ({ s, v: s.strength * (s.kind === 'day' ? dayK : 1) / (4 + s.p.distanceToSquared(cam.position)) })).filter(q => q.v > .001).sort((a, b) => b.v - a.v).slice(0, LIVE).map(q => q.s); for (const q of S) q.keep = q.src && need.includes(q.src); need = need.filter(s => !S.some(q => q.src === s)); need.sort((a, b) => (b.shadow - a.shadow) || b.strength - a.strength);
    for (const q of S) if (!q.keep && (now || q.w < .02)) { q.src = need.shift() || null; q.w = now && q.src ? 1 : 0; q.keep = !!q.src; if (q.src) { q.l.position.copy(q.src.p); q.l.color.setRGB(...q.src.colour); q.l.distance = q.src.reach; q.l.updateMatrixWorld(); if (q.l.castShadow) q.l.shadow.needsUpdate = true; } }
  }
  function burn(dt) {
    // A carried light in an otherwise unlit room. Reuse the first shadow slot.
    if (here.J.visitorLight && !here.src.length) {
      const l = here.slots[0].l;
      l.position.set(-.28, -.22, -.12).applyQuaternion(cam.quaternion).add(cam.position);
      l.color.setRGB(1, .64, .37);
      l.distance = 12;
      l.intensity = 13;
      l.shadow.needsUpdate = true;
      return;
    }
    const t = U.uTime.value; for (const q of here.slots) { q.w = clamp(q.w + (q.keep ? dt : -dt) * 2.5, 0, 1); if (!q.src) { q.l.intensity = 0; continue; } const s = q.src, f = s.flicker * (Math.sin(t * 9.1 + s.seed) * .4 + Math.sin(t * 15.7 + s.seed * 2) * .3 + Math.sin(t * 4.3 + s.seed * 3) * .3); q.l.intensity = s.strength * q.w * (1 + f) * (s.kind === 'day' ? H.day : here.inside ? 1 : H.lamps); if (s.kind === 'day') q.l.color.setRGB(...s.colour.map((c, i) => c * H.dayC[i])); } }
  function settle() { choose(true); burn(0); shade(false); look(true); }

  // ---- drawing ----
  const size = () => { const w = box.clientWidth || 1, h = box.clientHeight || 1; G.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }; const watch = new ResizeObserver(() => { size(); }); watch.observe(box); size();
  let gaze = 0, slow = 0, frames = 0, tick = 0, door = null, seenDoor = null; function draw() { shade(false); reflect(here); G.render(here.S, cam); }
  function frame(now) {
    if (closed) return; requestAnimationFrame(frame); const dt = Math.min(.1, (now - last) / 1000 || 0); last = now; if (!here || busy) return; U.uTime.value += dt; if (turn < 1) { turn = Math.min(1, turn + dt / 1.4); H = lerpH(from, HOURS[hour], turn * turn * (3 - 2 * turn)); applyHour(); }
    walk(dt); aim(); eye = Math.exp(mix(Math.log(eye), Math.log(wide), Math.min(1, dt * 2.2))); G.toneMappingExposure = (here.inside ? 1.32 : H.exposure) * eye; if ((gaze += dt) > .7) { gaze = 0; look(false); } if ((tick += dt) > .2) { tick = 0; choose(false); door = flying ? null : doorAhead(); if (door !== seenDoor) { seenDoor = door; const b = $('.d'); b.style.display = door ? 'block' : 'none'; if (door) b.textContent = `${door.to === 'world' ? 'Go out' : 'Go in'}: ${door.name}${touch ? '' : ' (E)'}`; } for (const q of doorsHere()) if (Math.hypot(q.at[0] - at.x, q.at[1] - at.y) < 13 && !spaces[q.to]) { space(q.to).then(s => G.compileAsync(s.S, cam)).catch(() => { }); break; } }
    burn(dt); draw(); frames++; slow += dt; if (slow > 2) { const fps = frames / slow; slow = frames = 0; if (fps < 42 && document.hasFocus()) { if (mirrored) mirrored = false; else if (ratio > .75) { ratio = Math.max(.75, ratio * .82); G.setPixelRatio(ratio); size(); } } }
  }
  function snapshot(w = 960) { draw(); const c = document.createElement('canvas'), s = G.domElement; c.width = Math.min(w, s.width); c.height = Math.round(c.width * s.height / s.width); c.getContext('2d').drawImage(s, 0, 0, c.width, c.height); return c.toDataURL('image/jpeg', .84); }
  const spot = () => ({ scene: sceneId || J.id, room: room === 'world' ? null : room, at: [at.x, at.y, at.z].map(v => +v.toFixed(2)), look: [yaw, pitch].map(v => +v.toFixed(3)), hour, flying, picture: snapshot() });
  async function goTo(s, instantly = true) {
    if (typeof s === 'string') { const v = J.views.find(v => v.name === s); if (!v) return false; s = v; } if (s.hour) setHour(hourOf(s.hour), true); else if (s.eye) setHour(hourOf(J.hour), true);
    if (s.eye) { const d = s.look.map((v, i) => v - s.eye[i]), l = Math.hypot(...d); flying = true; cam.fov = options.bare ? 2 * Math.atan(18 / (s.lens || 28) * 9 / 16) * 180 / Math.PI : 62; cam.updateProjectionMatrix(); await enter(s.room || 'world', [s.eye[0], s.eye[1], s.eye[2] - EYE], Math.atan2(-d[0], d[1]), Math.asin(clamp(d[2] / l, -1, 1)), instantly); if (!options.bare) { const z = under(at.x, at.y, at.z + .5); if (at.z - z < 1.1 && at.z - z > -.5) { flying = false; at.z = z; } } } else { flying = !!s.flying; await enter(s.room || 'world', s.at, s.look[0], s.look[1], instantly); } $('.fb').setAttribute('aria-pressed', flying); return true;
  }

  // ---- hands ----
  const off = [], on = (e, t, f, o) => { e.addEventListener(t, f, o); off.push(() => e.removeEventListener(t, f, o)); }, turnBy = (x, y, k) => { yaw -= x * k; pitch = clamp(pitch - y * k, -1.5, 1.5); }, note = () => options.onSpot && options.onSpot(spot()), fly = () => { flying = !flying; vz = 0; onFloor = false; $('.fb').setAttribute('aria-pressed', flying); };
  const typing = e => /INPUT|TEXTAREA|SELECT/.test(e.target.tagName) || e.target.isContentEditable; on(window, 'keydown', e => { if (typing(e) || e.ctrlKey || e.metaKey || e.altKey) return; const c = e.code; if (/^(Key[WASDQE]|Arrow|Space|Shift)/.test(c)) { if (e.target.tagName === 'BUTTON' && c === 'Space') return; keys.add(c); if (c !== 'ShiftLeft' && c !== 'ShiftRight') e.preventDefault(); } if (e.repeat) return; if (c === 'KeyE' && !flying) through(doorAhead()); if (c === 'KeyF') fly(); if (c === 'KeyN') { keys.clear(); note(); } if (c === 'Space' && onFloor && !flying) { vz = 4.6; onFloor = false; } hint(); });
  on(window, 'keyup', e => keys.delete(e.code)); on(window, 'blur', () => keys.clear()); let drag = null, thumb = null; const C = G.domElement;
  on(C, 'pointerdown', e => { box.focus({ preventScroll: true }); if (document.pointerLockElement === C) { through(doorAhead()); return; } C.setPointerCapture(e.pointerId); if (e.pointerType !== 'mouse' && e.clientX - box.getBoundingClientRect().left < box.clientWidth * .38 && !thumb) { thumb = { id: e.pointerId, x: e.clientX, y: e.clientY }; return; } drag = { id: e.pointerId, x: e.clientX, y: e.clientY, d: 0, t: performance.now() }; });
  on(C, 'pointermove', e => { if (document.pointerLockElement === C) return turnBy(e.movementX, e.movementY, .0021); if (thumb && e.pointerId === thumb.id) { const x = clamp((e.clientX - thumb.x) / 48, -1, 1), y = clamp((e.clientY - thumb.y) / 48, -1, 1); stick.x = x; stick.y = y; $('.s i').style.transform = `translate(${x * 34}px,${y * 34}px)`; return; } if (!drag || e.pointerId !== drag.id) return; const x = e.clientX - drag.x, y = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.d += Math.hypot(x, y); turnBy(x, y, e.pointerType === 'mouse' ? .0034 : .0052); });
  const lift = e => { if (thumb && e.pointerId === thumb.id) { thumb = null; stick.x = stick.y = 0; $('.s i').style.transform = ''; } else if (drag && e.pointerId === drag.id) { const tap = drag.d < 6 && performance.now() - drag.t < 350; drag = null; if (tap && e.type === 'pointerup') { const d = flying ? null : doorAhead(); if (d) through(d); else if (e.pointerType === 'mouse') try { const p = C.requestPointerLock(); p && p.catch && p.catch(() => { }); } catch { /* a frame may refuse: dragging turns the view */ } } } }; on(C, 'pointerup', lift); on(C, 'pointercancel', lift);
  $('.t b').textContent = J.title; $('.t span').textContent = J.line; $('.k').innerHTML = '<kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> walk &nbsp; <kbd>Shift</kbd> run &nbsp; <kbd>Space</kbd> jump &nbsp; drag, or click, to look round &nbsp; <kbd>E</kbd> door &nbsp; <kbd>F</kbd> fly &nbsp; <kbd>N</kbd> note'; let walked = 0; const hint = () => { if (++walked === 6) $('.k').style.opacity = 0; };
  for (const [k, h] of Object.entries(HOURS)) { const b = document.createElement('button'); b.textContent = h.label; b.dataset.h = k; b.onclick = () => { setHour(k); box.focus(); }; $('.h').append(b); } for (const v of J.views) { const b = document.createElement('button'); b.textContent = v.name[0].toUpperCase() + v.name.slice(1); b.onclick = () => { goTo(v, false); box.focus(); }; $('.v').append(b); }
  $('.vb').onclick = () => { const o = $('.v').classList.toggle('on'); $('.vb').setAttribute('aria-expanded', o); }; $('.fb').onclick = () => { fly(); box.focus(); }; $('.nb').onclick = note; if (!options.onSpot) $('.nb').style.display = 'none'; $('.d').onclick = () => { through(doorAhead()); box.focus(); };

  function close() { if (closed) return; closed = true; off.forEach(f => f()); watch.disconnect(); if (document.pointerLockElement === C) document.exitPointerLock(); for (const p of Object.values(spaces)) p.then(q => q.S.traverse(o => { o.geometry && o.geometry.dispose(); })); for (const s of Object.values(sheets)) for (const t of Object.values(s)) t && t.dispose(); G.dispose(); G.forceContextLoss(); box.remove(); }
  await enter('world', J.start.slice(0, 3), -J.start[3] * Math.PI / 180, 0, true); setHour(hour, true); if (options.spot) await goTo(options.spot); draw(); $('.l').style.opacity = 0; setTimeout(() => $('.l').style.display = 'none', options.bare ? 0 : 650); box.focus({ preventScroll: true }); if (!options.still) requestAnimationFrame(t => { last = t; frame(t); });
  return { goTo, close, snapshot, spot, scene: J, setHour: h => setHour(h, true), debug: { walk: (dt, k = []) => { keys.clear(); k.forEach(c => keys.add(c)); walk(dt); keys.clear(); aim(); }, face: (y, p = 0) => { yaw = y; pitch = p; aim(); }, state: () => ({ room, at: at.toArray(), yaw, onFloor, flying }), door: () => doorAhead(), through, land: () => { flying = false; vz = 0; onFloor = false; }, draw: () => { settle(); draw(); return G.info.render; }, put: p => { at.set(...p); safe.copy(at); vz = 0; onFloor = true; flying = false; aim(); }, enter, limits: () => ({ live: LIVE, calls: G.info.render.calls, triangles: G.info.render.triangles }) } };
}
