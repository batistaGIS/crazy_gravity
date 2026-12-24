"""Genera routes.js: niveles especiales de Papiro con varias rutas hasta la meta.

«Las tres galerías» es la prueba de los niveles con varios caminos que se pensaron para la expansión
(docs/DISENO_EXPANSION.md): dos losas largas parten la caverna en tres carriles que se cruzan a mitad
del nivel, para que cada jugador elija entre bajar el tiempo o subir los puntos.
  · Arriba, la ruta rápida: abierta y con viento a favor, pero pegada a un techo de espinas. Pocos premios.
  · En medio, la ruta de las grullas: estrecha, con erizos y aspas, y con las tres grullas.
  · Abajo, la ruta segura: un eslalon entre pilares, más lenta, con esencias y escudo.

El validador comprueba que el nivel se puede pasar y, además, que cada ruta llega sola a la meta
(cerrando las otras dos), y que cada premio está en un sitio alcanzable.

Uso: python3 tools/gen_routes.py [routes.js]
"""
import json, os, sys, copy
sys.path.insert(0, os.path.dirname(__file__))
import gen_levels as G

W, FIN = 7000, 6600
UP, MID, LOW = (0, 260), (320, 560), (620, 860)          # alturas de los tres carriles
SECTIONS = [(1000, 3200), (3700, 5900)]                    # tramos con carriles; entre ellos, la sala del cruce


def slalom(x0, x1, n):
    """Pilares alternos (del techo del carril y del suelo) con huecos de 140."""
    out, step = [], (x1 - x0 - 300) / (n - 1)
    for i in range(n):
        x = round(x0 + 150 + i * step)
        out.append([x, LOW[0], 60, 100] if i % 2 == 0 else [x, LOW[1] - 100, 60, 100])
    return out


def three_galleries():
    lv = G.base_level('Las tres galerías', W, FIN)
    blocks, spikes, orbs, fans, movers, zones, pickups = [], [], [], [], [], [], []
    for a, b in SECTIONS:
        blocks += [[a, UP[1], b - a, MID[0] - UP[1]], [a, MID[1], b - a, LOW[0] - MID[1]]]     # las dos losas
        spikes.append({'x': a + 100, 'w': b - a - 200, 'top': 1})                             # techo de espinas
        zones.append({'k': 'wind', 'x': a, 'y': 0, 'w': b - a, 'h': UP[1], 'fx': 420, 'fy': 0, 'turb': .25})
        blocks += slalom(a, b, 4)
    # Equilibrio (23-12, tras la primera partida: el centro ganaba en tiempo Y en puntos):
    # arriba, la más rápida: viento más fuerte y anillos turbo que lanzan por encima de la velocidad máxima
    rings = [{'x': x, 'y': 145, 'r': 75} for x in (1300, 2500, 3950, 5450)]
    # 2.º tramo de arriba: una compuerta que cuelga del techo, más rápida para que la espera sea corta
    movers.append({'x': 4800, 'w': 80, 'h': 200, 'base': -10, 'amp': 90, 'speed': 1.8, 'ph': 0})
    # en medio, la de los puntos pero lenta: pilares que obligan a zigzaguear y erizos a destiempo
    blocks += [[1400, MID[0], 50, 110], [2150, MID[1] - 110, 50, 110],
               [3950, MID[0], 50, 110], [4550, MID[1] - 110, 50, 110], [5550, MID[0], 50, 110]]
    # Ruta del medio: erizos y aspas
    orbs += [{'x': 1550, 'y': 450, 'r': 30, 'amp': 0, 'speed': 1, 'ph': 0},
             {'x': 2000, 'y': 400, 'r': 28, 'amp': 55, 'speed': 1.4, 'ph': 0},
             {'x': 2750, 'y': 470, 'r': 30, 'amp': 0, 'speed': 1, 'ph': 0},
             {'x': 4800, 'y': 405, 'r': 26, 'amp': 40, 'speed': 1.2, 'ph': 1},
             {'x': 5350, 'y': 480, 'r': 30, 'amp': 0, 'speed': 1, 'ph': 0},
             {'x': 4950, 'y': 380, 'r': 26, 'amp': 50, 'speed': 1.6, 'ph': 0},
             {'x': 5200, 'y': 500, 'r': 26, 'amp': 50, 'speed': 1.6, 'ph': 3.14}]
    # aspas pegadas a una losa, para que siempre quede un paso por el otro lado
    fans += [{'x': 2350, 'y': 385, 'r': 55, 'speed': 1.5}, {'x': 4250, 'y': 495, 'r': 55, 'speed': 1.7}]
    # Premios
    pickups += [
        {'t': 'dash', 'x': 700, 'y': 430},                                                    # sala de entrada
        {'t': 'time', 'x': 2100, 'y': 150}, {'t': 'heal', 'x': 4300, 'y': 150},              # arriba (24-12: un reloj menos, regalaba demasiado tiempo)
        {'t': 'heal', 'x': 1250, 'y': 440}, {'t': 'heal', 'x': 5650, 'y': 440},              # medio
        {'t': 'relic', 'x': 1800, 'y': 520}, {'t': 'relic', 'x': 2600, 'y': 360}, {'t': 'relic', 'x': 5070, 'y': 440},
        {'t': 'heal', 'x': 1600, 'y': 800}, {'t': 'shield', 'x': 2100, 'y': 690}, {'t': 'heal', 'x': 2600, 'y': 800},  # abajo
        {'t': 'heal', 'x': 4300, 'y': 800}, {'t': 'heal', 'x': 4800, 'y': 780},
        {'t': 'time', 'x': 3450, 'y': 440},                                                   # sala del cruce
    ]
    lv.update({'blocks': blocks, 'movers': movers, 'spikes': spikes, 'fans': fans, 'orbs': orbs, 'zones': zones,
               'rings': rings, 'pickups': pickups, 'par': 34, 'min': 2300,
               # para la telemetría: en qué carril va el avión al pasar por la mitad de cada tramo
               'routeAt': [2100, 4800], 'lanes': [290, 590],
               'signs': [{'x': 300, 'x2': 1000, 'tmax': 9,
                          'd': 'Tres caminos: arriba, el rápido (cuidado con el techo); en medio, el de las grullas; abajo, el seguro.',
                          't': 'Tres caminos: arriba, el rápido (cuidado con el techo); en medio, el de las grullas; abajo, el seguro.'},
                         {'x': 3250, 'x2': 3700,
                          'd': 'Aquí puedes cambiar de camino.', 't': 'Aquí puedes cambiar de camino.'}]})
    return lv


def check(lv):
    ok, why, reach = G.validate(lv)
    assert ok, (lv['name'], why)
    bad = [p for p in lv['pickups'] if not G.point_ok(lv, reach, p['x'], p['y'], p['t'] == 'relic')]
    assert not bad, (lv['name'], 'premios inalcanzables', bad)
    # Cada ruta, sola: se tapan las entradas de los otros dos carriles en los dos tramos
    lanes = {'arriba': UP, 'medio': MID, 'abajo': LOW}
    for name in lanes:
        v = copy.deepcopy(lv)
        for other, (y0, y1) in lanes.items():
            if other == name: continue
            for a, _ in SECTIONS:
                v['blocks'].append([a, y0, 40, y1 - y0])
        ok, why, _ = G.validate(v)
        assert ok, (lv['name'], 'la ruta de ' + name + ' no llega a la meta', why)
    return True


def report(lv):
    kinds = [p['t'] for p in lv['pickups']]
    mx = sum(G.PTS[k] for k in kinds) + 1000 + 1000 + lv['par'] * 50
    return (f"{lv['name']}: w={lv['w']} par={lv['par']} s min={lv['min']} premios={len(kinds) - kinds.count('relic')} "
            f"grullas={kinds.count('relic')} máx={mx} S≥{round(mx * .6)} A≥{round(mx * .45)} B≥{round(mx * .35)}")


if __name__ == '__main__':
    levels = [three_galleries()]
    for lv in levels:
        check(lv)
        print(report(lv), '· las tres rutas llegan a la meta')
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'routes.js')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('// Niveles especiales de Papiro, con varias rutas (generados por tools/gen_routes.py)\nwindow.CG_SPECIAL = ')
        f.write(json.dumps(levels, ensure_ascii=False, separators=(',', ':')))
        f.write(';\n')
