"""Flag wire routes that pass through glass or open cabin air. python3 test/route_audit.py [circuit]"""
import json, sys, math
def apx(z): return 156 + (z - 92) * 74 / 49          # A-pillar / windshield x at height z
def dpx(z): return 480 - (z - 92) * 11 / 50           # D-pillar / tailgate glass x at height z
def bad(p):
    x, y, z = p; ay = abs(y)
    if 93 < z < 139 and 156 < x < 232 and ay < 74 and x < apx(z) - 2: return 'outside, in front of the windshield'
    if 100 < z < 137 and apx(z) + 4 < x < dpx(z) - 4 and ay < 70: return 'open air in the cabin'
    if 95 < z < 138 and 70 <= ay < 82:
        near = min(abs(x - apx(z)), abs(x - 262), abs(x - 345), abs(x - dpx(z)))
        if near > 7: return 'across a side window'
    if 98 < z < 139 and x > dpx(z) - 4 and ay < 60: return 'across the tailgate glass'
    if 99 < x < 145 and ay < 13 and 33 < z < 72: return 'through the engine block or head'
    if 26 < x < 30 and ay < 28 and 42 < z < 78: return 'through the radiator core'
    if 150 < x < 153 and 32 < z < 91 and not (abs(ay - 42) < 6 and abs(z - 84) < 6) and not (ay < 22 and z < 46): return 'through the firewall away from a grommet'
    return None
f = sys.argv[1] if len(sys.argv) > 1 else 'all_circuits'
d = json.load(open(f'src/circuits/{f}.json', encoding='utf-8'))
C = {c['id']: c for c in d['components']}; R = {r['id']: r['pos'] for r in d['refs']}
def pos(ref):
    if ref in R: return R[ref]
    c = C[ref.split('.')[0]]; t = c.get('term3') or {}
    return t.get(ref.split('.')[1]) or c['location']['pos']
n = 0
for w in d['wires']:
    if w['color'] == 'MET' and (w['from'] in R or w['to'] in R): continue  # bonded through the metal, not drawn
    pts = [pos(w['from'])] + w.get('route', []) + [pos(w['to'])]
    hits = set()
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b); k = max(1, int(L / 3))
        for i in range(k + 1):
            p = [a[j] + (b[j] - a[j]) * i / k for j in range(3)]
            if min(math.dist(p, pts[0]), math.dist(p, pts[-1])) < 4: continue  # the part's own terminal
            r = bad(p)
            if r: hits.add(r)
    if hits: n += 1; print(w['id'], w['from'], '->', w['to'], '|', '; '.join(sorted(hits)))
print(n, 'bad of', len(d['wires']))
