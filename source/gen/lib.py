"""Tiny circuit-authoring helper for the Volvo 240 wiring viewer (format volvo240-wiring/0.2).

A circuit file (gen/c_*.py) places library parts on a 2D sheet and lists wires.
build() lays out pins, routes wires in 2D (orthogonal doglegs) and in 3D
(through harness trunk points), and returns the JSON the viewer reads.
"""
import json, math, copy

SOURCES = {
 'B-390-50': ('Bentley 390-50, 1990 wiring diagram p3 (A–D)', 'research/bentley_photos/closeups/390-50_1990_wiring_p3_AtoD_closeup.jpg'),
 'B-390-51': ('Bentley 390-51, 1990 wiring diagram p4 (D–G)', 'research/bentley_photos/closeups/390-51_1990_wiring_p4_DtoG_closeup.jpg'),
 'B-390-52': ('Bentley 390-52, 1990 wiring diagram p5 (H–L)', 'research/bentley_photos/closeups/390-52_1990_wiring_p5_HtoL_closeup.jpg'),
 'B-390-53': ('Bentley 390-53, 1990 wiring diagram p6 (M–O)', 'research/bentley_photos/closeups/390-53_1990_wiring_p6_MtoO_closeup.jpg'),
 'B-390-1': ('Bentley 390-1/390-2, fuse positions (1990 US)', 'research/bentley_photos/390-1_fuse_positions.jpg'),
 'B-390-3': ('Bentley 390-3, relay locations', 'research/bentley_photos/390-3_relay_locations.jpg'),
 'B-390-4': ('Bentley 390-4 to 390-7, ground locations', 'research/bentley_photos/390-4_grounds_main.jpg'),
 'B-390-10': ('Bentley 390-10, ignition switch power distribution 1990', 'research/bentley_photos/390-10_ignition_switch_power_1990.jpg'),
 'B-280-10': ('Bentley 280-10, EZ-116K schematic (Fig. 19)', 'research/bentley_photos/280-10_ezk116k_schematic.jpg'),
 'B-280-11': ('Bentley 280-11, EZK location and tests', 'research/bentley_photos/280-11_ezk_ecu_location_tests.jpg'),
 'REG': ('Component register for this car (tile-by-tile read of the Bentley 1990 diagram)', 'research/transcription/component_register.md'),
 'INV': ('Electrical inventory for this car', 'research/volvo240_1990_electrical_inventory.md'),
 'H-12-29': ('Haynes 12-29, charging and starter circuits (1984 on)', 'research/haynes_pages/12-29_charging_and_starter_circuits_1984on.png'),
 'H-12-30': ('Haynes 12-30, headlight circuit (1987 on)', 'research/haynes_pages/12-30_headlight_circuits_1984-86_and_1987on.png'),
 'H-12-31': ('Haynes 12-31, turn/hazard and tail lights (captions swapped)', 'research/haynes_pages/12-31_turn_hazard_and_tail_lights_1984on.png'),
 'H-12-32': ('Haynes 12-32, panel lighting', 'research/haynes_pages/12-32_panel_lighting_rheostat_1984on.png'),
 'H-12-33': ('Haynes 12-33, instrument cluster', 'research/haynes_pages/12-33_instrument_cluster_circuit_1984on.png'),
 'H-12-34': ('Haynes 12-34, horn', 'research/haynes_pages/12-34_horn_circuit_1984on.png'),
 'H-12-35': ('Haynes 12-35, clock', 'research/haynes_pages/12-35_clock_circuit_1984on.png'),
 'H-12-36': ('Haynes 12-36, windshield wiper/washer', 'research/haynes_pages/12-36_windshield_wiper_washer_1984on.png'),
 'H-12-37': ('Haynes 12-37, speedometer and power windows', 'research/haynes_pages/12-37_speedometer_and_power_windows_1984on.png'),
 'H-12-39': ('Haynes 12-39, brake lights', 'research/haynes_pages/12-39_brake_lights_1984on.png'),
 'H-12-40': ('Haynes 12-40, rear defogger', 'research/haynes_pages/12-40_rear_defogger_1984on.png'),
 'H-4A-25': ('Haynes 4A-25, LH 2.4 schematic 1987–91', 'research/haynes_pages/4A-25_lh24_schematic_1987-91.png'),
 'H-5-7': ('Haynes 5-7, EZ-116K schematic and wiring', 'research/haynes_pages/5-7_ezk116k_wiring_b230f.png'),
 'HAYNES': ('Haynes 240 manual notes for this car', 'research/charm_notes/05_haynes_240_notes.md'),
 'C-CHG': ('CHARM charging and starting fault tracing', 'research/charm_notes/01_charging_starting_power.md'),
 'C-LH': ('CHARM LH 2.4 / EZ-116K codes, specs and tests', 'research/charm_notes/02_lh24_ezk_codes_and_tests.md'),
 'C-PINS': ('CHARM pin-by-pin voltages, relay checks, TSBs', 'research/charm_notes/03_pinout_values_relays_tsbs.md'),
 'C-VDROP': ('CHARM general diagnostics: voltage-drop limits 0.3 V + / 0.1 V −', 'research/charm_notes/01_charging_starting_power.md'),
 'T-240': ('240turbo.com pin functions 1989–93', 'research/charm_notes/04_240turbo_pin_functions.md'),
 'PDF': ('volvo_240__1990.pdf (US circuit diagrams)', 'volvo_240__1990.pdf'),
 'OWNER': ('Chris (photos and notes on this car)', 'research/volvo240_1990_electrical_inventory.md'),
 'EST': ('Estimate, not from a source. Confirm on the car.', None),
 'VOC_SRS': ('Volvo Owners Club FAQ: SRS flash codes (code 4 low / code 5 high airbag loop resistance)', 'https://volvoclub.org.uk/faq/ElectricalSRS.html'),
 'BB_SRS5': ('Brickboard: 240 SRS code 5 traced to dirty orange connectors', 'https://brickboard.com/RWD/volvo/1689387/220/240/260/280/93_240_srs_code_5.html'),
 'BB_ACMS': ('Brickboard: 240 A/C knob microswitch keeps the fan on (1986 and later A/C overrides the fan switch)', 'https://brickboard.com/RWD/volvo/1103179/220/240/260/280/microswitch_side_ac_switch_inside.html'),
 'VF_WR': ('VolvoForums: 1990 240 blower; the W-R wire from the A/C microswitch forces at least low speed', 'https://volvoforums.com/forum/volvo-240-740-940-12/90-240-blower-motor-problem-73272/'),
}

KEY5 = [
 {'id': 'off', 'label': 'Key off', 'battery_v': 12.6, 'help': 'Key out or at 0. Only always-hot circuits (fuses 6–10, lights switch) are live.'},
 {'id': 'acc', 'label': 'Key at I', 'battery_v': 12.5, 'help': 'Accessory position: the X terminal is live (fuses 1–3: radio, wipers, horn, blower).'},
 {'id': 'on', 'label': 'Key on', 'battery_v': 12.4, 'help': 'Position II, engine off: everything on the ignition is live.'},
 {'id': 'crank', 'label': 'Cranking', 'battery_v': 10.2, 'help': 'Position III: the starter cranks. X and 15I drop out to save current; 15 stays on.'},
 {'id': 'run', 'label': 'Engine running', 'battery_v': 14.0, 'help': 'Engine running, alternator charging at about 14 V.'},
]

# ---------------------------------------------------------------- library
PARTS = {}
# short labels drawn beside ground symbols on the 2D sheets (the full name shows when a ground is picked)
GTAG = {'G_STC': 'Starter case', 'G_BATT': 'Battery to body', 'G_STRAP': 'Engine strap', 'G_ALT': 'Alternator case',
        'G_MAN1': 'Manifold 1', 'G_MAN2': 'Manifold 2', 'G_MAN3': 'Manifold 3', 'G_RS': 'Rear seat', 'G_CARGO': 'Cargo floor',
        'G_CONS': 'Console floor', 'G_RELAYL': 'Relay panel L', 'G_WHR': 'R wheelhousing', 'G_TAILL': 'Tail lamp L',
        'G_TAILR': 'Tail lamp R', 'G_TGATE': 'Tailgate', 'G_WIPER': 'Wiper motor', 'G_101': 'G101 R fender', 'G_302': 'G302 console',
        'G_SEATL': 'Under L seat', 'G_CONR': 'Console R', 'G_COMP': 'A/C compressor', 'G_TRANS': 'Gearbox case'}

def P(id, kind, name, short, loc, pos, pins, conf='documented', vnum=None, internal=(), faults=(), tests=(), notes=None, sources=('REG',), **extra):
    """pins: list of (id, name, fn, side)"""
    PARTS[id] = dict(id=id, kind=kind, name=name, short=short, vnum=vnum,
        location={'text': loc, 'pos': list(pos), 'confidence': conf},
        pins=[dict(id=p[0], name=p[1], fn=p[2], side=(p[3] if len(p) > 3 else 'L')) for p in pins],
        internal=list(internal), faults=list(faults), tests=list(tests), notes=notes, sources=list(sources), **extra)
    return PARTS[id]

def T(id, title, how, expect, red=None, black='BODY', state=None, src=('EST',)):
    t = dict(id=id, title=title, how=how, expect=expect, sources=list(src))
    if red: t['probe'] = dict(red=red, black=black, state=state)
    return t

def lamp(w, a='+', b='-', id='lamp'):
    return [{'type': 'load', 'id': id, 'a': a, 'b': b, 'ohms': round(144 / w, 2), 'min_run_v': 6}]

def motor(ohms, a='+', b='-', id='motor', min_v=5):
    return [{'type': 'load', 'id': id, 'a': a, 'b': b, 'ohms': ohms, 'min_run_v': min_v}]

LAMP_FAULT = [{'id': 'bulb', 'label': 'Bulb burnt out', 'effect': {'element': 'lamp', 'open': True}}]
MOTOR_FAULT = [{'id': 'open', 'label': 'Motor open (worn brushes or burnt winding)', 'effect': {'element': 'motor', 'open': True}}]

def fuse(n, rating, feeds, hot, outc, pos_y):
    col = {8: 'white', 16: 'red', 25: 'blue'}[rating]
    P(f'F{n}', 'fuse', f'Fuse {n}, {rating}A ({feeds})', f'Fuse {n}',
      f'Fuse block behind the left kick panel cover, position {n} counting from the top. {col.capitalize()} ceramic fuse.',
      (172, 68, 62 - n * 1.6), [('in', 'in', f'Feed: {hot}', 'L'), ('out', 'out', f'Out: {outc}', 'R')],
      internal=[{'type': 'fuse', 'id': 'elem', 'a': 'in', 'b': 'out', 'rating_a': rating, 'ohms': 0.006 if rating >= 16 else 0.01}],
      faults=[{'id': 'blown', 'label': 'Fuse blown', 'effect': {'element': 'elem', 'open': True}},
              {'id': 'clip', 'label': 'Corroded fuse clip (green crust)', 'effect': {'element': 'elem', 'ohms_add': 1.5},
               'note': 'Ceramic Bosch fuses corrode at the clips. Turn each fuse in its clip or clean with fine emery.'}],
      tests=[T('both', 'Both sides of the fuse', 'Circuit switched on. Test lamp or meter from each metal end of the fuse to bare metal.',
               'Battery voltage on both ends. Voltage on only one end = blown fuse or bad clip.', f'F{n}.out', 'BODY', None, ('C-VDROP',))],
      sources=['B-390-1', 'INV'], rating_a=rating, vnum=f'10/{n}')

def ground(id, name, loc, pos, base='BODY', src=('B-390-4',), conf='documented', notes=None):
    P(id, 'ground', name, name.split(' (')[0], loc, pos, [('lug', 'lug', 'Ground ring terminal')], conf=conf, sources=src, base=base, notes=notes,
      tests=[T('vd', 'Voltage drop to battery −', 'Load on. Red probe on the ground terminal, black on the battery − post.',
               'Under 0.1 V (CHARM). More = clean the ring terminal and the metal under it.', f'{id}.lug', 'BAT1.neg', None, ('C-VDROP',))])

# ---------------------------------------------------------------- circuit builder
class Circuit:
    def __init__(s, id, title, group, summary, states=KEY5, default_state='on', controls=(), sheet=(1240, 920), subtitle=None, **meta):
        s.meta = dict(id=id, title=title, group=group, summary=summary, default_state=default_state, subtitle=subtitle or '1990 Volvo 240 DL wagon', **meta)
        s.states = states; s.controls = list(controls); s.W, s.H = sheet
        s.comps = []; s.wires = []; s.traces = []; s.watch = []; s.labels3d = None; s.mystery = []
        s.engine_bar = True
        s._ids = set()

    def add(s, pid, at, w=None, h=None, pins=None, sides=None, step=30, top=22, **over):
        c = copy.deepcopy(PARTS[pid])
        if pins is not None:
            keep = [p for pid2 in pins for p in c['pins'] if p['id'] == pid2]
            ids = {p['id'] for p in keep}
            c['pins'] = keep
            def ok(e):
                return all((e.get(k) in ids) or (e.get(k) in ('gnd', 'm', 'x', 'y', 'n1', 'n2', 'n3') or e.get(k) is None) for k in ('a', 'b', 'pos', 'neg'))
            c['internal'] = [e for e in c['internal'] if ok(e)]
            el = {e['id'] for e in c['internal']}
            c['internal'] = [e for e in c['internal'] if not e.get('coil') or e['coil'] in el]
            el = {e['id'] for e in c['internal']}
            c['faults'] = [f for f in c['faults'] if all(x['element'] in el for x in ([f['effect']] if isinstance(f['effect'], dict) else f['effect']))]
            c['tests'] = [t for t in c['tests'] if 'probe' not in t or t['probe']['red'].split('.')[0] != pid or t['probe']['red'].split('.')[1] in ids]
        for p in c['pins']:
            if sides and p['id'] in sides: p['side'] = sides[p['id']]
        c.update(over)
        x, y = at
        if c['kind'] == 'splice':
            c['pins'] = [{'id': 'j', 'name': 'j', 'fn': 'Joint', 'sch': [x, y]}]
        elif c['kind'] == 'ground':
            c['pins'][0]['sch'] = [x, y]
            if pid in GTAG: c['tag'] = GTAG[pid]
        elif c['kind'] == 'connector':
            c['_x'] = x
            for p in c['pins']: p['sch'] = [x, None]
        else:
            if c['kind'] == 'fuse':
                w = w or 70; h = h or 30
                for p in c['pins']: p['sch'] = [x if p['side'] == 'L' else x + w, y + h / 2]
            else:
                L = [p for p in c['pins'] if p['side'] == 'L']; Rr = [p for p in c['pins'] if p['side'] == 'R']
                n = max(len(L), len(Rr), 1)
                w = w or 110; h = h or max(50, top + (n - 1) * step + 22)
                for lst, px in ((L, x), (Rr, x + w)):
                    for i, p in enumerate(lst): p['sch'] = [px, y + top + i * step]
            c['sch'] = {'x': x, 'y': y, 'w': w, 'h': h}
        for p in c['pins']: p.pop('side', None)
        if c['id'] in s._ids: raise ValueError('dup ' + c['id'])
        s._ids.add(c['id'])
        s.comps.append(c)
        return c

    def pin_y(s, cid, pid):
        c = next(x for x in s.comps if x['id'] == cid)
        return next(p for p in c['pins'] if p['id'] == pid)['sch'][1]

    def splice(s, id, name, at, pos, loc='Inside the harness (taped splice, not visible without opening the loom).', conf='estimate', src=('REG',)):
        PARTS.setdefault(id, dict(id=id, kind='splice', name=name, short=name, location={'text': loc, 'pos': list(pos), 'confidence': conf}, pins=[], internal=[], faults=[], tests=[], sources=list(src)))
        return s.add(id, at)

    def conn(s, pid, x, pins, mates=None, pinmap=None, ys=None):
        """pins: list of (id, fn, colour or {side: colour}). mates = (side, part id) when one half plugs straight onto a part."""
        PARTS[pid]['pins'] = []
        c = s.add(pid, (x, 0))
        c['pins'] = []
        for p in pins:
            q = {'id': p[0], 'fn': p[1], 'sch': [x, None]}
            if len(p) > 2 and p[2]: q['colors' if isinstance(p[2], dict) else 'color'] = p[2]
            c['pins'].append(q)
        if mates:
            c['mates'] = {'side': mates[0], 'component': mates[1]}
            if pinmap: c['mates']['pinmap'] = pinmap
            part = s._c(mates[1])
            for q in c['pins']:
                pid2 = (pinmap or {}).get(q['id'], q['id'])
                pp = next((z for z in part['pins'] if z['id'] == pid2), None)
                if pp: q['sch'][1] = pp['sch'][1]
        if ys:
            for q in c['pins']:
                if q['id'] in ys: q['sch'][1] = ys[q['id']]
        return c

    def wire(s, a, b, color, size=0.75, note=None, src=('REG',), conf=None, layer='factory', sch=None, id=None, size_conf=None, route=None):
        id = id or 'w_' + a.replace('.', '_') + '__' + b.replace('.', '_')
        n = 2
        base = id
        while any(w['id'] == id for w in s.wires): id = f'{base}_{n}'; n += 1
        w = dict(id=id, **{'from': a}, to=b, color=color, size=size, layer=layer, sources=list(src))
        if note: w['note'] = note
        if conf: w['confidence'] = conf
        if size_conf: w['size_confidence'] = size_conf
        if sch is not None: w['sch'] = sch
        if route is not None: w['route'] = route
        s.wires.append(w)
        return id

    def trace(s, id, label, for_, steps):
        s.traces.append(dict(id=id, label=label, **{'for': list(for_)}, steps=list(steps)))

    # ------------------------------------------------------------ build
    def _c(s, id): return next(c for c in s.comps if c['id'] == id)

    def _pin(s, ref):
        if ref in ('BODY', 'ENGINE'): return None
        p = ref.split('.')
        c = s._c(p[0])
        pin = next(q for q in c['pins'] if q['id'] == p[1]) if c['kind'] != 'splice' else c['pins'][0]
        return c, pin

    def build(s):
        # connector pin y: copy from the wire that lands on side 0 (or side 1)
        for c in s.comps:
            if c['kind'] != 'connector': continue
            for p in c['pins']:
                if p['sch'][1] is not None: continue
                for side in c['sides']:
                    ref = f"{c['id']}.{p['id']}.{side}"
                    for w in s.wires:
                        other = w['to'] if w['from'] == ref else w['from'] if w['to'] == ref else None
                        if other and other.split('.')[0] in [x['id'] for x in s.comps]:
                            oc, op = s._pin(other)
                            if op['sch'][1] is not None: p['sch'][1] = op['sch'][1]; break
                    if p['sch'][1] is not None: break
                if p['sch'][1] is None: p['sch'][1] = 100
        # 2D routes: doglegs with lanes so parallel verticals don't sit on top of each other
        used = []
        def pt(ref):
            if ref in ('BODY', 'ENGINE'): return None
            c, pin = s._pin(ref)
            if c['kind'] == 'connector':
                i = c['sides'].index(ref.split('.')[2]); return [pin['sch'][0] + (-8 if i == 0 else 8), pin['sch'][1]]
            return list(pin['sch'])
        boxes = [(c['id'], c['sch']) for c in s.comps if c.get('sch')]
        def hits(x0, y0, x1, y1, ends):
            # does an axis-aligned segment pass through another part's box?
            n = 0
            for cid, b in boxes:
                if cid in ends: continue
                if max(x0, x1) > b['x'] - 6 and min(x0, x1) < b['x'] + b['w'] + 6 and max(y0, y1) > b['y'] - 4 and min(y0, y1) < b['y'] + b['h'] + 4: n += 1
            return n
        def ends_of(w): return {w['from'].split('.')[0], w['to'].split('.')[0]}
        def nets(w): return {w['from'], w['to']}
        # vertical runs of hand-routed wires are obstacles too
        for w in s.wires:
            if not w.get('sch'): continue
            a, b = pt(w['from']), pt(w['to'])
            P = [q for q in [a] + w['sch'] + [b] if q]
            for q0, q1 in zip(P, P[1:]):
                if abs(q0[0] - q1[0]) < 0.5 and abs(q0[1] - q1[1]) > 0.5: used.append((q0[0], min(q0[1], q1[1]), max(q0[1], q1[1]), nets(w)))
        todo = []
        for w in s.wires:
            if 'sch' in w: continue
            a, b = pt(w['from']), pt(w['to'])
            if a is None or b is None or abs(a[1] - b[1]) < 0.5 or abs(a[0] - b[0]) < 0.5: w['sch'] = []; continue
            todo.append((w, a, b))
        todo.sort(key=lambda t: -abs(t[1][1] - t[2][1]))   # tall runs pick their lane first
        for w, a, b in todo:
            mx = (a[0] + b[0]) / 2
            lo, hi = min(a[1], b[1]), max(a[1], b[1])
            xl, xr = min(a[0], b[0]) + 8, max(a[0], b[0]) - 8
            E, N = ends_of(w), nets(w)
            best = None
            for k in range(0, 61):
                cand = mx + (k + 1) // 2 * 10 * (1 if k % 2 else -1)
                out = 0 if (xl <= cand <= xr) else 30 + abs(cand - mx) * 0.2   # a lane outside the span is a last resort
                ov = sum(1 for u in used if abs(cand - u[0]) < 8 and not (hi < u[1] - 4 or lo > u[2] + 4) and not (N & u[3]))
                bx = hits(cand, lo, cand, hi, E) + hits(a[0], a[1], cand, a[1], E) + hits(cand, b[1], b[0], b[1], E)
                score = bx * 100 + ov * 10 + out + abs(cand - mx) * 0.02
                if best is None or score < best[0]: best = (score, cand)
                if score < 0.5: break
            cand = best[1] if best else mx
            used.append((cand, lo, hi, N))
            w['sch'] = [[round(cand, 1), a[1]], [round(cand, 1), b[1]]]
        # 3D routes
        for w in s.wires:
            set_route(w, s.pos3)
        sids = {x['id'] for x in s.states}
        for c in s.comps:
            for e in c.get('internal', []):
                if 'states' in e: e['states'] = [x for x in e['states'] if x in sids]
        comps = []
        for c in s.comps:
            c = {k: v for k, v in c.items() if v not in (None, [], '') and not k.startswith('_')}
            comps.append(c)
        used_src = set()
        for x in comps + s.wires:
            used_src |= set(x.get('sources', []))
            for t in x.get('tests', []): used_src |= set(t.get('sources', []))
        used_src.add('EST')
        H = s.H
        refs = [{'id': 'BODY', 'label': 'Body / chassis ground', 'sch': {'y': H - 40, 'x1': 30, 'x2': s.W - 30}, 'pos': [250, 0, 25],
                 'help': 'All sheet metal. The meter\'s black probe sits here by default (any clean bare-metal point).'}]
        if s.engine_bar:
            refs.append({'id': 'ENGINE', 'label': 'Engine block ground', 'sch': {'y': H - 82, 'x1': 30, 'x2': s.W - 30}, 'pos': [124, 16, 50],
                         'help': 'The engine and intake manifold. Reaches the battery through the engine ground strap to the body, plus Chris\'s added alternator-to-battery cable.'})
        d = dict(format='volvo240-wiring/0.2', meta=s.meta, sheet={'w': s.W, 'h': s.H},
                 vehicle=VEHICLE, states=s.states, controls=s.controls,
                 sources=[dict(id=k, title=SOURCES[k][0], **({'file': SOURCES[k][1]} if SOURCES[k][1] else {})) for k in SOURCES if k in used_src],
                 refs=refs, components=comps, wires=s.wires, traces=s.traces, watch=s.watch, mystery_pool=s.mystery)
        if s.labels3d: d['labels3d'] = s.labels3d
        return d

    def pos3(s, ref):
        if ref == 'BODY': return [250, 0, 25]
        if ref == 'ENGINE': return [124, 16, 50]
        c = s._c(ref.split('.')[0]); t = c.get('term3') or {}; pin = ref.split('.')[1] if '.' in ref else None
        return t.get(pin) or c['location']['pos']   # term3: where a pin's wire really attaches, for wide parts like the heated-glass grid

VEHICLE = {"name": "1990 Volvo 240 DL wagon, US, B230F, LH 2.4 + EZ-116K, automatic",
           "dims_cm": {"length": 484, "width": 171, "height": 146, "wheelbase": 265, "front_axle_x": 87, "track_front": 143, "track_rear": 136, "wheel_radius": 31},
           "frame": "Positions are in cm. x = distance back from the front bumper, y = to the left (driver side, + left), z = height above the ground."}

# ---------------------------------------------------------------- 3D routing along the harness (gen/harness.py)
import harness as _H
VEHICLE['harness'] = _H.vehicle_harness()

def set_route(w, pos3):
    ends = (w['from'], w['to'])
    if any(e in ('BODY', 'ENGINE') for e in ends) and w['color'] == 'MET':
        w['route'] = []; w.pop('harness', None); return
    if (w['from'], w['to']) in _H.FIXED:
        w['route'] = _H.FIXED[(w['from'], w['to'])]; w.pop('harness', None); return
    a, b = pos3(w['from']), pos3(w['to'])
    if any(e in ('BODY', 'ENGINE') for e in ends):
        w['route'] = _H.legs(a, b); w.pop('harness', None); return
    pts, edges = _H.route(a, b)
    w['route'] = pts
    if edges: w['harness'] = edges
    else: w.pop('harness', None)


TRUNK = {
 'EBL': (95, 60, 76), 'EBR': (95, -60, 76), 'EBF': (25, 0, 70), 'EBFL': (25, 58, 72), 'EBFR': (25, -58, 72),
 'ENG': (120, 0, 80),
 'FWL': (150, 42, 82), 'FWR': (150, -42, 82),
 'DSL': (175, 48, 72), 'DSC': (175, 0, 74), 'DSR': (175, -48, 72),
 'KKL': (178, 72, 48), 'KKR': (178, -72, 48), 'TUN': (215, 0, 32),
 'SL1': (225, 74, 26), 'SL2': (330, 74, 26), 'SL3': (420, 72, 32),
 'RQL': (450, 70, 52), 'RQR': (450, -70, 52), 'RHD': (470, 0, 138), 'TGT': (482, 0, 100),
 'DRFL': (170, 82, 60), 'DRFR': (170, -82, 60), 'DRRL': (265, 82, 50), 'DRRR': (265, -82, 50),
 'UB': (300, 0, 20), 'SEATL': (240, 38, 30), 'SEATR': (240, -38, 30), 'COL': (195, 30, 70),
}
EDGES = [('EBF', 'EBFL'), ('EBF', 'EBFR'), ('EBFL', 'EBL'), ('EBFR', 'EBR'), ('EBL', 'ENG'), ('EBR', 'ENG'), ('EBL', 'FWL'), ('EBR', 'FWR'), ('ENG', 'FWL'), ('ENG', 'FWR'),
         ('FWL', 'DSL'), ('FWR', 'DSR'), ('DSL', 'DSC'), ('DSC', 'DSR'), ('DSL', 'KKL'), ('DSR', 'KKR'), ('DSL', 'COL'), ('DSC', 'COL'), ('DSC', 'TUN'),
         ('KKL', 'SL1'), ('SL1', 'SL2'), ('SL2', 'SL3'), ('SL3', 'RQL'), ('RQL', 'RHD'), ('RHD', 'RQR'), ('RHD', 'TGT'), ('RQL', 'TGT'),
         ('KKL', 'DRFL'), ('KKR', 'DRFR'), ('SL1', 'DRRL'), ('KKR', 'DRRR'), ('SL2', 'UB'), ('TUN', 'SEATL'), ('TUN', 'SEATR'), ('SL1', 'SEATL'), ('TUN', 'SL1'), ('KKR', 'TUN')]

def _d(a, b): return math.dist(a, b)

def route3(a, b):
    if _d(a, b) < 55: return []
    na = min(TRUNK, key=lambda k: _d(TRUNK[k], a)); nb = min(TRUNK, key=lambda k: _d(TRUNK[k], b))
    if na == nb: return [list(TRUNK[na])] if _d(a, b) > 80 else []
    G = {}
    for u, v in EDGES: G.setdefault(u, []).append(v); G.setdefault(v, []).append(u)
    dist = {na: 0}; prev = {}; todo = set(TRUNK)
    while todo:
        u = min(todo, key=lambda k: dist.get(k, 1e9)); todo.remove(u)
        if u == nb or dist.get(u, 1e9) >= 1e9: break
        for v in G.get(u, []):
            nd = dist[u] + _d(TRUNK[u], TRUNK[v])
            if nd < dist.get(v, 1e9): dist[v] = nd; prev[v] = u
    if nb not in dist: return []
    path = [nb]
    while path[-1] != na: path.append(prev[path[-1]])
    pts = [list(TRUNK[k]) for k in reversed(path)]
    # drop a first/last trunk point that sits behind the end point
    return pts
