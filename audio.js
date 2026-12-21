// Música y efectos de Crazy Gravity generados con Web Audio (sin archivos de sonido).
// Ambiente de caverna: zumbido grave, acordes lentos en re menor y campanillas con eco.
window.CGAudio = (() => {
  const KEY = 'crazygravity_audio_v1';
  const prefs = { music: .7, sfx: .8, muted: false };
  try { Object.assign(prefs, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch (e) {} };
  const mtof = m => 440 * Math.pow(2, (m - 69) / 12);

  let ac = null, master, musicBus, sfxBus, reverb, delay, noiseBuf, padFilter, ambBus, spdBus, spdFilter, spdDuck;
  let drone = [], droneFilter, thrustGain, thrustFilter, windGain, windFilter, rainGain, storm = 0;
  let mode = 'menu', transpose = 0, nextBar = 0, nextChime = 0, chord = 0, timer = 0;

  // Progresión en re menor: Rem · Sib · Solm · La
  const CHORDS = [[50, 53, 57, 62], [46, 50, 53, 58], [43, 46, 50, 55], [45, 49, 52, 57]];
  const CHIMES = [74, 77, 79, 81, 84, 86, 89];
  const BAR = 8;

  function impulse(sec, decay) {
    const len = Math.floor(ac.sampleRate * sec), b = ac.createBuffer(2, len, ac.sampleRate);
    for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, decay); }
    return b;
  }

  function init() {
    if (ac) { if (ac.state === 'suspended' && !document.hidden) ac.resume().catch(() => {}); return; }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    try { ac = new AC(); } catch (e) { ac = null; return; }
    master = ac.createGain(); master.gain.value = 0;
    const comp = ac.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4;
    master.connect(comp); comp.connect(ac.destination);
    musicBus = ac.createGain(); sfxBus = ac.createGain();
    musicBus.connect(master); sfxBus.connect(master);
    ambBus = ac.createGain(); ambBus.connect(musicBus);
    spdBus = ac.createGain(); spdBus.gain.value = 0;
    spdFilter = ac.createBiquadFilter(); spdFilter.type = 'lowpass'; spdFilter.frequency.value = 900; spdFilter.Q.value = 1.2;
    spdBus.connect(spdFilter); spdFilter.connect(musicBus);
    spdDuck = ac.createGain(); spdDuck.connect(spdBus);   // el pad "respira" con el bombo
    reverb = ac.createConvolver(); reverb.buffer = impulse(3.8, 2.6);
    const rv = ac.createGain(); rv.gain.value = .5; reverb.connect(rv); rv.connect(master);
    delay = ac.createDelay(1.5); delay.delayTime.value = .43;
    const fb = ac.createGain(); fb.gain.value = .4;
    const dlp = ac.createBiquadFilter(); dlp.type = 'lowpass'; dlp.frequency.value = 2400;
    delay.connect(dlp); dlp.connect(fb); fb.connect(delay); dlp.connect(ambBus); dlp.connect(reverb);
    noiseBuf = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate);
    const nd = noiseBuf.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;
    padFilter = ac.createBiquadFilter(); padFilter.type = 'lowpass'; padFilter.frequency.value = 900;
    padFilter.connect(ambBus); padFilter.connect(reverb);
    startDrone(); startLoops();
    nextBar = ac.currentTime + .1; nextChime = ac.currentTime + 1.5;
    timer = setInterval(schedule, 200);
    applyVolumes(); setMode(mode);
    if (ac.state === 'suspended') ac.resume().catch(() => {});
  }

  function applyVolumes() {
    if (!ac) return;
    const t = ac.currentTime;
    master.gain.setTargetAtTime(prefs.muted ? 0 : 1, t, .15);
    musicBus.gain.setTargetAtTime(prefs.music * .9, t, .2);
    sfxBus.gain.setTargetAtTime(prefs.sfx, t, .1);
  }

  // ---------- Música ----------
  function startDrone() {
    droneFilter = ac.createBiquadFilter(); droneFilter.type = 'lowpass'; droneFilter.frequency.value = 240; droneFilter.Q.value = 3;
    const lfo = ac.createOscillator(), lfoG = ac.createGain();
    lfo.frequency.value = .05; lfoG.gain.value = 110; lfo.connect(lfoG); lfoG.connect(droneFilter.frequency); lfo.start();
    const g = ac.createGain(); g.gain.value = .09;
    droneFilter.connect(g); g.connect(ambBus);
    const send = ac.createGain(); send.gain.value = .35; g.connect(send); send.connect(reverb);
    [[38, 'sawtooth', 0], [38, 'sawtooth', 8], [26, 'sine', 0], [45, 'triangle', -4]].forEach(([m, type, det]) => {
      const o = ac.createOscillator(); o.type = type; o.frequency.value = mtof(m + transpose); o.detune.value = det;
      const og = ac.createGain(); og.gain.value = type === 'sine' ? 1.4 : .5;
      o.connect(og); og.connect(droneFilter); o.start(); drone.push({ o, m });
    });
  }

  function pad(notes, t0) {
    for (const m of notes) for (const det of [-6, 6]) {
      const o = ac.createOscillator(), g = ac.createGain();
      o.type = 'triangle'; o.frequency.value = mtof(m + transpose); o.detune.value = det;
      g.gain.setValueAtTime(0, t0);
      g.gain.linearRampToValueAtTime(.022, t0 + 2.6);
      g.gain.setValueAtTime(.022, t0 + BAR - .5);
      g.gain.linearRampToValueAtTime(0, t0 + BAR + 2.5);
      o.connect(g); g.connect(padFilter); o.start(t0); o.stop(t0 + BAR + 2.6);
    }
  }

  function chime(t0) {
    const m = CHIMES[Math.floor(Math.random() * CHIMES.length)] + transpose;
    const o = ac.createOscillator(), o2 = ac.createOscillator(), g = ac.createGain();
    o.type = 'sine'; o2.type = 'triangle'; o.frequency.value = mtof(m); o2.frequency.value = mtof(m) * 2.01;
    const g2 = ac.createGain(); g2.gain.value = .25;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(.045, t0 + .008); g.gain.exponentialRampToValueAtTime(.0008, t0 + 2.6);
    o.connect(g); o2.connect(g2); g2.connect(g); g.connect(delay); g.connect(reverb); g.connect(ambBus);
    o.start(t0); o2.start(t0); o.stop(t0 + 2.7); o2.stop(t0 + 2.7);
  }

  function schedule() {
    if (!ac || ac.state !== 'running') return;
    const ahead = ac.currentTime + .6;
    while (nextBar < ahead) { if (!isX(mode)) pad(CHORDS[chord % CHORDS.length], nextBar); chord++; nextBar += BAR; }
    while (isX(mode) && nextStep < ahead) { speedStep(step16, nextStep); step16++; nextStep += sty().step; }
    while (nextChime < ahead) {
      if (!isX(mode)) chime(nextChime);
      const rate = mode === 'menu' ? 2.8 : 1.6;
      nextChime += rate * (.5 + Math.random());
    }
  }

  function setMode(m) {
    const was = mode;
    mode = m;
    if (!ac) return;
    const t = ac.currentTime;
    ambBus.gain.setTargetAtTime(isX(m) ? 0 : 1, t, isX(m) ? .25 : 1.2);
    spdBus.gain.setTargetAtTime(isX(m) ? 1 : 0, t, isX(m) ? .3 : .4);
    if (isX(m) && was !== m) { nextStep = t + .08; step16 = 0; intensity = 0; }
    padFilter.frequency.setTargetAtTime(m === 'menu' ? 650 : 1100, ac.currentTime, .8);
    droneFilter.Q.setTargetAtTime(m === 'menu' ? 2 : 4, ac.currentTime, .8);
    if (m !== 'play') { thrust(false, 0, false); weather(0, 0); }
  }

  // ---------- Música de los niveles extra: electrónica frenética, un estilo por nivel ----------
  // speed: 148 BPM en la menor, bombo a negras y bajo galopante
  // acro: 160 BPM en re menor, ritmo quebrado y arpegio que sube y baja
  // vert: 172 BPM en mi menor, dos golpes de bombo por compás (estilo drum and bass) y arpegio que cae
  const STYLES = {
    speed: { bpm: 148, prog: [[45, 'm'], [41, 'M'], [48, 'M'], [43, 'M']], kicks: [0, 4, 8, 12], snares: [4, 12], arp: s => s * 5, bassEvery: 2 },
    acro: { bpm: 160, prog: [[50, 'm'], [46, 'M'], [43, 'm'], [45, 'M']], kicks: [0, 6, 10], snares: [4, 12], arp: s => [0, 2, 4, 5, 4, 2, 1, 3][s % 8], bassEvery: 3 },
    vert: { bpm: 172, prog: [[52, 'm'], [48, 'M'], [55, 'M'], [50, 'M']], kicks: [0, 10], snares: [4, 12], arp: s => 15 - s, bassEvery: 4, reese: 1 },
  };
  for (const k in STYLES) STYLES[k].step = 60 / STYLES[k].bpm / 4;
  const isX = m => m in STYLES;
  const sty = () => STYLES[mode] || STYLES.speed;
  let nextStep = 0, step16 = 0, intensity = 0;

  function kick(t) {
    const o = ac.createOscillator(), g = ac.createGain();
    o.frequency.setValueAtTime(160, t); o.frequency.exponentialRampToValueAtTime(42, t + .13);
    g.gain.setValueAtTime(.7, t); g.gain.exponentialRampToValueAtTime(.001, t + .32);
    o.connect(g); g.connect(spdBus); o.start(t); o.stop(t + .34);
    spdDuck.gain.setValueAtTime(.25, t); spdDuck.gain.linearRampToValueAtTime(1, t + .22);
  }
  function hat(t, open, gain) {
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = noiseBuf; f.type = 'highpass'; f.frequency.value = 7500;
    g.gain.setValueAtTime(gain, t); g.gain.exponentialRampToValueAtTime(.001, t + (open ? .14 : .04));
    s.connect(f); f.connect(g); g.connect(spdBus); s.start(t, Math.random()); s.stop(t + .16);
  }
  function clap(t) {
    const s = ac.createBufferSource(), f = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = noiseBuf; f.type = 'bandpass'; f.frequency.value = 1700; f.Q.value = 1.2;
    g.gain.setValueAtTime(.32, t); g.gain.exponentialRampToValueAtTime(.001, t + .16);
    s.connect(f); f.connect(g); g.connect(spdBus); const w = ac.createGain(); w.gain.value = .25; g.connect(w); w.connect(reverb);
    s.start(t, Math.random()); s.stop(t + .18);
  }
  function synth(m, t, dur, { type = 'sawtooth', gain = .08, cut = 1800, q = 4, det = 8, dest = spdBus, wet = 0 } = {}) {
    const f = ac.createBiquadFilter(), g = ac.createGain();
    f.type = 'lowpass'; f.Q.value = q;
    f.frequency.setValueAtTime(cut, t); f.frequency.exponentialRampToValueAtTime(Math.max(120, cut * .25), t + dur);
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + .005); g.gain.exponentialRampToValueAtTime(.001, t + dur);
    for (const d of [-det, det]) { const o = ac.createOscillator(); o.type = type; o.frequency.value = mtof(m); o.detune.value = d; o.connect(f); o.start(t); o.stop(t + dur + .02); }
    f.connect(g); g.connect(dest);
    if (wet) { const w = ac.createGain(); w.gain.value = wet; g.connect(w); w.connect(delay); }
  }
  function speedStep(i, t) {
    const S = sty(), STEP = S.step;
    const bar = Math.floor(i / 16) % 4, s = i % 16, [root, q] = S.prog[bar];
    const tones = q === 'm' ? [0, 3, 7, 12, 15, 19] : [0, 4, 7, 12, 16, 19];
    const I = intensity;
    if (S.kicks.includes(s)) kick(t);
    if (S.snares.includes(s)) clap(t);
    if (s % 4 === 2) hat(t, true, .09 + I * .07);
    else if (I > .45 || S.reese) hat(t, false, .04 + I * .03);
    if (S.reese) {
      // bajo largo y desafinado, una nota por medio compás
      if (s % 8 === 0) synth(root - 24, t, STEP * 7.5, { gain: .16, cut: 300 + I * 900, q: 3, det: 22 });
    } else if (s % S.bassEvery === 0) {
      synth(root - 12 + (s % 4 === 2 ? 12 : 0), t, STEP * 1.8, { gain: .13, cut: 500 + I * 1600, q: 6 });
    }
    // pad del acorde, una vez por compás
    if (s === 0) for (const k of [0, 2, 3]) synth(root + 12 + tones[k], t, STEP * 15, { gain: .022, cut: 900 + I * 2500, q: 1, det: 14, dest: spdDuck });
    // arpegio que entra con la velocidad
    if (I > .3) synth(root + 24 + tones[(S.arp(s) + bar + tones.length * 4) % tones.length], t, STEP * .9, { type: 'square', gain: .028 + I * .02, cut: 2200 + I * 3000, q: 2, det: 4, wet: .35 });
    // al final de cada 4 compases, redoble de caja
    if (bar === 3 && s >= 12) clap(t + STEP / 2);
  }
  function speedIntensity(x) {
    if (!ac || !isX(mode)) return;
    intensity = Math.max(0, Math.min(1, x));
    spdFilter.frequency.setTargetAtTime(700 + Math.pow(intensity, 1.4) * 14000, ac.currentTime, .25);
  }
  // anillo de acrobacia: nota que sube con el combo
  function ring(combo) {
    const m = 74 + Math.min(12, (combo - 1) * 2) + transpose;
    tone(mtof(m), .35, { type: 'triangle', gain: .09, wet: .3 }); tone(mtof(m + 7), .35, { gain: .05, at: .05, wet: .3 });
  }
  function boost() {
    noise(.7, { f: 300, to: 6000, q: 3, gain: .32, wet: .3 });
    tone(mtof(69), .5, { type: 'sawtooth', gain: .05, to: mtof(93), wet: .3 });
  }

  function setLevel(i) {
    transpose = [0, 3, -2, 5, -4][i % 5];
    if (!ac) return;
    for (const d of drone) d.o.frequency.setTargetAtTime(mtof(d.m + transpose), ac.currentTime, 1.2);
  }

  // ---------- Efectos ----------
  function startLoops() {
    const mk = (type, f, q) => { const s = ac.createBufferSource(); s.buffer = noiseBuf; s.loop = true; const fl = ac.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = ac.createGain(); g.gain.value = 0; s.connect(fl); fl.connect(g); g.connect(sfxBus); s.start(); return [g, fl]; };
    [thrustGain, thrustFilter] = mk('lowpass', 300, .4);
    [windGain, windFilter] = mk('lowpass', 400, .5);
    [rainGain] = mk('highpass', 2600, .3);
  }

  function thrust(on, speed, flying) {
    if (!ac) return;
    const t = ac.currentTime, k = Math.min(1, speed / 640);
    thrustGain.gain.setTargetAtTime(on ? .075 : 0, t, on ? .09 : .12);
    thrustFilter.frequency.setTargetAtTime(260 + k * 380, t, .15);
    windGain.gain.setTargetAtTime(flying ? .04 + k * .14 + storm * .22 : 0, t, .25);
    windFilter.frequency.setTargetAtTime(250 + k * 1300, t, .2);
  }

  // Clima de la expansión: viento (0-1) y lluvia (0-1)
  function weather(w, r) {
    if (!ac) return;
    storm = w;
    rainGain.gain.setTargetAtTime(r * .11, ac.currentTime, .4);
  }

  function tone(f, dur, { type = 'sine', gain = .1, at = 0, to = null, wet = .4 } = {}) {
    if (!ac) return;
    const t0 = ac.currentTime + at, o = ac.createOscillator(), g = ac.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t0);
    if (to) o.frequency.exponentialRampToValueAtTime(to, t0 + dur);
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(gain, t0 + .006); g.gain.exponentialRampToValueAtTime(.0005, t0 + dur);
    o.connect(g); g.connect(sfxBus);
    if (wet) { const s = ac.createGain(); s.gain.value = wet; g.connect(s); s.connect(reverb); }
    o.start(t0); o.stop(t0 + dur + .05);
  }

  function noise(dur, { type = 'bandpass', f = 1000, to = null, q = 1, gain = .2, at = 0, wet = .2 } = {}) {
    if (!ac) return;
    const t0 = ac.currentTime + at, s = ac.createBufferSource(), fl = ac.createBiquadFilter(), g = ac.createGain();
    s.buffer = noiseBuf; fl.type = type; fl.Q.value = q; fl.frequency.setValueAtTime(f, t0);
    if (to) fl.frequency.exponentialRampToValueAtTime(to, t0 + dur);
    g.gain.setValueAtTime(gain, t0); g.gain.exponentialRampToValueAtTime(.0005, t0 + dur);
    s.connect(fl); fl.connect(g); g.connect(sfxBus);
    if (wet) { const w = ac.createGain(); w.gain.value = wet; g.connect(w); w.connect(reverb); }
    s.start(t0, Math.random()); s.stop(t0 + dur + .05);
  }

  const arp = (notes, step, opts) => notes.forEach((m, i) => tone(mtof(m + transpose), opts.dur || .6, { ...opts, at: i * step }));

  function pickup(kind) {
    if (kind === 'heal') arp([79, 83, 86], .06, { gain: .11, dur: .7 });
    else if (kind === 'time') { noise(.04, { f: 3500, q: 6, gain: .3, wet: .1 }); noise(.04, { f: 2600, q: 6, gain: .3, at: .14, wet: .1 }); tone(mtof(88 + transpose), .5, { gain: .05, at: .14 }); }
    else if (kind === 'shield') arp([74, 81, 86, 93], .045, { type: 'triangle', gain: .08, dur: .9 });
    else if (kind === 'dash') { noise(.35, { f: 400, to: 3000, q: 2, gain: .25 }); arp([74, 79, 86], .05, { gain: .08, dur: .6 }); }
    else if (kind === 'relic') { arp([74, 78, 81, 86, 90, 93], .085, { gain: .12, dur: 1.4, wet: .7 }); arp([62, 69], .0, { type: 'triangle', gain: .06, dur: 2 }); }
  }

  function hit(v) {
    const k = Math.min(1, Math.max(0, (v - 60) / 500));
    if (k <= 0) return;
    tone(130, .22, { gain: .35 * k + .05, to: 45, wet: .15 });
    noise(.1, { type: 'lowpass', f: 900, gain: .25 * k + .05, wet: .1 });
  }

  function crash() {
    noise(.55, { f: 2200, to: 300, q: 1.5, gain: .45, wet: .3 });
    noise(.25, { type: 'highpass', f: 3000, gain: .2, at: .05 });
    tone(320, .6, { type: 'sawtooth', gain: .06, to: 55, wet: .3 });
  }

  function shieldBreak() {
    [96, 100, 103, 108].forEach((m, i) => tone(mtof(m), .4, { gain: .05, at: i * .03, wet: .5 }));
    noise(.25, { type: 'highpass', f: 4000, gain: .18 });
  }

  function dash() { noise(.32, { f: 500, to: 2800, q: 2.5, gain: .35, wet: .2 }); tone(220, .3, { type: 'triangle', gain: .05, to: 660 }); }

  function end(pass) {
    if (pass) arp([62, 66, 69, 74, 78, 81], .09, { gain: .1, dur: 1.6, wet: .7 });
    else arp([50, 53, 56], .22, { type: 'triangle', gain: .09, dur: 1.4, wet: .6 });
  }

  function click() { tone(mtof(86 + transpose), .12, { gain: .04, wet: .2 }); }

  document.addEventListener('visibilitychange', () => {
    if (!ac) return;
    if (document.hidden) ac.suspend().catch(() => {}); else ac.resume().catch(() => {});
  });

  return {
    init, setMode, setLevel, weather, speedIntensity, boost, ring, pickup, hit, crash, shieldBreak, dash, end, thrust, click,
    prefs,
    sleep() { if (ac && ac.state === 'running') ac.suspend().catch(() => {}); },
    set(k, v) { prefs[k] = v; save(); applyVolumes(); },
    toggleMute() { prefs.muted = !prefs.muted; save(); applyVolumes(); return prefs.muted; },
  };
})();
