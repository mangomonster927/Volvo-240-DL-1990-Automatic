"""Adapt the v1 fuel pump slice to the v2 format and make it agree with the other circuits."""
def fix(d):
    d['format'] = 'volvo240-wiring/0.2'
    d['meta'] = dict(id='fuel_pump', title='Fuel pump', group='Power and engine', default_state='prime', subtitle='1990 Volvo 240 DL wagon',
        summary='Main relay 217 runs the main pump, the tank pump and the O2 sensor heater, switched by the LH unit.',
        mystery_state='crank', notes=['Ignition 15 reaches LH pin 35 through a splice and the white 9-pole connector. It does not go through fuse 13.'])
    d['sheet'] = {'w': 1240, 'h': 920}
    d['controls'] = []
    ids = {s['id'] for s in d['sources']}
    for k, t, f in (('B-390-50', 'Bentley 390-50, 1990 wiring diagram p3 (A–D)', 'research/bentley_photos/closeups/390-50_1990_wiring_p3_AtoD_closeup.jpg'), ('T-240', '240turbo.com pin functions 1989–93', 'research/charm_notes/04_240turbo_pin_functions.md')):
        if k not in ids: d['sources'].append({'id': k, 'title': t, 'file': f})
    comps = d['components']
    f13 = next(c for c in comps if c['id'] == 'F13')
    i = comps.index(f13)
    comps[i] = {'id': 'S15', 'kind': 'splice', 'name': 'Ignition 15 splice', 'short': 'Ignition 15 splice',
                'location': {'text': 'Inside the harness (taped splice, not visible without opening the loom).', 'pos': [180, 20, 60], 'confidence': 'estimate'},
                'pins': [{'id': 'j', 'name': 'j', 'fn': 'Joint', 'sch': [895, 665]}], 'sources': ['B-390-50']}
    for w in d['wires']:
        if w['id'] == 'w_ign_f13':
            w.update(to='S15.j', color='BL', size=2.5, note='Ignition terminal 15 (2.5 BL) to the splice that feeds LH 35, EZK 6, the coil and the power stage.', sources=['B-390-50', 'T-240']); w.pop('confidence', None)
        if w['id'] == 'w_f13_c9':
            w.update(**{'from': 'S15.j'}, color='BL', sources=['T-240']); w.pop('confidence', None)
            w['sch'] = [[950, 665], [950, 612], [700, 612], [700, 580]]
    for t in d['traces']: t['steps'] = ['S15' if s == 'F13' else s for s in t['steps']]
    d['mystery_pool'] = [m for m in d['mystery_pool'] if not m.startswith('F13')] + ['w_c9_lh35.open']
    d['watch'] = ['MP100', 'TP97', 'O2_162', 'R217', 'F212', 'F4']
    d['labels3d'] = ['BAT1', 'F212', 'R217', 'LH214', 'MP100', 'TP97', 'F4', 'G_RS', 'G_CARGO', 'G_MAN1']
    # states: add the X position for consistency? keep v1's prime/on/crank/run plus off
    for c in comps:
        if c['id'] == 'IGN3':
            c['vnum'] = '3'
    return d
