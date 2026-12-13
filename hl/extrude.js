/**
 * Extrude: a 3D pen draws a small house. Filament comes out of the nozzle as
 * a line; the line traces the footprint, then zigzags back and forth until it
 * is a face; then it climbs in loops, one layer on another, until the face is
 * a wall; last, the roof rises over it. The pointer's x scrubs the build, from
 * the first line on the left to the finished house on the right, on a spring.
 * The line being laid is the one bright stroke. At rest the walls are half
 * printed and the pen is mid-loop. The slider is the number of wall layers.
 *
 * The pattern: scrub, as Exploded. A spring on one number, a hit test on the
 * pointer's screen x alone (it never moves), and a rest caught mid-build.
 */
const {
  Cam, clamp, facing, fit, hull, lerp, open, poly, prism, proj, ringAt, rings, rrect, run, seg,
  spring, stepS, disposer, mk, pointer, put, register, solid,
} = HL;

const W = 64, D = 46, R = 4, WALL = 26, ROOF = 22, E = 4, Z0 = 0.4;
const A = 0.22, B = 0.42, C = 0.82, REST = 0.7;

/** Cumulative lengths of a polyline of world points, and the point and the drawn part at length s. */
function track(pts) {
  const L = [0];
  for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
  const len = L[L.length - 1];
  function upTo(f) {
    const s = clamp(f, 0, 1) * len, out = [pts[0]];
    let i = 1;
    while (i < pts.length && L[i] <= s) out.push(pts[i++]);
    if (i < pts.length) { const t = (s - L[i - 1]) / (L[i] - L[i - 1] || 1); out.push(pts[i - 1].map((v, k) => lerp(v, pts[i][k], t))); }
    return out;
  }
  return upTo;
}

function mount({ stage, svg, read }, value) {
  const bag = disposer();
  let NL = Math.round(value);

  const Cm = Cam(45, 0.5, 2.0);
  fit(Cm, [[-E, -E, 0], [W + E, D + E, 0], [W + E, -E, 0], [-E, D + E, 0], [W / 2, D / 2, WALL + ROOF], [W + 12, -22, WALL + ROOF + 55]], 200, 168);
  const P = proj(Cm), front = facing(Cm);
  const [ring, inner] = rings(0, 0, W, D, R, 1.4);
  const loop = ring.map((q) => [q.u, q.v]).concat([[ring[0].u, ring[0].v]]);
  const outline = track(loop.map(([x, y]) => [x, y, Z0]));
  const zig = [];
  for (let k = 0, y = 4; y <= D - 4; y += 4.2, k++) zig.push(k % 2 ? [W - 4, y, Z0] : [4, y, Z0], k % 2 ? [4, y, Z0] : [W - 4, y, Z0]);
  const fill = track(zig);
  const foot = rrect(-E, -E, W + E, D + E, 3, 6), yc = D / 2;

  const g = mk("g", {}, svg);
  const floor = mk("path", { class: "nf lo" }, g), hatch = mk("path", { class: "nf lo" }, g);
  const wall = solid(g), layers = mk("path", { class: "nf lo" }, g);
  const roof = solid(g), slope = mk("path", { class: "nf lo" }, g);
  const laying = mk("path", { class: "nf hi" }, g);
  const pen = solid(g), nozzle = solid(g), grip = mk("path", { class: "nf lo" }, g);
  const sp = spring(REST, { eps: 0.0006 });
  let drawn = NaN;
  const r3 = (v) => Math.round(v * 1000) / 1000;

  /** Everything at build progress t; returns the nozzle's world point. */
  function build(t) {
    let tip, live = [];
    floor.setAttribute("d", t < A ? "" : poly(loop.map(([x, y]) => P(x, y, Z0))));
    if (t < A) { live = outline(t / A); tip = live[live.length - 1]; }
    hatch.setAttribute("d", t < A ? "" : open(fill(t < B ? (t - A) / (B - A) : 1).map((p) => P(...p))));
    if (t >= A && t < B) { live = fill((t - A) / (B - A)).slice(-2); tip = live[live.length - 1]; }
    const wt = clamp((t - B) / (C - B), 0, 1), done = Math.floor(wt * NL), part = wt * NL - done;
    const h = t < B ? 0 : (t >= C ? NL : done) * (WALL / NL);
    if (h > 0.5) put(wall, prism(P, front, ring, inner, 0, h)); else put(wall, { sil: "", crease: "" });
    let lines = "";
    for (let j = 1; j * (WALL / NL) < h - 0.1; j++) lines += open(ringAt(P, run(ring, front), j * (WALL / NL)));
    layers.setAttribute("d", lines);
    if (t >= B && t < C) {
      const z = (done + 1) * (WALL / NL), f = track(loop.map(([x, y]) => [x, y, z]));
      live = f(part); tip = live[live.length - 1];
    }
    const q = clamp((t - C) / (1 - C), 0, 1);
    if (t >= C) {
      const rh = Math.max(1, q * ROOF), xa = -E + 2, xb = W + E - 2;
      const ridge = rrect(xa, yc - 0.8, xb, yc + 0.8, 0.7, 3);
      put(roof, { sil: poly(hull(ringAt(P, foot, WALL).concat(ringAt(P, ridge, WALL + rh)))), crease: seg(P(xa, yc, WALL + rh), P(xb, yc, WALL + rh)) });
      let s = "";
      for (let x = xa + 6; x < lerp(xa, xb, q); x += 6) s += seg(P(x, D + E, WALL), P(x, yc, WALL + rh));
      slope.setAttribute("d", s);
      live = q < 1 ? [[xa, yc, WALL + rh], [lerp(xa, xb, q), yc, WALL + rh]] : [];
      tip = [lerp(xa, xb, q), yc, WALL + rh];
    } else { put(roof, { sil: "", crease: "" }); slope.setAttribute("d", ""); }
    laying.setAttribute("d", live.length > 1 ? open(live.map((p) => P(...p))) : "");
    return tip;
  }

  /** The pen leans back over its nozzle: a slanted body (the hull of two circles), a tapered nozzle, a grip line. */
  function drawPen([x, y, z]) {
    const lift = 1.2, n0 = z + lift, n1 = n0 + 8, top = n1 + 44, dx = 10, dy = -24;
    const at = (cx, cy, r, zz) => rings(cx - r, cy - r, cx + r, cy + r, r, 0.9)[0].map((s) => P(s.u, s.v, zz));
    put(nozzle, { sil: poly(hull(at(x, y, 0.9, n0).concat(at(x + 1.6, y - 3.4, 3.4, n1)))), crease: "" });
    const b0 = at(x + 1.6, y - 3.4, 5.2, n1), b1 = at(x + dx, y + dy, 6.4, top);
    put(pen, { sil: poly(hull(b0.concat(b1))), crease: open(at(x + dx, y + dy, 5.2, top - 1.2)) });
    const mid = (k) => [lerp(x + 1.6, x + dx, k), lerp(y - 3.4, y + dy, k), lerp(n1, top, k)];
    grip.setAttribute("d", seg(P(...mid(0.22)), P(...mid(0.5))));
  }

  const Bk = register(stage, (dt) => {
    const moving = stepS(sp, dt), t = r3(sp.x);
    if (t !== drawn) { drawn = t; drawPen(build(t)); }
    return moving;
  });
  bag.add(Bk.unregister);

  const name = (t) => (t < A ? "line" : t < B ? "face" : t < C ? "wall " + Math.min(NL, Math.floor(((t - B) / (C - B)) * NL) + 1) : t < 0.995 ? "roof" : "done");
  function aim(t) { sp.t = t; read.textContent = t === REST ? "rest" : name(t); Bk.wake(); }
  // the pointer's screen x scrubs the build: it is read from the pointer alone, never from the drawing
  bag.add(pointer(stage, { move: ([x]) => aim(clamp((x - 80) / 240, 0, 1)), leave: () => aim(REST) }));
  read.textContent = "rest";
  bag.add(() => svg.replaceChildren());

  return {
    set: (v) => { NL = Math.round(v); drawn = NaN; Bk.wake(); },
    destroy: bag.dispose,
  };
}

hairline({
  name: "extrude",
  means: "A 3D pen draws a house: a line, then a face, then layer on layer of wall, then the roof. Slide across to build it.",
  rules: [1, 3, 5, 8],
  range: [5, 8, 12],
  tour: [[100, 170], [180, 170], [250, 170], [330, 170], null],
  mount,
});
