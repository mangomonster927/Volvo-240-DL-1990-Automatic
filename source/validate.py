"""Check every circuit: wire ends, probes, sources, states, controls, traces, faults.  python3 validate.py"""
import json, sys, os, glob
H = os.path.dirname(os.path.abspath(__file__))
COLS = {'R', 'Y', 'BL', 'GN', 'SB', 'W', 'BN', 'GR', 'OR', 'VO', 'P', 'MET'}
bad = 0
for f in json.load(open(os.path.join(H, 'src/circuits/order.json'), encoding='utf-8')):
    d = json.load(open(os.path.join(H, 'src/circuits', f + '.json'), encoding='utf-8'))
    C = {c['id']: c for c in d['components']}; R = {r['id'] for r in d['refs']}; W = {w['id']: w for w in d['wires']}
    S = {s['id'] for s in d['sources']}; ST = {s['id'] for s in d['states']}; CT = {k['id']: {o['id'] for o in k['options']} for k in d.get('controls', [])}
    err = []
    def ref(x, where):
        if x in R: return
        p = x.split('.'); c = C.get(p[0])
        if not c: return err.append(f'{where}: unknown part {x}')
        if c['kind'] == 'connector':
            if len(p) != 3 or p[2] not in c['sides'] or p[1] not in [q['id'] for q in c['pins']]: err.append(f'{where}: bad connector ref {x}')
        elif len(p) != 2 or p[1] not in [q['id'] for q in c['pins']]: err.append(f'{where}: bad pin ref {x}')
    for w in d['wires']:
        ref(w['from'], w['id']); ref(w['to'], w['id'])
        for part in w['color'].split('-'):
            if part not in COLS: err.append(f"{w['id']}: bad colour {w['color']}")
        for s in w.get('sources', []): s in S or err.append(f"{w['id']}: unknown source {s}")
    used = set()
    for w in d['wires']: used |= {w['from'], w['to']}
    for c in d['components']:
        if c.get('mates'): used.add(c['mates']['component'] + '.x')
    for c in d['components']:
        for s in c.get('sources', []): s in S or err.append(f"{c['id']}: unknown source {s}")
        pins = {p['id'] for p in c['pins']}
        for p in c['pins']:
            if 'sch' not in p or None in p['sch']: err.append(f"{c['id']}.{p['id']}: no 2D position")
        for e in c.get('internal', []):
            for k in ('a', 'b', 'pos', 'neg'):
                if k in e and e[k] not in pins and e[k] not in ('gnd', 'm', 'x', 'y', 'n1', 'n2', 'n3'): err.append(f"{c['id']}:{e['id']} uses missing pin {e[k]}")
            for s in e.get('states', []): s in ST or err.append(f"{c['id']}:{e['id']} unknown state {s}")
            for k, v in e.get('when', {}).items():
                if k not in CT: err.append(f"{c['id']}:{e['id']} unknown control {k}")
                else:
                    for o in v: o in CT[k] or err.append(f"{c['id']}:{e['id']} unknown option {k}={o}")
        for t in c.get('tests', []):
            for s in t.get('sources', []): s in S or err.append(f"{c['id']}.{t['id']}: unknown source {s}")
            if 'probe' in t:
                ref(t['probe']['red'], c['id']); ref(t['probe']['black'], c['id'])
                t['probe']['state'] in ST or t['probe']['state'] is None or err.append(f"{c['id']}.{t['id']}: bad state {t['probe']['state']}")
        if c['kind'] not in ('connector', 'splice') and not any(u.split('.')[0] == c['id'] for u in used):
            err.append(f"{c['id']}: nothing wired to it")
    for t in d['traces']:
        for s in t['steps']: (s in C or s in R or s in W) or err.append(f"trace {t['id']}: unknown step {s}")
        for s in t['for']: s in C or err.append(f"trace {t['id']}: unknown 'for' {s}")
    for x in d.get('watch', []): x in C or err.append(f'watch: unknown {x}')
    fids = set()
    for c in d['components']:
        for fl in c.get('faults', []): fids.add(c['id'] + '.' + fl['id'])
        if c['kind'] == 'ground': fids |= {c['id'] + '.corroded', c['id'] + '.loose'}
        if c['kind'] == 'connector':
            for p in c['pins']: fids |= {f"{c['id']}.{p['id']}.corroded", f"{c['id']}.{p['id']}.open"}
    for w in d['wires']: fids |= {w['id'] + '.open', w['id'] + '.short'}
    for m in d.get('mystery_pool', []): m in fids or err.append(f'mystery: unknown fault {m}')
    n_t = sum(len(c.get('tests', [])) for c in d['components'])
    print(f"{f:14s} {'OK ' if not err else 'ERR'} {len(C):3d} parts {len(W):3d} wires {n_t:3d} tests")
    for e in err: print('   ', e)
    bad += len(err)

# Across circuits: the whole-car view merges parts that share an id, so a splice id used in two circuits
# must be the same physical splice. Same splice = at least one wire (same far end, same colour) in common.
nb = {}
for f in json.load(open(os.path.join(H, 'src/circuits/order.json'), encoding='utf-8')):
    d = json.load(open(os.path.join(H, 'src/circuits', f + '.json'), encoding='utf-8'))
    if d['meta'].get('view') == 'all': continue
    splices = {c['id'] for c in d['components'] if c['kind'] == 'splice'}
    for w in d['wires']:
        for a, b in ((w['from'], w['to']), (w['to'], w['from'])):
            if a.split('.')[0] in splices:
                nb.setdefault(a.split('.')[0], {}).setdefault(f, set()).add((b.split('.')[0], w['color']))
for sid, per in nb.items():
    if len(per) > 1 and not set.intersection(*per.values()):
        print(f'splice {sid} is used in {", ".join(sorted(per))} with no wire in common: two different splices share one id')
        bad += 1
sys.exit(1 if bad else 0)
