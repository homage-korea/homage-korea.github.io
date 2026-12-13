/**
 * Layers: a small house drawn the way a 3D pen draws it, one layer at a time.
 * A base plate, four wall courses and a pitched roof sit stacked with a small
 * gap between them, like a print not yet pressed together. The pointer picks a
 * course; the stack above it lifts away, staggered outwards from it, so its top
 * shows, and it takes the bright edge. At rest the roof floats a little higher
 * and is the bright mark. The door and the window are set into their courses.
 * The slider is the gap between courses, in world units.
 *
 * The pattern: discrete items, as Riffle. Tweens with a stagger by distance,
 * and a hit test on each course's rest centre, so a lifting course cannot move
 * out from under the pointer.
 */
const {
  Cam, clamp, facing, fit, hull, open, poly, prism, proj, ringAt, rings, rrect, run, seg,
  tdone, tset, tval, tween, disposer, mk, pointer, put, register, solid,
} = HL;

const X0 = 0, X1 = 92, Y0 = 0, Y1 = 68, WR = 5, WB = 1.6;
const BASE = 5, WALL = 11, NW = 4, ROOF = 30, EAVE = 5, OPEN = 20, ROOFREST = 9;
const NAMES = ["base", "L1", "L2", "L3", "L4", "roof"];
const N = NAMES.length;

/** A course's own height. */
const hOf = (i) => (i === 0 ? BASE : i === N - 1 ? ROOF : WALL);
/** Where course i sits at rest with gap g: every course below it, plus the gaps. */
function z0Of(i, g) {
  let z = 0;
  for (let k = 0; k < i; k++) z += hOf(k) + g;
  return z + (i === N - 1 ? ROOFREST : 0);
}

/** The roof: a gable whose ridge runs along x, so its top is a line over the middle of its foot. */
function roofPaths(P, front, z0) {
  const foot = rrect(X0 - EAVE, Y0 - EAVE, X1 + EAVE, Y1 + EAVE, 3, 6);
  const yc = (Y0 + Y1) / 2, z1 = z0 + ROOF, xa = X0 - EAVE + 2, xb = X1 + EAVE - 2;
  const top = rrect(xa, yc - 0.8, xb, yc + 0.8, 0.7, 3);
  // the crease: the ridge, the near gable's slope, and the near eave
  const crease = seg(P(xa, yc, z1), P(xb, yc, z1)) + seg(P(X1 + EAVE, Y1 + EAVE - 2, z0 + 1.2), P(xb, yc, z1))
    + open(ringAt(P, run(rrect(X0 - EAVE + 1.4, Y0 - EAVE + 1.4, X1 + EAVE - 1.4, Y1 + EAVE - 1.4, 2, 6), front), z0 + 1.2));
  return { sil: poly(hull(ringAt(P, foot, z0).concat(ringAt(P, foot, z0 + 1.2), ringAt(P, top, z1)))), crease };
}

/** A small rounded hole on the near face y = Y1 (door) or x = X1 (window), at heights v0..v1 on the course. */
function setIn(P, face, u0, u1, v0, v1, z) {
  const pts = rrect(u0, v0, u1, v1, 1.6, 4).map((q) => (face === "y" ? P(q.u, Y1, q.v + z) : P(X1, q.u, q.v + z)));
  return poly(pts);
}

function mount({ stage, svg, read }, value) {
  const bag = disposer();
  let gap = value;

  // Fitted to the stack at its tallest: the widest gap, opened over the base.
  const C = Cam(45, 0.5, 1.5);
  const top = z0Of(N - 1, 9) + OPEN + ROOF;
  fit(C, [[X0 - EAVE, Y0 - EAVE, 0], [X1 + EAVE, Y1 + EAVE, 0], [X1 + EAVE, Y0 - EAVE, 0], [X0 - EAVE, Y1 + EAVE, 0], [X0, Y0, top], [X1, Y1, top - 20]], 200, 170);
  const P = proj(C), front = facing(C);

  const [bRing, bIn] = rings(X0 - 6, Y0 - 6, X1 + 6, Y1 + 6, 7, 2);
  const [wRing, wIn] = rings(X0, Y0, X1, Y1, WR, WB);

  const g = mk("g", {}, svg), courses = [];
  for (let i = 0; i < N; i++) {
    const grp = mk("g", {}, g), el = solid(grp);
    const marks = [];
    if (i === 1) marks.push({ face: "y", u0: 30, u1: 44, v0: 0.8, v1: WALL + 0.2 });
    if (i === 3) marks.push({ face: "x", u0: 20, u1: 36, v0: 2.5, v1: WALL - 2.5 });
    if (i === 3) marks.push({ face: "y", u0: 60, u1: 76, v0: 2.5, v1: WALL - 2.5 });
    const mel = marks.map(() => mk("path", { class: "nf lo" }, grp));
    courses.push({ el, marks, mel, z: tween(z0Of(i, gap)), drawn: NaN });
  }

  function draw(i, z) {
    const c = courses[i];
    if (z === c.drawn) return;
    c.drawn = z;
    if (i === 0) put(c.el, prism(P, front, bRing, bIn, z, z + BASE));
    else if (i === N - 1) put(c.el, roofPaths(P, front, z));
    else put(c.el, prism(P, front, wRing, wIn, z, z + WALL));
    c.marks.forEach((m, k) => c.mel[k].setAttribute("d", setIn(P, m.face, m.u0, m.u1, m.v0, m.v1, z)));
  }

  const B = register(stage, (_dt, now) => {
    let moving = false;
    courses.forEach((c, i) => { draw(i, tval(c.z, now)); if (!tdone(c.z, now)) moving = true; });
    return moving;
  });
  bag.add(B.unregister);

  // Hit test on the REST pose: each course's centre on screen at the current gap. Nothing that moves is read.
  const cx = (X0 + X1) / 2, cy = (Y0 + Y1) / 2;
  const L = P(X0 - EAVE, Y1 + EAVE, 0)[0] - 8, R = P(X1 + EAVE, Y0 - EAVE, 0)[0] + 8;
  function hit([x, y]) {
    if (x < L || x > R) return -1;
    let best = -1, bd = Infinity;
    for (let i = 0; i < N; i++) {
      const sy = P(cx, cy, z0Of(i, gap) + hOf(i) / 2)[1], d = Math.abs(sy - y);
      if (d < bd) { bd = d; best = i; }
    }
    const lo = P(cx, cy, 0)[1] + 40, hi = P(cx, cy, z0Of(N - 1, gap) + ROOF)[1] - 30;
    return y > lo || y < hi ? -1 : best;
  }

  let act = -2;
  function setActive(a, stagger = 45) {
    if (a === act) return;
    const now = performance.now(), from = a >= 0 ? a : Math.max(act, 0);
    act = a;
    courses.forEach((c, i) => {
      const lift = a >= 0 && i > a ? OPEN : 0;
      tset(c.z, z0Of(i, gap) + lift, now, Math.abs(i - from) * stagger);
      c.el.sil.classList.toggle("hi", a < 0 ? i === N - 1 : i === a);
    });
    read.textContent = a < 0 ? "rest" : NAMES[a];
    B.wake();
  }
  setActive(-1);

  bag.add(pointer(stage, { move: (p) => setActive(hit(p)), leave: () => setActive(-1) }));
  bag.add(() => svg.replaceChildren());

  return {
    set: (v) => { gap = clamp(v, 0, 9); const a = act; act = -3; setActive(a, 0); },
    destroy: bag.dispose,
  };
}

hairline({
  name: "layers",
  means: "A house drawn layer by layer, like a 3D pen: the course under the pointer opens up as the ones above it lift away.",
  rules: [1, 2, 5, 9],
  range: [1, 3.5, 9],
  tour: [[200, 214], [200, 160], [200, 110], null],
  mount,
});
