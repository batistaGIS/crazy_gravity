// Niveles extra de Crazy Gravity: infinitos, generados por tramos mientras vuelas.
// No tienen meta: el recorrido termina cuando el avión se rompe.
window.CG_EXTRAS = (() => {
  const GY = 860, SW = 1000;   // suelo (mundo horizontal) y anchura del pozo (mundo vertical)
  const U = (r, a, b) => a + (b - a) * r();
  const pick = (r, arr) => arr[Math.floor(r() * arr.length)];
  const C = () => ({ blocks: [], spikes: [], orbs: [], fans: [], movers: [], rings: [], pickups: [], zones: [] });

  // ---------- Velocidad: corredor sin obstáculos verticales ----------
  function speedChunk(x, d, r, n) {
    const c = C(), ln = U(r, 950, 1250) - d * 150;
    const kinds = ['open', 'squeeze_top', 'slab', 'squeeze_bot', 'tunnel'];
    if (d > .3) kinds.push('orbs', 'slab', 'tunnel');
    const k = n < 2 ? 'open' : pick(r, kinds);
    let lanes;
    if (k === 'open') {
      c.spikes.push({ x: x + 80, w: ln - 160 }, { x: x + 200, w: ln - 400, top: 1 });
      c.zones.push({ k: 'wind', x, y: 0, w: ln, h: GY, fx: 340, fy: 0, turb: .4 });
      lanes = [[110, 740]];
    } else if (k === 'squeeze_top') {
      const h = U(r, 240, 300) + d * 80;
      c.blocks.push([x, 0, ln, h]); c.spikes.push({ x: x + 120, w: ln - 240 });
      lanes = [[h + 60, 770]];
    } else if (k === 'squeeze_bot') {
      const t = U(r, 560, 620) - d * 80;
      c.blocks.push([x, t, ln, GY - t]); c.spikes.push({ x: x + 120, w: ln - 240, top: 1 });
      lanes = [[90, t - 60]];
    } else if (k === 'slab') {
      const y = U(r, 380, 470);
      c.blocks.push([x + 60, y, ln - 120, 44]); c.spikes.push({ x, w: ln }, { x, w: ln, top: 1 });
      lanes = [[100, y - 60], [y + 104, 770]];
    } else if (k === 'tunnel') {
      const g = 270 - d * 80, cy = U(r, 220 + g / 2, 640 - g / 2);
      c.blocks.push([x, 0, ln, cy - g / 2], [x, cy + g / 2, ln, GY - cy - g / 2]);
      c.zones.push({ k: 'wind', x, y: cy - g / 2, w: ln, h: g, fx: 440, fy: 0, turb: .3 });
      lanes = [[cy - g / 2 + 45, cy + g / 2 - 45]];
    } else { // erizos en eslalon, arriba y abajo
      c.spikes.push({ x, w: ln }, { x, w: ln, top: 1 });
      for (let i = 0; i < 3; i++) {
        const hi = i % 2 === 0;
        c.orbs.push({ x: x + 220 + i * (ln - 340) / 2, y: hi ? U(r, 170, 250) : U(r, 610, 690), r: 38, amp: d > .6 ? 50 : 0, speed: 1.6, ph: r() * 6 });
      }
      lanes = [[330, 530]];
    }
    const L = pick(r, lanes), mid = (L[0] + L[1]) / 2;
    c.rings.push({ x: x + ln * .35, y: mid, r: 70, boost: 560 });
    if (n % 4 === 3) c.pickups.push({ t: 'heal', x: x + ln * .75, y: mid });
    if (n % 9 === 8) c.pickups.push({ t: 'shield', x: x + ln * .75, y: mid });
    if (n % 6 === 5) { const L2 = lanes[lanes.length - 1]; c.pickups.push({ t: 'relic', x: x + ln * .6, y: L2[1] - 10 }); }
    c.len = ln + 180;
    return c;
  }

  // ---------- Acrobacia: combos de anillos, loopings, eslalon ----------
  function acroChunk(x, d, r, n) {
    const c = C();
    const k = n < 1 ? 'wave' : pick(r, ['wave', 'slalom', 'grav', 'fan', 'launch', 'loop', 'wave', 'slalom']);
    let ln;
    if (k === 'wave') {
      ln = 1350; const A = 190 + d * 90;
      for (let i = 0; i < 7; i++) c.rings.push({ x: x + 120 + i * 180, y: 430 + Math.sin(i / 6 * Math.PI * 2) * A, r: 58, boost: 120, combo: 1 });
      if (d > .3) c.spikes.push({ x, w: ln }, { x: x + 150, w: ln - 300, top: 1 });
    } else if (k === 'slalom') {
      const cnt = 4 + Math.round(d * 2), sp = 330 - d * 80, g = 270 - d * 50;
      ln = cnt * sp + 120; let up = r() < .5;
      for (let i = 0; i < cnt; i++) {
        const px = x + 120 + i * sp;
        if (up) { const top = U(r, g, GY - 170); c.blocks.push([px, top, 70, GY - top]); c.rings.push({ x: px + 35, y: top - g / 2, r: 52, boost: 160, combo: 1 }); }
        else { const bot = U(r, 170, GY - g); c.blocks.push([px, 0, 70, bot]); c.rings.push({ x: px + 35, y: bot + g / 2, r: 52, boost: 160, combo: 1 }); }
        up = !up;
      }
    } else if (k === 'grav') {
      ln = 1150;
      c.zones.push({ k: 'grav', x: x + 100, y: 0, w: ln - 200, h: GY });
      c.spikes.push({ x: x + 260, w: 300, top: 1 }, { x: x + 660, w: 320 });
      c.rings.push({ x: x + 420, y: 620, r: 60, boost: 150, combo: 1 }, { x: x + 820, y: 260, r: 60, boost: 150, combo: 1 });
    } else if (k === 'fan') {
      const rad = 130 + d * 30, fx = x + rad + 160, fy = U(r, 380, 480);
      ln = 2 * rad + 520;
      c.fans.push({ x: fx, y: fy, r: rad, speed: (1.6 + d) * (r() < .5 ? 1 : -1) });
      c.pickups.push({ t: 'relic', x: fx, y: fy - rad * .6 });
      c.rings.push({ x: fx, y: fy - rad - 70, r: 50, boost: 150, combo: 1 }, { x: fx, y: Math.min(780, fy + rad + 70), r: 50, boost: 150, combo: 1 });
    } else if (k === 'launch') {
      ln = 1000;
      c.blocks.push([x + 200, GY - 40, 110, 40]);
      c.zones.push({ k: 'turbine', x: x + 255, y: GY - 40, a: -1.15, len: 720, wid: 90, pow: 2300 });
      for (let i = 0; i < 4; i++) c.rings.push({ x: x + 340 + i * 130, y: 600 - i * 120, r: 55, boost: 140, combo: 1 });
      c.spikes.push({ x: x + 400, w: 520 });
    } else { // looping: anillos en círculo con una grulla en el centro
      ln = 1050; const cx = x + 520, cy = 430, R0 = 230;
      for (let i = 0; i < 8; i++) { const a = -Math.PI / 2 + i / 8 * Math.PI * 2; c.rings.push({ x: cx + Math.cos(a) * R0, y: cy + Math.sin(a) * R0, r: 46, boost: 90, combo: 1 }); }
      c.pickups.push({ t: 'relic', x: cx, y: cy });
    }
    if (n % 3 === 2) c.pickups.push({ t: 'heal', x: x + ln - 60, y: 430 });
    if (n % 7 === 6) c.pickups.push({ t: 'shield', x: x + ln - 60, y: 300 });
    c.len = ln + 200;
    return c;
  }

  // ---------- Caída libre: pozo vertical sin fondo ----------
  function vertChunk(y, d, r, n) {
    const c = C();
    const k = n < 1 ? 'ledges' : pick(r, ['ledges', 'ledges', 'center', 'fan', 'orbs', 'wind']);
    let ln;
    if (k === 'ledges') {
      const cnt = 3, sp = 430 - d * 100, gap = 310 - d * 70;
      ln = cnt * sp + 100; let left = r() < .5;
      for (let i = 0; i < cnt; i++) {
        const ly = y + 160 + i * sp;
        if (left) { c.blocks.push([0, ly, SW - gap, 40]); c.spikes.push({ x: 50, w: SW - gap - 100, y: ly }); c.rings.push({ x: SW - gap / 2, y: ly + 20, r: 70, boost: 320 }); }
        else { c.blocks.push([gap, ly, SW - gap, 40]); c.spikes.push({ x: gap + 50, w: SW - gap - 100, y: ly }); c.rings.push({ x: gap / 2, y: ly + 20, r: 70, boost: 320 }); }
        left = !left;
      }
    } else if (k === 'center') {
      ln = 750; const w = 420 - d * 60, lx = (SW - w) / 2;
      c.blocks.push([lx, y + 320, w, 40]); c.spikes.push({ x: lx + 40, w: w - 80, y: y + 320 });
      c.rings.push({ x: lx / 2, y: y + 340, r: 62, boost: 280 }, { x: SW - lx / 2, y: y + 340, r: 62, boost: 280 });
      c.pickups.push({ t: 'relic', x: SW / 2, y: y + 255 });
    } else if (k === 'fan') {
      ln = 850; const rad = 150 + d * 30;
      c.fans.push({ x: SW / 2, y: y + 420, r: rad, speed: 2 * (r() < .5 ? 1 : -1) });
      c.pickups.push({ t: 'relic', x: SW / 2 + rad * .58, y: y + 420 });
      c.rings.push({ x: 120, y: y + 420, r: 62, boost: 280 }, { x: SW - 120, y: y + 420, r: 62, boost: 280 });
    } else if (k === 'orbs') {
      ln = 950;
      for (let i = 0; i < 4; i++) c.orbs.push({ x: U(r, 260, 740), y: y + 160 + i * 210, r: 36, amp: 0, ax: 140 + d * 140, speed: 1.4 + d, ph: r() * 6 });
    } else { // corriente lateral que te empuja contra una cornisa con espinas
      ln = 760; const dir = r() < .5 ? 1 : -1;
      c.zones.push({ k: 'wind', x: 0, y: y + 60, w: SW, h: 620, fx: dir * 460, fy: 0, turb: 1.2 });
      c.blocks.push([dir > 0 ? SW - 270 : 0, y + 430, 270, 40]);
      c.spikes.push({ x: dir > 0 ? SW - 230 : 40, w: 190, y: y + 430 });
    }
    if (n % 3 === 2) c.pickups.push({ t: 'heal', x: U(r, 250, 750), y: y + ln - 60 });
    if (n % 7 === 6) c.pickups.push({ t: 'shield', x: U(r, 250, 750), y: y + ln - 60 });
    c.len = ln + 150;
    return c;
  }

  return [
    { id: 'speed', name: 'Velocidad', world: 'h', music: 'speed', chunk: speedChunk, ramp: 30000,
      physics: { maxSpeed: 1150, thrust: 1900, boostMax: 1650, grow: 400 }, ranks: [24000, 12000, 5000],
      tip: 'Velocidad: pisa a fondo. Los anillos te lanzan más allá del límite. No hay meta: llega lo más lejos que puedas.' },
    { id: 'acro', name: 'Acrobacia', world: 'h', music: 'acro', chunk: acroChunk, ramp: 25000,
      physics: { maxSpeed: 950, thrust: 1750, boostMax: 1300, turn: 8.5, grow: 150 }, ranks: [20000, 10000, 4000],
      tip: 'Acrobacia: encadena anillos para multiplicar el combo y haz loopings completos para ganar puntos extra.' },
    { id: 'vert', name: 'Caída libre', world: 'v', music: 'vert', chunk: vertChunk, ramp: 25000, shaft: SW,
      physics: { maxSpeed: 1250, thrust: 1600, boostMax: 1700, grow: 350 }, ranks: [22000, 11000, 4500],
      tip: 'Caída libre: lánzate en picado por el pozo. Esquiva las cornisas con espinas y usa los anillos para caer aún más rápido.' },
  ];
})();
