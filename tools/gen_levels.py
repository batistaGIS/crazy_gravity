"""Genera levels.js para Papiro: tutorial + nivel 1 (diseño original) + niveles 2-16.

Cada nivel se construye con tramos (pilares, túnel, puertas móviles, aspas, espinas,
erizos, zigzag) cuya dificultad escala con d (0.2 -> 1.0). Todo nivel pasa por un
validador de rejilla: debe existir un camino libre (con margen) de la salida a la meta
y cada premio debe quedar en zona alcanzable.
"""
import json, math, random, sys
from collections import deque

GY = 860          # suelo
SPIKE_H = 30
R = 13            # radio de colisión del avión
CLEAR = R + 9     # margen de seguridad del validador
PTS = {'heal': 150, 'time': 150, 'shield': 300, 'dash': 300, 'relic': 1000}
HP_PTS, FULL_BONUS = 1000, 1000


def lerp(a, b, t):
    return a + (b - a) * t


class Level:
    def __init__(self):
        self.blocks, self.movers, self.spikes, self.fans, self.orbs = [], [], [], [], []
        self.safe, self.risky = [], []      # puntos candidatos para premios (x, y, seg)
        self.zones, self.signs = [], []     # adelantos de la expansión
        self.seg = 0

    def block(self, x, y, w, h):
        self.blocks.append([round(x), round(y), round(w), round(h)])


# ---------------- Tramos ----------------
def seg_pillars(L, x, d, r):
    n = r.choice([2, 3]) if d < .6 else r.choice([3, 4])
    g = lerp(300, 165, d); sp = lerp(400, 270, d)
    cur, up = x, r.random() < .5
    for i in range(n):
        w = r.randint(70, 110)
        if up:
            top = r.uniform(g, GY - 150); L.block(cur, top, w, GY - top)
            L.risky.append((cur + w / 2, top - 34, L.seg))
        else:
            bot = r.uniform(150, GY - g); L.block(cur, 0, w, bot)
            L.risky.append((cur + w / 2, bot + 34, L.seg))
        if i < n - 1:
            L.safe.append((cur + w + sp / 2, r.uniform(300, 560), L.seg))
        cur += w + sp; up = not up
    return cur - sp - x


def seg_tunnel(L, x, d, r):
    g = lerp(270, 150, d)
    parts = 1 if d < .45 or r.random() < .4 else 2
    cur = x
    for p in range(parts):
        ln = r.uniform(lerp(300, 450, d), lerp(450, 750, d))
        c = r.uniform(150 + g / 2, GY - 150 - g / 2)
        L.block(cur, 0, ln, c - g / 2); L.block(cur, c + g / 2, ln, GY - (c + g / 2))
        L.safe.append((cur + ln / 2, c, L.seg))
        if p == 0 and parts == 2:
            L.safe.append((cur + ln + 120, 430, L.seg))
        cur += ln + (240 if p == 0 else 0)
    return cur - x


def seg_doors(L, x, d, r):
    n = 1 if d < .4 else r.choice([2, 2, 3])
    speed = lerp(0.8, 1.8, d); sp = lerp(380, 260, d)
    cur = x
    for i in range(n):
        w = 80
        if d < .3:   # sin marco: se puede pasar por arriba o por abajo
            amp = lerp(90, 150, d); base = r.uniform(150 + amp, 500 - amp)
            L.movers.append({'x': round(cur), 'w': w, 'h': 220, 'base': round(base), 'amp': round(amp),
                             'speed': round(speed, 2), 'ph': round(r.uniform(0, 6.28), 2)})
            L.risky.append((cur + w / 2, 70, L.seg))
        else:        # puerta enmarcada: el hueco se abre arriba o abajo según el bloque
            top, bot = 150, 710
            amp = (bot - top - 220) / 2
            L.block(cur - 25, 0, w + 50, top); L.block(cur - 25, bot, w + 50, GY - bot)
            L.movers.append({'x': round(cur), 'w': w, 'h': 220, 'base': round(top + amp), 'amp': round(amp),
                             'speed': round(speed, 2), 'ph': round(r.uniform(0, 6.28), 2)})
            L.risky.append((cur + w / 2, 430, L.seg))
        if i < n - 1:
            L.safe.append((cur + w + sp / 2, 430, L.seg))
        cur += w + sp
    return cur - sp - x


def seg_fan(L, x, d, r):
    rad = lerp(115, 165, d); spd = lerp(1.2, 2.5, d) * r.choice([1, -1])
    cy = r.uniform(360, 500); fx = x + rad + 40
    L.fans.append({'x': round(fx), 'y': round(cy), 'r': round(rad), 'speed': round(spd, 2)})
    g = lerp(230, 150, d)
    top_free, bot_free = cy - rad - 18, GY - (cy + rad + 18)
    if d > .5:
        if r.random() < .5 and top_free > g + 60:
            L.block(fx - 70, 0, 140, top_free - g); top_free = g
        elif bot_free > g + 60:
            L.block(fx - 70, GY - (bot_free - g), 140, bot_free - g); bot_free = g
    if d > .7 and bot_free > SPIKE_H + 150:
        L.spikes.append({'x': round(x), 'w': round(2 * rad + 80)})
    L.risky.append((fx, cy - rad * .62, L.seg))
    L.safe.append((fx + rad + 140, 430, L.seg))
    return 2 * rad + 80


def seg_spikes(L, x, d, r):
    ln = r.uniform(lerp(320, 500, d), lerp(450, 800, d))
    L.spikes.append({'x': round(x), 'w': round(ln)})
    if d > .35:
        L.spikes.append({'x': round(x + r.uniform(0, 80)), 'w': round(ln * .8), 'top': 1})
    if d > .55:
        g = lerp(240, 165, d); bw = r.uniform(110, 200); bx = x + ln * r.uniform(.25, .55)
        L.block(bx, 0, bw, GY - SPIKE_H - g)
        L.risky.append((bx + bw / 2, GY - SPIKE_H - g / 2, L.seg))
    L.risky.append((x + ln * r.uniform(.15, .85), GY - 78, L.seg))
    L.safe.append((x + ln * .85, 400, L.seg))
    return ln


def seg_orbs(L, x, d, r):
    cols = 2 + round(d * 3); sp = lerp(230, 165, d)
    for c in range(cols):
        cx = x + c * sp + 50
        n = 1 if d < .5 or r.random() < .5 else 2
        ys = sorted(r.uniform(140, 720) for _ in range(n))
        if n == 2 and ys[1] - ys[0] < 330:
            ys = [ys[0], min(720, ys[0] + 330)]
        for y in ys:
            amp = 0 if d < .25 else r.uniform(0, lerp(30, 130, d))
            L.orbs.append({'x': round(cx), 'y': round(y), 'r': r.randint(32, 44), 'amp': round(amp),
                           'speed': round(lerp(.8, 1.8, d), 2), 'ph': round(r.uniform(0, 6.28), 2)})
        L.safe.append((cx + sp / 2, r.uniform(200, 660), L.seg))
        o = L.orbs[-1]
        L.risky.append((cx, o['y'] + (o['r'] + o['amp'] + 40) * r.choice([1, -1]), L.seg))
    return (cols - 1) * sp + 100


def seg_zigzag(L, x, d, r):
    g = lerp(240, 160, d); sp = lerp(330, 220, d); w = r.randint(80, 110)
    L.block(x, 0, w, GY - g)
    if g >= 200 and d > .6:
        L.spikes.append({'x': round(x - 20), 'w': w + 40})
    L.block(x + w + sp, g, w, GY - g)
    L.safe.append((x + w + sp / 2, 430, L.seg))
    L.risky.append((x + w / 2, GY - 40 if not (g >= 200 and d > .6) else GY - SPIKE_H - 45, L.seg))
    return 2 * w + sp


# ---------------- Adelantos de la expansión «La tormenta» ----------------
TEASER = {
    10: ['rain'], 11: ['turbine'], 12: ['wind'], 13: ['grav'],
    14: ['wind', 'rain'], 15: ['turbine', 'wind'], 16: ['grav', 'rain'],
}
TEASER_TXT = {
    ('wind',): 'Adelanto de la expansión «La tormenta»: viento. Las ráfagas te frenan y hacen temblar el avión.',
    ('turbine',): 'Adelanto de la expansión «La tormenta»: turbinas. Su chorro de aire te lanza hacia donde apuntan.',
    ('rain',): 'Adelanto de la expansión «La tormenta»: lluvia. El papel mojado pesa más y cae más rápido.',
    ('grav',): 'Adelanto de la expansión «La tormenta»: gravedad invertida. Dentro del campo violeta caes hacia el techo.',
    ('wind', 'rain'): 'Adelanto de la expansión: tormenta. Viento y lluvia a la vez.',
    ('turbine', 'wind'): 'Adelanto de la expansión: una turbina te eleva… contra el viento.',
    ('grav', 'rain'): 'Adelanto de la expansión: gravedad invertida bajo la lluvia. Cuidado con el techo.',
}


def seg_teaser(L, x, kinds, r, d):
    W = 950
    if 'wind' in kinds:
        L.zones.append({'k': 'wind', 'x': round(x), 'y': 0, 'w': W, 'h': GY, 'fx': -300, 'fy': 70, 'turb': 2.2})
    if 'rain' in kinds:
        L.zones.append({'k': 'rain', 'x': round(x), 'y': 0, 'w': W, 'h': GY, 'grav': .35, 'turb': 1.4})
    if 'grav' in kinds:
        L.zones.append({'k': 'grav', 'x': round(x + 120), 'y': 0, 'w': W - 240, 'h': GY})
        L.spikes.append({'x': round(x + 360), 'w': 260, 'top': 1})
        L.risky.append((x + 490, 330, L.seg))
    if 'turbine' in kinds:
        L.block(x + 300, GY - 40, 110, 40)                    # carcasa en el suelo
        L.block(x + 560, 300, 90, GY - 300)                    # muro: se pasa por arriba
        L.zones.append({'k': 'turbine', 'x': round(x + 355), 'y': GY - 40, 'a': -1.48, 'len': 700, 'wid': 95, 'pow': 2100})
        L.risky.append((x + 610, 230, L.seg))
    elif 'grav' not in kinds:
        L.block(x + 260, r.uniform(470, 560), 80, 0); b = L.blocks[-1]; b[3] = GY - b[1]
        L.block(x + 620, 0, 80, r.uniform(240, 320))
        L.risky.append((x + 300, b[1] - 34, L.seg))
    L.safe.append((x + 450 if 'turbine' not in kinds else x + 180, 430 if 'turbine' not in kinds else 500, L.seg))
    L.signs.append({'x': round(x), 'x2': round(x + W + 150), 'd': TEASER_TXT[tuple(kinds)], 't': TEASER_TXT[tuple(kinds)]})
    return W


SEGS = {'pillars': seg_pillars, 'tunnel': seg_tunnel, 'doors': seg_doors, 'fan': seg_fan,
        'spikes': seg_spikes, 'orbs': seg_orbs, 'zigzag': seg_zigzag}


# ---------------- Validador ----------------
CELL = 10


def grid_block(lv, W, clear, skip_hazard_sweep=False):
    nx, ny = int(W / CELL) + 1, int(900 / CELL) + 1
    blk = bytearray(nx * ny)

    def rect(x0, y0, x1, y1):
        for gx in range(max(0, int((x0 - clear) / CELL)), min(nx, int((x1 + clear) / CELL) + 1)):
            for gy in range(max(0, int((y0 - clear) / CELL)), min(ny, int((y1 + clear) / CELL) + 1)):
                blk[gy * nx + gx] = 1

    def disk(cx, cy, rad, sweep=0):
        for gx in range(max(0, int((cx - rad - clear) / CELL)), min(nx, int((cx + rad + clear) / CELL) + 1)):
            for gy in range(max(0, int((cy - sweep - rad - clear) / CELL)), min(ny, int((cy + sweep + rad + clear) / CELL) + 1)):
                px, py = gx * CELL, gy * CELL
                dy = max(0, abs(py - cy) - sweep)
                if (px - cx) ** 2 + dy ** 2 < (rad + clear) ** 2:
                    blk[gy * nx + gx] = 1

    rect(-500, GY, W + 500, 1300); rect(-500, -500, W + 500, 0)
    rect(-500, -500, 0, 1300); rect(W, -500, W + 500, 1300)
    p = lv['pad']; rect(p[0], p[1], p[0] + p[2], p[1] + p[3])
    for b in lv['blocks']:
        rect(b[0], b[1], b[0] + b[2], b[1] + b[3])
    for s in lv['spikes']:
        if s.get('top'): rect(s['x'], 0, s['x'] + s['w'], SPIKE_H)
        else: rect(s['x'], GY - SPIKE_H, s['x'] + s['w'], GY)
    for f in lv['fans']:
        disk(f['x'], f['y'], f['r'] + 9)
    for o in lv['orbs']:
        disk(o['x'], o['y'], o['r'], 0 if skip_hazard_sweep else o['amp'])
    return blk, nx, ny


def validate(lv):
    W = lv['w']
    blk, nx, ny = grid_block(lv, W, CLEAR)
    sx, sy = lv['start']
    s = (int(sx / CELL), int((sy - 60) / CELL))
    if blk[s[1] * nx + s[0]]:
        return False, 'salida bloqueada', None
    seen = bytearray(nx * ny); seen[s[1] * nx + s[0]] = 1
    q = deque([s])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + dx, y + dy
            if 0 <= a < nx and 0 <= b < ny:
                i = b * nx + a
                if not seen[i] and not blk[i]:
                    seen[i] = 1; q.append((a, b))
    f = lv['finish']
    fc = (int((f['x'] + f['w'] / 2) / CELL), int((f['y'] + f['h'] / 2) / CELL))
    if not seen[fc[1] * nx + fc[0]]:
        return False, 'meta inalcanzable', None
    return True, 'ok', (seen, nx)


def point_ok(lv, reach, x, y, risky):
    seen, nx = reach
    if not risky:
        # premio normal: en zona alcanzable con margen completo
        gx, gy = int(x / CELL), int(y / CELL)
        return 0 <= gy < 91 and 0 <= gx < nx and seen[gy * nx + gx]
    # premio arriesgado: fuera de sólidos y peligros (posición de reposo), con margen exacto
    if y < 40 or y > GY - 40:
        return False
    for b in lv['blocks'] + [lv['pad']]:
        if b[0] - R - 6 < x < b[0] + b[2] + R + 6 and b[1] - R - 6 < y < b[1] + b[3] + R + 6:
            return False
    for s_ in lv['spikes']:
        if s_['x'] - R < x < s_['x'] + s_['w'] + R:
            if s_.get('top') and y < SPIKE_H + R + 18: return False
            if not s_.get('top') and y > GY - SPIKE_H - R - 18: return False
    for o in lv['orbs']:
        if math.hypot(x - o['x'], y - o['y']) < o['r'] + R + 10: return False
    for f in lv['fans']:
        if math.hypot(x - f['x'], y - f['y']) < 40: return False
    # debe estar cerca de alguna zona alcanzable (a menos de 70 unidades)
    seen, nx = reach
    for gx in range(int((x - 70) / CELL), int((x + 70) / CELL) + 1):
        for gy in range(max(0, int((y - 70) / CELL)), min(90, int((y + 70) / CELL) + 1)):
            if 0 <= gx < nx and seen[gy * nx + gx]:
                return True
    return False


# ---------------- Ensamblado ----------------
def base_level(name, W, finish_x):
    return {'name': name, 'w': round(W), 'start': [165, 684], 'pad': [110, 700, 120, 160],
            'finish': {'x': round(finish_x), 'y': 300, 'w': 170, 'h': 440}}


def scoring(lv, d, frac):
    base = sum(PTS[p['t']] for p in lv['pickups']) + HP_PTS + FULL_BONUS
    lv['par'] = round(lv['w'] / lerp(200, 165, d))
    lv['min'] = int(round(base * frac / 50) * 50)


def place_pickups(lv, L, r, d, reach):
    safe = [p for p in L.safe if point_ok(lv, reach, p[0], p[1], False)]
    risky = [p for p in L.risky if point_ok(lv, reach, p[0], p[1], True)]
    chosen = []

    def far(p):
        return all(math.hypot(p[0] - c['x'], p[1] - c['y']) > 140 for c in chosen)

    # grullas: 3 en tramos distintos, repartidas
    r.shuffle(risky)
    segs_used = set()
    for p in sorted(risky, key=lambda p: (p[2] in segs_used, r.random())):
        if len([c for c in chosen if c['t'] == 'relic']) == 3: break
        if p[2] in segs_used or not far(p): continue
        chosen.append({'t': 'relic', 'x': round(p[0]), 'y': round(p[1])}); segs_used.add(p[2])
    for p in risky:   # si faltan, permitir mismo tramo
        if len([c for c in chosen if c['t'] == 'relic']) == 3: break
        if far(p): chosen.append({'t': 'relic', 'x': round(p[0]), 'y': round(p[1])})
    safe.sort(key=lambda p: p[0])
    # extra: puntos intermedios entre tramos
    plan = ['dash'] + ['heal', 'time'] * 6
    shield_at = len(safe) // 2
    n_heal = 3 if d < .6 else 4
    n_time = 3 + round(d * 2)
    counts = {'heal': 0, 'time': 0}
    for i, p in enumerate(safe):
        if not far(p): continue
        if not any(c['t'] == 'dash' for c in chosen):
            t = 'dash'
        elif i >= shield_at and not any(c['t'] == 'shield' for c in chosen):
            t = 'shield'
        else:
            t = 'heal' if counts['heal'] * n_time <= counts['time'] * n_heal else 'time'
            if counts[t] >= (n_heal if t == 'heal' else n_time):
                t = 'time' if t == 'heal' else 'heal'
                if counts[t] >= (n_heal if t == 'heal' else n_time): continue
            counts[t] += 1
        chosen.append({'t': t, 'x': round(p[0]), 'y': round(p[1])})
    lv['pickups'] = chosen


def make_level(idx, name, d, seed):
    for attempt in range(200):
        r = random.Random(seed * 1000 + attempt)
        L = Level()
        n = 4 + round(d * 6)
        pool = ['pillars', 'tunnel', 'doors', 'fan', 'spikes']
        if d >= .2: pool.append('orbs')
        if d >= .35: pool.append('zigzag')
        order, prev = [], None
        must = pool[:]; r.shuffle(must)
        while len(order) < n:
            choice = must.pop() if must else r.choice(pool)
            if choice == prev:
                choice = r.choice([p for p in pool if p != prev])
            order.append(choice); prev = choice
        x = 620
        gap = lerp(280, 170, d)
        teaser_at = len(order) // 2 if idx in TEASER else -1
        for si, s in enumerate(order):
            if si == teaser_at:
                L.seg += 1
                w = seg_teaser(L, x, TEASER[idx], r, d)
                L.safe.append((x + w + gap / 2, 430, L.seg))
                x += w + gap
            L.seg += 1
            w = SEGS[s](L, x, d, r)
            L.safe.append((x + w + gap / 2, 430, L.seg))
            x += w + gap
        finish_x = x + 160
        lv = base_level(name, finish_x + 170 + 320, finish_x)
        lv.update({'blocks': L.blocks, 'movers': L.movers, 'spikes': L.spikes, 'fans': L.fans, 'orbs': L.orbs})
        if L.zones:
            lv['zones'] = L.zones; lv['signs'] = L.signs; lv['teaser'] = TEASER[idx]
        ok, why, reach = validate(lv)
        if not ok:
            continue
        place_pickups(lv, L, r, d, reach)
        kinds = [p['t'] for p in lv['pickups']]
        if kinds.count('relic') < 3 or 'dash' not in kinds or 'shield' not in kinds or kinds.count('heal') < 2:
            continue
        scoring(lv, d, lerp(.30, .62, d))
        lv['segments'] = order
        lv['attempt'] = attempt
        return lv
    raise RuntimeError('no se pudo generar el nivel ' + name)


def level_one():
    lv = base_level('La caverna', 5200, 4800)
    lv['finish'] = {'x': 4800, 'y': 330, 'w': 170, 'h': 420}
    lv.update({
        'blocks': [[860, 720, 80, 140], [950, 0, 80, 330], [1300, 560, 80, 300], [2050, 0, 480, 270],
                   [2050, 560, 480, 300], [4200, 0, 100, 470], [4500, 450, 100, 410]],
        'movers': [{'x': 2780, 'w': 80, 'h': 220, 'base': 330, 'amp': 110, 'speed': .9, 'ph': 0}],
        'spikes': [{'x': 1420, 'w': 560}, {'x': 3550, 'w': 520}],
        'fans': [{'x': 3200, 'y': 450, 'r': 140, 'speed': 1.7}],
        'signs': [{'x': 300, 'x2': 1250, 'tmax': 7,
                   'd': 'Vuela con toques cortos de ESPACIO: apunta un poco hacia arriba para saltar los pilares y deja que el avión planee.',
                   't': 'Vuela con toques cortos del dedo propulsor: apunta un poco hacia arriba para saltar los pilares y deja que el avión planee.'}],
        'orbs': [{'x': 3680, 'y': 230, 'r': 34, 'amp': 0, 'speed': 1, 'ph': 0},
                 {'x': 3820, 'y': 610, 'r': 38, 'amp': 0, 'speed': 1, 'ph': 0},
                 {'x': 3990, 'y': 400, 'r': 32, 'amp': 0, 'speed': 1, 'ph': 0}],
        'pickups': [{'t': 'dash', 'x': 870, 'y': 560}, {'t': 'heal', 'x': 1150, 'y': 300}, {'t': 'time', 'x': 1600, 'y': 260},
                    {'t': 'shield', 'x': 1700, 'y': 720}, {'t': 'heal', 'x': 2290, 'y': 410}, {'t': 'time', 'x': 2660, 'y': 560},
                    {'t': 'time', 'x': 3200, 'y': 150}, {'t': 'heal', 'x': 3480, 'y': 430}, {'t': 'time', 'x': 3905, 'y': 520},
                    {'t': 'heal', 'x': 4400, 'y': 620}, {'t': 'time', 'x': 4660, 'y': 330},
                    {'t': 'relic', 'x': 1490, 'y': 780}, {'t': 'relic', 'x': 2820, 'y': 70}, {'t': 'relic', 'x': 3200, 'y': 360}],
    })
    lv['grav'], lv['dmg'] = .85, .6   # nivel de iniciación: gravedad y golpes más suaves
    scoring(lv, .15, .28)
    return lv


def tutorial():
    lv = base_level('Tutorial', 6200, 5800)
    lv.update({
        'blocks': [[1300, 640, 90, 220], [2300, 0, 90, 300]],
        'movers': [{'x': 4560, 'w': 80, 'h': 200, 'base': 330, 'amp': 90, 'speed': .8, 'ph': 0}],
        'spikes': [{'x': 2900, 'w': 520}],
        'fans': [], 'orbs': [],
        'pickups': [{'t': 'heal', 'x': 1650, 'y': 470}, {'t': 'time', 'x': 2700, 'y': 470},
                    {'t': 'shield', 'x': 3700, 'y': 470}, {'t': 'dash', 'x': 4200, 'y': 470},
                    {'t': 'relic', 'x': 5100, 'y': 470}],
        'signs': [
            {'x': 520, 'y': 250, 'd': 'Mantén ESPACIO para propulsar.\nEl avión acelera hacia\ndonde apunta el morro.',
             't': 'Mantén un segundo dedo\nen la pantalla para propulsar.\nAcelera hacia donde apunta el morro.'},
            {'x': 1000, 'y': 230, 'd': 'Apunta con el ratón para girar.\nSi sueltas, el avión planea\npor inercia mientras cae.',
             't': 'Desliza el primer dedo\n(joystick) para girar. Si sueltas,\nel avión planea por inercia.'},
            {'x': 1650, 'y': 250, 'd': 'Esencia: repara el avión.', 't': 'Esencia: repara el avión.'},
            {'x': 2050, 'y': 560, 'd': 'Rozar la piedra no pasa nada,\npero los golpes fuertes dañan.\nSi la barra llega a cero, se rompe.',
             't': 'Rozar la piedra no pasa nada,\npero los golpes fuertes dañan.\nSi la barra llega a cero, se rompe.'},
            {'x': 2700, 'y': 250, 'd': 'Reloj de arena:\nresta 2 segundos al cronómetro.', 't': 'Reloj de arena:\nresta 2 segundos al cronómetro.'},
            {'x': 3160, 'y': 300, 'd': 'Lo que brilla en ámbar\nrompe el avión al instante.', 't': 'Lo que brilla en ámbar\nrompe el avión al instante.'},
            {'x': 3700, 'y': 250, 'd': 'Escudo: te salva una vez\nde las espinas o de un golpe mortal.', 't': 'Escudo: te salva una vez\nde las espinas o de un golpe mortal.'},
            {'x': 4200, 'y': 250, 'd': 'Impulso: pulsa dos veces ESPACIO\n(o Mayús) para embestir.\nPruébalo ahora.',
             't': 'Impulso: toca dos veces con el\ndedo propulsor o pulsa el botón ».\nPruébalo ahora.'},
            {'x': 5100, 'y': 250, 'd': 'Grulla de papel: +1.000 puntos.\nSuelen estar en sitios peligrosos.', 't': 'Grulla de papel: +1.000 puntos.\nSuelen estar en sitios peligrosos.'},
            {'x': 5560, 'y': 200, 'd': 'Cada nivel pide una puntuación mínima.\nSuman el tiempo, los premios, las grullas\ny la vida con la que llegues.\nAquí la gravedad es suave: en los niveles tira más.',
             't': 'Cada nivel pide una puntuación mínima.\nSuman el tiempo, los premios, las grullas\ny la vida con la que llegues.\nAquí la gravedad es suave: en los niveles tira más.'},
        ],
    })
    lv['par'] = 60; lv['min'] = 0; lv['tutorial'] = 1
    return lv


def speed_level():
    """Nivel velocidad: un corredor sin obstáculos verticales. Solo peligros horizontales
    (espinas de suelo y techo, techos y suelos que se estrechan, losas que separan carriles)
    y anillos que lanzan el avión por encima del límite normal de velocidad."""
    r = random.Random(4242)
    W = 17500
    lv = base_level('Velocidad', W, W - 520)
    lv['finish'] = {'x': W - 520, 'y': 260, 'w': 190, 'h': 520}
    blocks, spikes, zones, rings, pick = [], [], [], [], []
    x = 1300
    lanes = []   # (x0, x1, top_libre, fondo_libre) para colocar anillos y premios
    pattern = ['open', 'squeeze_top', 'slab', 'squeeze_bot', 'tunnel', 'slab', 'open', 'squeeze_top', 'slab', 'tunnel', 'squeeze_bot', 'slab']
    for k, kind in enumerate(pattern):
        ln = r.uniform(1050, 1350)
        top, bot = 30, 830
        if kind == 'open':
            spikes.append({'x': round(x + 100), 'w': round(ln - 200)})
            spikes.append({'x': round(x + 300), 'w': round(ln - 500), 'top': 1})
            zones.append({'k': 'wind', 'x': round(x), 'y': 0, 'w': round(ln), 'h': GY, 'fx': 320, 'fy': 0, 'turb': .5})
            lanes.append((x, x + ln, 120, 730))
        elif kind == 'squeeze_top':
            h = r.uniform(240, 320)
            blocks.append([round(x), 0, round(ln), round(h)])
            spikes.append({'x': round(x + 150), 'w': round(ln - 300)})
            lanes.append((x, x + ln, h + 60, 760))
        elif kind == 'squeeze_bot':
            t = r.uniform(540, 620)
            blocks.append([round(x), round(t), round(ln), round(GY - t)])
            spikes.append({'x': round(x + 150), 'w': round(ln - 300), 'top': 1})
            lanes.append((x, x + ln, 100, t - 60))
        elif kind == 'slab':
            y = r.uniform(380, 470)
            blocks.append([round(x + 80), round(y), round(ln - 160), 44])
            spikes.append({'x': round(x), 'w': round(ln)})
            spikes.append({'x': round(x), 'w': round(ln), 'top': 1})
            lanes.append((x, x + ln, 110, y - 60)); lanes.append((x, x + ln, y + 104, 770))
            pick.append({'t': 'relic' if k in (2, 8) else 'time', 'x': round(x + ln * .55), 'y': round(y + 44 + 60 if k == 2 else y - 62)})
        elif kind == 'tunnel':
            c = r.uniform(380, 480); g = 230
            blocks.append([round(x), 0, round(ln), round(c - g / 2)]); blocks.append([round(x), round(c + g / 2), round(ln), round(GY - c - g / 2)])
            zones.append({'k': 'wind', 'x': round(x), 'y': round(c - g / 2), 'w': round(ln), 'h': g, 'fx': 420, 'fy': 0, 'turb': .3})
            lanes.append((x, x + ln, c - g / 2 + 50, c + g / 2 - 50))
        x += ln + r.uniform(160, 260)
    # anillos de velocidad: uno por tramo, en el carril libre
    for (x0, x1, t, b) in lanes[::1]:
        rings.append({'x': round(x0 + (x1 - x0) * .3), 'y': round((t + b) / 2), 'r': 70})
    # premios: relojes en línea (premian ir rápido), unas esencias, el Impulso al principio
    pick.append({'t': 'dash', 'x': 700, 'y': 520})
    pick.append({'t': 'shield', 'x': 1100, 'y': 430})
    for i, (x0, x1, t, b) in enumerate(lanes):
        if i % 3 == 1: pick.append({'t': 'heal', 'x': round(x0 + (x1 - x0) * .75), 'y': round((t + b) / 2)})
        elif i % 3 == 2: pick.append({'t': 'time', 'x': round(x0 + (x1 - x0) * .8), 'y': round((t + b) / 2)})
    # tercera grulla: pegada a las espinas del último tramo abierto
    pick.append({'t': 'relic', 'x': round(lanes[6][0] + 500), 'y': 770})
    lv.update({'blocks': blocks, 'movers': [], 'spikes': spikes, 'fans': [], 'orbs': [], 'zones': zones,
               'rings': rings, 'pickups': pick, 'par': 26, 'min': 0, 'speed': 1,
               'physics': {'maxSpeed': 1150, 'thrust': 1900, 'boostMax': 1650},
               'signs': [{'x': 300, 'x2': 2200, 'd': 'Nivel velocidad: pisa a fondo. Los anillos te lanzan más allá del límite; el viento a favor también.',
                          't': 'Nivel velocidad: pisa a fondo. Los anillos te lanzan más allá del límite; el viento a favor también.'}]})
    return lv


NAMES = ['Galería de los ecos', 'Raíces hundidas', 'Pozo de niebla', 'Cripta de cristal', 'Corredor de espinas',
         'Lago oscuro', 'Las fauces', 'Torres de sal', 'Bosque de estalactitas', 'El engranaje', 'Sima del viento',
         'Catacumbas', 'Nido de erizos', 'El abismo', 'Corazón de la montaña']

if __name__ == '__main__':
    levels = [tutorial(), level_one()]
    for i, name in enumerate(NAMES):
        d = .2 + i / 14 * .8
        levels.append(make_level(i + 2, name, d, seed=17 + i * 31))
    report = []
    for i, lv in enumerate(levels):
        ok, why, reach = validate(lv)
        assert ok, (lv['name'], why)
        bad = [p for p in lv['pickups'] if not point_ok(lv, reach, p['x'], p['y'], p['t'] == 'relic')]
        assert not bad, (lv['name'], bad)
        kinds = [p['t'] for p in lv['pickups']]
        report.append(f"{i:2d} {lv['name']:<24} w={lv['w']:5d} par={lv['par']:3d}s min={lv['min']:5d} "
                      f"premios={len(kinds) - kinds.count('relic'):2d} grullas={kinds.count('relic')} "
                      f"tramos={','.join(lv.get('segments', []))}")
    for lv in levels:
        lv.pop('segments', None); lv.pop('attempt', None)
    sp = speed_level()
    ok, why, reach = validate(sp)
    assert ok, ('velocidad', why)
    bad = [p for p in sp['pickups'] if not point_ok(sp, reach, p['x'], p['y'], p['t'] == 'relic')]
    assert not bad, ('velocidad', bad)
    report.append(f"VEL {sp['name']:<24} w={sp['w']:5d} par={sp['par']:3d}s anillos={len(sp['rings'])} premios={len(sp['pickups'])}")
    out = sys.argv[1] if len(sys.argv) > 1 else 'levels.js'
    with open(out, 'w') as f:
        f.write('// Niveles de Papiro (generados por tools/gen_levels.py)\nwindow.CG_LEVELS = ')
        f.write(json.dumps(levels, ensure_ascii=False, separators=(',', ':')))
        f.write(';\nwindow.CG_SPEED = ')
        f.write(json.dumps(sp, ensure_ascii=False, separators=(',', ':')))
        f.write(';\n')
    print('\n'.join(report))
