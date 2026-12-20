"""Wiring-harness model for 3D routing.

Nodes are points on the real harness paths of a 240 wagon (car frame: x back from the front bumper, y left, z up, cm):
along the inner fenders and radiator support, over the intake side of the engine, through the two firewall grommets,
behind the dashboard, down the kick panels, under the carpet along both sills, up the D-pillar into the tailgate and
across the rear panel. Positions follow the harness drawings and Haynes photos only roughly (estimate).

A wire leaves its part, drops to the nearest harness node in the same compartment with straight, axis-aligned legs,
follows the harness, and climbs out to the other part the same way."""
import math, heapq

N = {
    # engine bay
    'EF_L': (30, 50, 74), 'EF_C': (28, 0, 84), 'EF_F': (16, 0, 82), 'EF_R': (30, -50, 74),
    'EL1': (70, 56, 82), 'EL2': (110, 56, 84), 'EL3': (144, 48, 86),
    'ER1': (70, -56, 82), 'ER2': (110, -56, 84), 'ER3': (144, -48, 86),
    'EI0': (96, 36, 86), 'EI1': (104, 20, 87), 'EI2': (144, 20, 87),
    'ERD': (92, -48, 62), 'ELO1': (104, -28, 52), 'ELO2': (144, -20, 42),
    'FWC': (146, 0, 89), 'XL': (84, 44, 36), 'XC': (90, 0, 24), 'XR': (104, -27, 26),
    'TR1': (172, -14, 38), 'TR2': (198, 14, 34),
    # firewall grommets
    'GL': (150, 42, 84), 'GR': (150, -42, 84),
    # behind the dash
    'DL': (164, 42, 80), 'DC': (164, 0, 82), 'DR': (164, -42, 80),
    'COL': (184, 37, 76), 'DSH': (184, 0, 80), 'CS': (186, 8, 48),
    'KL': (168, 70, 60), 'KL2': (168, 72, 32), 'KR': (168, -68, 60), 'KR2': (168, -70, 32),
    # up the A-pillar inside its trim, along the roof side rail above the headliner (z 140, between headliner and roof skin)
    'APB': (160, 76, 92), 'AP': (196, 77, 119.5), 'APT': (229, 74, 139.5), 'RF1': (234, 44, 140), 'RFC': (234, 0, 140), 'RFL': (350, 73, 140), 'RFL2': (440, 71, 140),
    # doors
    'DFL': (168, 82, 70), 'DFR': (168, -82, 70), 'SBL': (264, 76, 30), 'SBR': (264, -76, 30), 'DRL': (264, 82, 60), 'DRR': (264, -82, 60),
    # floor
    'SL1': (184, 74, 27), 'SL2': (300, 74, 27), 'SL3': (400, 72, 30), 'SR1': (184, -74, 27), 'SR2': (300, -74, 27), 'SR3': (400, -72, 30),
    'CON1': (204, 8, 30), 'CON2': (250, 8, 30), 'FLC': (240, 12, 27), 'SEATL': (240, 38, 28), 'SEATR': (240, -38, 28),
    'UB1': (330, 30, 22), 'UB2': (360, -20, 22), 'TANKH': (398, 40, 46),
    # rear
    'RQL': (450, 72, 50), 'RCL': (478, 60, 58), 'RCC': (480, 0, 58), 'RCR': (478, -60, 58), 'RQR': (450, -72, 50),
    # D-pillar inside its trim; rear roof header; into the tailgate through the hinge boot and down both side frames of the glass
    'DPB': (477, 73, 92), 'DPL': (475, 74, 118), 'DPT': (470, 71, 140), 'RFT': (471, 30, 140.5),
    'TGH': (472, 40, 141.5), 'TGS1': (473, 61, 139), 'TGS2': (482, 63.5, 98), 'TGHR': (472, -40, 141.5), 'TGS1R': (473, -61, 139), 'TGS2R': (482, -63.5, 98),
    'TG2': (481.5, 20, 90), 'TG3': (481.5, 24, 66),
}
E = [('EF_L', 'EF_C'), ('EF_C', 'EF_R'), ('EF_F', 'EF_C'), ('EF_L', 'EL1'), ('EF_R', 'ER1'), ('EL1', 'EL2'), ('EL2', 'EL3'), ('ER1', 'ER2'), ('ER2', 'ER3'),
     ('EL1', 'EI0'), ('EI0', 'EI1'), ('EI1', 'EI2'), ('EI2', 'EL3'), ('ER1', 'ERD'), ('ERD', 'ELO1'), ('ELO1', 'ELO2'), ('ER3', 'ELO2'),
     ('EL3', 'FWC'), ('FWC', 'ER3'), ('EL1', 'XL'), ('XL', 'XC'), ('XC', 'XR'), ('XR', 'ELO1'),
     ('EL3', 'GL'), ('ER3', 'GR'), ('ELO2', 'TR1'), ('TR1', 'TR2'),
     ('GL', 'DL'), ('GR', 'DR'), ('DL', 'DC'), ('DC', 'DR'), ('DL', 'COL'), ('DC', 'DSH'), ('DSH', 'CS'), ('CS', 'CON1'), ('CON1', 'CON2'), ('CON1', 'FLC'),
     ('FLC', 'SEATL'), ('FLC', 'SEATR'), ('CON1', 'TR2'),
     ('DL', 'KL'), ('KL', 'KL2'), ('DR', 'KR'), ('KR', 'KR2'), ('KL', 'DFL'), ('KR', 'DFR'), ('KL', 'APB'), ('APB', 'AP'), ('AP', 'APT'), ('APT', 'RF1'), ('RF1', 'RFC'), ('APT', 'RFL'), ('RFL', 'RFL2'),
     ('KL2', 'SL1'), ('SL1', 'SL2'), ('SL2', 'SL3'), ('KR2', 'SR1'), ('SR1', 'SR2'), ('SR2', 'SR3'), ('SL1', 'SBL'), ('SBL', 'DRL'), ('SR1', 'SBR'), ('SBR', 'DRR'),
     ('SL1', 'CON1'), ('SL2', 'UB1'), ('UB1', 'UB2'), ('SL3', 'TANKH'),
     ('SL3', 'RQL'), ('SR3', 'RQR'), ('RQL', 'RCL'), ('RCL', 'RCC'), ('RCC', 'RCR'), ('RCR', 'RQR'),
     ('RQL', 'DPB'), ('DPB', 'DPL'), ('DPL', 'DPT'), ('DPT', 'RFL2'), ('DPT', 'RFT'), ('RFT', 'TGH'), ('TGH', 'TGS1'), ('TGS1', 'TGS2'), ('TGS2', 'TG2'),
     ('RFT', 'TGHR'), ('TGHR', 'TGS1R'), ('TGS1R', 'TGS2R'), ('TGS2R', 'TG2'), ('TG2', 'TG3')]

G = {}
for u, v in E: G.setdefault(u, []).append(v); G.setdefault(v, []).append(u)


def bay(p): return p[0] < 151  # engine bay vs passenger compartment / rear


def _d(a, b): return math.dist(a, b)


GATE = {'TGH', 'TGS1', 'TGS2', 'TGHR', 'TGS1R', 'TGS2R', 'TG2', 'TG3'}
def in_gate(p): return p[0] >= 476 and abs(p[1]) <= 66 and p[2] > 40   # parts carried by the tailgate itself


def nearest(p):
    if in_gate(p): cand = sorted(GATE)   # sorted: a set's order changes between runs, and min() keeps the first of equal candidates
    else: cand = [k for k in N if bay(N[k]) == bay(p) and (k not in GATE or k in ('TGH', 'TGHR'))]
    side = lambda k: 25 if (N[k][1] * p[1] < 0 and abs(N[k][1]) > 10 and abs(p[1]) > 10) else 0   # keep to the part's own side of the engine/car
    return min(cand, key=lambda k: _d(N[k], p) + (0 if abs(N[k][1] - p[1]) < 60 else 40) + side(k))


def legs(p, q):
    """Axis-aligned legs from p to q: move along the axes with the smallest change first."""
    pts = []; cur = list(p)
    for ax in sorted(range(3), key=lambda i: abs(q[i] - p[i])):
        if abs(q[ax] - cur[ax]) < .5: continue
        cur = cur[:]; cur[ax] = q[ax]; pts.append([round(c, 1) for c in cur])
    return pts[:-1]  # last one equals q


def path(na, nb):
    dist = {na: 0}; prev = {}; pq = [(0, na)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == nb: break
        if d > dist[u]: continue
        for v in G[u]:
            nd = d + _d(N[u], N[v])
            if nd < dist.get(v, 1e9): dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    out = [nb]
    while out[-1] != na: out.append(prev[out[-1]])
    return out[::-1]


def route(a, b):
    """Waypoints between end points a and b (not including them) and the harness edges used."""
    if bay(a) == bay(b) and in_gate(a) == in_gate(b) and _d(a, b) < 30:
        return legs(a, b), []
    na, nb = nearest(a), nearest(b)
    ks = path(na, nb)
    pts = legs(a, N[na]) + [list(N[na])]
    for k in ks[1:]: pts.append(list(N[k]))
    pts += legs(N[nb], b)
    edges = [[ks[i], ks[i + 1]] for i in range(len(ks) - 1)]
    return pts, edges


def vehicle_harness():
    return {'nodes': {k: list(v) for k, v in N.items()}, 'edges': [list(e) for e in E]}


# heavy cables that do not run in the harness: battery + to the starter runs down the left inner fender,
# under the front crossmember and back along the right side of the oil pan to the starter solenoid
FIXED = {
    ('BAT1.pos', 'M7.30'): [[61, 54, 84], [64, 56, 84], [64, 56, 40], [90, 40, 27], [110, 0, 24], [130, -22, 30], [146, -26, 40]],
    ('M7.30', 'BAT1.pos'): [[146, -27, 41], [131, -24, 31], [111, 2, 25], [91, 42, 28], [66, 57, 41], [66, 57, 85], [61, 55, 85]],
}
