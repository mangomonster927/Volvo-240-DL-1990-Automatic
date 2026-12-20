import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import parts  # noqa: registers the library
import c_batch1
OUT = os.path.join(os.path.dirname(__file__), '..', 'src', 'circuits')
MODS = [c_batch1]
for extra in ('c_batch2', 'c_batch3', 'c_batch4'):
    try: MODS.append(__import__(extra))
    except ModuleNotFoundError as e:
        if e.name != extra: raise
order = []
import scenarios
def augment(d):
    """Extra part faults (scenarios.XF) and the symptom scenarios for this circuit."""
    for c in d['components']:
        ids = {e['id'] for e in c.get('internal', [])}; have = {f['id'] for f in c.get('faults', [])}
        add = []
        for f in scenarios.XF.get(c['id'], []):
            if f['id'] in have: continue
            effs = [f['effect']] if isinstance(f['effect'], dict) else f['effect']
            if f.get('partial'):   # keep the effects whose elements this circuit draws
                effs = [x for x in effs if x['element'] in ids]
                if effs: add.append({k: v for k, v in f.items() if k != 'partial'} | {'effect': effs if len(effs) > 1 else effs[0]})
            elif all(x['element'] in ids for x in effs): add.append(f)
        if add: c['faults'] = list(c.get('faults', [])) + add
    d['scenarios'] = [s_ for s_ in scenarios.SC if s_['circuit'] == d['meta']['id']]
    from lib import GTAG
    for c in d['components']:
        if c['kind'] == 'ground' and c['id'] in GTAG and 'tag' not in c: c['tag'] = GTAG[c['id']]
for m in MODS:
    for f in m.ALL:
        d = f(); order.append(d['meta']['id']); augment(d)
        json.dump(d, open(os.path.join(OUT, d['meta']['id'] + '.json'), 'w', encoding='utf-8', newline=''), ensure_ascii=False, indent=1)
# fuel pump circuit from prototype v1, adapted
fp = json.load(open(os.path.join(os.path.dirname(__file__), 'fuel_pump_v1.json'), encoding='utf-8'))
import fix_fuel
fp = fix_fuel.fix(fp)
import lib
fp['vehicle'] = lib.VEHICLE
for c in fp['components']:
    if c['id'] in lib.PARTS: c['location'] = lib.PARTS[c['id']]['location']
for r in fp['refs']:
    if r['id'] == 'ENGINE': r['pos'] = [124, 16, 50]
_C = {c['id']: c for c in fp['components']}; _R = {r['id']: r for r in fp['refs']}
for w in fp['wires']:
    w.pop('route', None)
    lib.set_route(w, lambda ref: _R[ref]['pos'] if ref in _R else _C[ref.split('.')[0]]['location']['pos'])
for c in fp['components']:
    if c['id'] == 'CT6': c['lab_pos'] = 'below'
    if c['id'] in ('CTP', 'CMP'): c['lab_anchor'] = 'end'
for w in fp['wires']:
    if w['id'] == 'w_jb2_ign': w['sch'] = [[195, 600], [195, 755], [720, 755], [720, 665]]   # below the LH unit instead of through it
augment(fp)
json.dump(fp, open(os.path.join(OUT, 'fuel_pump.json'), 'w', encoding='utf-8', newline=''), ensure_ascii=False, indent=1)
order.insert(order.index('ignition') if 'ignition' in order else len(order), 'fuel_pump')
json.dump(order, open(os.path.join(OUT, 'order.json'), 'w', encoding='utf-8', newline=''))
print('circuits:', order)

# ---- whole-car view: every circuit on one sheet (tiles) and one car ----
import copy
ds = [json.load(open(os.path.join(OUT, o + '.json'), encoding='utf-8')) for o in order]
COLS, GX, GY, TOP, LEFT = 5, 140, 200, 230, 60
cw = max(d['sheet']['w'] for d in ds) + GX; ch = max(d['sheet']['h'] for d in ds) + GY
off = [(LEFT + (i % COLS) * cw, TOP + (i // COLS) * ch) for i in range(len(ds))]
SW_ = LEFT + COLS * cw - GX + LEFT; SH_ = TOP + ((len(ds) + COLS - 1) // COLS) * ch - GY + 80
def mv(p, o): return [p[0] + o[0], p[1] + o[1]] if p and p[0] is not None and p[1] is not None else p
def shift_comp(c, o):
    if 'sch' in c: c['sch'] = dict(c['sch'], x=c['sch']['x'] + o[0], y=c['sch']['y'] + o[1])
    for p in c['pins']:
        if 'sch' in p: p['sch'] = mv(p['sch'], o)
comps, ctile, wires, wid, seen, ctrls, states, srcs, refs, bars, zones = {}, {}, [], set(), set(), {}, {}, {}, {}, {}, []
for ti, d in enumerate(ds):
    o = off[ti]
    zones.append({'id': d['meta']['id'], 'title': d['meta']['title'], 'x': o[0] - 30, 'y': o[1] - 110, 'w': d['sheet']['w'] + 60, 'h': d['sheet']['h'] + 140})
    for r in d['refs']:
        bars.setdefault(r['id'], []).append({'y': r['sch']['y'] + o[1], 'x1': r['sch']['x1'] + o[0], 'x2': r['sch']['x2'] + o[0]})
    for c in d['components']:
        if c['id'] not in comps:
            m = copy.deepcopy(c); shift_comp(m, o); comps[c['id']] = m; ctile[c['id']] = ti; continue
        m = comps[c['id']]; have = {p['id'] for p in m['pins']}
        for p in c['pins']:
            if p['id'] in have: continue
            q = copy.deepcopy(p)
            if m['kind'] == 'connector':
                q['sch'] = [m['pins'][0]['sch'][0], max(z['sch'][1] for z in m['pins']) + 22]
            elif m['kind'] not in ('splice', 'ground') and 'sch' in m:
                s = m['sch']; lp = next((z for z in lib.PARTS.get(m['id'], {}).get('pins', []) if z['id'] == p['id']), None)
                left = (lp or {}).get('side', 'L') == 'L'
                px = s['x'] if left else s['x'] + s['w']
                ys = [z['sch'][1] for z in m['pins'] if (z['sch'][0] <= s['x'] + 1) == left]
                y = (max(ys) + 30) if ys else s['y'] + 22
                q['sch'] = [px, y]
                if y > s['y'] + s['h'] - 14: s['h'] = y - s['y'] + 22
            m['pins'].append(q)
        for key in ('internal', 'faults', 'tests'):
            ids = {e['id'] for e in m.get(key, [])}
            m.setdefault(key, []).extend(copy.deepcopy(e) for e in c.get(key, []) if e['id'] not in ids)
    for w in d['wires']:
        k = (w['from'], w['to'], w.get('layer')); k2 = (w['to'], w['from'], w.get('layer'))
        if k in seen or k2 in seen: continue
        seen.add(k); w2 = copy.deepcopy(w)
        if w2['id'] in wid: w2['id'] = d['meta']['id'] + '__' + w2['id']
        wid.add(w2['id'])
        ends = [e.split('.')[0] for e in (w['from'], w['to']) if e not in ('BODY', 'ENGINE')]
        tiles = {ctile[e] for e in ends}
        if len(tiles) > 1:
            w2['sch'] = []; w2['stub'] = True          # ends sit in different tiles: drawn as two labelled leads
        elif tiles == {ti}:
            w2['sch'] = [mv(p, o) for p in w2.get('sch', [])]
        else:
            w2['sch'] = []                              # both ends placed in an earlier tile: plain dogleg there
        w2['circuit'] = d['meta']['id']
        wires.append(w2)
    for k in d.get('controls', []): ctrls.setdefault(k['id'], k)
    for s_ in d['states']: states.setdefault(s_['id'], s_)
    for s_ in d['sources']: srcs.setdefault(s_['id'], s_)
    for r in d['refs']: refs.setdefault(r['id'], copy.deepcopy(r))
for rid, r in refs.items():
    r['bars'] = bars[rid]; r['sch'] = bars[rid][0]
for cid, m in comps.items():
    m['tile'] = ds[ctile[cid]]['meta']['id']
# full part behaviour from the library where it exists, limited to the pins actually wired in some circuit
for cid, m in comps.items():
    if cid in lib.PARTS and m['kind'] not in ('splice', 'connector', 'ground'):
        full = lib.PARTS[cid]; pins = {p['id'] for p in m['pins']}
        ok = lambda e: all((e.get(x) in pins) or e.get(x) in (None, 'gnd', 'm', 'x', 'y', 'n1', 'n2', 'n3') for x in ('a', 'b', 'pos', 'neg'))
        el = [copy.deepcopy(e) for e in full.get('internal', []) if ok(e)]
        ids = {e['id'] for e in el}; el = [e for e in el if not e.get('coil') or e['coil'] in ids]; ids = {e['id'] for e in el}
        for e in el:
            if 'states' in e: e['states'] = [x for x in e['states'] if x in states]
        m['internal'] = el
        m['faults'] = [f for f in m.get('faults', []) if all(x['element'] in ids for x in ([f['effect']] if isinstance(f['effect'], dict) else f['effect']))]
order_states = [s_ for s_ in ['off', 'acc', 'prime', 'on', 'crank', 'run'] if s_ in states]
nstub = sum(1 for w in wires if w.get('stub'))
allc = dict(format='volvo240-wiring/0.2',
            meta=dict(id='all_circuits', title='All circuits (whole car)', group='Whole car', view='all', default_state='on', subtitle='1990 Volvo 240 DL wagon',
                      summary=f'Every circuit in this prototype on one sheet and one car: {len(comps)} parts and {len(wires)} wires. In 2D each circuit keeps its own panel; a part shared by several circuits is drawn once, in the first panel that uses it, and wires that reach it from another panel end in a tag naming the far end (tap the tag to jump there). Tap a panel title to open that circuit.',
                      notes=['Each part is drawn once. Wires between panels end in tags instead of crossing the sheet.', 'Switches sit at their default positions here. Open a single circuit for traces, switch controls and the mystery fault.']),
            sheet={'w': SW_, 'h': SH_, 'zones': zones}, vehicle=lib.VEHICLE, states=[states[s_] for s_ in order_states], controls=list(ctrls.values()),
            sources=list(srcs.values()), refs=list(refs.values()), components=list(comps.values()), wires=wires, traces=[], watch=[], mystery_pool=[], scenarios=scenarios.SC,
            labels3d=['BAT1', 'ALT8', 'M7', 'LH214', 'R217', 'F1', 'HL_L', 'MP100', 'TL_L', 'RAD178'])
json.dump(allc, open(os.path.join(OUT, 'all_circuits.json'), 'w', encoding='utf-8', newline=''), ensure_ascii=False, indent=1)
order.append('all_circuits')
json.dump(order, open(os.path.join(OUT, 'order.json'), 'w', encoding='utf-8', newline=''))
print('all_circuits:', len(comps), 'parts', len(wires), 'wires', nstub, 'tagged', 'sheet', SW_, SH_)
