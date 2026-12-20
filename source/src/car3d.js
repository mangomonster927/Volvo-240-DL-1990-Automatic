/* ===== 3D car model and circuit-part shapes =====
   Car frame: x = cm back from the front bumper, y = cm to the left (driver side +), z = cm up from the ground.
   Overall size follows the 1990 US 240 wagon: length 484, width 172, height 146, wheelbase 265 (Edmunds spec),
   185/70R14 tyres (radius 32). Part sizes are real-world sizes in cm. */

/* ---- geometry kit: every helper takes car coordinates ---- */
function geoKit(T) {
  const fin = (g, x = 0, y = 0, z = 0) => g.translate(x, z, y);
  const ax = (g, a) => { if (a === 'x') g.rotateZ(Math.PI / 2); else if (a === 'y') g.rotateX(Math.PI / 2); return g };
  const K = {
    V: (x, y, z) => new T.Vector3(x, z, y),
    box: (lx, ly, lz, x, y, z) => fin(new T.BoxGeometry(lx, lz, ly), x, y, z),
    /* rounded box: bevel radius b */
    rbox(lx, ly, lz, b, x, y, z) {
      b = Math.min(b, lx / 2 - .01, ly / 2 - .01, lz / 2 - .01);
      const s = new T.Shape(), w = lx / 2 - b, h = lz / 2 - b;
      s.moveTo(-w, -h); s.lineTo(w, -h); s.lineTo(w, h); s.lineTo(-w, h); s.lineTo(-w, -h);
      const g = new T.ExtrudeGeometry(s, { depth: Math.max(.01, ly - 2 * b), bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 2, curveSegments: 4 });
      g.translate(0, 0, -(ly - 2 * b) / 2); return fin(g, x, y, z);
    },
    cyl: (r, len, a, x, y, z, r2, seg = 20) => fin(ax(new T.CylinderGeometry(r2 ?? r, r, len, seg), a), x, y, z),
    hex: (r, len, a, x, y, z) => fin(ax(new T.CylinderGeometry(r, r, len, 6), a), x, y, z),
    /* lathe: pts = [[radius, along-axis], ...] */
    lathe: (pts, a, x, y, z, seg = 28) => fin(ax(new T.LatheGeometry(pts.map(p => new T.Vector2(p[0], p[1])), seg), a), x, y, z),
    tor(R, r, a, x, y, z, arc = Math.PI * 2, seg = 28) {
      const g = new T.TorusGeometry(R, r, 8, seg, arc);
      if (a === 'x') g.rotateY(Math.PI / 2); else if (a === 'z') g.rotateX(Math.PI / 2);
      return fin(g, x, y, z);
    },
    sph: (r, x, y, z, sx = 1, sy = 1, sz = 1, seg = 14) => fin(new T.SphereGeometry(r, seg, Math.max(6, seg * .7 | 0)).scale(sx, sz, sy), x, y, z),
    tube: (pts, r, closed = false, seg) => new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p => new T.Vector3(p[0], p[2], p[1])), closed, 'catmullrom', .3), seg || pts.length * 10, r, 8, closed),
    /* extrude a profile drawn in the x–z plane, across y from y0 to y1 */
    prof(pts, y0, y1, bevel = 0) {
      const s = new T.Shape(); s.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) s.lineTo(p[0], p[1]);
      const g = new T.ExtrudeGeometry(s, { depth: y1 - y0 - 2 * bevel, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 2 });
      return g.translate(0, 0, y0 + bevel);
    },
    /* extrude a profile drawn in the y–z plane, along x from x0 to x1 */
    profX(pts, x0, x1) {
      const s = new T.Shape(); s.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) s.lineTo(p[0], p[1]);
      const g = new T.ExtrudeGeometry(s, { depth: x1 - x0, bevelEnabled: false });
      g.rotateY(-Math.PI / 2); return g.translate(x1, 0, 0);
    },
    rot(g, a, ang, cx = 0, cy = 0, cz = 0) {
      g.translate(-cx, -cz, -cy);
      if (a === 'x') g.rotateX(ang); else if (a === 'y') g.rotateZ(ang); else g.rotateY(ang);
      return g.translate(cx, cz, cy);
    },
    /* merge [[geometry, colour], ...] into one geometry with vertex colours */
    merge(list) {
      let n = 0; const gs = [];
      for (const [g0, col] of list) { if (!g0) continue; const g = g0.index ? g0.toNonIndexed() : g0; if (!g.attributes.normal) g.computeVertexNormals(); gs.push([g, new T.Color(col)]); n += g.attributes.position.count }
      const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), cl = new Float32Array(n * 3), uv = new Float32Array(n * 2); let o = 0;
      for (const [g, c] of gs) { const k = g.attributes.position.count; pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); if (g.attributes.uv) uv.set(g.attributes.uv.array, o * 2); for (let i = 0; i < k; i++) { cl[(o + i) * 3] = c.r; cl[(o + i) * 3 + 1] = c.g; cl[(o + i) * 3 + 2] = c.b } o += k }
      const r = new T.BufferGeometry(); r.setAttribute('position', new T.BufferAttribute(pos, 3)); r.setAttribute('normal', new T.BufferAttribute(nor, 3)); r.setAttribute('color', new T.BufferAttribute(cl, 3)); r.setAttribute('uv', new T.BufferAttribute(uv, 2));
      r.computeBoundingSphere(); r.computeBoundingBox(); return r;
    },
  };
  return K;
}

const CC = { blk: 0x1d2024, dgy: 0x3a3f45, gry: 0x6f767e, alu: 0xb9bfc6, stl: 0x8d959e, cu: 0xb8743a, brass: 0xc9a64a, wht: 0xeeeeea, ivory: 0xe8e2c8, red: 0xc8352c, blu: 0x3b6fd6,
  beige: 0xd9c79a, amb: 0xff9d1c, clr: 0xf4f1dc, org: 0xd97b2a, yel: 0xe8c22a, grn: 0x2f8f4e, rub: 0x17191c, paint: 0x9a9fa5, cast: 0x5d646c, chrome: 0xd0d5db, fab: 0x585b60, tan: 0xa08a70 };

/* ---- circuit part shapes, real sizes, centred on the part's location ---- */
function partGeo(T, c) {
  const K = geoKit(T), C = CC, L = [], add = (g, col) => L.push([g, col]);
  const id = c.id, side = (c.location.pos[1] >= 0 ? 1 : -1), rearOf = c.location.pos[0] > 300;
  const relay = (lx = 2.8, ly = 2.8, lz = 3.6, col = C.stl) => { add(K.rbox(lx + .6, ly + .6, .9, .15, 0, 0, -lz / 2), C.blk); add(K.rbox(lx, ly, lz, .25, 0, 0, .45), col); add(K.box(lx * .6, .1, .6, 0, ly / 2 + .05, lz / 2 - .2), C.blk) };
  const plug = (lx = 3.6, ly = 2.2, lz = 2.6, col = C.ivory) => { add(K.rbox(lx, ly, lz, .3), col); add(K.box(lx * .4, ly + .3, .5, 0, 0, lz / 2 - .1), col) };
  const sensor = (col = C.brass, a = 'z') => { add(K.hex(1.1, 1.2, a), col); add(K.cyl(.6, 1.6, a, a === 'x' ? 1.4 : 0, a === 'y' ? 1.4 : 0, a === 'z' ? -1.4 : 0), col); add(K.rbox(1.6, 1.6, 1.8, .3, a === 'x' ? -1.5 : 0, a === 'y' ? -1.5 : 0, a === 'z' ? 1.5 : 0), C.blk) };
  const bulbW = () => { add(K.cyl(.45, 1.2, 'z', 0, 0, .3), C.clr); add(K.box(.8, .25, .6, 0, 0, -.5), C.wht) };
  const lens = (ly, lz, col, depth = 5, face = rearOf ? 1 : -1) => { add(K.rbox(1, ly, lz, .3, face * .5 * 0, 0, 0), col); add(K.rbox(depth, ly - .6, lz - .6, .5, -face * depth / 2, 0, 0), C.blk) };
  const motor = (r, len, a, col = C.blk) => { add(K.cyl(r, len, a), col); add(K.cyl(r * .55, .6, a, a === 'x' ? len / 2 + .3 : 0, a === 'y' ? len / 2 + .3 : 0, a === 'z' ? len / 2 + .3 : 0), C.stl) };
  const swDash = (col = C.blk) => { add(K.rbox(5, 2.3, 3.4, .3, -.8, 0, 0), C.dgy); add(K.rbox(1.2, 2.1, 3.1, .4, 2, 0, 0), col) };
  const plunger = () => { add(K.cyl(.85, 3.2, 'x', 0, 0, 0), C.stl); add(K.cyl(1.2, .3, 'x', 1.6, 0, 0), C.stl); add(K.cyl(.6, 1.2, 'x', 2.3, 0, 0), C.rub) };
  const kind = c.kind, icon = c.icon || '';
  const COLUMN = .45; let tilt = 0, base = null; // base: the face that sits against the car ('+y', '-x', ...); built with it at -z
  const [px, py, pz] = c.location.pos;
  const panelFace = () => Math.abs(py) >= 55 ? (py > 0 ? '+y' : '-y') : px >= 478 ? '+x' : (px > 138 && px < 156 && pz > 40) ? '+x' : (px > 160 && px < 192 && pz > 78) ? '-x' : '-z';

  /* parts with their own shape */
  if (id === 'BAT1') { // group 24/48 class battery, about 27.5 × 17.5 × 19 cm
    // long side across the car, terminals along the edge nearest the engine (+ outboard)
    add(K.rbox(17.5, 27.5, 17, .6, 0, 0, -1), C.blk); add(K.rbox(17.5, 27.5, 1.8, .4, 0, 0, 8.4), 0x2a2e33);
    add(K.cyl(.95, 2.2, 'z', 5.5, 10, 10), C.stl); add(K.cyl(1.3, 1.4, 'z', 5.5, 10, 10.4), C.red);
    add(K.cyl(.85, 2.2, 'z', 5.5, -10, 10), C.stl); add(K.box(.4, 3, 1.4, -8.9, 0, 5), C.dgy);
  } else if (id === 'JB2') { add(K.rbox(9, 6, 5, .5), C.blk); add(K.rbox(8, 5, 1, .3, 0, 0, 2.8), C.dgy); for (const x of [-2.5, 0, 2.5]) add(K.cyl(.45, 1.6, 'z', x, 0, 3.4), C.brass)
  } else if (id === 'F212') { add(K.cyl(1.2, 7, 'x'), C.blk); add(K.cyl(1.25, .6, 'x', 0, 0, 0), C.dgy); add(K.cyl(.35, 9, 'x'), C.red)
  } else if (kind === 'fuse') { // Bosch ceramic fuse, 6 × 25 mm; colour gives the rating
    const col = { 8: C.wht, 16: C.red, 25: C.blu }[c.rating_a] || C.wht;
    add(K.cyl(.32, 1.9, 'x'), col); add(K.cyl(.34, .35, 'x', -1.1), C.brass); add(K.cyl(.34, .35, 'x', 1.1), C.brass); add(K.box(.2, .5, .6, -1.4, 0, 0), C.cu); add(K.box(.2, .5, .6, 1.4, 0, 0), C.cu);
  } else if (id === 'ALT8') { // Denso-style alternator, about 13 cm across
    add(K.lathe([[0, -7], [5.6, -7], [6.3, -5.5], [6.3, 4.5], [5.4, 6.5], [0, 6.5]], 'x'), C.alu);
    for (let i = -4; i <= 4; i += 2) add(K.cyl(6.5, .5, 'x', i), C.stl);
    add(K.cyl(5.4, 1, 'x', -7.6), C.blk); add(K.cyl(3, 2.4, 'x', -9.4), C.stl); add(K.cyl(1.2, 2, 'x', -10.6), C.stl);
    add(K.box(3, 2, 2.4, 0, 0, 7), C.alu); add(K.box(3, 2, 2.4, 0, 0, -7), C.alu); add(K.cyl(.5, 1.6, 'x', 7.4, 2.5, 2), C.brass);
  } else if (id === 'M7') { // Bosch starter, motor 8 cm across, solenoid on top
    // motor end points forward, drive end engages the flywheel at the back
    add(K.cyl(4, 13, 'x', -3), C.blk); add(K.cyl(3.4, 5, 'x', 6.5), C.alu); add(K.cyl(2.2, 3, 'x', 10), C.alu); add(K.cyl(1.6, 1.2, 'x', -10), C.alu);
    add(K.cyl(2.5, 9, 'x', 2.5, 0, 5.4), C.stl); add(K.cyl(1.4, 1.5, 'x', -2.6, 0, 5.4), C.blk); add(K.cyl(.45, 1.4, 'x', -3.6, .8, 6.2), C.brass);
    add(K.cyl(5.2, .8, 'x', 8.6), C.alu);
  } else if (id === 'MP100') { add(K.cyl(3, 15, 'x'), C.stl); add(K.cyl(1.2, 2, 'x', -8.4), C.brass); add(K.cyl(1, 2, 'x', 8.4), C.brass); add(K.cyl(.35, 1, 'z', 6, 1.2, 3.2), C.brass); add(K.cyl(.35, 1, 'z', 6, -1.2, 3.2), C.brass)
  } else if (id === 'TP97') { add(K.cyl(1.8, 10, 'z'), C.stl); add(K.cyl(2.4, 3, 'z', 0, 0, -6.4), C.wht); add(K.cyl(.5, 9, 'z', 3, 0, 4), C.stl); add(K.cyl(4.5, .5, 'z', 0, 0, 11), C.stl)
  } else if (id === 'R217') { relay(4.4, 3.6, 5, C.stl); base = panelFace()
  } else if (id === 'STEP13') { relay(4.6, 4.6, 4, C.beige); base = panelFace()
  } else if (id === 'FL28') { relay(3, 3, 4, C.stl); base = panelFace()
  } else if (kind === 'relay') { relay(); base = panelFace()
  } else if (id === 'LH214') { // LH 2.4 control unit, cast box about 19 × 15 × 4.5
    add(K.rbox(19, 4.5, 15, .5), C.alu); for (let z = -6; z <= 6; z += 2) add(K.box(18, .4, .5, 0, side * -2.4, z), C.stl); add(K.rbox(7, 2, 3, .3, 0, -side * 3, 6), C.blk);
  } else if (id === 'EZK211') { add(K.rbox(14, 4, 11, .5), C.alu); add(K.rbox(5, 2, 3, .3, 0, 3, 4), C.blk)
  } else if (id === 'PS216') { add(K.rbox(11, 2, 7, .3, 0, side * .8, 0), C.alu); for (let x = -4.5; x <= 4.5; x += 1.5) add(K.box(.4, 1.6, 7, x, -side * .9, 0), C.alu); add(K.rbox(3, 2, 2.4, .3, 6.4, 0, 0), C.blk)
  } else if (id === 'RAD178') { add(K.rbox(16, 18, 5, .3, -1, 0, 0), C.blk); add(K.box(.6, 18.4, 5.3, 7.2, 0, 0), C.dgy); add(K.box(.2, 6, 1.4, 7.6, 0, .8), 0x3c6a4a); add(K.cyl(.8, 1.4, 'x', 8, 6.5, 0), C.dgy); add(K.cyl(.8, 1.4, 'x', 8, -6.5, 0), C.dgy)
  } else if (id === 'SRS161') { add(K.rbox(18, 12, 5, .5), C.blk); add(K.rbox(4, 3, 2.4, .3, 9.5, 2, 0), C.yel)
  } else if (id === 'VS71') { add(K.rbox(2, 1.4, 1, .2), C.blk); for (const y of [-.4, 0, .4]) add(K.box(.15, .15, .8, 0, y, -.8), C.brass)
  } else if (id === 'BFS12' || id === 'BR94') { relay(3.2, 3.2, 4, C.blk); base = panelFace()
  } else if (kind === 'module') { add(K.rbox(...(c.size3arr || [10, 3, 8]), .4), C.alu); add(K.rbox(3, 1.5, 2, .3, 0, 2, 0), C.blk)
  } else if (id === 'HL_L' || id === 'HL_R') { // composite rectangular headlamp, about 26 × 13 face, 10 deep
    add(K.rbox(.8, 26, 13, .4, -4.6), C.clr); add(K.rbox(9, 25, 12, 1, 0), C.dgy); add(K.lathe([[0, 0], [5, 1.5], [5.6, 4]], 'x', -3.8, 0, 0, 20).scale(1, 1, 1), C.chrome); add(K.cyl(1.6, 3, 'x', 5.5), C.blk);
  } else if (/^(PK|TF)_/.test(id)) { add(K.rbox(.8, 13, 5.6, .3, -.4), id[0] === 'P' ? C.clr : C.amb); add(K.rbox(5, 12, 5, .6, 2.5), C.dgy); add(K.cyl(.9, 2, 'x', 5.5), C.blk)
  } else if (/^SM_/.test(id)) { add(K.rbox(5.5, .8, 3, .3, 0, side * .3, 0), C.amb); add(K.rbox(4.5, 2, 2.4, .4, 0, -side * 1, 0), C.blk)
  } else if (/^(TL|BR|TR|RV)_/.test(id)) { // wagon tail-lamp cluster segments, 17 wide
    const col = id[1] === 'V' ? C.clr : id[0] === 'T' && id[1] === 'R' ? C.amb : C.red, h = { TL: 5, BR: 5, TR: 8, RV: 8 }[id.slice(0, 2)];
    add(K.rbox(.8, 17, h - .3, .2, .4), col); add(K.rbox(5, 16, h - .8, .5, -2.4), C.dgy); add(K.cyl(.5, 1.8, 'x', -4.8), C.blk);
  } else if (id === 'BR_H') { add(K.rbox(3.5, 32, 3, .6), C.red); add(K.rbox(3, 31, 2.4, .4, -1, 0, 0), C.dgy)
  } else if (id === 'PL20') { for (const y of [-14, 14]) { add(K.rbox(3.5, 4.5, 1.6, .3, 0, y, 0), C.clr); add(K.rbox(3, 4, 1.4, .3, -1, y, .9), C.blk) }
  } else if (id === 'DOME54') { add(K.lathe([[0, 0], [5.5, 0], [5.2, -1.2], [0, -1.6]], 'z', 0, 0, 0, 24).scale(1.6, 1, 1), C.wht); add(K.rbox(4, 3, .6, .2, 0, 0, -1.6), C.clr)
  } else if (id === 'CARGO130') { add(K.rbox(12, 6, 2, .5), C.wht); add(K.box(10, 4.4, .3, 0, 0, -1.1), C.clr)
  } else if (id === 'GLOVE53') { add(K.rbox(3, 2, 1.5, .3), C.blk); add(K.cyl(.4, 1, 'z', 0, 0, -1), C.clr)
  } else if (icon === 'lamp') { bulbW() // instrument bulbs: T10 wedge bulbs, about 1 cm
  } else if (icon === 'gauge') { add(K.cyl(3.6, 2.6, 'x', -1), C.blk); add(K.cyl(3.4, .2, 'x', .4), 0x111316); add(K.box(.1, 2.8, .3, .55, 0, .6), C.org)
  } else if (id === 'GRID88') { // heating lines printed on the tailgate glass
    const k = 11 / 45;
    for (let i = 0; i < 13; i++) { const z = -16 + i * 2.8; add(K.box(.3, 112, .25, -z * k, 0, z), 0x9a6a4a) }
    for (const y of [-57, 57]) add(K.rot(K.box(.4, 1.4, 38, 0, y, 0), 'y', Math.atan(k)), 0x9a6a4a);
  } else if (id === 'SEAT_L' || id === 'SEAT_R') { // heating pads in the cushion and backrest
    add(K.box(38, 34, .4, -10, 0, 5.4), C.org); add(K.rot(K.box(.4, 34, 44, 23, 0, 31), 'y', -.2, 23, 0, 10), C.org); add(K.cyl(.4, 6, 'z', 8, 0, 0), C.blk);
  } else if (id === 'CIG74') { add(K.cyl(1.3, 6, 'x', -2), C.stl); add(K.cyl(1.7, .5, 'x', 1.2), C.chrome); add(K.cyl(1.25, 1, 'x', 1.8), C.blk)
  } else if (icon === 'horn') { add(K.cyl(4.6, 2.4, 'x'), C.blk); add(K.lathe([[0, 0], [2.8, 0], [1.5, 1.4], [0, 1.6]], 'x', -1.2), C.blk); add(K.box(.4, 1.4, 6, 1.8, 0, 3.5), C.stl)
  } else if (id === 'CLU105') { // compressor with clutch pulley at the front
    add(K.cyl(6.4, 3, 'x', -1.5), C.blk); add(K.cyl(2.2, .8, 'x', -3.4), C.stl); add(K.cyl(5.8, 18, 'x', 9.5), C.alu); add(K.cyl(6.1, 1, 'x', 4), C.stl); add(K.cyl(1, 2, 'z', 14, 0, 6.5), C.alu);
  } else if (id === 'COIL4') { add(K.cyl(2.8, 12, 'z'), C.blk); add(K.cyl(3.2, 1.5, 'z', 0, 0, 6.5), C.dgy); add(K.cyl(1, 2.5, 'z', 0, 0, 8.4), C.dgy); add(K.box(1.2, 7, 1, 0, 0, -3), C.stl)
  } else if (id === 'INJ225') { for (let i = 0; i < 4; i++) { const x = -15 + i * 10; add(K.cyl(.75, 6, 'z', x), 0x2b4a7a); add(K.rbox(1.6, 1.4, 1.6, .3, x, 1.3, 2), C.blk); add(K.cyl(1, .6, 'z', x, 0, -3.2), C.stl) } add(K.cyl(.8, 34, 'x', 0, 0, 3.5), C.alu)
  } else if (id === 'IAC132') { add(K.cyl(2, 7, 'y'), C.alu); add(K.cyl(.8, 2.5, 'y', 0, 4.6, 0), C.alu); add(K.cyl(.8, 2.5, 'y', 0, -4.6, 0), C.alu); add(K.rbox(1.8, 1.6, 2, .3, 0, 0, 2.6), C.blk)
  } else if (id === 'CSI95') { add(K.cyl(.8, 5, 'z'), C.stl); add(K.rbox(1.6, 1.4, 1.6, .3, 0, 0, 3.2), C.blk)
  } else if (id === 'ODS220') { add(K.cyl(1.3, 4, 'y'), C.stl); add(K.hex(1.6, 1, 'y', 0, side * 2, 0), C.stl); add(K.rbox(1.6, 1.4, 1.6, .3, 0, -side * 2.6, 0), C.blk)
  } else if (icon === 'solenoid') { add(K.cyl(1.5, 4.5, 'z'), C.stl); add(K.rbox(1.6, 1.4, 1.6, .3, 0, 0, 3), C.blk)
  } else if (id === 'AMM215') { add(K.cyl(4.3, 17, 'x'), C.blk); add(K.cyl(4.7, 1, 'x', -8), C.dgy); add(K.cyl(4.7, 1, 'x', 8), C.dgy); add(K.rbox(6, 4, 3, .4, 0, 0, 5.4), C.blk); add(K.rbox(2.4, 1.6, 2, .3, 0, 2.6, 6), C.blk)
  } else if (id === 'RPM_S') { add(K.cyl(.9, 4, 'z'), C.blk); add(K.box(3, .3, 1.8, 0, 0, 2), C.stl)
  } else if (id === 'KNOCK224') { add(K.cyl(1.4, 1.2, 'y'), C.blk); add(K.cyl(.5, 2, 'y', 0, -1.2, 0), C.stl); add(K.rbox(1.6, 1.4, 1.6, .3, 0, 0, 1.6), C.blk)
  } else if (id === 'CTS221' || id === 'TS58') { sensor(C.brass, 'y')
  } else if (id === 'FS57') { add(K.cyl(5, .5, 'z', 0, 0, 12), C.stl); add(K.cyl(.35, 22, 'z', 2, 0, 1), C.stl); add(K.box(1.4, 3, 6, 2, 1.4, -2), C.blk); add(K.rbox(4, 2.4, 1.2, .3, 0, 3, 7), C.blk)
  } else if (id === 'RHEO50') { add(K.cyl(1.4, .7, 'y'), C.dgy); add(K.rbox(2.4, 2.4, 2.4, .3, -1.8, 0, 0), C.blk)
  } else if (id === 'SS113') { add(K.rbox(4, 3, 3, .4), C.blk); add(K.box(1, 3.2, 3.2, -2, 0, 0), C.dgy)
  } else if (/^SPK_/.test(id)) { const a = rearOf ? 'y' : 'z'; const cone = K.lathe([[2, 0], [6.5, 3.5], [6.6, 3.8]], a); if (rearOf && side > 0) K.rot(cone, 'x', Math.PI); add(cone, C.blk); add(K.cyl(2.4, 2.2, a, 0, rearOf ? side * 1 : 0, rearOf ? 0 : -1), C.stl)
  } else if (id === 'REEL159') { add(K.cyl(5.5, 2.4, 'x'), C.blk); add(K.cyl(2.2, 2.6, 'x'), C.dgy); add(K.rbox(2, 2, 1.6, .3, 0, 0, -5.6), C.yel); tilt = COLUMN
  } else if (id === 'BAG160') { add(K.lathe([[0, 0], [7.5, 0], [7.5, 2.4], [6, 4.2], [0, 4.6]], 'x', -2.2), C.blk); add(K.box(.2, 6, 1.2, 2.5, 0, 0), C.dgy); tilt = COLUMN
  } else if (id === 'SPU165') { add(K.rbox(10, 8, 4, .5), C.blk); add(K.rbox(2.4, 2, 1.8, .3, 5.6, 0, 0), C.yel)
  } else if (icon === 'sensor') { sensor()
  } else if (icon === 'motor') {
    if (id === 'BLW75') { add(K.cyl(9, 9.5, 'y'), C.blk); add(K.cyl(4, 7, 'y', 0, -8, 0), C.stl); add(K.box(8, 9.5, 7, -6, 0, 6), C.blk) }
    else if (id === 'WM78') { motor(3.4, 10, 'y'); add(K.rbox(7, 4, 6, .5, 0, 7, 0), C.alu); add(K.cyl(.7, 4, 'z', 0, 7, 4.5), C.stl) }
    else if (id === 'RWM83') { add(K.rbox(6, 7, 5, .5), C.alu); add(K.cyl(2.6, 8, 'y', -1, -7, 0), C.blk); add(K.cyl(.6, 6, 'x', 5, 0, 1), C.stl) }
    else if (/^WM_/.test(id)) { motor(2.6, 9, 'x'); add(K.cyl(4.2, 2.6, 'y', 6, 0, 0), C.blk) }
    else if (id === 'WP79' || id === 'RWP84') { motor(1.6, 6, 'z'); add(K.cyl(.4, 2, 'x', -1.8, 0, 2.6), C.blk) }
    else motor(3, c.size3 || 8, 'x');
  } else if (icon === 'heater') { add(K.rbox(4, 4, 1, .3), C.org)
  } else if (icon === 'clutch') { add(K.cyl(6, 3, 'x'), C.blk)
  } else if (kind === 'load' || kind === 'pump') { add(K.cyl(2, 6, 'x'), C.dgy)
  } else if (id === 'IGN3') { add(K.cyl(1.9, 6, 'x'), C.blk); add(K.cyl(1.2, 1, 'x', 3.4), C.chrome); add(K.box(.3, 1.6, 2.6, 4.2, 0, .6), C.stl); add(K.rbox(3, 3, 2, .3, -3.6, 0, 0), C.blk); tilt = COLUMN
  } else if (id === 'LSW11') { add(K.cyl(1.7, 1.6, 'x', 1.6), C.blk); add(K.rbox(4, 4.4, 4.4, .4, -1.4, 0, 0), C.dgy)
  } else if (id === 'WSTK77' || id === 'STK26') { const s = id === 'STK26' ? 1 : -1; add(K.cyl(.8, 15, 'y', 0, s * 7.5, 0), C.blk); add(K.cyl(1.1, 3, 'y', 0, s * 15, 0), C.blk); add(K.rbox(4, 4, 4, .4, 0, 0, 0), C.dgy); tilt = COLUMN
  } else if (id === 'HAZ27') { swDash(C.red)
  } else if (['FSW76', 'ACS', 'DSW176', 'RWS82'].includes(id)) { swDash(id === 'FSW76' ? C.dgy : C.blk)
  } else if (/^HSS_|^WS_/.test(id)) { add(K.rbox(3.6, 1.6, 4, .3, 0, 0, -1), C.dgy); add(K.rbox(3, 1.3, 1, .4, 0, 0, 1.2), C.blk)
  } else if (/^DS|^TGS|^GBS/.test(id)) { plunger()
  } else if (id === 'BRSW21') { add(K.cyl(1.1, 5, 'x'), C.wht); add(K.cyl(.5, 2, 'x', -3.4), C.blk); add(K.rbox(2, 2, 2, .3, 3.4, 0, 0), C.blk)
  } else if (id === 'INH24') { add(K.rbox(5, 3, 6, .4), C.blk); add(K.cyl(1.2, 1, 'y', 0, -2, 0), C.stl)
  } else if (id === 'PS223') { add(K.cyl(3.4, 18, 'z', 0, 0, -9), C.blk); add(K.hex(1.2, 1.4, 'z', 0, 0, 1), C.stl); add(K.rbox(1.6, 1.4, 2, .3, 0, 0, 2.6), C.blk)
  } else if (id === 'OPS59') { add(K.hex(1.2, 1, 'y'), C.stl); add(K.cyl(1.6, 2.6, 'y', 0, -1.6, 0), C.stl); add(K.cyl(.3, 1, 'y', 0, -3.4, 0), C.brass)
  } else if (id === 'BS65') { add(K.rbox(7, 3, 2.2, .6), C.blk); add(K.box(1.4, 2, .3, -1.4, 0, 1.2), C.red)
  } else if (id === 'ODB109') { add(K.rbox(1.6, .7, 1.1, .3), C.blk); add(K.box(.8, .3, .5, 0, .45, .1), 0xe8c22a)
  } else if (id === 'TPS218') { add(K.rbox(4, 2, 4.4, .4), C.blk); add(K.rbox(1.6, 1.4, 1.6, .3, 0, 1.6, 2.6), C.blk)
  } else if (id === 'HSW73') { add(K.rbox(1.2, 9, 6, .8), C.blk); tilt = COLUMN
  } else if (kind === 'switch') { add(K.rbox(3, 2.4, 2.4, .4), C.blk)
  } else if (id === 'CTG') { add(K.tube([[-4, 0, 3], [0, 0, 0], [4, 0, -4]], 1.6), C.rub)
  } else if (id === 'C214') { plug(6, 2.2, 4, C.blk)
  } else if (id === 'C217') { add(K.rbox(5, 4, 1.5, .3), C.blk)
  } else if (kind === 'connector') { plug()
  } else if (kind === 'junction') { add(K.rbox(9, 6, 5, .5), C.blk)
  } else if (kind === 'splice') { add(K.cyl(.45, 3, 'x'), C.blk)
  } else if (kind === 'ground') { // bolt head, washer and ring terminal on the metal
    add(K.cyl(1.15, .25, 'z', 0, 0, 0), C.stl); add(K.cyl(.95, .25, 'z', 0, 0, .25), C.cu); add(K.box(1.8, .7, .1, 1.5, 0, .3), C.cu); add(K.hex(.8, .7, 'z', 0, 0, .75), C.stl); base = panelFace(); if (base === '-z' && pz > 60) base = '-z';
  } else add(K.rbox(3, 3, 3, .4), C.gry);
  // fixings: relays, modules, junction boxes and horns get mounting tabs with screws on the face they bolt to (built at -z before the turn)
  if ((kind === 'relay' || kind === 'module' || kind === 'junction' || icon === 'horn') && !/cluster|steering wheel|airbag|reel/i.test(c.location.text || '')) {
    const bb = K.merge(L); bb.computeBoundingBox(); const b = bb.boundingBox, z0 = b.min.y, x0 = b.min.x, x1 = b.max.x, ym = (b.min.z + b.max.z) / 2, big = (x1 - x0) > 12;
    const tab = (x, y) => { add(K.box(2.4, 2.4, .3, x, y, z0 + .15), C.stl); add(K.hex(.55, .45, 'z', x, y, z0 + .55), C.stl); add(K.cyl(.75, .12, 'z', x, y, z0 + .36), C.stl) };
    if (big) { for (const x of [x0 - 1, x1 + 1]) for (const y of [b.min.z + 1.5, b.max.z - 1.5]) tab(x, y) } else { tab(x0 - 1.1, ym); tab(x1 + 1.1, ym) }
  }
  const g = K.merge(L);
  const R = { '+y': ['x', -Math.PI / 2], '-y': ['x', Math.PI / 2], '+x': ['y', Math.PI / 2], '-x': ['y', -Math.PI / 2] }[base];
  if (R) K.rot(g, R[0], R[1]);
  if (tilt) K.rot(g, 'y', tilt);
  return g;
}

/* ---- the car itself (display only) ---- */
function buildCar3D(E) {
  const { T, sc, P, M, name, box, bar, quad, lines, dm, fx, rx, dark, lineM, paint, door, glass, trim, rubber, chrome, fabric, plastic, metal, engine, radM, tankM, fuelline, cargo, fluid, head, amber, red, white, plate } = E;
  const K = geoKit(T), C = CC;
  const VC = f => M(0xffffff, { vertexColors: true, roughness: .55 }, f);
  const mBody = VC(1), mShell = VC(1), mMech = VC(2.8), mEng = VC(3), mInt = VC(2.6), mUnder = VC(3.2), mTrim = VC(3.2);
  /* surface types: each merged part is split into paint, bright metal, rubber/black plastic, fabric and the rest, so they shade differently */
  const fabTex = (() => { const cv = document.createElement('canvas'); cv.width = cv.height = 128; const g = cv.getContext('2d'), d = g.createImageData(128, 128);
    for (let i = 0; i < 128 * 128; i++) { const x = i % 128, y = i / 128 | 0, v = 140 + 60 * Math.random() + 30 * Math.sin(x * 1.6) * Math.sin(y * 1.6); d.data.set([v, v, v, 255], i * 4) } g.putImageData(d, 0, 0);
    const t = new T.CanvasTexture(cv); t.wrapS = t.wrapT = T.RepeatWrapping; t.repeat.set(.6, .6); return t })();
  const KIND = new Map([[C.paint, 'p'], [C.alu, 'm'], [C.stl, 'm'], [C.chrome, 'm'], [C.brass, 'm'], [C.cu, 'm'], [0xa8aeb5, 'm'], [0x9fb7c9, 'm'], [0x7a828a, 'm'],
    [C.blk, 'r'], [C.rub, 'r'], [0x1a1c1f, 'r'], [0x24272b, 'r'], [0x111316, 'r'], [C.fab, 'f'], [C.tan, 'f'], [0x55504a, 'f'], [0xcfc8b8, 'f'], [0x585b60, 'f'], [0x5b5f64, 'f']]);
  const PROPS = { o: { roughness: .6, envMapIntensity: .6 }, p: { roughness: .3, metalness: .45 }, m: { roughness: .28, metalness: .85 }, r: { roughness: .9, envMapIntensity: .5 }, f: { roughness: 1, bumpMap: fabTex, bumpScale: .12, envMapIntensity: .35 } };
  const MATS = {}, mat = (f, k) => MATS[f + k] || (MATS[f + k] = M(0xffffff, { vertexColors: true, ...PROPS[k] }, f));
  const put = (list, m0, n, note) => {
    const f = m0.userData.f || 0, grp = {};
    for (const it of list) { const k = KIND.get(it[1]) || 'o'; (grp[k] = grp[k] || []).push(it) }
    const ks = Object.keys(grp).sort((a, b) => grp[b].length - grp[a].length);
    const m = new T.Mesh(K.merge(grp[ks[0]]), f ? mat(f, ks[0]) : m0); m.position.copy(P([0, 0, 0])); sc.add(m); if (n) name(m, n, note);
    for (const k of ks.slice(1)) { const c = new T.Mesh(K.merge(grp[k]), f ? mat(f, k) : m0); m.add(c); if (n) { c.userData.ctx = m.userData.ctx; c.userData.skin = m.userData.skin } }
    return m };
  const L = s => s > 0 ? 'Left' : 'Right';
  const yW = 82, yR = 78, ar = 37.5;

  /* ---- body shell: side profile extruded across the car, with real wheel arches ---- */
  {
    const sh = new T.Shape(), S = (x, z) => [x - 242, z];
    sh.moveTo(...S(5, 30)); sh.lineTo(...S(4, 70)); sh.lineTo(...S(6, 76)); sh.lineTo(...S(12, 80.5)); sh.lineTo(...S(149, 89)); sh.lineTo(...S(156, 92.5));
    sh.lineTo(...S(478, 94)); sh.lineTo(...S(484.5, 92)); sh.lineTo(...S(485, 36)); sh.lineTo(...S(482, 29));
    sh.lineTo(...S(rx + ar + 4, 29)); sh.absarc(rx - 242, 30, ar, 0, Math.PI, false); sh.lineTo(...S(fx + ar + 4, 29)); sh.absarc(fx - 242, 30, ar, 0, Math.PI, false); sh.lineTo(...S(8, 29)); sh.lineTo(...S(5, 30));
    const bw = dm.width - 6;
    const lg = new T.ExtrudeGeometry(sh, { depth: bw, bevelEnabled: true, bevelThickness: 2.5, bevelSize: 2.5, bevelSegments: 3, curveSegments: 20 }); lg.translate(0, 0, -bw / 2);
    const shell = new T.Mesh(lg, paint); sc.add(shell); name(shell, 'Body', 'The steel body shell. Every ground point bolts to it.'); sc.add(new T.LineSegments(new T.EdgesGeometry(lg, 30), lineM));
  }
  /* roof with rain gutters and roof rails, pillars and glass */
  box(232, 472, -yR, yR, 141, 145.5, paint, 'Roof', 'Steel roof skin over cross bows; the headliner hangs about 4 cm below it.', true);
  put([[K.box(236, 2 * yR - 8, 1.2, 354, 0, 138.6), 0xcfc8b8], [K.box(3, 2 * yR - 6, 4, 262, 0, 140), C.stl], [K.box(3, 2 * yR - 6, 4, 345, 0, 140), C.stl], [K.box(4, 2 * yR - 6, 5, 232, 0, 140), C.stl], [K.box(4, 2 * yR - 6, 5, 470, 0, 140), C.stl]], mInt, 'Headliner and roof bows');
  const trimL = [];
  for (const s of [1, -1]) {
    trimL.push([K.box(240, 1.2, 1.4, 352, s * (yR - .2), 145.6), C.chrome]); // gutter
    trimL.push([K.box(196, 2.2, 1.6, 368, s * (yR - 8), 148.2), C.blk], [K.box(5, 3, 3, 272, s * (yR - 8), 146.6), C.blk], [K.box(5, 3, 3, 464, s * (yR - 8), 146.6), C.blk]); // roof rails
    // body-side rubbing strip and wheel-arch lips
    for (const [a, b] of [[8, fx - ar - 3], [fx + ar + 3, rx - ar - 3], [rx + ar + 3, 482]]) trimL.push([K.box(b - a, 1.2, 4, (a + b) / 2, s * 86.2, 58), C.blk]);
    for (const x of [fx, rx]) trimL.push([K.tor(ar + 1.5, .8, 'y', x, s * 85.8, 30, Math.PI, 24), C.blk]);
    // door seams and handles
    for (const [x0, x1] of [[159, 261], [263, 344]]) { trimL.push([K.box(.4, .4, 58, x0, s * 86, 63), C.dgy], [K.box(.4, .4, 58, x1, s * 86, 63), C.dgy], [K.rbox(10, 1.4, 2.4, .5, x1 - 16, s * 86.6, 84), C.chrome]) }
    trimL.push([K.rbox(9, 1.4, 2.4, .5, 474, s * 86.4, 84), C.chrome]);
    // pillars
    bar([156, s * (yW - 1.5), 92], [230, s * (yR - 1.5), 141], 3.2, trim, L(s) + ' A-pillar'); bar([262, s * (yW - 3), 92], [262, s * (yR - 3), 141], 4.4, trim, L(s) + ' B-pillar'); bar([345, s * (yW - 2.5), 92], [345, s * (yR - 2.5), 141], 3.4, trim, L(s) + ' C-pillar'); bar([480, s * (yW - 3), 92], [469, s * (yR - 3), 142], 5, trim, L(s) + ' D-pillar');
    trimL.push([K.box(150, 12, 9, 236, s * 79, 30.5), C.dgy]); // sill (rocker) box section under the doors
    quad([[160, s * yW, 93], [259, s * yW, 93], [259, s * yR, 141], [229, s * yR, 141]], glass, L(s) + ' front door window'); quad([[265, s * yW, 93], [342, s * yW, 93], [342, s * yR, 141], [265, s * yR, 141]], glass, L(s) + ' rear door window'); quad([[348, s * yW, 93], [479, s * yW, 93], [470, s * yR, 141], [348, s * yR, 141]], glass, L(s) + ' rear side window');
    box(159, 261, s > 0 ? 74 : -86.4, s > 0 ? 86.4 : -74, 35, 93, door, L(s) + ' front door', (s > 0 ? 'Driver side. The fuse block is behind the kick panel just ahead of this door.' : 'Passenger side. The LH unit and main relay are behind the kick panel ahead of this door.') + ' About 12 cm thick from the outer skin to the trim panel; the window motor and regulator sit inside.');
    box(263, 344, s > 0 ? 74 : -86.4, s > 0 ? 86.4 : -74, 35, 93, door, L(s) + ' rear door', 'About 12 cm thick from the outer skin to the trim panel.');
    for (const [x0, x1, xt] of [[160, 260, 229], [264, 343, 265]]) { bar([x1, s * yW, 93], [x1, s * yR, 141], 1.1, trim); bar([xt, s * yR, 141], [x1, s * yR, 141], 1.1, trim) }
    // mirror: base, arm and housing
    put([[K.box(8, 3, 6, 164, s * 85, 96), C.blk], [K.rbox(11, 12, 8, 1.5, 167, s * 92, 100), C.blk], [K.box(.3, 10.5, 6.5, 161.4, s * 92, 100), 0x9fb7c9]], mTrim, L(s) + ' mirror');
    // lamps as fitted to the body
    box(0, 4, s * 41, s * 67, 60.5, 73.5, head, L(s) + ' headlight'); box(1, 7, s * 68, s * 83, 60, 74, amber, L(s) + ' front turn signal and parking light'); box(16, 26, s * 86, s * 87.5, 64, 70, amber, L(s) + ' front side marker');
    box(481, 486, s * 66, s * 83, 80, 92, red, L(s) + ' tail and brake light'); box(481, 486, s * 66, s * 83, 69, 80, amber, L(s) + ' rear turn signal'); box(481, 486, s * 66, s * 83, 60, 69, white, L(s) + ' reverse light'); box(470, 478, s * 86, s * 87.5, 62, 68, red, L(s) + ' rear side marker');
    // wiper arms and blades (park position)
    put([[K.tube([[150, s * 4, 93], [154, s * 30, 94.5]], .5), C.blk], [K.box(1.2, 46, 1.2, 152, s * 26, 94.6), C.rub]], mTrim, s > 0 ? 'Driver wiper' : 'Passenger wiper');
  }
  put(trimL, mTrim, 'Body trim', 'Rubbing strips, arch lips, gutters, roof rails and door handles.');
  quad([[156, -yW, 93], [156, yW, 93], [230, yR, 141], [230, -yR, 141]], glass, 'Windshield'); quad([[482.5, -62, 97], [482.5, 62, 97], [471.5, 58, 140], [471.5, -58, 140]], glass, 'Tailgate window');
  box(476, 487, -66, 66, 36, 96, door, 'Tailgate', 'The wagon rear door, about 11 cm thick below the glass. The rear wiper motor sits inside it, centred just under the window.');
  for (const s of [1, -1]) bar([482.5, s * 64, 96], [471.5, s * 60, 141], 1.6, trim); bar([482.5, -64, 96.5], [482.5, 64, 96.5], 1.6, trim); bar([471.5, -60, 141], [471.5, 60, 141], 1.6, trim);
  /* rear wiper: spindle through the tailgate just under the glass, arm parked along the bottom of the window */
  put([[K.cyl(1.4, 2, 'x', 487.4, 0, 92), C.blk], [K.tube([[488, 0, 92], [486, -6, 95], [483.6, -24, 98.4]], .55), C.blk], [K.box(1.2, 40, 1.4, 483.2, -22, 99.2), C.rub]], mTrim, 'Rear wiper arm and blade', 'Parks along the bottom of the tailgate glass. The motor (83) is inside the tailgate behind the trim, on the same spindle.'); box(486, 487.5, -26, 26, 50, 63, plate, 'Licence plate'); put([[-20, 52.5], [20, 52.5], [-20, 60.5], [20, 60.5]].map(([y, z]) => [K.cyl(.6, .3, 'x', 487.7, y, z), C.chrome]), mTrim, 'Licence plate screws');
  box(474, 478, -16, 16, 139, 142, red, 'High-mounted brake light');
  /* US 5-mph bumpers: aluminium beam, black rubber top and wrap-around end caps */
  for (const [x, f, n] of [[-1, -1, 'Front bumper'], [489, 1, 'Rear bumper']]) {
    const l = [[K.rbox(8, 140, 12, 2, x, 0, 44), C.alu], [K.rbox(8.6, 141, 3.6, 1.4, x, 0, 50), C.blk], [K.box(2, 30, 4, x + f * 4, 0, 39), C.blk]];
    for (const s of [1, -1]) l.push([K.rot(K.rbox(8, 22, 14, 2.5, x - f * 5, s * 76, 44), 'z', -s * f * .55, x - f * 5, s * 76, 44), C.blk]);
    l.push([K.box(4, 14, 4, x - f * 6, 52, 44), C.stl], [K.box(4, 14, 4, x - f * 6, -52, 44), C.stl]);
    put(l, mTrim, n, 'Energy-absorbing US bumper on two shock absorbers.');
  }
  /* grille: chrome surround, egg-crate, centre badge */
  {
    const l = [[K.rbox(2.4, 80, 1.6, .5, 2.2, 0, 74), C.chrome], [K.rbox(2.4, 80, 1.6, .5, 2.2, 0, 59), C.chrome], [K.rbox(2.4, 1.6, 16, .5, 2.2, 39.2, 66.5), C.chrome], [K.rbox(2.4, 1.6, 16, .5, 2.2, -39.2, 66.5), C.chrome], [K.box(2, 76, 13, 3, 0, 66.5), C.blk]];
    for (let y = -36; y <= 36; y += 4) l.push([K.box(1, .4, 12.6, 1.6, y, 66.5), C.dgy]);
    for (let z = 61; z <= 72; z += 3) l.push([K.box(1, 76, .4, 1.6, 0, z), C.dgy]);
    l.push([K.box(.6, 1.6, 15, 1, 0, 66.5), C.chrome], [K.rot(K.box(.6, 1.4, 22, 1, 0, 66.5), 'x', -.65, 1, 0, 66.5), C.chrome]);
    put(l, mTrim, 'Grille');
  }
  put([[K.prof([[13, 80.6], [150, 89.2], [150, 92], [13, 83.2]], -70, 70), C.paint]], mBody, 'Hood', 'Lift it for the battery, 25A in-line fuse, junction box and the intake manifold grounds. It follows the body line, rising from the grille to the windshield.');

  /* ---- wheels: 185/70R14 tyres (section 18.5 cm, sidewall 13 cm, 61.5 cm across) on 14 × 5.5 styled steel wheels, 5 × 108 mm, five lug bolts ---- */
  {
    const V2 = p => new T.Vector2(p[0], p[1]);
    const tyreL = [[new T.LatheGeometry([[17.9, -8.4], [19.5, -9], [24, -9.5], [28, -9], [29.8, -7.8], [30.6, -6], [30.8, -3], [30.8, 3], [30.6, 6], [29.8, 7.8], [28, 9], [24, 9.5], [19.5, 9], [17.9, 8.4]].map(V2), 72), 0x1b1e22]];
    for (const y of [-3.6, 0, 3.6]) tyreL.push([new T.TorusGeometry(30.62, .22, 6, 96).rotateX(Math.PI / 2).translate(0, y, 0), 0x0b0c0e]); // circumferential grooves
    for (let i = 0; i < 64; i++) for (const [y, o] of [[-5.4, 0], [-1.8, .5], [1.8, 0], [5.4, .5]]) { const a = (i + o) * Math.PI * 2 / 64; // staggered tread-block sipes
      tyreL.push([new T.BoxGeometry(.24, 3, .45).rotateY(-a).translate(Math.cos(a) * 30.7, y, Math.sin(a) * 30.7), 0x0b0c0e]) }
    for (const y of [-9.3, 9.3]) tyreL.push([new T.TorusGeometry(21.5, .35, 6, 72).rotateX(Math.PI / 2).translate(0, y, 0), 0x24272b]); // sidewall rib
    const tyreG = K.merge(tyreL);
    const W = 0xb4b9be, rimL = [[new T.LatheGeometry([[17.8, -7.4], [18.7, -7.4], [18.7, -6.6], [17.4, -5.8], [16.6, -2], [16.6, 2], [17.4, 5.8], [18.7, 6.6], [18.7, 7.4], [17.8, 7.4]].map(V2), 64), W],
      [new T.LatheGeometry([[16.6, 1.2], [15.4, 3.2], [12.4, 4.2], [9, 4], [7.4, 5.2], [3.4, 5.2], [3.4, 4.2]].map(V2), 64), W]];
    for (let i = 0; i < 5; i++) { const a = (i + .5) * Math.PI * 2 / 5, b = i * Math.PI * 2 / 5;
      rimL.push([new T.CylinderGeometry(1.7, 1.7, .4, 16).scale(1.7, 1, 1).rotateY(-a).translate(Math.cos(a) * 12.2, 4.3, Math.sin(a) * 12.2), 0x101214]); // ventilation slots between the spokes
      rimL.push([new T.CylinderGeometry(.95, .95, 1.3, 6).translate(Math.cos(b) * 5.4, 5.9, Math.sin(b) * 5.4), C.stl], [new T.CylinderGeometry(1.15, 1.25, .4, 16).translate(Math.cos(b) * 5.4, 5.3, Math.sin(b) * 5.4), C.stl]) } // lug bolts and seats
    rimL.push([new T.CylinderGeometry(3.3, 3.3, .9, 24).translate(0, 6, 0), C.blk], [new T.CylinderGeometry(1.6, 1.6, .2, 20).translate(0, 6.5, 0), C.chrome]); // centre cap with emblem
    const rimG = K.merge(rimL), discG = K.merge([[K.cyl(13.1, 2.2, 'z'), C.stl], [K.cyl(7, 4, 'z', 0, 0, -2), C.stl]]);
    for (const [x, t, fr] of [[fx, dm.track_front, 'front'], [rx, dm.track_rear, 'rear']]) for (const s of [1, -1]) {
      const c = P([x, s * t / 2, dm.wheel_radius]), rot = s > 0 ? Math.PI / 2 : -Math.PI / 2;
      const a = new T.Mesh(tyreG, mat(3.5, 'r')); a.rotation.x = rot; a.position.copy(c); sc.add(a); name(a, L(s) + ' ' + fr + ' wheel', '185/70R14 tyre on a 14 × 5.5 steel wheel, 5 × 108 mm, held by five lug bolts.');
      const b = new T.Mesh(rimG, mat(3.5, 'm')); b.rotation.x = rot; b.position.copy(c); sc.add(b); b.userData.ctx = a.userData.ctx;
      const d = new T.Mesh(discG, mat(3.2, 'm')); d.rotation.x = -rot; d.position.copy(P([x, s * (t / 2 - 8), dm.wheel_radius])); sc.add(d); name(d, L(s) + ' ' + fr + ' brake disc');
      // caliper on the trailing side of the disc, with its two mounting bolts and the flexible hose
      const cx = x + 10, cy = s * (t / 2 - 8), cz = dm.wheel_radius + 6;
      put([[K.rbox(6, 7, 10, 1.2, cx, cy, cz), C.cast], [K.rbox(4, 2, 7, .6, cx + 1, cy - s * 3.2, cz), 0x8a6a4a], [K.hex(.8, 1.4, 'y', cx, cy - s * 4.4, cz + 3.5), C.stl], [K.hex(.8, 1.4, 'y', cx, cy - s * 4.4, cz - 3.5), C.stl],
        [K.tube([[cx - 1, cy - s * 3, cz + 5], [cx - 4, cy - s * 8, cz + 14], [cx - 8, cy - s * 12, cz + 18]], .45), C.blk]], mUnder, L(s) + ' ' + fr + ' brake caliper', 'Bolted to the ' + (fr === 'front' ? 'strut' : 'axle') + ' with two bolts; the flexible hose feeds it from the steel brake line.');
    }
  }
  /* ---- suspension and driveline ---- */
  {
    const l = [[K.rbox(24, 98, 8, 1, 86, 0, 24), C.cast]];
    for (const s of [1, -1]) {
      l.push([K.cyl(2.4, 34, 'z', 108, s * 60, 56), C.stl], [K.cyl(3.4, 20, 'z', 108, s * 60, 48), C.blk], [K.lathe([[11, 0], [10.5, 6], [8.5, 12], [5, 14.5], [0, 15]], 'z', 108, s * 60, 72), C.paint], [K.cyl(1, 2, 'z', 108, s * 60, 87.5), C.stl]); // strut, damper, tower dome
      for (let i = 0; i < 7; i++) l.push([K.tor(7, .9, 'z', 108, s * 60, 52 + i * 2.8, Math.PI * 2, 18), 0x353a40]);
      l.push([K.tube([[94, s * 24, 25], [fx, s * 62, 27]], 1.6), C.stl], [K.tube([[78, s * 24, 25], [fx - 4, s * 60, 27]], 1.2), C.stl]); // control arm + radius rod
      l.push([K.tube([[250, s * 48, 26], [rx, s * 48, 30]], 2.2), C.stl], [K.tube([[262, s * 30, 30], [rx - 10, s * 52, 34]], 1.4), C.stl]); // trailing arm + torque rod
      for (let i = 0; i < 8; i++) l.push([K.tor(5.5, .9, 'z', rx - 4, s * 46, 38 + i * 3, Math.PI * 2, 18), 0x353a40]);
      l.push([K.cyl(1.8, 26, 'z', rx + 14, s * 52, 48), C.blk]);
    }
    l.push([K.cyl(3.2, 124, 'y', rx, 0, 32), C.cast], [K.lathe([[0, -9], [9, -6], [12, 0], [11, 6], [6, 9], [0, 10]], 'x', rx - 6, 0, 32), C.cast], [K.cyl(12, 2, 'x', rx + 3, 0, 32), C.cast]); // axle and diff
    l.push([K.cyl(3.2, 118, 'x', 270, 0, 31), C.blk], [K.cyl(4.6, 6, 'x', 270, 0, 31), C.stl]); // propshaft with centre bearing
    put(l, mUnder, 'Suspension and rear axle', 'MacPherson struts at the front, live rear axle on coil springs with trailing arms and a Panhard rod.');
  }

  /* ---- body structure under the skin: front frame rails, radiator support, cowl, floor pan with tunnel, rear rails ---- */
  {
    const l = [];
    for (const s of [1, -1]) {
      l.push([K.prof([[2, 30], [150, 28], [150, 36], [2, 38]], s > 0 ? 44 : -52, s > 0 ? 52 : -44), C.stl]); // front frame rail (box section) under the inner fender
      l.push([K.prof([[330, 26], [360, 38], [400, 38], [486, 36], [486, 44], [400, 46], [360, 46], [330, 34]], s > 0 ? 44 : -52, s > 0 ? 52 : -44), C.stl]); // rear rail, kicked up over the axle
      l.push([K.box(4, 4, 46, 20, s * 64, 60), C.stl]); // radiator support side post
      for (const z of [44, 76]) l.push([K.hex(.7, 1.2, 'x', 17.6, s * 64, z), C.stl]);
    }
    l.push([K.box(4, 132, 4, 20, 0, 82), C.stl], [K.box(4, 132, 4, 20, 0, 38), C.stl]); // radiator support upper and lower cross members
    for (const y of [-40, -20, 20, 40]) l.push([K.hex(.7, 1, 'z', 20, y, 84.5), C.stl]);
    l.push([K.prof([[150, 86], [158, 88], [158, 93], [150, 92]], -78, 78), C.dgy], [K.box(10, 140, .4, 154, 0, 92.9), C.blk]); // cowl panel and its grille
    l.push([K.box(200, 20, 2, 236, 0, 21), C.stl]); // floor pan centre (under the tunnel)
    for (const x of [205, 330, 432]) l.push([K.box(6, 150, 4, x, 0, 20), C.stl]); // floor cross members
    l.push([K.box(3, 134, 8, 485.5, 0, 33), C.stl]); // rear panel below the tailgate
    put(l, mUnder, 'Body frame and floor structure', 'Unit body: front frame rails under the inner fenders, radiator support, cowl, floor cross members, rear rails over the axle and the rear panel. The engine crossmember and the rear axle arms bolt to these.');
    // floor carpet over the transmission tunnel, footwells and rear floor
    const fl = [[K.profX([[-80, 22], [-17, 22], [-12, 40], [12, 40], [17, 22], [80, 22], [80, 25], [17.5, 25], [13, 43], [-13, 43], [-17.5, 25], [-80, 25]], 153, 300), 0x4c4f54],
      [K.profX([[-80, 22], [-12, 22], [-8, 32], [8, 32], [12, 22], [80, 22], [80, 25], [12.5, 25], [8.5, 35], [-8.5, 35], [-12.5, 25], [-80, 25]], 300, 358), 0x4c4f54]];
    put(fl, mInt, 'Floor and carpet', 'Moulded carpet over the floor pan, with the transmission tunnel down the middle.');
    // door and tailgate hinges, each held by bolts
    const h = [];
    for (const s of [1, -1]) for (const [x, z] of [[158.6, 50], [158.6, 80], [262.8, 46], [262.8, 76]]) { h.push([K.rbox(4, 3, 7, .6, x, s * 84.6, z), C.dgy], [K.cyl(.7, 4.4, 'z', x + 1.4, s * 85.6, z), C.stl]);
      for (const dz of [-2, 2]) h.push([K.hex(.6, .8, 'y', x - 1, s * 86.4, z + dz), C.stl]) }
    for (const s of [1, -1]) h.push([K.rbox(6, 4, 2, .6, 476, s * 40, 142.8), C.dgy], [K.hex(.6, .8, 'z', 474, s * 40, 144), C.stl], [K.hex(.6, .8, 'z', 478, s * 40, 144), C.stl]);
    put(h, mTrim, 'Door and tailgate hinges', 'Each front door hangs on two hinges bolted to the A-pillar, each rear door on the B-pillar; the tailgate on two hinges at the roof.');
    // window seals: rubber surrounds on the windshield, tailgate glass and fixed rear side windows
    const sl = [];
    const edge = (pts, r = .75) => pts.forEach((p, i) => sl.push([K.tube([p, pts[(i + 1) % pts.length]], r, false, 2), C.rub]));
    edge([[156, -80, 93], [156, 80, 93], [230, 77, 141], [230, -77, 141]]);
    for (const s of [1, -1]) edge([[348, s * 82, 93], [479, s * 82, 93], [470, s * 78, 141], [348, s * 78, 141]], .6);
    put(sl, mTrim, 'Window seals', 'Rubber surrounds that hold the fixed glass: windshield and rear side windows.');
  }
  /* ---- steering, brake and fuel lines, mounts, exhaust hangers ---- */
  {
    const st = [[K.cyl(2.4, 66, 'y', 80, 0, 30), C.alu]];
    for (const s of [1, -1]) {
      for (let i = 0; i < 6; i++) st.push([K.cyl(i % 2 ? 2.6 : 3.2, 1.6, 'y', 80, s * (34 + i * 1.6), 30), C.rub]); // rack boots
      st.push([K.tube([[80, s * 43, 30], [fx - 12, s * 60, 31]], .8), C.stl], [K.sph(1.4, fx - 12, s * 60, 31), C.stl]); // tie rod and end
      st.push([K.rbox(4, 5, 4, .6, 80, s * 26, 25.5), C.rub], [K.hex(.7, 3, 'z', 80, s * 26, 23), C.stl]); // rack mounting bushes and bolts
    }
    st.push([K.cyl(3, 8, 'z', 82, 26, 34), C.alu], [K.tube([[82, 26, 38], [118, 30, 50], [150, 34, 62], [178, 37, 74]], 1), C.stl], [K.sph(1.8, 118, 30, 50), C.stl]); // pinion and intermediate shaft with U-joint, up through the firewall to the column
    put(st, mUnder, 'Steering rack and linkage', 'Rack-and-pinion on the front crossmember, two bolts through rubber bushes; tie rods out to the strut steering arms; the intermediate shaft runs up through the firewall to the column.');
    const bl = [];
    const line = (pts, r = .3, col = C.cu) => bl.push([K.tube(pts, r, false, pts.length * 14), col]);
    line([[132, 52, 76], [138, 62, 62], [148, 66, 30], [300, 66, 23], [336, 40, 27], [rx - 6, 20, 34], [rx, 50, 36], [rx + 8, 58, 38]]); // to the rear axle
    line([[128, 46, 77], [118, 58, 62], [fx + 4, 58, 50], [fx + 6, 60, 40]]); // left front
    line([[128, 50, 77], [146, 20, 72], [146, -40, 64], [120, -58, 56], [fx + 4, -58, 50], [fx + 6, -60, 40]]); // right front, along the firewall
    line([[372, -30, 20], [340, -30, 17], [316, -46, 17], [160, -44, 24], [124, -32, 58], [112, 26, 82]], .45, 0xb7b0a0); // fuel return
    for (const x of [200, 260, 330]) bl.push([K.rbox(2, 8, 2, .3, x, -42, 19.6), C.blk]); // line clips under the floor
    put(bl, mUnder, 'Brake and fuel lines', 'Steel brake lines from the master cylinder to each wheel (front pair along the firewall and inner fenders, rear line along the left floor to the axle), and the fuel return line beside the feed, held in plastic clips.');
    const mt = [];
    for (const s of [1, -1]) mt.push([K.rbox(7, 6, 6, 1, 112, s * 20, 29), C.rub], [K.box(9, 7, 1, 112, s * 20, 32.5), C.stl], [K.hex(.8, 1, 'z', 109, s * 20, 33.5), C.stl], [K.hex(.8, 1, 'z', 115, s * 20, 33.5), C.stl]); // engine mounts on the crossmember
    mt.push([K.rbox(10, 80, 4, .8, 206, 0, 22), C.stl], [K.rbox(8, 8, 5, 1, 206, 0, 26.5), C.rub], [K.hex(.8, 1, 'z', 206, 36, 24.5), C.stl], [K.hex(.8, 1, 'z', 206, -36, 24.5), C.stl]); // transmission crossmember and mount
    for (const x of [225, 300, 430, 470]) mt.push([K.tor(1.8, .6, 'x', x, -32, 23), C.rub], [K.cyl(.4, 5, 'z', x, -32, 23.5), C.stl]); // exhaust rubber hangers
    put(mt, mUnder, 'Engine, transmission and exhaust mounts', 'Two rubber engine mounts bolted to the front crossmember, a rubber transmission mount on its own crossmember, and rubber rings hanging the exhaust.');
  }
  /* ---- engine bay ---- */
  box(150, 153, -80, 80, 30, 92, M(0x8a939e, {}, 1.3), 'Firewall', 'The engine harness passes through it on the right to the LH unit and main relay.');
  for (const s of [1, -1]) put([[K.prof([[20, 40], [150, 40], [150, 85], [128, 85], [20, 79]], s > 0 ? 59 : -61, s > 0 ? 61 : -59), C.stl]], VC(1.4), L(s) + ' inner fender');
  put([[K.box(19, 29, 1, 55, 44, 62), C.blk], [K.box(19, 1, 4, 55, 29.5, 64), C.blk], [K.box(1, 29, 4, 45.5, 44, 64), C.blk], [K.box(1.2, 24, .8, 55, 44, 81.6), C.blk], [K.cyl(.45, 20, 'z', 55, 32.5, 72), C.stl], [K.cyl(.45, 20, 'z', 55, 55.5, 72), C.stl], [K.hex(.8, .8, 'z', 55, 32.5, 82.4), C.stl], [K.hex(.8, .8, 'z', 55, 55.5, 82.4), C.stl]], mMech, 'Battery tray', 'Tray, clamp bar and the two J-bolts with nuts that hold the battery down.');
  put([[K.rbox(7, 1.6, 32, .4, 172, 69.4, 48.5), C.ivory], [K.rbox(8, .6, 34, .3, 172, 70.4, 48.5), C.blk], [K.hex(.5, .6, 'y', 172, 68.5, 66.2), C.stl], [K.hex(.5, .6, 'y', 172, 68.5, 30.8), C.stl]], mInt, 'Fuse block', 'Sixteen ceramic fuses behind the left kick panel cover, fuse 1 at the top.');
  /* ---- engine bay, laid out from the Haynes engine-bay photo (fig. 1-3): battery, air cleaner, brake master cylinder,
     power steering and both dipsticks on the left; washer bottle and coolant tank on the right; radiator across the front ---- */
  const mBay = VC(4.6), mFluid = VC(3.6);
  const hull = P2 => { P2 = P2.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]); const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lo = [], up = []; for (const p of P2) { while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p) }
    for (const p of P2.slice().reverse()) { while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], p) <= 0) up.pop(); up.push(p) } return lo.slice(0, -1).concat(up.slice(0, -1)) };
  /* a V-belt wrapped round pulleys [[y, z, r], ...] in the plane x */
  const belt = (x, pl) => { const pts = []; for (const [y, z, r] of pl) for (let i = 0; i < 36; i++) { const a = i * Math.PI / 18; pts.push([y + Math.cos(a) * (r + .5), z + Math.sin(a) * (r + .5)]) }
    const h = hull(pts), out = []; for (let i = 0; i < h.length; i++) { const a = h[i], b = h[(i + 1) % h.length]; out.push([x, a[0], a[1]]); if (Math.hypot(b[0] - a[0], b[1] - a[1]) > 6) out.push([x, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2]) }
    return new T.TubeGeometry(new T.CatmullRomCurve3(out.map(p => new T.Vector3(p[0], p[2], p[1])), true, 'centripetal'), out.length * 3, .55, 6, true) };
  /* radiator: cross-flow core with side tanks */
  {
    const RX = 28, l = [[K.box(3, 56, 38, RX, 0, 60), 0x4e555c], [K.rbox(4, 6, 42, .8, RX, 31, 60), C.blk], [K.rbox(4, 6, 42, .8, RX, -31, 60), C.blk], [K.cyl(1.8, 5, 'x', RX + 3, 31, 76), C.blk], [K.cyl(1.8, 5, 'x', RX + 3, -31, 44), C.blk], [K.cyl(2.2, 2, 'z', RX, 31, 82), C.stl]];
    for (let z = 43; z < 79; z += 1.5) l.push([K.box(3.2, 56, .15, RX, 0, z), 0x7a828a]);
    put(l, mBay, 'Radiator', 'Cross-flow radiator across the front of the bay, with plastic side tanks. Upper hose from the thermostat housing, lower hose to the water pump.');
    put([[K.tube([[RX + 4, 31, 76], [50, 26, 78], [74, 14, 74], [94, 4, 70]], 2), C.blk], [K.tube([[RX + 4, -31, 44], [50, -26, 42], [74, -12, 46], [92, -6, 50]], 2), C.blk]], mBay, 'Radiator hoses', 'Upper hose from the thermostat housing on the front of the head; lower hose into the water pump.');
    /* shroud, 8-blade fan and viscous clutch on the water-pump shaft */
    const f = [[K.box(4, 58, 3, RX + 5, 0, 39.5), C.blk], [K.box(4, 58, 3, RX + 5, 0, 80.5), C.blk], [K.box(4, 3, 44, RX + 5, 27.5, 60), C.blk], [K.box(4, 3, 44, RX + 5, -27.5, 60), C.blk], [K.rot(K.lathe([[22, 0], [20, 8], [19, 20]], 'x', RX + 7, 0, 58, 32), 'z', Math.PI, RX + 7, 0, 58), C.blk]];
    for (let i = 0; i < 8; i++) f.push([K.rot(K.rot(K.box(.5, 6, 14, 60, 0, 58 + 10), 'x', .35, 60, 0, 68), 'x', i * Math.PI / 4, 60, 0, 58), C.blk]);
    f.push([K.cyl(7, 7, 'x', 66, 0, 58), C.alu], [K.cyl(3, 14, 'x', 76, 0, 58), C.stl]);
    for (let i = 0; i < 12; i++) f.push([K.rot(K.box(6.4, .4, 1, 66, 0, 64.6), 'x', i * Math.PI / 6, 66, 0, 58), C.alu]);
    put(f, mBay, 'Engine cooling fan', 'Belt-driven fan with a viscous clutch, bolted to the water-pump pulley, turning inside the radiator shroud.');
  }
  /* accessory drive: crank, water pump, alternator, A/C compressor and power-steering pump on V-belts */
  {
    const X = 85.5, crank = [0, 42, 8], wp = [0, 58, 6.5], alt = [-36, 60, 3.6], comp = [-32, 40, 6.2], ps = [26, 58, 6];
    const l = [[K.cyl(8, 3, 'x', X, 0, 42), C.stl], [K.cyl(7, 1.2, 'x', X - 2, 0, 42), C.dgy], [K.cyl(2.4, 3, 'x', X - 3.4, 0, 42), C.stl], [K.cyl(6.5, 2.4, 'x', X, 0, 58), C.stl], [K.cyl(6, 2.4, 'x', X, 26, 58), C.stl]];
    l.push([belt(X - .8, [crank, wp, alt]), C.blk], [belt(X + .8, [crank, comp]), C.blk], [belt(X - .2, [[0, 42, 6.8], ps]), C.blk]);
    put(l, mBay, 'Accessory belts and pulleys', 'Three V-belts at the front of the engine: crank to water pump and alternator, crank to A/C compressor, crank to power-steering pump. A slipping alternator belt shows up as low charging voltage.');
    put([[K.rbox(8, 16, 14, 2, 92, 0, 56), C.cast], [K.cyl(3.2, 6, 'x', 88, 0, 58), C.cast], [K.cyl(2, 5, 'x', 91, 6, 50), C.cast], [K.rbox(5, 7, 5, 1, 95, 4, 72), C.cast]], mBay, 'Water pump and thermostat housing', 'Water pump on the front of the block, driven by the accessory belt; the thermostat housing on the front of the head takes the upper radiator hose.');
    put([[K.cyl(6, 12, 'x', 96, 26, 58), C.cast], [K.cyl(4.2, 4, 'x', 103.5, 26, 58), C.cast], [K.tube([[100, 26, 64], [96, 28, 74], [88, 28, 78]], .8), C.blk]], mBay, 'Power steering pump', 'Belt driven, on the left front of the engine, fed from the reservoir above it.');
    put([[K.cyl(6.4, 22, 'x', 98, -32, 40), C.alu], [K.box(10, 4, 4, 100, -26, 46), C.cast]], mBay, 'A/C compressor', 'Low on the right front of the engine. The electromagnetic clutch at its front pulley is part 105 in the A/C circuit.');
  }
  put([[K.rbox(16, 14, 26, 2, 38, -66, 66), 0xd9e6ee], [K.box(15.6, 13.6, 14, 38, -66, 60), 0x5aa9e6], [K.cyl(2, 2, 'z', 38, -66, 80), C.blk], [K.cyl(.4, 30, 'x', 60, -62, 78), C.blk]], mFluid, 'Washer fluid reservoir', 'Translucent bottle in the right front corner. The washer pump (79) sits low on its front face.');
  put([[K.rbox(24, 12, 16, 2, 66, -64, 78), 0xeeeeea], [K.box(23.6, 11.6, 8, 66, -64, 74), 0x66c08a], [K.cyl(2.4, 2.4, 'z', 61, -64, 87), C.blk], [K.tube([[61, -58, 72], [80, -40, 66], [92, -10, 60]], .7), C.blk]], mFluid, 'Coolant expansion tank', 'White plastic tank on the right inner fender, behind the washer bottle (Haynes fig. 1-3). Check the level here when cold.');
  /* B230F engine: 2.3 litre inline 4, longitudinal; intake on the left (driver) side, exhaust on the right */
  {
    const l = [];
    l.push([K.rbox(50, 30, 30, 2, 122, 0, 47), C.cast]); // block, crank centre about z 42
    l.push([K.rbox(44, 26, 10, 2, 120, 0, 27), C.stl]); // oil pan
    l.push([K.rbox(48, 26, 11, 1.5, 123, 0, 67.5), C.alu]); // head
    l.push([K.rbox(46, 18, 6, 2, 123, 0, 76), C.alu]); // cam cover
    for (let x = 103; x <= 143; x += 3.5) l.push([K.box(.8, 16, .8, x, 0, 79.2), 0xa8aeb5]);
    l.push([K.cyl(1.8, 2.4, 'z', 104, -6, 80), C.blk], [K.cyl(2.2, .8, 'z', 104, -6, 81.4), C.yel]); // oil filler cap
    l.push([K.prof([[90, 36], [97, 36], [97, 82], [90, 80]], -14, 14, .8), C.blk]); // timing belt cover
    l.push([K.box(30, 6, 2, 122, 0, 33), C.cast]);
    l.push([K.cyl(4, 8, 'z', 136, -12, 34), C.org]); // oil filter
    put(l, mBay, 'Engine (B230F)', 'Inline 4 cylinder, 2.3 litres, about 50 cm long without the fan. Intake manifold on the left side, exhaust on the right. Oil filler cap on the cam cover, oil filter low on the right.');
    // exhaust manifold: four runners into one downpipe
    const ex = [];
    for (let i = 0; i < 4; i++) { const x = 108 + i * 10; ex.push([K.tube([[x, -13, 66], [x, -20, 64], [126, -24, 56]], 2), 0x6a5a50]) }
    ex.push([K.tube([[126, -24, 56], [134, -24, 44], [140, -22, 34], [150, -24, 26]], 2.6), 0x6a5a50], [K.box(30, 1, 14, 125, -27, 60), C.stl]);
    put(ex, mBay, 'Exhaust manifold and downpipe', 'On the right side of the engine. The O2 sensor is further down the pipe near the catalytic converter.');
    // intake: plenum along the left side, four runners down to the head, throttle body at the front
    const it = [[K.rbox(44, 12, 10, 3, 124, 31, 80), C.alu]];
    for (let i = 0; i < 4; i++) { const x = 109 + i * 10; it.push([K.tube([[x, 28, 76], [x, 22, 72], [x, 14, 68]], 2.2), C.alu]) }
    it.push([K.cyl(3.4, 6, 'x', 100, 31, 82), C.alu], [K.cyl(2, 3, 'y', 101, 35, 82), C.alu], [K.tube([[66, 32, 86], [84, 32, 86], [97, 31, 82]], 4.2), C.blk]);
    put(it, mBay, 'Intake manifold and throttle body', 'Along the left side of the engine. Ground studs 1 to 3 are on it. The rubber intake hose runs forward to the air mass meter.');
    put([[K.cyl(2.2, 10, 'z', 100, 22, 76), C.blk], [K.cyl(4.6, 3, 'z', 100, 22, 82), C.blk], ...[0, 1, 2, 3].map(i => [K.tube([[100, 22, 84], [104 + i * 3, 14, 86], [108 + i * 10, 2, 80]], .45), C.red])], mBay, 'Distributor and plug leads', 'Cap and rotor on the left front of the engine (CHARM). The four plug leads run across the cam cover.');
    // dipsticks: both at the rear left of the engine, just ahead of the firewall (Haynes fig. 1-3, items 1 and 2)
    put([[K.tube([[128, 15, 44], [132, 20, 62], [136, 24, 80], [137, 25, 86]], .5), C.stl], [K.tor(1.6, .45, 'y', 137, 25, 88.4), C.yel]], mBay, 'Engine oil dipstick', 'Rear left of the engine, next to the intake manifold (Haynes fig. 1-3, item 1). Yellow loop handle.');
    put([[K.tube([[160, 12, 46], [152, 20, 62], [145, 28, 80], [144, 29, 86]], .6), C.stl], [K.tor(1.6, .45, 'y', 144, 29, 88.4), C.red]], mBay, 'ATF dipstick', 'Automatic transmission fluid dipstick, rear left of the engine bay just ahead of the firewall (Haynes fig. 1-3, item 2). The tube goes down to the AW71 transmission. Check with the engine running, in P.');
    put([[K.rbox(18, 22, 18, 3, 34, 46, 72), C.blk], [K.rbox(17, 21, 2, 1, 34, 46, 82), C.dgy], [K.tube([[43, 40, 76], [52, 36, 84], [56, 33, 86]], 3.6), C.blk]], mBay, 'Air cleaner housing', 'Front left, ahead of the battery (Haynes fig. 1-3, item 6). The air mass meter bolts to its outlet.');
    put([[K.cyl(11.5, 14, 'x', 143, 48, 80), C.blk], [K.cyl(10, 1.6, 'x', 135.4, 48, 80), C.dgy]], mBay, 'Brake booster', 'Vacuum servo on the firewall, left side. The master cylinder bolts to its front.');
    put([[K.cyl(2.6, 16, 'x', 127, 48, 80), C.alu], [K.box(4, 5, 5, 132, 52, 76), C.alu], [K.rbox(10, 8, 7, 1.2, 126, 48, 86.5), 0xe6e2d0], [K.box(9.6, 7.6, 4, 126, 48, 85), 0xc9a33a], [K.cyl(2.2, 1.8, 'z', 126, 48, 91), C.blk], [K.tube([[132, 52, 76], [138, 60, 72], [150, 62, 70]], .35), C.cu], [K.tube([[128, 46, 77], [138, 40, 72], [150, 40, 66]], .35), C.cu]], mFluid, 'Brake master cylinder and fluid reservoir', 'Left rear of the engine bay on the booster (Haynes fig. 1-3, item 4). Translucent reservoir with MIN/MAX marks; the brake failure switch (62) is on the valve beside it.');
    put([[K.cyl(3.4, 9, 'z', 88, 28, 80), 0xe6e2d0], [K.cyl(3.3, 4, 'z', 88, 28, 78), 0xd08a3a], [K.cyl(3.6, 1.6, 'z', 88, 28, 85.4), C.blk]], mFluid, 'Power steering reservoir', 'Left front of the engine, above the pump (Haynes fig. 1-3, item 7).');
    put([[K.cyl(3.4, 18, 'z', 46, -55, 70), C.blk], [K.tube([[46, -55, 78], [70, -40, 80], [100, -34, 50]], .8), C.alu]], mBay, 'A/C receiver-drier', 'Right front. The A/C pressure switch (223) screws into its top.');
  }
  /* AW71 automatic: bellhousing, case, oil pan and tailshaft */
  put([[K.rot(K.lathe([[0, 0], [21, 0], [20, 6], [14, 18], [12, 44], [8, 50], [5, 50], [4.5, 76], [0, 76]], 'x', 147, 0, 40, 32), 'z', Math.PI, 147, 0, 40), C.alu], [K.rbox(36, 22, 6, 1.5, 180, 0, 26), C.cast], [K.cyl(1.4, 60, 'x', 200, 14, 34), C.blk], [K.cyl(.6, 30, 'x', 190, -12, 30), C.blk]], mBay, 'Automatic transmission (AW71)', 'Four-speed automatic with electric overdrive, behind the engine in the tunnel. The overdrive solenoid (220) is on its left side; the start inhibitor switch is on the selector shaft. Its fluid dipstick comes up at the rear left of the engine bay.');
  /* ---- exhaust and fuel system ---- */
  put([[K.tube([[150, -24, 26], [190, -30, 20], [225, -30, 18]], 2.6), 0x6a5a50], [K.cyl(7, 30, 'x', 207, -30, 19), C.stl], [K.tube([[222, -30, 18], [300, -32, 18], [428, -32, 18]], 2.6), 0x6a5a50], [K.rbox(26, 26, 14, 5, 442, -32, 20), C.stl], [K.tube([[455, -32, 19], [480, -36, 22], [492, -36, 24]], 2.4), 0x6a5a50]], mUnder, 'Exhaust system', 'Downpipe, catalytic converter, pipes and muffler.');
  {
    const l = [[K.rbox(70, 100, 24, 5, 409, 0, 29), 0x8a7a50], [K.tube([[436, -40, 30], [440, -70, 40], [446, -80, 70], [448, -84, 82]], 3), C.stl]];
    put(l, VC(2), 'Fuel tank', 'The tank (feed) pump sits inside it, under an access cover in the cargo floor.');
    put([[K.rbox(28, 22, 13, 1.5, 358, -29, 18), C.stl], [K.cyl(4, 14, 'x', 359, -36, 18), C.stl], [K.rbox(16, 8, 8, 1, 308, -42, 18), C.stl]], mUnder, 'Main pump mounting assembly', 'Holds the main pump, accumulator and check valve just forward of the tank, and tilts down for access (Haynes). The fuel filter is just ahead of it.');
    put([[K.tube([[372, -30, 20], [344, -30, 16], [316, -42, 16], [300, -42, 16], [160, -40, 24], [120, -30, 60], [110, 24, 82]], .5), 0xb7b0a0]], mUnder, 'Fuel lines');
    box(444, 452, -86, -84.5, 76, 88, door, 'Fuel filler door');
  }
  /* ---- interior ---- */
  {
    /* dashboard (1990 240, left-hand drive): upright main panel, cluster hood over three dials, centre stack with
       vents, switch row, climate knobs, radio and ashtray; end vents; glove box on the right (owner's manual p. 7 key) */
    const DK = 0x34383d, BK = 0x1a1c1f, dash = [];
    dash.push([K.prof([[154, 50], [188, 50], [191, 58], [190.5, 72], [192, 80], [190.5, 86], [186, 92], [176, 96], [158, 94]], -80, 80, .8), DK]);
    dash.push([K.box(8, 124, .3, 163, 0, 94.6), 0x111316]); // defroster slot along the windshield
    for (const s of [1, -1]) { dash.push([K.rbox(11, 17, .5, .2, 172, s * 62, 95.8), 0x222528]); for (let i = -3; i <= 3; i++) dash.push([K.box(9, .4, .3, 172, s * 62 + i * 2, 96.1), 0x111316]) } // speaker grilles
    dash.push([K.prof([[178, 97.5], [197, 98], [196.4, 100.6], [187, 101.6], [178, 100]], 19, 57, .5), 0x2a2e33], [K.prof([[185, 85], [194, 86], [197, 98.5], [185, 98.5]], 19, 21.5), 0x2a2e33], [K.prof([[185, 85], [194, 86], [197, 98.5], [185, 98.5]], 54.5, 57), 0x2a2e33]); // cluster hood: visor and side cheeks
    dash.push([K.box(.6, 34, 14, 190.4, 38, 91.5), 0x111316]); // cluster face
    for (const [y, z, r] of [[38, 92.5, 6], [49.5, 92.5, 3.8], [26.5, 92.5, 3.8]]) {
      dash.push([K.cyl(r, .4, 'x', 190.8, y, z), 0x16191c], [K.tor(r + .3, .3, 'x', 191, y, z, Math.PI * 2, 32), 0x8a9096]);
      for (let i = 0; i < 11; i++) { const a = -2.3 + i * 4.6 / 10; dash.push([K.rot(K.box(.12, .35, r * .2, 191.1, y, z + r * .8), 'x', a, 191.1, y, z), 0xf2f2f2]) }
      dash.push([K.rot(K.box(.15, .4, r * .8, 191.2, y, z + r * .35), 'x', .9, 191.2, y, z), 0xff7a1a], [K.cyl(.6, .3, 'x', 191.3, y, z), 0x111316]);
    }
    dash.push([K.box(.3, 30, 2.4, 190.9, 38, 86.3), 0x1c1410]); // warning-lamp strip
    [0xc8352c, 0xe8a32a, 0x2f8f4e, 0xc8352c, 0xe8a32a, 0x3b6fd6, 0xc8352c, 0xe8a32a, 0xc8352c, 0x2f8f4e].forEach((c, i) => dash.push([K.box(.2, 1.6, 1.2, 191.1, 51 - i * 2.9, 86.3), c]));
    dash.push([K.box(.6, 14, 8, 191, 64, 82), 0x2a2e33]); // left switch panel (lights, dimmer)
    // centre stack
    dash.push([K.box(1.2, 28, 42, 192, 0, 74), 0x2a2e33]);
    for (const s of [1, -1]) { dash.push([K.rbox(1.6, 11, 8, .3, 193, s * 6.8, 89.5), BK]); for (let z = 86.7; z < 92.5; z += 1.4) dash.push([K.box(.8, 10, .35, 193.6, s * 6.8, z), 0x2a2e33]) } // centre vents
    dash.push([K.rbox(1.2, 3.4, 2.2, .3, 193, 10.5, 82), BK]); // spare blank (fog-light position)
    dash.push([K.rbox(.8, 26, 8.5, .4, 193, 0, 75), 0x2a2e33], [K.box(.2, 24, .3, 193.5, 0, 71.6), 0x5b6066]); // climate panel
    for (const y of [0, -6]) dash.push([K.cyl(1.8, 1.6, 'x', 193.6, y, 75), BK], [K.box(.2, .4, 1.4, 194.45, y, 75.8), 0xe8e8e8]);
    dash.push([K.rbox(1.4, 14, 5.5, .4, 194.4, -3, 58), BK], [K.box(.3, 10, .5, 195.2, -3, 59.6), 0x5b6066]); // ashtray drawer
    for (const s of [1, -1]) { dash.push([K.rbox(1.4, 9, 7, .3, 191, s * 72, 88), BK]); for (let z = 85.4; z < 91; z += 1.3) dash.push([K.box(.8, 8, .3, 191.6, s * 72, z), 0x2a2e33]) } // end vents
    dash.push([K.rbox(1.4, 32, 12.5, .6, 191.6, -46, 68), DK], [K.rbox(.8, 8, 1.6, .3, 192.6, -46, 72.4), 0x5b6066]); // glove box lid and latch
    dash.push([K.box(2, 30, 14, 190, 37, 60), DK]); // driver knee panel
    put([[K.rbox(14, 30, 11, .6, 184.2, -46, 68.2), 0x2b2e33], [K.box(13, 28, .3, 184.6, -46, 62.9), 0x3a3d42], [K.box(1.2, 4, 1, 190.6, -38.2, 70.2), 0x5b6066]], mInt, 'Glove box', 'Glove box bin behind the lid on the passenger side. The glove-box light sits at the top of the opening and its plunger switch on the left edge, so the light comes on when the lid drops. The EZK unit is below it, behind the trim.');
    put(dash, mInt, 'Dashboard', 'Instrument cluster in front of the driver (clock, speedometer, fuel and temperature), lights switch to its left. Centre stack top to bottom: air vents, hazard / rear defroster / rear wiper switches, heater and A/C knobs, radio, ashtray. Glove box on the right with the EZK unit below it.');
    box(160, 182, -14, 14, 40, 60, plastic, 'Heater box');
    // steering wheel: rim, four spokes, square airbag pad; column with shroud
    const sw = [[K.tor(19, 1.7, 'x', 0, 0, 0, Math.PI * 2, 48), 0x1a1c1f], [K.rbox(4.5, 14, 12, 2, 2, 0, 0), 0x1a1c1f], [K.box(.3, 4, 1.4, 4.3, 0, -2), 0x5b6066]];
    for (const a of [.2, Math.PI - .2, 1.05, Math.PI - 1.05]) sw.push([K.rot(K.box(1.4, 12, 3, 1, 12, 0), 'x', a), 0x1a1c1f]);
    const swm = new T.Mesh(K.merge(sw), mat(2.6, 'r')); swm.position.copy(P([206, 37, 88])); swm.rotation.z = .45; sc.add(swm); name(swm, 'Steering wheel', 'Four-spoke wheel with the airbag in the square hub pad. Do not probe its wiring.');
    put([[K.tube([[178, 37, 74], [204, 37, 87]], 2.4), C.dgy], [K.rot(K.rbox(14, 12, 10, 2, 194, 37, 82), 'y', .45, 194, 37, 82), 0x2a2e33]], mInt, 'Steering column', 'The ignition switch is behind the column shroud.');
    // centre console: tunnel cover from the stack back between the seats, selector gate, switch plate, parking brake, rear ashtray
    const cons = [[K.prof([[193, 25], [264, 25], [264, 42], [240, 44], [222, 47], [204, 51], [196, 55], [193, 55]], -11, 11, 1), DK]];
    cons.push([K.rbox(12, 9, .6, .3, 232, 0, 45.6), BK], [K.box(9, 1.2, .2, 232, -3, 46), 0xd8c9a0]); // selector gate with P R N D 3 2 1 strip
    cons.push([K.cyl(.9, 14, 'z', 230, 0, 52), C.chrome], [K.rot(K.rbox(4.6, 4, 6, 1.6, 230, 0, 61), 'y', .1, 230, 0, 61), BK], [K.cyl(1.6, 3, 'z', 230, 0, 46.8), BK]); // lever, knob, boot
    cons.push([K.rbox(8, 18, .6, .3, 217, 0, 48.6), BK]); // seat-heat switch plate
    cons.push([K.rbox(16, 13, 1, .4, 252, 0, 43.4), 0x111316]); // storage tray
    cons.push([K.box(.6, 10, 5, 264.4, 0, 36), BK], [K.box(.3, 10.4, .4, 264.8, 0, 38.6), 0x5b6066]); // rear ashtray
    put(cons, mInt, 'Center console', 'Gear selector (P R N D 3 2 1) with the O/D button on the knob, seat-heater switches ahead of it, a storage tray and the rear ashtray. The parking brake lever sits beside it, next to the driver seat.');
    put([[K.box(26, 4, 3, 250, 16, 34), BK], [K.rot(K.tube([[238, 16, 35], [262, 16, 43]], 1.1), 'z', 0), C.stl], [K.rot(K.rbox(14, 3.6, 3.6, 1.2, 258, 16, 42.4), 'y', -.32, 258, 16, 42.4), BK], [K.cyl(.7, 1.2, 'x', 265.6, 16, 44.6), C.chrome]], mInt, 'Parking brake lever', 'Between the driver seat and the console. Its warning switch is under the console.');
    // pedals
    put([[K.box(2, 8, 6, 182, 44, 36), C.blk], [K.tube([[182, 44, 39], [176, 44, 64]], .8), C.stl]], mInt, 'Brake pedal', 'The brake light switch is at the top of this pedal arm.');
    put([[K.box(2, 6, 12, 184, 28, 40), C.blk], [K.tube([[184, 28, 46], [176, 30, 66]], .5), C.stl]], mInt, 'Accelerator pedal');
    /* a seat-belt strap (webbing 4.8 cm wide) from a to b */
    const strap = (a, b, w = 4.8) => { const A = new T.Vector3(a[0], a[2], a[1]), B = new T.Vector3(b[0], b[2], b[1]), d = B.clone().sub(A), g = new T.BoxGeometry(w, d.length(), .25);
      g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.clone().normalize())); return g.translate((A.x + B.x) / 2, (A.y + B.y) / 2, (A.z + B.z) / 2) };
    const WEB = 0x2c2f33, belts = [];
    // front seats: cushion with bolsters, reclined backrest, headrest; 3-point belts stowed on the B-pillars; buckles beside the console
    for (const s of [1, -1]) {
      const l = [[K.rbox(48, 48, 13, 3, 238, s * 38, 43.5), C.fab], [K.rbox(46, 6, 5, 2, 238, s * 38 + 21, 51.5), C.fab], [K.rbox(46, 6, 5, 2, 238, s * 38 - 21, 51.5), C.fab], [K.box(40, 40, 10, 238, s * 38, 31), C.blk], [K.box(44, 3, 2, 236, s * 38 + s * 26, 33), C.stl]];
      const bk = [[K.rbox(11, 48, 58, 3, 268, s * 38, 80), C.fab], [K.rbox(9, 6, 50, 2, 264, s * 38 + 21, 80), C.fab], [K.rbox(9, 6, 50, 2, 264, s * 38 - 21, 80), C.fab], [K.rbox(8, 28, 15, 3, 270, s * 38, 118), C.fab], [K.cyl(.6, 8, 'z', 270, s * 38 + 8, 108), C.chrome], [K.cyl(.6, 8, 'z', 270, s * 38 - 8, 108), C.chrome]];
      bk.forEach(g => K.rot(g[0], 'y', -.2, 266, s * 38, 50));
      put(l.concat(bk), mInt, s > 0 ? 'Driver seat' : 'Front passenger seat', 'Heating pads in the cushion and backrest. The SRS unit and standby power unit are under the driver seat.');
      belts.push([strap([262.5, s * 77.5, 127], [262, s * 77, 36]), WEB], [K.rbox(3, 1.2, 6, .4, 262.5, s * 77.8, 127.5), BK], [K.rbox(6, 7, 10, 1, 262, s * 76, 34), BK], [K.box(3.2, .5, 5, 261.4, s * 76.4, 64), C.chrome], [K.rbox(3, 1, 4, .3, 261.6, s * 76.2, 59), BK]);
      belts.push([K.tube([[246, s * 13.5, 34], [246, s * 13.5, 45]], .9), BK], [K.rbox(3, 2.4, 6, .6, 246, s * 13.5, 47.5), BK], [K.box(.4, 1.4, 1.6, 247.6, s * 13.5, 48), C.red]);
      box(152, 166, s * 70, s * 80, 25, 62, plastic, L(s) + ' kick panel', s > 0 ? 'The 16-fuse block is behind this cover.' : 'LH control unit, EZK unit and main relay are behind this panel and under the glove box.');
      const dt = [[K.box(100, 2, 54, 210, s * 73, 64), 0x5b5f64], [K.box(70, 5, 3, 214, s * 71, 74), 0x2a2e33], [K.box(78, 2, 52, 304, s * 73, 62), 0x5b5f64], [K.box(60, 4, 2.6, 306, s * 71, 72), 0x2a2e33], [K.rbox(5, 1.2, 2.4, .4, 172, s * 72, 82), C.chrome], [K.rbox(5, 1.2, 2.4, .4, 275, s * 72, 80), C.chrome]];
      if (s > 0) dt.push([K.rbox(13, 4, 2, .5, 222, 71.2, 76), BK]); // driver's window-switch pod
      put(dt, mInt, L(s) + ' door trim panels', s > 0 ? 'Armrests and door pulls. The driver armrest holds the window switches for all four doors (1990 owner\'s manual).' : 'Armrests and door pulls.');
    }
    // rear seat: 60/40 split folding bench (cushion and backrest), split 40 on the left
    const rs = [];
    for (const [y0, y1] of [[14.5, 70], [-70, 13.5]]) { const w = y1 - y0, yc = (y0 + y1) / 2;
      rs.push([K.rbox(46, w, 13, 3, 323, yc, 41.5), C.fab], [K.rbox(6, w - 2, 5, 2.4, 301, yc, 46), C.fab]);
      const b = [[K.rbox(11, w, 54, 3, 352, yc, 75), C.fab], [K.box(10, w - 4, 1, 357.6, yc, 75), 0x2a2e33]]; b.forEach(g => K.rot(g[0], 'y', -.15, 350, yc, 48)); rs.push(...b) }
    put(rs, mInt, 'Rear seat', '60/40 split folding bench. Lift the cushion to reach the main pump ground on the floor.');
    // rear belts: outboard 3-point from the C-pillar to the floor, centre lap belt, buckles at the seat crease
    for (const s of [1, -1]) {
      belts.push([strap([352, s * 74, 122], [358, s * 70, 52]), WEB], [K.rbox(3, 1.2, 6, .4, 352, s * 74.6, 122.5), BK], [K.box(3.2, .5, 5, 356.6, s * 71, 62), C.chrome]);
      belts.push([K.rbox(3, 2.4, 6, .6, 346, s * 20, 46.5), BK], [K.box(.4, 1.4, 1.6, 344.4, s * 20, 47), C.red], [K.rbox(3, 2.4, 6, .6, 346, s * 8, 46.5), BK]);
    }
    belts.push([strap([346, -8, 48], [330, 6, 48.6]), WEB], [K.box(3.2, 5, .5, 329, 7, 48.8), C.chrome]);
    put(belts, mInt, 'Seat belts', 'Three-point belts at all four outboard seats (stowed: webbing up the pillar to the upper anchor, retractor at the floor) and a lap belt in the rear centre. Buckles stand beside the console in front; the driver buckle carries the belt-reminder switch.');
  }
  /* ---- cargo area ---- */
  box(358, 478, -74, 74, 46, 48, cargo, 'Cargo floor', 'The tank pump and its connector are under an access cover in this floor.');
  for (const s of [1, -1]) box(358, 478, s * 75 - 1, s * 75 + 1, 48, 92, cargo, L(s) + ' cargo side panel');
  put([[K.box(14, 14, .6, 398, 10, 48.6), C.blk]], mInt, 'Tank pump access cover');
  { const l = []; for (const s of [1, -1]) l.push([K.prof([[rx - 40, 46], [rx - 34, 62], [rx - 18, 72], [rx + 18, 72], [rx + 34, 62], [rx + 40, 46]], s > 0 ? 62 : -75, s > 0 ? 75 : -62, 1), 0x5b5f64]); put(l, mInt, 'Rear wheel housings') }
  /* ---- more of the car (Dec 20): anti-roll bars, A/C condenser and hoses, heater hoses, flame trap, spare wheel and jack,
     tailgate struts, hood hinges, interior mirror ---- */
  {
    const l = [];
    l.push([K.tube([[70, 56, 31], [63, 42, 27], [63, -42, 27], [70, -56, 31]], 1.1), C.blk]); // front bar ahead of the crossmember
    for (const s of [1, -1]) l.push([K.tube([[70, s * 56, 31], [84, s * 57, 28]], .8), C.stl], [K.cyl(1.7, 4, 'y', 63, s * 32, 27), C.rub], [K.box(4, 4, 1, 63, s * 32, 29), C.stl]);
    l.push([K.tube([[rx - 20, 47, 28], [rx - 25, 32, 25], [rx - 25, -32, 25], [rx - 20, -47, 28]], .9), C.blk]); // rear bar between the trailing arms
    put(l, mUnder, 'Anti-roll bars', 'Front bar across the front of the crossmember in rubber bushes, with links to the lower control arms; rear bar between the trailing arms (position approximate).');
  }
  {
    const l = [[K.box(2.4, 58, 34, 23, 0, 60), 0x3a3f45], [K.rbox(3, 3, 36, .6, 23, 30.5, 60), C.alu], [K.rbox(3, 3, 36, .6, 23, -30.5, 60), C.alu]];
    for (let z = 44; z < 77; z += 1.6) l.push([K.box(2.6, 58, .12, 23, 0, z), 0x5d646c]);
    put(l, mBay, 'A/C condenser', 'In front of the radiator. Hot refrigerant from the compressor gives up its heat here; road debris in its fins reduces A/C performance.');
    const h = [];
    h.push([K.tube([[100, -26, 46], [80, -40, 46], [50, -46, 48], [26, -32, 50]], .9), C.blk]); // discharge: compressor to condenser
    h.push([K.tube([[26, -32, 72], [36, -48, 74], [46, -55, 72]], .7), C.alu]); // condenser to receiver-drier
    h.push([K.tube([[46, -55, 74], [80, -60, 80], [120, -56, 80], [150, -46, 74]], .7), C.alu]); // liquid line to the evaporator
    h.push([K.tube([[150, -40, 70], [126, -42, 62], [106, -34, 50]], 1.3), C.blk]); // suction hose back to the compressor
    for (const p of [[150, -46, 74], [150, -40, 70]]) h.push([K.cyl(1.6, 2, 'x', ...p), C.alu]);
    put(h, mBay, 'A/C refrigerant lines', 'Compressor → condenser → receiver-drier → evaporator behind the firewall → back to the compressor. The pressure switch sits on the receiver-drier.');
    const w = [[K.tube([[132, -14, 66], [142, -10, 70], [150, -8, 73]], 1.1), C.blk], [K.tube([[40, -10, 52], [80, -22, 54], [120, -18, 60], [140, -2, 68], [150, 2, 73]], 1.1), C.blk], [K.cyl(1.8, 3, 'x', 150, -3, 73), C.blk]];
    put(w, mBay, 'Heater hoses', 'Two hoses from the engine through the firewall to the heater core in the heater box. A leaking core fogs the windshield and smells sweet.');
    put([[K.cyl(1.8, 6, 'x', 112, 24, 50), C.blk], [K.tube([[109, 24, 50], [104, 24, 56], [104, 22, 62]], .55), C.blk], [K.tube([[115, 24, 50], [118, 18, 46]], .55), C.blk]], mBay, 'Flame trap (PCV)', 'Crankcase ventilation flame trap under the intake manifold. A blocked one raises crankcase pressure and pushes oil past seals; clean or replace it at service.');
  }
  {
    const sp = [[new T.TorusGeometry(24.5, 6.5, 14, 48).translate(420, 52, 64), 0x1b1d20]]; // tyre standing on edge, axis across the car
    sp.push([K.cyl(18, 13, 'y', 420, 64, 52), 0xa8aeb5], [K.cyl(4, 14, 'y', 420, 64, 52), C.stl]);
    sp.push([K.box(30, 8, 9, 452, 64, 36), C.blk], [K.tube([[440, 64, 41], [462, 64, 44]], .6), C.stl]);
    put(sp, mInt, 'Spare wheel and jack', 'Under the hatch on the left of the cargo compartment (1992 240 owner\'s manual).');
  }
  {
    const l = [];
    for (const s of [1, -1]) { l.push([K.cyl(1.4, 22, 'z', 470, s * 64, 112), C.blk], [K.tube([[470, s * 64, 123], [472, s * 62, 134]], .5), C.chrome]); // tailgate gas struts
      l.push([K.box(6, 2, 4, 146, s * 66, 89), C.stl], [K.tube([[143, s * 66, 88], [140, s * 64, 82], [146, s * 66, 80]], .6), C.stl]) } // hood hinges and springs
    l.push([K.cyl(.6, 4, 'z', 226, 0, 137), C.blk], [K.rbox(4, 22, 6.5, 1.2, 224, 0, 133), C.blk], [K.box(.3, 20.5, 5.2, 222, 0, 133), 0x9fb7c9]); // interior mirror
    put(l, mTrim, 'Struts, hinges and interior mirror', 'Two gas struts hold the tailgate up; the hood hinges are spring-loaded so the hood stays open by itself; the interior mirror is glued to the windshield.');
  }
  E.paintVC = Object.keys(MATS).filter(k => k.endsWith('p')).map(k => MATS[k]);

}
