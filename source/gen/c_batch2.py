from lib import Circuit
from parts import LIGHTS
from c_batch1 import key5, GEAR
import copy

def ctl(base, default):
    c = copy.deepcopy(base); c['default'] = default; return c

BEAM = {'id': 'beam', 'label': 'Beams', 'default': 'low', 'options': [{'id': 'low', 'label': 'Low'}, {'id': 'high', 'label': 'High'}]}
TURN = {'id': 'turn', 'label': 'Turn stalk', 'default': 'left', 'options': [{'id': 'off', 'label': 'Centre'}, {'id': 'left', 'label': 'Left'}, {'id': 'right', 'label': 'Right'}]}
HAZ = {'id': 'hazard', 'label': 'Hazards', 'default': 'off', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'On'}]}
BRAKE = {'id': 'brake', 'label': 'Brake pedal', 'default': 'on', 'options': [{'id': 'off', 'label': 'Released'}, {'id': 'on', 'label': 'Pressed'}]}
DOORS = {'id': 'doors', 'label': 'Doors', 'default': 'driver', 'options': [{'id': 'closed', 'label': 'All shut'}, {'id': 'driver', 'label': 'Driver'}, {'id': 'pass', 'label': 'Passenger'}, {'id': 'rear', 'label': 'Rear'}, {'id': 'tailgate', 'label': 'Tailgate'}, {'id': 'all', 'label': 'All open'}]}
GLOVE = {'id': 'glove', 'label': 'Glove box', 'default': 'closed', 'options': [{'id': 'closed', 'label': 'Shut'}, {'id': 'open', 'label': 'Open'}]}

def base(c, bat=(40, 80), jb=(190, 150), gb=(180, 760)):
    c.add('BAT1', bat, w=90); c.add('JB2', jb, w=70); c.add('G_BATT', gb)
    c.wire('BAT1.neg', 'G_BATT.lug', 'SB', 16, id='w_batneg', src=('B-390-4',))
    c.wire('BAT1.pos', 'JB2.in', 'R', 6.0, id='w_bat_jb', src=('B-390-10',))
    c.engine_bar = False

# ------------------------------------------------------------------ headlights
def headlights():
    c = Circuit('headlights', 'Headlights', 'Lights',
        'The light switch (fed from ignition 15I) pulls in the headlight relay; the step relay sends the power to the high or low beams. Low beams pass through the bulb-failure sensor.',
        states=key5(), default_state='on', controls=[ctl(LIGHTS, 'head'), BEAM], sheet=(1300, 920), mystery_ctl={'lights': 'head'},
        notes=['Headlights only work with the key on. That is normal for a US 240.', 'Composite headlamps with a replaceable bulb that plugs in at the back (confirmed on the car). The 3-pin plug carries high, low and ground.'])
    base(c)
    c.add('IGN3', (330, 240), w=90, pins=['30', '15I'])
    c.add('LSW11', (500, 240), w=110, pins=['15I', '56'])
    c.add('R124', (680, 150), w=110)
    c.add('STEP13', (860, 180), w=110)
    c.add('BFS12', (930, 300), w=160, pins=['1', '31', '2', '7'])
    c.add('F13', (500, 420)); c.add('BFL41', (700, 560))
    c.splice('S_HI', 'High-beam splice', (1070, 202), (40, 40, 75)); c.splice('S_LO', 'Low-beam splice', (1110, 322), (40, 30, 75))
    c.add('HB42', (1150, 60), w=110); c.add('HL_L', (1150, 150), w=110); c.add('HL_R', (1150, 500), w=110)
    c.add('G_CONS', (820, 430)); c.add('G_RELAYL', (1280, 300)); c.add('G_WHR', (1280, 660))
    W = c.wire
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign', src=('B-390-10',))
    W('JB2.out', 'R124.30', 'R', 2.5, id='w_jb_124', src=('H-12-30',), conf='colour and size not legible on the photos', size_conf='estimate')
    W('IGN3.15I', 'LSW11.15I', 'BL-R', 1.5, id='w_15i_lsw', src=('T-240', 'B-390-50'))
    W('LSW11.56', 'R124.86', 'BL-W', 1.5, id='w_56', src=('B-390-50',))
    W('R124.85', 'G_CONS.lug', 'SB', 1.0, id='w_124g', src=('B-390-50', 'B-390-4'))
    W('R124.87', 'STEP13.56', 'Y', 2.5, id='w_124_step', src=('B-390-50', 'REG'))
    W('STEP13.56a', 'S_HI.j', 'R', 1.5, id='w_hi', src=('B-390-50',))
    W('STEP13.56b', 'BFS12.1', 'BL', 1.5, id='w_lo', src=('B-390-50', 'H-12-30'), conf='drawn as one path through the sensor; Haynes 12-30 shows the left and right low beams on separate sensor coils (the warning logic compares the two lamps either way)', sch=[[985, 232], [985, 266], [912, 266], [912, 322]])
    W('BFS12.2', 'S_LO.j', 'BL', 1.5, id='w_bfs_lo', src=('B-390-50',))
    W('BFS12.31', 'G_CONS.lug', 'SB', 0.75, id='w_bfsg', src=('B-390-4',))
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_15i_f13', src=('B-390-10',))
    W('F13.out', 'BFL41.+', 'BL-R', 0.75, id='w_bfl', src=('B-390-51',)); W('BFL41.-', 'BFS12.7', 'BL-Y', 0.75, id='w_bfl_s', src=('B-390-51', 'REG'), sch=[[1102, 582], [1102, 352]])
    W('S_HI.j', 'HL_L.hi', 'R', 1.5, id='w_hi_l', src=('B-390-50',)); W('S_HI.j', 'HL_R.hi', 'R', 1.5, id='w_hi_r', src=('B-390-50',))
    W('S_HI.j', 'HB42.+', 'R-W', 0.75, id='w_hb', src=('H-12-33', 'REG'))
    W('S_LO.j', 'HL_L.lo', 'BL', 1.5, id='w_lo_l', src=('B-390-50',)); W('S_LO.j', 'HL_R.lo', 'BL', 1.5, id='w_lo_r', src=('B-390-50',))
    W('HL_L.g', 'G_RELAYL.lug', 'SB', 1.5, id='w_hll_g', src=('B-390-50', 'B-390-4')); W('HL_R.g', 'G_WHR.lug', 'SB', 1.5, id='w_hlr_g', src=('B-390-50', 'B-390-4'))
    W('HB42.-', 'G_CONS.lug', 'SB', 0.75, id='w_hbg', sch=[[1270, 82], [1270, 30], [800, 30], [800, 430]], src=('H-12-33',))
    c.watch = ['HL_L', 'HL_R', 'HB42', 'BFL41', 'R124']
    c.labels3d = ['HL_L', 'HL_R', 'R124', 'STEP13', 'LSW11', 'BFS12', 'G_RELAYL', 'G_WHR']
    c.trace('t_low', 'Low beams: relay → step relay → sensor → lamps', ['HL_L', 'HL_R', 'BFS12'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_124', 'R124', 'w_124_step', 'STEP13', 'w_lo', 'BFS12', 'w_bfs_lo', 'S_LO', 'w_lo_l', 'HL_L', 'w_hll_g', 'G_RELAYL', 'BODY', 'G_BATT', 'w_lo_r', 'HL_R', 'w_hlr_g', 'G_WHR'])
    c.trace('t_ctrl', 'Relay control: key → light switch → relay coil', ['R124', 'LSW11'], ['BAT1', 'JB2', 'w_jb_ign', 'IGN3', 'w_15i_lsw', 'LSW11', 'w_56', 'R124', 'w_124g', 'G_CONS', 'BODY'])
    c.trace('t_hi', 'High beams and indicator', ['STEP13', 'HB42'], ['R124', 'w_124_step', 'STEP13', 'w_hi', 'S_HI', 'w_hi_l', 'HL_L', 'w_hi_r', 'HL_R', 'w_hb', 'HB42'])
    c.mystery = ['R124.dead', 'R124.burnt', 'STEP13.stuck', 'STEP13.lowdead', 'LSW11.p56', 'HL_L.lowout', 'G_RELAYL.corroded', 'G_WHR.loose', 'BFS12.low', 'w_124_step.open', 'G_CONS.loose']
    return c.build()

# ------------------------------------------------------------------ parking, tail, plate, panel
def parking():
    c = Circuit('parking', 'Parking, tail, plate and panel lights', 'Lights',
        'Light switch terminal 58 feeds fuse 15 (left side and plate lights) and fuse 16 (right side and the panel lights through the dimmer, including the gear selector and ashtray lights). The tail lights pass through the bulb-failure sensor.',
        states=key5(), default_state='off', controls=[ctl(LIGHTS, 'park')], mystery_ctl={'lights': 'park'}, sheet=(1380, 1120),
        notes=['These work with the key off.', 'The plate lights are on fuse 15 (Bentley fuse table and Haynes). Their feed is white up to the tailgate connector and grey (GR) inside the tailgate, which is easy to mistake for a fuse 16 wire.'])
    base(c)
    # lanes: x=665/680 fuse feeds into the sensor, 688 sensor ground, 640 fuse-16 feed down to the dimmer,
    # 955 warning-lamp return, 980 fuse-15 lamp feeds, 995 fuse-16 lamp feeds, 990 dimmer output; grounds stepped at the right
    c.add('LSW11', (330, 150), w=110, pins=['30', '58'])
    c.add('F15', (540, 157)); c.add('F16', (540, 465))
    c.splice('S15o', 'Fuse 15 output splice', (640, 172), (175, 60, 55)); c.splice('S16o', 'Fuse 16 output splice', (640, 480), (175, 60, 52))
    c.add('BFS12', (700, 120), w=240, pins=['15', '16', '31', '17', 'BN', '7'])
    c.add('IGN3', (330, 330), w=90, pins=['30', '15I']); c.add('F13', (540, 337)); c.add('BFL41', (760, 330))
    c.add('TL_L', (1040, 100)); c.add('TL_R', (1040, 180))
    c.add('PK_L', (1040, 280)); c.add('SM_L', (1040, 350))
    c.add('PK_R', (1040, 520)); c.add('SM_R', (1040, 590)); c.add('PL20', (1040, 660))
    c.add('RHEO50', (760, 760), w=110); c.add('PNL51', (1040, 780)); c.add('ASH48', (1040, 850)); c.add('GSL49', (1040, 920)); c.add('PNL52', (1040, 990))
    for g, x, y in (('G_TAILL', 1290, 122), ('G_TAILR', 1270, 202), ('G_RELAYL', 1250, 372), ('G_WHR', 1230, 612), ('G_TGATE', 1210, 682), ('G_CONS', 1190, 1050)): c.add(g, (x, y), **({'tag_left': True} if g == 'G_CONS' else {}))
    W = c.wire
    W('JB2.out', 'LSW11.30', 'GN-R', 1.0, id='w_hot_lsw', src=('B-390-50', 'B-390-10'), note='From the always-hot side of the fuse block (drawn near fuse 7).')
    W('LSW11.58', 'F15.in', 'W', 1.0, id='w_58', src=('B-390-50', 'H-12-32'))
    W('F15.in', 'F16.in', 'MET', 1.0, id='w_bus1516', sch=[[520, 172], [520, 480]], note='The 58 feed reaches both fuses.', src=('INV',), conf='busbar layout estimated')
    W('F15.out', 'S15o.j', 'W', 0.75, id='w_f15'); W('F16.out', 'S16o.j', 'GR', 0.75, id='w_f16')
    W('S15o.j', 'BFS12.15', 'W', 0.75, id='w_s15_bfs', src=('B-390-50',), sch=[[665, 172], [665, 142]]); W('S16o.j', 'BFS12.16', 'GR', 0.75, id='w_s16_bfs', src=('B-390-50',), sch=[[680, 480], [680, 172]])
    W('BFS12.31', 'G_CONS.lug', 'SB', 0.75, id='w_bfsg', sch=[[688, 202], [688, 1050]])
    W('BFS12.17', 'TL_L.+', 'R', 0.75, id='w_tl_l', src=('B-390-51', 'REG')); W('BFS12.BN', 'TL_R.+', 'BN', 0.75, id='w_tl_r', src=('B-390-51', 'REG'))
    W('S15o.j', 'PK_L.+', 'W', 0.75, id='w_pk_l', src=('H-12-31',), sch=[[640, 262], [980, 262], [980, 302]]); W('S15o.j', 'SM_L.+', 'W', 0.75, id='w_sm_l', src=('B-390-50',), conf='feed colour simplified', sch=[[640, 262], [980, 262], [980, 372]])
    W('S16o.j', 'PK_R.+', 'GR', 0.75, id='w_pk_r', src=('B-390-50',), sch=[[995, 480], [995, 542]]); W('S16o.j', 'SM_R.+', 'GR', 0.75, id='w_sm_r', conf='feed colour simplified', sch=[[995, 480], [995, 612]])
    # Fuse 15 per Bentley's 1990 fuse table and Haynes 12-31. On the wagon (390-51 G4) the body-side W feed meets
    # the tailgate harness at a connector and continues as GR to the lamps; the GR is tailgate colour, not fuse 16.
    W('S15o.j', 'PL20.+', 'W', 0.75, id='w_pl', src=('B-390-1', 'H-12-31', 'B-390-51'), note='White in the body, grey (GR) in the tailgate past the tailgate connector.', sch=[[640, 262], [980, 262], [980, 682]])
    W('S16o.j', 'RHEO50.58b', 'GR', 0.75, id='w_rheo', src=('H-12-32',), sch=[[640, 782]])
    W('RHEO50.58a', 'PNL51.+', 'BN', 0.75, id='w_pnl', src=('H-12-32',), sch=[[990, 782], [990, 802]])
    W('RHEO50.58a', 'ASH48.+', 'BN', 0.5, id='w_ash', src=('REG',), conf='colour from the register', sch=[[990, 782], [990, 872]])
    W('RHEO50.58a', 'PNL52.+', 'BN', 0.75, id='w_pnl52', src=('H-12-32', 'REG'), sch=[[990, 782], [990, 1012]])
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign', src=('B-390-10',))
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_15i_f13', src=('B-390-10',))
    W('F13.out', 'BFL41.+', 'BL-R', 0.75, id='w_bfl', src=('B-390-51',)); W('BFL41.-', 'BFS12.7', 'BL-Y', 0.75, id='w_bfl_s', src=('B-390-51', 'REG'), sch=[[955, 352], [955, 202]])
    W('RHEO50.58a', 'GSL49.+', 'R-W', 0.5, id='w_gsl', src=('REG',), conf='colour from the register (BN / R-W listed for 48 / 49)', sch=[[990, 782], [990, 942]])
    for a, g, gid in (('TL_L', 'G_TAILL', 'w_tll_g'), ('TL_R', 'G_TAILR', 'w_tlr_g'), ('PK_L', 'G_RELAYL', 'w_pkl_g'), ('SM_L', 'G_RELAYL', 'w_sml_g'), ('PK_R', 'G_WHR', 'w_pkr_g'), ('SM_R', 'G_WHR', 'w_smr_g'), ('PL20', 'G_TGATE', 'w_pl_g'), ('PNL52', 'G_CONS', 'w_pnl52_g'), ('PNL51', 'G_CONS', 'w_pnl_g'), ('ASH48', 'G_CONS', 'w_ash_g'), ('GSL49', 'G_CONS', 'w_gsl_g')):
        gx = {'G_TAILL': 1290, 'G_TAILR': 1270, 'G_RELAYL': 1250, 'G_WHR': 1230, 'G_TGATE': 1210, 'G_CONS': 1190}[g]
        W(f'{a}.-', f'{g}.lug', 'SB', 0.75, id=gid, src=('B-390-4',), sch=[[gx, c.pin_y(a, '-')]])
    c.watch = ['TL_L', 'TL_R', 'PK_L', 'PL20', 'PNL51', 'PNL52', 'GSL49', 'BFL41', 'F15', 'F16']
    c.labels3d = ['LSW11', 'TL_L', 'TL_R', 'PK_L', 'PK_R', 'PL20', 'BFS12', 'F15']
    c.trace('t_left', 'Left tail: switch 58 → fuse 15 → sensor → lamp', ['TL_L'], ['BAT1', 'w_bat_jb', 'JB2', 'w_hot_lsw', 'LSW11', 'w_58', 'F15', 'w_f15', 'S15o', 'w_s15_bfs', 'BFS12', 'w_tl_l', 'TL_L', 'w_tll_g', 'G_TAILL', 'BODY', 'G_BATT'])
    c.trace('t_panel', 'Panel lights: fuse 16 → dimmer → bulbs', ['PNL51', 'RHEO50'], ['LSW11', 'w_58', 'w_bus1516', 'F16', 'w_f16', 'S16o', 'w_rheo', 'RHEO50', 'w_pnl', 'PNL51', 'w_pnl_g', 'G_CONS', 'BODY'])
    c.trace('t_gsl', 'Gear selector light: fuse 16 → dimmer → bulb under the selector gate', ['GSL49'], ['LSW11', 'w_58', 'w_bus1516', 'F16', 'w_f16', 'S16o', 'w_rheo', 'RHEO50', 'w_gsl', 'GSL49', 'w_gsl_g', 'G_CONS', 'BODY'])
    c.mystery = ['F15.blown', 'F16.clip', 'LSW11.p58', 'TL_L.bulb', 'G_TAILR.corroded', 'RHEO50.open', 'PL20.bulb', 'w_58.open', 'G_TGATE.loose', 'G_RELAYL.corroded']
    return c.build()

# ------------------------------------------------------------------ turn signals and hazards
def turn():
    c = Circuit('turn', 'Turn signals and hazards', 'Lights',
        'Turn signals run from fuse 5 (key on) through the hazard switch to the flasher and back to the stalk. Hazards run from fuse 9 (always hot) and feed both sides at once.',
        states=key5(), default_state='on', controls=[TURN, HAZ], sheet=(1300, 920), mystery_ctl={'turn': 'left'},
        notes=['The flasher pulses; the bulbs blink on screen while the circuit has power.', 'A worn hazard switch is a common reason for dead turn signals, because they feed through it.'])
    base(c)
    c.add('IGN3', (330, 240), w=90, pins=['30', '15'])
    c.add('F9', (520, 157)); c.add('F5', (520, 247))
    c.add('HAZ27', (700, 140), w=110)
    c.add('FL28', (700, 420), w=110)
    c.add('STK26', (900, 160), w=110)
    c.splice('SL', 'Left turn feed splice (GN)', (1060, 182), (190, 50, 70)); c.splice('SR', 'Right turn feed splice (BL)', (1060, 422), (190, 10, 70))
    for i, b in enumerate(('TF_L', 'TR_L', 'TI_L')): c.add(b, (1120, 100 + i * 80), w=110)
    for i, b in enumerate(('TF_R', 'TR_R', 'TI_R')): c.add(b, (1120, 400 + i * 80), w=110)
    for g, x, y in (('G_RELAYL', 1250, 340), ('G_TAILL', 1280, 260), ('G_WHR', 1250, 700), ('G_TAILR', 1280, 620), ('G_CONS', 820, 640)): c.add(g, (x, y))
    W = c.wire
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign', sch=[[300, 172], [300, 262]])
    W('JB2.out', 'F9.in', 'R', 4.0, id='w_jb_f9', note='Always-hot busbar in the fuse block.', src=('B-390-10',))
    W('IGN3.15', 'F5.in', 'BL', 2.5, id='w_15', src=('B-390-10',))
    W('F9.out', 'HAZ27.30', 'GN-W', 1.5, id='w_f9', src=('B-390-51', 'H-12-31'), note='CHARM gives W-GN.')
    W('F5.out', 'HAZ27.15', 'BL', 1.5, id='w_f5', src=('B-390-51', 'H-12-31'))
    W('HAZ27.49', 'FL28.49', 'Y', 1.5, id='w_49', sch=[[840, 162], [840, 330], [680, 330], [680, 442]], src=('B-390-51',))
    W('FL28.49a', 'HAZ27.49a', 'W', 1.5, id='w_49a', sch=[[860, 442], [860, 350], [670, 350], [670, 222]], src=('B-390-51',))
    W('FL28.31', 'G_CONS.lug', 'SB', 0.75, id='w_flg', src=('B-390-51', 'B-390-4'))
    W('HAZ27.Y', 'STK26.Y', 'Y', 1.5, id='w_y', src=('B-390-51',))
    W('STK26.L', 'SL.j', 'GN', 1.5, id='w_stk_l', src=('B-390-51',)); W('STK26.R', 'SR.j', 'BL', 1.5, id='w_stk_r', src=('B-390-51',))
    W('HAZ27.L', 'SL.j', 'GN', 1.5, id='w_haz_l', sch=[[880, 222], [880, 260], [1040, 260], [1040, 182]], src=('B-390-51',))
    W('HAZ27.R', 'SR.j', 'BL', 1.5, id='w_haz_r', sch=[[870, 252], [870, 380], [1050, 380], [1050, 422]], src=('B-390-51',))
    for b, s, col in (('TF_L', 'SL', 'GN'), ('TR_L', 'SL', 'GN'), ('TI_L', 'SL', 'GN'), ('TF_R', 'SR', 'BL'), ('TR_R', 'SR', 'BL'), ('TI_R', 'SR', 'BL')):
        W(f'{s}.j', f'{b}.+', col, 0.75, id=f'w_{b.lower()}', src=('B-390-51', 'H-12-33'))
    for b, g in (('TF_L', 'G_RELAYL'), ('TR_L', 'G_TAILL'), ('TI_L', 'G_CONS'), ('TF_R', 'G_WHR'), ('TR_R', 'G_TAILR'), ('TI_R', 'G_CONS')):
        W(f'{b}.-', f'{g}.lug', 'SB', 0.75, id=f'w_{b.lower()}_g', src=('B-390-4',))
    c.watch = ['TF_L', 'TR_L', 'TF_R', 'TR_R', 'FL28', 'F5', 'F9']
    c.labels3d = ['FL28', 'HAZ27', 'STK26', 'TF_L', 'TR_L', 'TF_R', 'TR_R', 'F5']
    c.trace('t_left', 'Left turn: fuse 5 → hazard switch → flasher → stalk → bulbs', ['TF_L', 'TR_L', 'STK26'], ['BAT1', 'JB2', 'w_jb_ign', 'IGN3', 'w_15', 'F5', 'w_f5', 'HAZ27', 'w_49', 'FL28', 'w_49a', 'w_y', 'STK26', 'w_stk_l', 'SL', 'w_tf_l', 'TF_L', 'w_tf_l_g', 'G_RELAYL', 'w_tr_l', 'TR_L', 'w_tr_l_g', 'G_TAILL', 'BODY', 'G_BATT'])
    c.trace('t_haz', 'Hazards: fuse 9 → hazard switch → flasher → both sides', ['HAZ27', 'FL28'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_f9', 'F9', 'w_f9', 'HAZ27', 'w_49', 'FL28', 'w_49a', 'w_haz_l', 'SL', 'w_haz_r', 'SR'])
    c.mystery = ['FL28.dead', 'FL28.gnd', 'HAZ27.worn', 'STK26.left', 'F5.blown', 'TR_L.bulb', 'G_TAILL.corroded', 'w_49a.open', 'w_y.open']
    return c.build()

# ------------------------------------------------------------------ brake and reverse lights
def brake_reverse():
    c = Circuit('brake_reverse', 'Brake and reverse lights', 'Lights',
        'Fuse 7 (always hot) feeds the brake switch at the pedal; the current runs through the bulb-failure sensor to both brake lights and the high-level light. The reverse lights run from fuse 5 through the inhibitor switch in R.',
        states=key5(), default_state='on', controls=[BRAKE, GEAR], mystery_ctl={'brake': 'on'},
        notes=['The inner bulb in each tail cluster (127/22) may also be wired as an extra brake light on cars without a rear fog light. Check whether it lights with the brakes (car check 18).'])
    base(c)
    c.add('F7', (360, 157)); c.add('BRSW21', (500, 150), w=110)
    c.add('BFS12', (700, 140), w=230, pins=['8', '31', '10', '11', '5', '7'])
    c.add('BR_L', (980, 120)); c.add('BR_R', (980, 220)); c.add('BR_H', (980, 320))
    c.add('IGN3', (330, 450), w=90, pins=['30', '15', '15I']); c.add('F5', (520, 457)); c.add('F13', (520, 637)); c.add('BFL41', (700, 640))
    c.add('INH24', (700, 450), w=110, pins=['rin', 'rout'])
    c.splice('SRV', 'Reverse feed splice (SB)', (900, 472), (300, 0, 30))
    c.add('RV_L', (980, 450)); c.add('RV_R', (980, 550))
    for g, x, y in (('G_TAILL', 1160, 200), ('G_TAILR', 1180, 300), ('G_TGATE', 1200, 400), ('G_CONS', 640, 800)): c.add(g, (x, y))
    W = c.wire
    W('JB2.out', 'F7.in', 'R', 4.0, id='w_jb_f7', note='Always-hot busbar in the fuse block.', src=('B-390-10',))
    W('F7.out', 'BRSW21.1', 'GN-R', 1.5, id='w_f7', src=('H-12-39', 'B-390-50'))
    W('BRSW21.2', 'BFS12.8', 'BL-R', 1.0, id='w_brk', src=('H-12-39', 'B-390-50'))
    W('BFS12.31', 'G_CONS.lug', 'SB', 0.75, id='w_bfsg', sch=[[670, 192], [670, 800]])
    W('BFS12.10', 'BR_L.+', 'Y-GR', 1.0, id='w_br_l', src=('B-390-51', 'REG')); W('BFS12.11', 'BR_R.+', 'Y', 1.0, id='w_br_r', src=('B-390-51', 'REG'))
    W('BFS12.5', 'BR_H.+', 'BL-SB', 1.0, id='w_br_h', src=('B-390-52', 'REG'))
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign', sch=[[290, 172], [290, 472]])
    W('IGN3.15', 'F5.in', 'BL', 2.5, id='w_15')
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_15i_f13', src=('B-390-10',))
    W('F13.out', 'BFL41.+', 'BL-R', 0.75, id='w_bfl', src=('B-390-51',)); W('BFL41.-', 'BFS12.7', 'BL-Y', 0.75, id='w_bfl_s', src=('B-390-51', 'REG'))
    W('F5.out', 'INH24.rin', 'BL', 1.5, id='w_f5_rev', src=('REG', 'B-390-51'))
    W('INH24.rout', 'SRV.j', 'SB', 1.0, id='w_rev', src=('REG',))
    W('SRV.j', 'RV_L.+', 'SB', 1.0, id='w_rv_l', src=('REG',)); W('SRV.j', 'RV_R.+', 'SB', 1.0, id='w_rv_r', src=('REG',))
    for b, g in (('BR_L', 'G_TAILL'), ('BR_R', 'G_TAILR'), ('BR_H', 'G_TGATE'), ('RV_L', 'G_TAILL'), ('RV_R', 'G_TAILR')):
        W(f'{b}.-', f'{g}.lug', 'SB', 0.75, id=f'w_{b.lower()}_g', src=('B-390-4',))
    c.watch = ['BR_L', 'BR_R', 'BR_H', 'RV_L', 'BFL41', 'F7']
    c.labels3d = ['BRSW21', 'BFS12', 'BR_L', 'BR_R', 'BR_H', 'RV_L', 'INH24', 'F7']
    c.trace('t_brk', 'Brake lights: fuse 7 → switch → sensor → bulbs', ['BR_L', 'BR_R', 'BR_H', 'BRSW21'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_f7', 'F7', 'w_f7', 'BRSW21', 'w_brk', 'BFS12', 'w_br_l', 'BR_L', 'w_br_l_g', 'G_TAILL', 'BODY', 'G_BATT'])
    c.trace('t_rev', 'Reverse lights: fuse 5 → inhibitor switch (R) → bulbs', ['RV_L', 'RV_R'], ['BAT1', 'JB2', 'w_jb_ign', 'IGN3', 'w_15', 'F5', 'w_f5_rev', 'INH24', 'w_rev', 'SRV', 'w_rv_l', 'RV_L', 'w_rv_l_g', 'G_TAILL'])
    c.mystery = ['F7.blown', 'BRSW21.misadj', 'BRSW21.stuckon', 'BFS12.brake', 'BR_L.bulb', 'G_TAILR.corroded', 'INH24.revdead', 'w_brk.open', 'G_TGATE.loose']
    return c.build()

# ------------------------------------------------------------------ interior lights and clock
def interior():
    c = Circuit('interior', 'Interior lights and clock', 'Lights',
        'Fuse 8 (always hot) feeds the dome light, cargo light, glove-box light and the clock. The lights are switched on the ground side: each door switch grounds the light when its door opens.',
        states=key5(), default_state='off', controls=[DOORS, GLOVE],
        notes=['The dome light is switched through the delayed courtesy-light relay (167): the door switches pull it in and it grounds the lamp. The car has it: the dome light goes off a minute or two after the door shuts. The delay itself is not simulated. The car has a front dome light and a cargo light, no rear dome.'])
    base(c)
    c.add('F8', (360, 157))
    c.splice('S8', 'Fuse 8 output splice (GN)', (500, 172), (176, 60, 60))
    c.add('CARGO130', (600, 120)); c.add('TGS', (960, 120))
    c.add('GLOVE53', (600, 220)); c.add('GBS', (960, 220))
    c.add('DOME54', (600, 340)); c.add('R167', (780, 330), w=110, sides={'3': 'L', 'L': 'L', '31': 'L', 'D': 'R'})
    c.add('DS55', (960, 330)); c.add('DS56', (960, 420)); c.add('DS85', (960, 510))
    c.add('CLOCK91', (600, 640)); c.add('G_CONS', (750, 780))
    W = c.wire
    W('JB2.out', 'F8.in', 'R', 4.0, id='w_jb_f8', note='Always-hot busbar in the fuse block.', src=('B-390-10',))
    W('F8.out', 'S8.j', 'GN', 1.0, id='w_f8', src=('B-390-50', 'H-12-35'))
    for b, wid in (('DOME54', 'w_dome'), ('CARGO130', 'w_cargo'), ('GLOVE53', 'w_glove'), ('CLOCK91', 'w_clock')): W('S8.j', f'{b}.+', 'GN', 0.75, id=wid, src=('B-390-50', 'B-390-52'))
    W('JB2.out', 'R167.3', 'R', 1.0, id='w_jb_167', src=('REG', 'B-390-52'), sch=[[290, 172], [290, 300], [740, 300], [740, 352]])
    W('DOME54.-', 'R167.L', 'GN', 0.75, id='w_dome_167', src=('REG',), conf='pin layout estimated')
    W('R167.31', 'G_CONS.lug', 'SB', 0.75, id='w_167_g', src=('REG',), sch=[[750, 412]])
    W('R167.D', 'DS55.a', 'BL-SB', 0.75, id='w_ds55', src=('B-390-50',)); W('R167.D', 'DS56.a', 'W-SB', 0.75, id='w_ds56', src=('B-390-50',))
    W('R167.D', 'DS85.a', 'BL-SB', 0.75, id='w_ds85', src=('B-390-52',), conf='rear door switches probably share the driver-side wire')
    W('CARGO130.-', 'TGS.a', 'GN', 0.75, id='w_tgs', conf='colour not confirmed', src=('B-390-51',))
    W('GLOVE53.-', 'GBS.a', 'GN', 0.75, id='w_gbs', conf='colour not confirmed')
    for s in ('DS55', 'DS56', 'DS85', 'TGS', 'GBS'): W(f'{s}.g', 'BODY', 'MET', 1, id=f'w_{s.lower()}_g', note='The switch body grounds to the door pillar or panel it is screwed into.')
    W('CLOCK91.-', 'G_CONS.lug', 'SB', 0.75, id='w_clock_g', src=('B-390-4',), sch=[[750, 662]])
    c.watch = ['DOME54', 'CARGO130', 'GLOVE53', 'CLOCK91', 'F8']
    c.labels3d = ['DOME54', 'R167', 'CARGO130', 'DS55', 'DS56', 'F8', 'CLOCK91']
    c.trace('t_dome', 'Dome light: fuse 8 → bulb → courtesy relay → ground (pulled in by a door switch)', ['DOME54', 'R167'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_f8', 'F8', 'w_f8', 'S8', 'w_dome', 'DOME54', 'w_dome_167', 'R167', 'w_167_g', 'G_CONS', 'BODY', 'G_BATT'])
    c.mystery = ['F8.blown', 'DS55.dirty', 'DOME54.bulb', 'w_ds56.open', 'CARGO130.bulb', 'TGS.dirty']
    return c.build()

ALL = [headlights, parking, turn, brake_reverse, interior]
