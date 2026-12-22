"""Ajustes de la beta (22-12-2026) según las estadísticas: tutorial y principio del nivel 1 más suaves."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
P = os.path.join(os.path.dirname(__file__), '..', 'levels.js')
s = open(P, encoding='utf-8').read()
m = re.search(r'window\.CG_LEVELS = (\[.*?\]);\n', s, re.S)
L = json.loads(m.group(1))
tut, lv1 = L[0], L[1]
assert tut['name'] == 'Tutorial' and lv1['name'] == 'La caverna'
# Tutorial: el pilar del suelo más bajo y algo más lejos; el del techo más corto
tut['blocks'] = [[1300, 640, 90, 220], [2300, 0, 90, 300]]
# Nivel 1: el primer pilar, más bajo y más lejos de la salida; el Impulso fuera de su pie
lv1['blocks'][0] = [720, 620, 80, 240]
for k in lv1['pickups']:
    if k['t'] == 'dash' and k['x'] == 810: k['x'], k['y'] = 870, 560
s = s[:m.start(1)] + json.dumps(L, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
open(P, 'w', encoding='utf-8').write(s)
# Comprobar que se pueden pasar
import gen_levels
for i in (0, 1):
    ok = gen_levels.validate(L[i])
    ok = ok[0] if isinstance(ok, tuple) else ok
    print(L[i]['name'], 'se puede pasar' if ok else 'NO SE PUEDE PASAR')
