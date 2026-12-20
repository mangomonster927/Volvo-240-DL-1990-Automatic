from lib import Circuit, KEY5
import copy

def key5(**bv):
    st = copy.deepcopy(KEY5)
    for s in st:
        if s['id'] in bv: s['battery_v'] = bv[s['id']]
    return st

GEAR = {'id': 'gear', 'label': 'Gear selector', 'default': 'P', 'options': [{'id': 'P', 'label': 'P'}, {'id': 'R', 'label': 'R'}, {'id': 'N', 'label': 'N'}, {'id': 'D', 'label': 'D'}]}

# ------------------------------------------------------------------ power distribution and starting
def power_start():
    c = Circuit('power_start', 'Power feeds and starting', 'Power and engine',
        'How battery power reaches the ignition switch and the fuse block, and how the key cranks the starter through the start inhibitor.',
        states=key5(crank=12.6), default_state='off', controls=[GEAR], mystery_state='crank',
        notes=['Fuse feeds: X (key at I and II) → fuses 1–3 · 15 (run and start) → fuses 5 and 11 · 15I (run only) → fuses 12 and 13 · always hot → fuses 6–10. Fuse 4 is fed by the main relay (see Fuel pump) and 15–16 by the light switch.',
               'Which ignition terminal feeds fuses 1, 3 and 11 is inferred from the "hot when" column of the 1990 fuse table; confirm with a test lamp.'])
    c.add('BAT1', (40, 90), w=90)
    c.add('JB2', (190, 160), w=70)
    c.add('IGN3', (360, 160), w=90)
    y = lambda n: 60 + (n - 1) * 46
    for n in (1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13): c.add(f'F{n}', (640, y(n)), lab='right')
    ym = lambda n: y(n) + 15
    c.add('M7', (960, 110), w=110)
    c.add('G_STC', (1110, 780))
    c.add('INH24', (900, 678), w=100, pins=['in', 'out'])
    c.add('SS113', (560, 740), w=110, sides={'a': 'R'})
    # Automatic: Bentley 390-50 shows P in to the inhibitor and BL-Y back out. Haynes 12-29 draws a BL loop, which is the
    # manual-gearbox jumper at this connector; this car follows Bentley.
    c.conn('B112', 820, [('1', 'Start signal: P from the ignition switch, on to the inhibitor', {'dash': 'P', 'engine': 'P'}),
                         ('2', 'Inhibitor return: BL-Y back, on to the starter (and LH pin 30)', {'engine': 'BL-Y', 'dash': 'BL-Y'})], ys={'1': 700, '2': 760})
    c.add('G_BATT', (200, 700)); c.add('G_STRAP', (320, 790))
    W = c.wire
    W('BAT1.neg', 'G_BATT.lug', 'SB', 16, id='w_batneg', src=('B-390-4',))
    W('ENGINE', 'G_STRAP.lug', 'SB', 16, id='w_strap', src=('H-12-29',), note='Engine to body ground strap. A bad strap makes the starter grind slowly and can cook small ground wires.')
    W('BAT1.pos', 'M7.30', 'R', 25, id='w_bat_st', sch=[[150, 112], [150, 40], [930, 40], [930, 132]], src=('H-12-29',), note='Battery cable to the starter, 25 mm² R (35 mm² on some cars).')
    W('M7.30', 'BAT1.pos', 'R', 25, id='w_mod_st', layer='owner_mod', size_conf='estimate', sch=[[945, 132], [945, 55], [165, 55], [165, 112]], src=('OWNER',),
      note='Owner "big three" upgrade: extra heavy cable from starter 30 to battery +.')
    W('M7.case', 'G_STC.lug', 'MET', 50, id='w_stcase', src=('H-12-29',), note='Starter case bolts to the bellhousing; current returns through the engine.')
    W('BAT1.pos', 'JB2.in', 'R', 6.0, id='w_bat_jb', src=('B-390-10',))
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign', src=('B-390-10',))
    W('JB2.out', 'F6.in', 'R', 4.0, id='w_jb_fb', sch=[[300, 182], [300, ym(6)]], src=('B-390-10', 'B-390-50'),
      note='Always-hot feed into the fuse block at the fuse 6 position (Bentley 390-10 shows 2.5 R; the 1990 diagram shows 4.0 R).')
    W('IGN3.X', 'F2.in', 'Y', 4.0, id='w_x', src=('H-12-34', 'B-390-50'))
    W('IGN3.15', 'F5.in', 'BL', 2.5, id='w_15', src=('B-390-10', 'T-240'), note='Terminal 15 also feeds LH 35, EZK 6, the coil and the power stage through a splice (see Ignition).')
    W('IGN3.15I', 'F12.in', 'BL-Y', 4.0, id='w_15i', src=('B-390-10', 'H-12-29'))
    bus = lambda a, b, x, note: W(f'F{a}.in', f'F{b}.in', 'MET', 4.0, sch=[[x, ym(a)], [x, ym(b)]], note=note, src=('INV',), conf='busbar layout estimated')
    bus(2, 1, 615, 'Busbar inside the fuse block (X group).'); bus(2, 3, 615, 'Busbar inside the fuse block (X group).')
    for a, b in ((6, 7), (7, 8), (8, 9), (9, 10)): bus(a, b, 622, 'Always-hot busbar inside the fuse block.')
    bus(5, 11, 600, 'Busbar inside the fuse block (15 group, live while cranking).')
    bus(12, 13, 608, 'Busbar inside the fuse block (15I group).')
    W('IGN3.50', 'B112.1.dash', 'P', 1.5, id='w_50', sch=[[470, 272], [470, 700]], src=('H-12-29', 'B-390-50'))
    W('B112.1.engine', 'INH24.in', 'P', 1.5, id='w_inh_in', src=('B-390-50', 'H-12-29'), note='Haynes draws this BL; on the automatic Bentley shows P.')
    W('INH24.out', 'B112.2.engine', 'BL-Y', 1.5, id='w_inh_out', sch=[[1030, 700], [1030, 760]], src=('B-390-50', 'H-12-29'), note='Haynes draws this BL; on the automatic Bentley shows BL-Y.')
    W('B112.2.dash', 'M7.50', 'BL-Y', 1.5, id='w_st50', sch=[[780, 760], [780, 162]], src=('H-12-29', 'REG'), note='Runs through the 8-pin engine connector, pin 5. A branch (BL-Y) goes to LH pin 30 as the cranking signal.')
    W('B112.1.dash', 'SS113.a', 'P', 1.0, id='w_ss', src=('H-12-29', 'B-390-50'))
    c.watch = ['M7', 'F2', 'F5', 'F13']
    c.labels3d = ['BAT1', 'JB2', 'IGN3', 'M7', 'INH24', 'F5', 'G_STRAP']
    c.trace('t_crank', 'Starter motor: heavy current loop', ['M7'], ['BAT1', 'w_bat_st', 'M7', 'w_stcase', 'G_STC', 'ENGINE', 'w_strap', 'G_STRAP', 'BODY', 'G_BATT', 'w_batneg'])
    c.trace('t_sig', 'Start signal: key → inhibitor → solenoid', ['INH24', 'B112', 'SS113'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_50', 'B112', 'w_inh_in', 'INH24', 'w_inh_out', 'w_st50', 'M7'])
    c.trace('t_feed', 'Key feeds into the fuse block', ['IGN3', 'JB2'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_x', 'F2', 'w_15', 'F5', 'w_15i', 'F12', 'w_jb_fb', 'F6'])
    c.mystery = ['M7.contacts', 'M7.solopen', 'INH24.misadj', 'IGN3.dead50', 'JB2.loose', 'G_STRAP.loose', 'G_BATT.corroded', 'BAT1.weak', 'w_st50.open', 'B112.2.corroded', 'G_STC.corroded']
    return c.build()

# ------------------------------------------------------------------ charging
def charging():
    c = Circuit('charging', 'Charging and charge warning lamp', 'Power and engine',
        'The alternator charges the battery through its B+ cable, and the charge lamp in the cluster tells you when it isn\'t charging.',
        states=key5(off=12.6, acc=12.5, on=12.4, crank=10.5, run=13.8), default_state='run', mystery_state='run',
        notes=['Chris\'s car has a Denso-style alternator and "big three" cable upgrades (dashed red). Tick "Owner mods" off to see the factory wiring only.',
               'The Denso plug\'s IG terminal is not drawn: how it is wired on this car is not known yet.'])
    c.add('BAT1', (40, 90), w=90)
    c.add('M7', (520, 60), w=110, pins=['30'])
    c.add('ALT8', (900, 150), w=120, pins=['B', 'L', 'case'])
    c.add('G_ALT', (1080, 700)); c.add('G_BATT', (180, 700)); c.add('G_STRAP', (330, 780))
    c.add('JB2', (200, 380), w=70); c.add('IGN3', (360, 380), w=90, pins=['30', '15I'])
    c.add('F13', (560, 387))
    c.add('CL40', (720, 380), w=110, sides={'-': 'R'})
    W = c.wire
    W('BAT1.neg', 'G_BATT.lug', 'SB', 16, id='w_batneg', src=('B-390-4',))
    W('ENGINE', 'G_STRAP.lug', 'SB', 16, id='w_strap', src=('H-12-29',))
    W('BAT1.pos', 'M7.30', 'R', 25, id='w_bat_st', sch=[[160, 112], [160, 82], [520, 82]], src=('H-12-29',))
    W('M7.30', 'ALT8.B', 'R', 6.0, id='w_st_alt', sch=[[700, 82], [700, 172]], src=('H-12-29',), note='Factory alternator output runs to the starter 30 stud, then to the battery (6.0 R, 10 mm² on some cars).')
    W('ALT8.case', 'G_ALT.lug', 'MET', 50, id='w_altcase', src=('H-12-29',))
    W('ALT8.B', 'BAT1.pos', 'R', 16, id='w_mod_altb', layer='owner_mod', size_conf='estimate', sch=[[860, 172], [860, 30], [145, 30], [145, 112]], src=('OWNER',),
      note='Owner upgrade: heavy cable straight from the alternator B+ to battery +.')
    W('M7.30', 'BAT1.pos', 'R', 25, id='w_mod_st', layer='owner_mod', size_conf='estimate', sch=[[505, 82], [505, 46], [152, 46], [152, 112]], src=('OWNER',))
    W('G_ALT.lug', 'BAT1.neg', 'SB', 16, id='w_mod_altgnd', layer='owner_mod', size_conf='estimate', sch=[[1080, 650], [140, 650], [140, 142]], src=('OWNER',),
      note='Owner upgrade: ground cable from the alternator body to battery −.')
    W('BAT1.pos', 'JB2.in', 'R', 6.0, id='w_bat_jb', sch=[[170, 112], [170, 402]], src=('B-390-10',))
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign', src=('B-390-10',))
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_15i', src=('H-12-29',))
    W('F13.out', 'CL40.+', 'BL-R', 0.75, id='w_f13_cl', src=('H-12-29',), note='Reaches the lamp at cluster connector 32/A.')
    W('CL40.-', 'ALT8.L', 'R', 0.75, id='w_cl_alt', sch=[[860, 402], [860, 202]], src=('H-12-29', 'H-12-33'),
      note='Cluster pin 31/11 to the alternator through connector A (8-pin engine connector, pin 3). Was D+/61 on the Bosch; lands on L of the Denso plug.')
    c.watch = ['ALT8', 'CL40', 'F13']
    c.labels3d = ['BAT1', 'ALT8', 'M7', 'CL40', 'F13', 'G_ALT', 'G_STRAP']
    c.trace('t_out', 'Charging current: alternator → battery', ['ALT8'], ['ALT8', 'w_st_alt', 'M7', 'w_bat_st', 'BAT1', 'w_batneg', 'G_BATT', 'BODY', 'G_STRAP', 'w_strap', 'ENGINE', 'G_ALT', 'w_altcase'])
    c.trace('t_lamp', 'Charge lamp: key → fuse 13 → lamp → alternator L', ['CL40'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_15i', 'F13', 'w_f13_cl', 'CL40', 'w_cl_alt', 'ALT8', 'G_ALT', 'ENGINE'])
    c.mystery = ['ALT8.nocharge', 'ALT8.lowout', 'CL40.bulb', 'F13.blown', 'w_cl_alt.open', 'w_st_alt.open', 'G_ALT.corroded', 'BAT1.weak']
    return c.build()

# ------------------------------------------------------------------ ignition
def ignition():
    c = Circuit('ignition', 'Ignition (EZ-116K)', 'Power and engine',
        'The EZK unit reads the rpm and knock sensors and fires the coil through the power stage. It also sends the rpm signal the LH unit needs to run the pumps and injectors.',
        states=key5(), default_state='crank', mystery_state='crank', sheet=(1240, 920),
        notes=['Sensor signals are pulses or AC; the meter here shows averages. Use the expected values in each test card.',
               'The rpm sensor colours at firewall connector B (BL-Y, R-Y, SB screen) are from Haynes; which colour lands on which EZK pin is from 240turbo.com.'])
    c.add('BAT1', (40, 70), w=90)
    c.add('F212', (200, 77))
    c.add('JB2', (200, 300), w=70); c.add('IGN3', (340, 300), w=90, pins=['30', '15'])
    c.splice('S15', 'Ignition 15 splice', (520, 352), (180, 20, 60))
    c.add('EZK211', (620, 60), w=250, pins=['5', '6', '20', '16', '17', '23', '10', '13', '12', '2'], sides={'20': 'L'})
    c.add('PS216', (960, 330), w=190)
    c.add('COIL4', (960, 520), w=110, sides={'15': 'L', '1': 'L'})
    c.add('RPM_S', (1040, 110), w=110, sides={'a': 'R', 'b': 'R'})
    c.add('KNOCK224', (1040, 220), w=110, sides={'s': 'R', 'g': 'R'})
    c.add('CTS221', (360, 520), w=120, pins=['ezk', 'g'], sides={'ezk': 'R', 'g': 'L'})
    c.add('LH214', (360, 640), w=130, pins=['1'], sides={'1': 'R'})
    c.add('G_MAN2', (590, 760)); c.add('G_MAN3', (1150, 720)); c.add('G_BATT', (170, 760)); c.add('G_STRAP', (260, 800))
    W = c.wire
    W('BAT1.neg', 'G_BATT.lug', 'SB', 16, id='w_batneg'); W('ENGINE', 'G_STRAP.lug', 'SB', 16, id='w_strap')
    W('BAT1.pos', 'F212.in', 'R', 4.0, id='w_bat_f212', src=('B-390-52',))
    W('F212.out', 'EZK211.5', 'R', 1.0, id='w_f212_ezk5', src=('B-390-52', 'T-240'), size_conf='estimate', note='Battery memory feed (+30) through the 25A system fuse.')
    W('BAT1.pos', 'JB2.in', 'R', 6.0, id='w_bat_jb', sch=[[160, 92], [160, 322]])
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign')
    W('IGN3.15', 'S15.j', 'BL', 2.5, id='w_ign15', src=('B-390-50',))
    W('S15.j', 'EZK211.6', 'BL', 0.75, id='w_s15_ezk6', src=('T-240', 'C-LH'), note='Through pin 1 of the white 9-pole connector under the right dash (1989–90).')
    W('S15.j', 'PS216.4', 'BL', 1.0, id='w_s15_ps4', src=('B-390-52',), size_conf='estimate')
    W('S15.j', 'COIL4.15', 'BL', 1.5, id='w_s15_coil', src=('B-390-50',), size_conf='estimate', sch=[[540, 352], [540, 542]])
    W('EZK211.16', 'PS216.5', 'GR', 0.75, id='w_trig', src=('B-390-52', 'T-240'), note='Screened lead; the screen is grounded at power stage pin 3.')
    W('PS216.1', 'COIL4.1', 'R-W', 1.5, id='w_ps_coil', sch=[[1170, 352], [1170, 480], [930, 480], [930, 572]], src=('B-390-52', 'HAYNES'),
      note='Also runs to the cluster as the tach lead (this car has a clock, not a tach).')
    W('PS216.2', 'G_MAN3.lug', 'SB', 1.5, id='w_ps_gnd', src=('B-390-52', 'B-390-4'))
    W('EZK211.20', 'G_MAN2.lug', 'BN', 0.75, id='w_ezk20', src=('B-280-10', 'T-240'), note='BN, same colour as the pin 17 wire: tell them apart by position.')
    W('RPM_S.a', 'EZK211.23', 'R-Y', 0.75, id='w_rpm23', src=('HAYNES', 'T-240'))
    W('RPM_S.b', 'EZK211.10', 'BL-Y', 0.75, id='w_rpm10', src=('HAYNES', 'T-240'))
    W('KNOCK224.s', 'EZK211.13', 'GN', 0.75, id='w_knock', src=('T-240',))
    W('KNOCK224.g', 'EZK211.12', 'SB', 0.75, id='w_knockg', src=('T-240',), note='Screen of the knock sensor lead.')
    W('CTS221.ezk', 'EZK211.2', 'R-BL', 0.75, id='w_cts', src=('T-240', 'B-390-52'))
    W('CTS221.g', 'ENGINE', 'MET', 4, id='w_ctsg', sch=[[340, 542]], note='The sensor body grounds through its thread in the head.')
    W('EZK211.17', 'LH214.1', 'BN', 0.75, id='w_rpmout', src=('B-280-10', 'B-390-52'), note='Rpm signal to the LH unit. Without it: no pump, no injection, no start.')
    c.watch = ['COIL4', 'F212']
    c.labels3d = ['EZK211', 'PS216', 'COIL4', 'RPM_S', 'F212', 'G_MAN2', 'G_MAN3', 'IGN3']
    c.trace('t_coil', 'Coil primary: key → coil → power stage → ground', ['COIL4', 'PS216'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_ign15', 'S15', 'w_s15_coil', 'COIL4', 'w_ps_coil', 'PS216', 'w_ps_gnd', 'G_MAN3', 'ENGINE', 'w_strap', 'G_STRAP', 'BODY', 'G_BATT'])
    c.trace('t_ezk', 'EZK power, ground and trigger', ['EZK211'], ['BAT1', 'w_bat_f212', 'F212', 'w_f212_ezk5', 'EZK211', 'w_s15_ezk6', 'S15', 'w_ezk20', 'G_MAN2', 'w_trig', 'PS216'])
    c.mystery = ['PS216.dead', 'EZK211.dead', 'RPM_S.open', 'G_MAN3.loose', 'G_MAN2.loose', 'F212.blown', 'COIL4.open', 'IGN3.worn15', 'w_trig.open', 'w_s15_ezk6.open']
    return c.build()

# ------------------------------------------------------------------ fuel injection
def injection():
    THR = {'id': 'throttle', 'label': 'Throttle', 'default': 'idle', 'options': [{'id': 'idle', 'label': 'Closed'}, {'id': 'part', 'label': 'Part'}, {'id': 'full', 'label': 'Floored'}]}
    c = Circuit('injection', 'Fuel injection (LH 2.4)', 'Power and engine',
        'The LH unit powers the main relay, reads the air mass meter, coolant sensor, throttle switch and O2 sensor, and pulses all four injectors together.',
        states=key5(), default_state='on', controls=[THR], mystery_state='crank', sheet=(1300, 1180),
        notes=['The fuel pumps on relay 217\'s pump side are in the Fuel pump circuit.',
               'Sensor and pulse signals show as averages here. Use the expected values on each test card.'])
    c.add('BAT1', (40, 60), w=90)
    c.add('F212', (190, 67))
    c.splice('S1', 'Splice after the 25A fuse', (320, 82), (92, 58, 84), src=('B-390-52',))
    c.add('R217', (380, 60), w=110, pins=['3', '1', '4', '6'])
    c.splice('S87', 'Main relay output splice (OR)', (560, 82), (168, -50, 70), src=('B-390-52',))
    c.add('JB2', (190, 320), w=70); c.add('IGN3', (320, 320), w=90, pins=['30', '15', '15I'])
    c.splice('S15', 'Ignition 15 splice', (470, 342), (180, 20, 60))
    L = ['4', '9', '35', '21', '20', '5', '17', '19', '29']; Rr = ['6', '7', '8', '18', '33', '2', '3', '13', '24', '22', '32']
    c.add('LH214', (600, 180), w=280, pins=L + Rr, sides={**{k: 'L' for k in L}, **{k: 'R' for k in Rr}}, step=28)
    c.add('INJ225', (1080, 260), w=120)
    c.add('IAC132', (1080, 370), w=120)
    c.add('AMM215', (1080, 70), w=120, pins=['5', '1', '3', '2', '4'], sides={'5': 'L', '1': 'L', '3': 'L', '2': 'L', '4': 'L'}, step=26)
    c.add('TPS218', (1080, 480), w=120, sides={'18': 'L'})
    c.add('CTS221', (1080, 620), w=120, pins=['lh', 'g'], sides={'lh': 'L', 'g': 'R'})
    c.add('O2_162', (1080, 730), w=120, pins=['s', 'hneg'], sides={'s': 'L', 'hneg': 'L'})
    c.add('CEL110', (1080, 850), w=120, sides={'+': 'L', '-': 'L'})
    c.add('CSI95', (760, 60), w=120, sides={'+': 'L', '-': 'L'})
    c.add('F13', (780, 830))
    c.add('G_MAN1', (480, 980)); c.add('G_MAN2', (600, 990)); c.add('G_BATT', (150, 1010)); c.add('G_STRAP', (300, 1030))
    W = c.wire
    W('BAT1.neg', 'G_BATT.lug', 'SB', 16, id='w_batneg'); W('ENGINE', 'G_STRAP.lug', 'SB', 16, id='w_strap')
    W('BAT1.pos', 'F212.in', 'R', 4.0, id='w_bat_f212', src=('B-390-52',))
    W('F212.out', 'S1.j', 'R', 4.0, id='w_f212_s1', src=('B-390-52',))
    W('S1.j', 'R217.3', 'R', 2.5, id='w_s1_217', src=('B-390-52', 'T-240'))
    W('S1.j', 'LH214.4', 'R', 0.75, id='w_s1_lh4', sch=[[330, 82], [330, 202]], src=('T-240',))
    W('R217.1', 'S87.j', 'OR', 2.5, id='w_87', src=('B-390-52',))
    W('S87.j', 'LH214.9', 'OR', 1.5, id='w_87_lh9', sch=[[560, 230]], src=('B-390-52', 'T-240'))
    W('S87.j', 'INJ225.+', 'OR', 1.0, id='w_87_inj', sch=[[575, 82], [575, 12], [1030, 12], [1030, 282]], src=('B-390-52',))
    W('S87.j', 'IAC132.+', 'OR', 0.75, id='w_87_iac', sch=[[585, 82], [585, 19], [1022, 19], [1022, 392]], src=('B-390-52',))
    W('S87.j', 'AMM215.5', 'OR', 1.5, id='w_87_amm', sch=[[595, 82], [595, 26], [1040, 26], [1040, 92]], src=('B-390-52',))
    W('S87.j', 'CSI95.+', 'OR', 0.75, id='w_87_csi', sch=[[605, 82], [605, 33], [740, 33], [740, 82]], conf='feed to the cold-start injector assumed from relay 87/1 (240turbo)', src=('T-240',))
    W('R217.4', 'LH214.21', 'Y-SB', 0.75, id='w_217_21', sch=[[520, 112], [520, 286]], src=('B-390-52', 'T-240'))
    W('R217.6', 'LH214.20', 'BL-GN', 0.75, id='w_217_20', sch=[[530, 142], [530, 314]], src=('B-390-52', 'T-240'))
    W('BAT1.pos', 'JB2.in', 'R', 6.0, id='w_bat_jb', sch=[[150, 82], [150, 342]])
    W('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign')
    W('IGN3.15', 'S15.j', 'BL', 2.5, id='w_ign15')
    W('S15.j', 'LH214.35', 'BL', 0.75, id='w_15_lh35', sch=[[480, 342], [480, 258]], src=('T-240', 'B-390-50'), note='Through pin 1 of the white 9-pole connector under the right dash.')
    for p, col, sz in (('5', 'SB-BN', 0.75), ('19', 'SB-BN', 0.75), ('29', 'SB', 0.75)):
        W(f'LH214.{p}', 'G_MAN1.lug', col, sz, id=f'w_lh{p}', src=('T-240', 'B-390-4'))
    W('LH214.17', 'G_MAN2.lug', 'SB', 1.5, id='w_lh17', src=('T-240', 'B-390-4'))
    W('INJ225.-', 'LH214.18', 'GN-W', 1.0, id='w_inj', src=('B-390-52', 'T-240'))
    W('IAC132.-', 'LH214.33', 'R-GN', 0.75, id='w_iac', src=('T-240',), note='Bentley 1990 prints GN-R.')
    W('AMM215.3', 'LH214.7', 'R-W', 0.75, id='w_amm7', src=('T-240', 'B-390-52'))
    W('AMM215.2', 'LH214.6', 'GN-Y', 0.75, id='w_amm6', src=('T-240', 'B-390-52'))
    W('AMM215.4', 'LH214.8', 'W', 0.75, id='w_amm8', src=('T-240', 'B-390-52'), note='Burn-off: the module heats the wire clean for a second after shut-off.')
    W('AMM215.1', 'G_MAN1.lug', 'SB-BN', 0.75, id='w_amm1', src=('B-390-52',), conf='colour from Bentley (BN-SB)')
    W('TPS218.2', 'LH214.2', 'Y-W', 0.75, id='w_tps2', src=('T-240',), note='Also runs to EZK pin 7.')
    W('TPS218.3', 'LH214.3', 'BL-W', 0.75, id='w_tps3', src=('T-240',))
    W('TPS218.18', 'G_MAN2.lug', 'SB', 0.75, id='w_tpsg', src=('B-390-4', 'HAYNES'), sch=[[1012, 562], [1012, 960], [600, 960]])
    W('CTS221.lh', 'LH214.13', 'R-BL', 0.75, id='w_cts', src=('T-240',))
    W('CTS221.g', 'ENGINE', 'MET', 4, id='w_ctsg', sch=[[1225, 642]])
    W('O2_162.s', 'LH214.24', 'GN', 0.75, id='w_o2s', src=('T-240',), note='Screened lead.')
    W('O2_162.hneg', 'G_MAN2.lug', 'SB', 1.0, id='w_o2g', src=('B-390-52',), sch=[[1004, 782], [1004, 960], [600, 960]])
    W('CEL110.-', 'LH214.22', 'P-W', 0.75, id='w_cel', src=('T-240', 'B-390-51'))
    W('F13.out', 'CEL110.+', 'BL-R', 0.75, id='w_f13_cel', src=('H-12-33',), conf='cluster feed assumed from fuse 13')
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_f13feed', sch=[[440, 372], [440, 845]], src=('H-12-29',))
    W('CSI95.-', 'LH214.32', 'GR-SB', 0.75, id='w_csi', src=('T-240',), sch=[[730, 112], [730, 160], [910, 160], [910, 482]])
    c.watch = ['R217', 'INJ225', 'IAC132', 'CEL110']
    c.labels3d = ['LH214', 'R217', 'INJ225', 'AMM215', 'TPS218', 'G_MAN1', 'F212', 'IAC132']
    c.trace('t_inj', 'Injectors: relay 87/1 → injectors → LH pin 18', ['INJ225'], ['BAT1', 'w_bat_f212', 'F212', 'S1', 'w_s1_217', 'R217', 'w_87', 'S87', 'w_87_inj', 'INJ225', 'w_inj', 'LH214', 'w_lh17', 'G_MAN2', 'ENGINE'])
    c.trace('t_relay', 'Main relay control (pin 21) and LH power', ['R217', 'LH214'], ['BAT1', 'F212', 'S1', 'w_s1_lh4', 'LH214', 'w_15_lh35', 'S15', 'w_217_21', 'R217', 'w_87_lh9', 'w_lh5', 'G_MAN1', 'ENGINE'])
    c.trace('t_sens', 'Sensors into the LH unit', ['AMM215', 'TPS218', 'CTS221', 'O2_162'], ['AMM215', 'w_amm7', 'w_amm6', 'w_amm8', 'TPS218', 'w_tps2', 'w_tps3', 'CTS221', 'w_cts', 'O2_162', 'w_o2s', 'LH214'])
    c.mystery = ['R217.solder', 'LH214.noinj', 'INJ225.one', 'INJ225.all', 'IAC132.open', 'G_MAN1.loose', 'G_MAN2.loose', 'F212.blown', 'w_87_inj.open', 'w_inj.short', 'AMM215.dead', 'TPS218.stuck']
    return c.build()

ALL = [power_start, charging, ignition, injection]
