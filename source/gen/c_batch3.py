from lib import Circuit
from parts import WIPER, RWIPER, HORN, LIGHTER, PBRAKE, BELT, FUEL, DEFROST, SEATL, SEATR, SEATT, WIN
from c_batch1 import key5
from c_batch2 import base

WASHER = {'id': 'washer', 'label': 'Washer', 'default': 'off', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'Pulled'}]}


def ign(c, pins, at=(330, 240), jb_sch=None):
    c.add('IGN3', at, w=90, pins=['30'] + list(pins))
    c.wire('JB2.out', 'IGN3.30', 'R', 4.0, id='w_jb_ign', src=('B-390-10',), sch=jb_sch)


def strap(c, at=(330, 840)):
    c.add('G_STRAP', at)
    c.wire('ENGINE', 'G_STRAP.lug', 'SB', 16, id='w_strap', src=('H-12-29',), note='Engine to body ground strap.')
    c.engine_bar = True


# ------------------------------------------------------------------ front wipers and washer
def front_wipers():
    c = Circuit('front_wipers', 'Windshield wipers and washer', 'Body',
        'Fuse 2 (ignition X) feeds the wiper stalk and the interval relay. The stalk sends power straight to the motor for low and high speed; on interval, the relay pulses the low-speed wire. The washer pump runs from the stalk.',
        states=key5(), default_state='on', controls=[WIPER, WASHER], mystery_ctl={'wiper': 'low'},
        notes=['The motor\'s park switch, which brings the arms home when switched off, is not drawn.', 'Fuse 2 also feeds the horns.'])
    base(c)
    ign(c, ['X'])
    c.add('F2', (520, 247))
    c.splice('S_F2', 'Fuse 2 output splice (Y)', (650, 262), (172, 60, 58))
    c.add('WSTK77', (760, 140), w=110)
    c.add('IR148', (760, 420), w=110)
    c.add('WM78', (1020, 140), w=120)
    c.add('WP79', (1020, 330), w=120)
    c.add('G_WIPER', (1220, 210)); c.add('G_101', (1220, 400)); c.add('G_CONS', (960, 640))
    W = c.wire
    W('IGN3.X', 'F2.in', 'Y', 4.0, id='w_x_f2', src=('B-390-10', 'B-390-51'))
    W('F2.out', 'S_F2.j', 'Y', 1.5, id='w_f2', src=('B-390-51',))
    W('S_F2.j', 'WSTK77.15', 'Y', 1.5, id='w_s2_stk', src=('B-390-51', 'H-12-36'))
    W('S_F2.j', 'IR148.15', 'Y', 1.5, id='w_s2_ir', src=('B-390-51',))
    W('WSTK77.53', 'WM78.53', 'GN', 1.5, id='w_53', src=('B-390-51', 'H-12-36'))
    W('WSTK77.53b', 'WM78.53b', 'GN', 1.5, id='w_53b', src=('B-390-51', 'H-12-36'), conf='same colour as low speed on the drawing; check the stripe')
    W('WSTK77.I', 'IR148.I', 'R', 1.5, id='w_int', src=('B-390-51',))
    W('IR148.S', 'WM78.53', 'GN', 1.5, id='w_ir_53', src=('B-390-51',), sch=[[900, 442], [990, 442], [990, 162], [1020, 162]], note='Simplified: drawn to the low-speed wire.')
    W('IR148.31', 'G_CONS.lug', 'SB', 0.75, id='w_ir_g', src=('B-390-51', 'B-390-4'), conf='ground point estimated')
    W('WM78.31', 'G_WIPER.lug', 'SB', 1.5, id='w_wm_g', src=('PDF',), note='TSB: this ground lead is a known weak spot.')
    W('WSTK77.W', 'WP79.+', 'BL-Y', 1.5, id='w_wash', src=('B-390-51', 'H-12-36'))
    W('WP79.-', 'G_101.lug', 'SB', 1.5, id='w_wp_g', src=('PDF',))
    c.watch = ['WM78', 'WP79', 'IR148', 'F2']
    c.labels3d = ['WM78', 'WP79', 'IR148', 'WSTK77', 'F2', 'G_WIPER']
    c.trace('t_low', 'Low speed: fuse 2 → stalk → motor → ground', ['WM78', 'WSTK77'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_x_f2', 'F2', 'w_f2', 'S_F2', 'w_s2_stk', 'WSTK77', 'w_53', 'WM78', 'w_wm_g', 'G_WIPER', 'BODY', 'G_BATT'])
    c.trace('t_int', 'Interval: stalk → relay coil; relay pulses the motor', ['IR148'], ['S_F2', 'w_s2_ir', 'IR148', 'w_int', 'WSTK77', 'w_ir_g', 'G_CONS', 'w_ir_53', 'WM78'])
    c.trace('t_wash', 'Washer: stalk → pump → G101', ['WP79'], ['S_F2', 'w_s2_stk', 'WSTK77', 'w_wash', 'WP79', 'w_wp_g', 'G_101'])
    c.mystery = ['F2.blown', 'F2.clip', 'WSTK77.low', 'WM78.open', 'G_WIPER.corroded', 'w_53.open', 'w_s2_stk.open']
    return c.build()


# ------------------------------------------------------------------ rear wiper and washer
def rear_wiper():
    c = Circuit('rear_wiper', 'Tailgate wiper and washer', 'Body',
        'Fuse 1 (ignition X) feeds the dash switch and the rear wiper relay. The switch triggers the relay, which pulses the motor through the harness in the tailgate hinge boot. Wash runs the rear pump from the switch.',
        states=key5(), default_state='on', controls=[RWIPER], mystery_ctl={'rwiper': 'on'},
        notes=['Fuse 1 also feeds the cigar lighter and the radio, so a dead rear wiper plus a dead radio points at fuse 1.', 'Wires in the tailgate hinge boot crack from years of opening and closing.'])
    base(c)
    ign(c, ['X'])
    c.add('F1', (520, 247))
    c.splice('S_F1', 'Fuse 1 output splice (Y-SB)', (650, 262), (172, 60, 60))
    c.add('RWS82', (740, 120), w=110)
    c.add('IR163', (740, 330), w=110)
    c.conn('CTG', 960, [('53', 'Rear wiper feed (BN)', 'BN'), ('31', 'Motor ground (SB)', 'SB')], ys={'53': 352, '31': 480})
    c.add('RWM83', (1060, 330), w=120)
    c.add('RWP84', (1060, 140), w=120)
    c.add('G_TGATE', (1240, 520)); c.add('G_CARGO', (1240, 220)); c.add('G_CONS', (860, 640))
    W = c.wire
    W('IGN3.X', 'F1.in', 'Y', 4.0, id='w_x_f1', src=('B-390-10', 'B-390-50'), note='Drawn straight to fuse 1 for clarity: really the 4.0 Y from switch X into the fuse 2 position, bussed across to fuse 1 inside the block.')
    W('F1.out', 'S_F1.j', 'Y-SB', 1.5, id='w_f1', src=('B-390-52',))
    W('S_F1.j', 'RWS82.15', 'Y-SB', 1.0, id='w_s1_sw', src=('B-390-52', 'PDF'))
    W('S_F1.j', 'IR163.15', 'Y-SB', 1.0, id='w_s1_ir', src=('B-390-52',))
    W('RWS82.I', 'IR163.I', 'Y', 0.75, id='w_req', sch=[[870, 142], [870, 260], [720, 260], [720, 382], [740, 382]], src=('B-390-52',))
    W('IR163.31', 'G_CONS.lug', 'SB', 0.75, id='w_ir_g', src=('B-390-52',), conf='ground point estimated')
    W('IR163.53', 'CTG.53.body', 'BN', 2.5, id='w_53_body', src=('B-390-52',))
    W('CTG.53.gate', 'RWM83.53', 'BN', 2.5, id='w_53_gate', src=('B-390-52', 'HAYNES'))
    W('RWM83.31', 'CTG.31.gate', 'SB', 1.5, id='w_rwm_g', src=('HAYNES',), sch=[[1200, 352], [1200, 480], [960, 480]])
    W('CTG.31.body', 'G_TGATE.lug', 'SB', 1.5, id='w_ctg_g', src=('B-390-4',), conf='where the motor ground lands is not confirmed', sch=[[960, 480], [940, 480], [940, 560], [1240, 560], [1240, 520]])
    W('RWS82.W', 'RWP84.+', 'BL-R', 0.75, id='w_rwash', src=('B-390-52',))
    W('RWP84.-', 'G_CARGO.lug', 'SB', 0.75, id='w_rwp_g', src=('B-390-52',), conf='estimate')
    c.watch = ['RWM83', 'RWP84', 'IR163', 'F1']
    c.labels3d = ['RWM83', 'IR163', 'RWS82', 'CTG', 'F1', 'RWP84']
    c.trace('t_wipe', 'Wipe: fuse 1 → relay → hinge harness → motor', ['RWM83', 'IR163', 'CTG'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_x_f1', 'F1', 'w_f1', 'S_F1', 'w_s1_ir', 'IR163', 'w_53_body', 'CTG', 'w_53_gate', 'RWM83', 'w_rwm_g', 'w_ctg_g', 'G_TGATE', 'BODY', 'G_BATT'])
    c.trace('t_ctrl', 'Request: switch → relay coil → ground', ['RWS82'], ['S_F1', 'w_s1_sw', 'RWS82', 'w_req', 'IR163', 'w_ir_g', 'G_CONS'])
    c.mystery = ['F1.blown', 'IR163.dead', 'IR163.coil', 'RWM83.open', 'w_53_gate.open', 'w_rwm_g.open', 'G_TGATE.corroded']
    return c.build()


# ------------------------------------------------------------------ horns and cigar lighter
def horn_lighter():
    c = Circuit('horn_lighter', 'Horns and cigar lighter', 'Body',
        'Fuse 2 feeds both horns all the time the key is on; the horn pad grounds them through the slip ring in the steering column. Fuse 1 feeds the cigar lighter.',
        states=key5(), default_state='on', controls=[HORN, LIGHTER], mystery_ctl={'horn': 'on'},
        notes=['There is no horn relay on this car: the full horn current runs through the slip ring.', 'Horns only work with the key on (fuse 2 is on ignition X).'])
    base(c)
    ign(c, ['X'])
    c.add('F2', (520, 187)); c.add('F1', (520, 427))
    c.splice('S_F2', 'Fuse 2 horn feed splice (Y)', (660, 202), (40, 0, 55))
    c.add('HORN_L', (740, 100), w=110); c.add('HORN_R', (740, 250), w=110)
    c.splice('SH', 'Horn ground-side splice (SB)', (920, 197), (16, 0, 52), loc='On the horn bracket in front of the radiator, where the two horn ground leads join (estimate).')
    c.add('HSW73', (1000, 175), w=110)
    c.add('CIG74', (740, 420), w=110)
    c.add('G_302', (960, 520))
    W = c.wire
    W('IGN3.X', 'F2.in', 'Y', 4.0, id='w_x_f2', src=('B-390-10',))
    W('IGN3.X', 'F1.in', 'Y', 4.0, id='w_x_f1', src=('B-390-10', 'B-390-50'), note='Drawn straight to fuse 1 for clarity: really the 4.0 Y from switch X into the fuse 2 position, bussed across to fuse 1 inside the block.')
    W('F2.out', 'S_F2.j', 'Y', 1.5, id='w_f2', src=('H-12-34',))
    W('S_F2.j', 'HORN_L.+', 'Y', 1.5, id='w_hl', src=('H-12-34',)); W('S_F2.j', 'HORN_R.+', 'Y', 1.5, id='w_hr', src=('H-12-34',))
    W('HORN_L.-', 'SH.j', 'SB', 1.5, id='w_hl_sw', src=('H-12-34',)); W('HORN_R.-', 'SH.j', 'SB', 1.5, id='w_hr_sw', src=('H-12-34',))
    W('SH.j', 'HSW73.a', 'SB', 1.5, id='w_horn_sw', src=('H-12-34', 'B-390-50'))
    W('HSW73.g', 'BODY', 'MET', 1, id='w_col_g', note='The horn contact grounds through the steering column.')
    W('F1.out', 'CIG74.+', 'Y-SB', 1.5, id='w_cig', src=('B-390-51',))
    W('CIG74.-', 'G_302.lug', 'SB', 1.5, id='w_cig_g', src=('PDF',), conf='ground point estimated')
    c.watch = ['HORN_L', 'HORN_R', 'CIG74', 'F2', 'F1']
    c.labels3d = ['HORN_L', 'HORN_R', 'HSW73', 'CIG74', 'F2', 'F1']
    c.trace('t_horn', 'Horns: fuse 2 → horns → horn pad → column ground', ['HORN_L', 'HORN_R', 'HSW73'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_x_f2', 'F2', 'w_f2', 'S_F2', 'w_hl', 'HORN_L', 'w_hl_sw', 'w_hr', 'HORN_R', 'w_hr_sw', 'SH', 'w_horn_sw', 'HSW73', 'w_col_g', 'BODY', 'G_BATT'])
    c.trace('t_cig', 'Lighter: fuse 1 → element → G302', ['CIG74'], ['IGN3', 'w_x_f1', 'F1', 'w_cig', 'CIG74', 'w_cig_g', 'G_302'])
    c.mystery = ['F2.blown', 'HSW73.ring', 'HORN_L.dead', 'w_horn_sw.open', 'w_f2.open', 'F2.clip']
    return c.build()


# ------------------------------------------------------------------ instruments and warning lamps
def instruments():
    c = Circuit('instruments', 'Gauges, warning lamps and belt reminder', 'Body',
        'Fuse 13 (ignition 15I) feeds the instrument cluster. The fuel and temperature gauges run on 10 V from the voltage stabilizer; each sender grounds its gauge through a resistance. The warning lamps light when their switch grounds them. Fuse 12 feeds the seat-belt reminder relay.',
        states=key5(), default_state='on', controls=[PBRAKE, BELT, FUEL], sheet=(1300, 1110), mystery_ctl={'pbrake': 'off'},
        notes=['The charge warning lamp is in the charging circuit, the high-beam and turn indicators in the lighting circuits.', 'The temperature sender is shown at a fixed warm-engine value (an estimate).'])
    base(c, gb=(180, 860))
    ign(c, ['15I', '15'])
    c.add('F13', (480, 247)); c.add('F12', (480, 547))
    c.splice('S13', 'Cluster feed splice (BL-R)', (600, 262), (190, 30, 95))
    c.add('VS71', (615, 60), w=235)
    c.add('FG69', (900, 60), w=110); c.add('TG70', (900, 150), w=110)
    c.add('FS57', (1080, 60), w=110); c.add('TS58', (1080, 150), w=110)
    c.add('OIL35', (720, 250)); c.add('PBL37', (720, 340)); c.add('BFL38', (720, 430))
    c.add('OPS59', (1000, 250), w=110); c.add('PBS61', (1000, 340), w=110); c.add('BFW62', (1000, 430), w=110)
    c.add('BR94', (620, 560), w=200)
    c.add('BLT45', (900, 640)); c.add('BS65', (900, 540), w=110); c.add('RBL135', (900, 710))
    c.add('G_CARGO', (1250, 120)); c.add('G_CONS', (1100, 760))
    c.add('SPD228', (630, 850), w=230); c.add('SS229', (420, 880), w=100, sides={'a': 'R', 'b': 'R'}); c.add('LH214', (890, 850), w=100, pins=['34'])
    strap(c, (290, 900))
    W = c.wire
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_15i_f13', src=('B-390-10',))
    W('IGN3.15I', 'F12.in', 'BL-Y', 4.0, id='w_15i_f12', src=('B-390-10',), sch=[[440, 262], [440, 562], [480, 562]], note='Shared 15I busbar in the fuse block.')
    W('F13.out', 'S13.j', 'BL-R', 1.5, id='w_f13', src=('B-390-51', 'H-12-33'))
    W('S13.j', 'VS71.in', 'BL-R', 1.0, id='w_vs', src=('H-12-33',))
    W('VS71.g', 'G_CONS.lug', 'SB', 0.75, id='w_vs_g', src=('H-12-33',), sch=[[600, 112], [600, 760], [1100, 760]])
    W('VS71.out', 'FG69.+', 'MET', 0.5, id='w_10v_fg', note='Printed circuit on the back of the cluster.')
    W('VS71.out', 'TG70.+', 'MET', 0.5, id='w_10v_tg', note='Printed circuit on the back of the cluster.')
    W('FG69.-', 'FS57.s', 'GR', 0.75, id='w_fuel', src=('B-390-50', 'H-12-33'))
    W('FS57.g', 'G_CARGO.lug', 'SB', 0.75, id='w_fs_g', src=('B-390-50', 'B-390-4'))
    W('TG70.-', 'TS58.s', 'Y', 0.75, id='w_temp', src=('B-390-50', 'H-12-33'))
    W('TS58.g', 'ENGINE', 'MET', 1, id='w_ts_g', note='The sender grounds through its thread in the cylinder head.')
    for b, s, col, wid in (('OIL35', 'OPS59', 'SB', 'w_oil'), ('PBL37', 'PBS61', 'BN', 'w_pbl'), ('BFL38', 'BFW62', 'GR', 'w_bfl')):
        W('S13.j', f'{b}.+', 'MET', 0.5, id=f'{wid}_feed', note='Cluster feed on the printed circuit.')
        W(f'{b}.-', f'{s}.a', col, 0.75, id=wid, src=('B-390-50', 'H-12-33'))
    W('OPS59.g', 'ENGINE', 'MET', 1, id='w_ops_g', note='Grounds through its thread in the block.')
    W('PBS61.g', 'BODY', 'MET', 1, id='w_pbs_g', note='Grounds through its bracket.')
    W('BFW62.g', 'BODY', 'MET', 1, id='w_bfw_g', note='Grounds through the valve body.')
    W('F12.out', 'BR94.15', 'BL-Y', 1.0, id='w_f12', src=('B-390-52',))
    W('BR94.31', 'G_CONS.lug', 'SB', 0.75, id='w_br_g', src=('B-390-52',))
    W('BR94.8', 'BS65.a', 'BL', 0.75, id='w_belt', src=('B-390-52',), sch=[[600, 612], [600, 690], [870, 690], [870, 562], [900, 562]])
    W('BS65.g', 'BODY', 'MET', 1, id='w_bs_g', note='Grounds through the buckle mounting.')
    W('BR94.L', 'BLT45.+', 'Y', 0.75, id='w_blt', src=('B-390-52',))
    W('BR94.L', 'RBL135.+', 'Y', 0.5, id='w_rbl', src=('REG', 'B-390-52')); W('RBL135.-', 'G_CONS.lug', 'SB', 0.5, id='w_rbl_g', src=('REG',))
    W('BLT45.-', 'G_CONS.lug', 'SB', 0.75, id='w_blt_g', src=('B-390-52',))
    W('S13.j', 'SPD228.+', 'MET', 0.5, id='w_spd_feed', sch=[[590, 262], [590, 872]], note='Cluster feed on the printed circuit.')
    W('SPD228.31', 'G_CONS.lug', 'SB', 0.75, id='w_spd_g', src=('REG',), sch=[[875, 902], [875, 960], [1100, 960]])
    W('SS229.a', 'SPD228.in', 'GN-W', 0.75, id='w_spd_sig', src=('REG',))
    W('SS229.b', 'SPD228.ref', 'SB', 0.75, id='w_spd_ref', src=('REG',))
    W('SPD228.out', 'LH214.34', 'BL-SB', 0.75, id='w_spd_lh', src=('REG',), note='Road-speed signal for the LH unit.')
    c.watch = ['FG69', 'TG70', 'OIL35', 'PBL37', 'BLT45', 'VS71', 'SPD228', 'F13']
    c.labels3d = ['VS71', 'FS57', 'TS58', 'OPS59', 'PBS61', 'BR94', 'F13', 'G_CARGO']
    c.trace('t_fuel', 'Fuel gauge: fuse 13 → stabilizer → gauge → sender → ground', ['FG69', 'FS57', 'VS71'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_15i_f13', 'F13', 'w_f13', 'S13', 'w_vs', 'VS71', 'w_10v_fg', 'FG69', 'w_fuel', 'FS57', 'w_fs_g', 'G_CARGO', 'BODY', 'G_BATT'])
    c.trace('t_temp', 'Temperature gauge: stabilizer → gauge → sender → engine', ['TG70', 'TS58'], ['VS71', 'w_10v_tg', 'TG70', 'w_temp', 'TS58', 'w_ts_g', 'ENGINE', 'w_strap', 'G_STRAP', 'BODY'])
    c.trace('t_oil', 'Oil lamp: cluster feed → lamp → pressure switch → block', ['OIL35', 'OPS59'], ['S13', 'w_oil_feed', 'OIL35', 'w_oil', 'OPS59', 'w_ops_g', 'ENGINE'])
    c.trace('t_belt', 'Belt reminder: fuse 12 → relay → lamp (buckle switch tells the relay)', ['BR94', 'BLT45', 'BS65'], ['IGN3', 'w_15i_f12', 'F12', 'w_f12', 'BR94', 'w_blt', 'BLT45', 'w_blt_g', 'G_CONS', 'w_belt', 'BS65'])
    c.trace('t_spd', 'Speedometer: rear-axle sender → GN-W/SB wires → speedometer → road speed to the LH unit', ['SPD228', 'SS229'], ['S13', 'w_spd_feed', 'SPD228', 'w_spd_sig', 'SS229', 'w_spd_ref', 'w_spd_lh', 'LH214', 'w_spd_g', 'G_CONS'])
    c.mystery = ['F13.blown', 'VS71.open', 'FS57.open', 'OPS59.stuck', 'BFW62.tripped', 'w_fuel.open', 'w_temp.open', 'G_CARGO.corroded', 'OIL35.bulb', 'PBL37.bulb']
    return c.build()


# ------------------------------------------------------------------ rear window defroster
def defroster():
    c = Circuit('defroster', 'Heated rear window', 'Body',
        'Fuse 12 feeds the push button; the button triggers the timer relay, which switches fuse 11 power through the tailgate hinge harness to the heating grid on the glass.',
        states=key5(), default_state='on', controls=[DEFROST], mystery_ctl={'defrost': 'on'},
        notes=['The grid draws about 10 A, which is why it has its own relay.', 'On the screen the button is shown latched on; on the car the relay timer turns it off after about 10 minutes.'])
    base(c)
    ign(c, ['15', '15I'])
    c.add('F11', (520, 247)); c.add('F12', (520, 307))
    c.add('DSW176', (680, 300), w=110)
    c.add('DR175', (860, 230), w=110)
    c.conn('CTG', 1040, [('Y', 'Grid feed (Y)', 'Y')], ys={'Y': 312})
    c.add('GRID88', (1110, 290), w=120)
    c.add('G_TGATE', (1290, 420)); c.add('G_CONS', (1000, 520))
    W = c.wire
    W('IGN3.15', 'F11.in', 'BL', 2.5, id='w_15_f11', src=('B-390-10',))
    W('IGN3.15I', 'F12.in', 'BL-Y', 4.0, id='w_15i_f12', src=('B-390-10',))
    W('F11.out', 'DR175.30', 'BL-SB', 2.5, id='w_f11', src=('B-390-52',))
    W('F12.out', 'DSW176.15', 'BL-Y', 1.0, id='w_f12', src=('B-390-52',))
    W('DSW176.out', 'DR175.86', 'BL', 0.75, id='w_trig', src=('B-390-52',), conf='colour not legible')
    W('DR175.85', 'G_CONS.lug', 'SB', 0.75, id='w_dr_g', src=('B-390-52',))
    W('DR175.87', 'CTG.Y.body', 'Y', 2.5, id='w_87', src=('B-390-52',))
    W('CTG.Y.gate', 'GRID88.+', 'Y', 2.5, id='w_grid', src=('B-390-51', 'H-12-40'))
    W('GRID88.-', 'G_TGATE.lug', 'SB', 1.5, id='w_grid_g', src=('B-390-51', 'B-390-4'))
    c.watch = ['GRID88', 'DR175', 'F11', 'F12']
    c.labels3d = ['GRID88', 'DR175', 'DSW176', 'CTG', 'G_TGATE', 'F11']
    c.trace('t_grid', 'Grid: fuse 11 → timer relay → hinge harness → glass → tailgate ground', ['GRID88', 'DR175', 'CTG'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_15_f11', 'F11', 'w_f11', 'DR175', 'w_87', 'CTG', 'w_grid', 'GRID88', 'w_grid_g', 'G_TGATE', 'BODY', 'G_BATT'])
    c.trace('t_ctrl', 'Button: fuse 12 → switch → relay coil', ['DSW176'], ['IGN3', 'w_15i_f12', 'F12', 'w_f12', 'DSW176', 'w_trig', 'DR175', 'w_dr_g', 'G_CONS'])
    c.mystery = ['F11.blown', 'DR175.dead', 'GRID88.tab', 'GRID88.lines', 'w_grid.open', 'G_TGATE.corroded', 'w_87.open']
    return c.build()


# ------------------------------------------------------------------ heated seats
def heated_seats():
    c = Circuit('heated_seats', 'Heated front seats', 'Body',
        'Fuse 13 (ignition 15I) feeds a switch for each front seat. Each seat has a cushion pad with a built-in thermostat and a backrest pad, grounded under the seat.',
        states=key5(), default_state='on', controls=[SEATL, SEATR, SEATT], mystery_ctl={'seatl': 'on', 'seatt': 'cold'},
        notes=['The thermostat opens when the cushion is warm, so a seat that cycles on and off is normal.', 'Seat wiring runs through a plug under each seat that gets kicked and pulled.'])
    base(c)
    ign(c, ['15I'])
    c.add('F13', (520, 247))
    c.splice('S13', 'Fuse 13 seat feed splice (BL-R)', (650, 262), (225, 0, 35))
    c.add('HSS_L', (740, 160), w=110); c.add('HSS_R', (740, 380), w=110)
    c.add('SEAT_L', (980, 160), w=120); c.add('SEAT_R', (980, 380), w=120)
    c.add('G_SEATL', (1180, 260)); c.add('G_RS', (1180, 480))
    W = c.wire
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_15i_f13', src=('B-390-10',))
    W('F13.out', 'S13.j', 'BL-R', 1.5, id='w_f13', src=('B-390-51',))
    W('S13.j', 'HSS_L.15', 'BL-R', 1.5, id='w_sl', src=('B-390-51', 'PDF')); W('S13.j', 'HSS_R.15', 'BL-R', 1.5, id='w_sr', src=('B-390-51', 'PDF'))
    W('HSS_L.out', 'SEAT_L.+', 'BL-Y', 1.5, id='w_seat_l', src=('B-390-51',)); W('HSS_R.out', 'SEAT_R.+', 'BL-SB', 1.5, id='w_seat_r', src=('B-390-51',))
    W('SEAT_L.-', 'G_SEATL.lug', 'SB', 1.5, id='w_sl_g', src=('B-390-4',))
    W('SEAT_R.-', 'G_RS.lug', 'SB', 1.5, id='w_sr_g', src=('B-390-4',), conf='which floor stud the passenger seat uses is not confirmed')
    c.watch = ['SEAT_L', 'SEAT_R', 'F13']
    c.labels3d = ['SEAT_L', 'SEAT_R', 'HSS_L', 'HSS_R', 'F13', 'G_SEATL']
    c.trace('t_left', 'Driver seat: fuse 13 → switch → pads → floor ground', ['SEAT_L', 'HSS_L'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_15i_f13', 'F13', 'w_f13', 'S13', 'w_sl', 'HSS_L', 'w_seat_l', 'SEAT_L', 'w_sl_g', 'G_SEATL', 'BODY', 'G_BATT'])
    c.trace('t_right', 'Passenger seat', ['SEAT_R', 'HSS_R'], ['S13', 'w_sr', 'HSS_R', 'w_seat_r', 'SEAT_R', 'w_sr_g', 'G_RS'])
    c.mystery = ['SEAT_L.pad', 'SEAT_L.thermo', 'w_seat_l.open', 'G_SEATL.corroded', 'G_SEATL.loose', 'F13.clip']
    return c.build()


# ------------------------------------------------------------------ power windows
def windows():
    c = Circuit('windows', 'Power windows', 'Body',
        'Fuse 10 (always hot) feeds the window relay; fuse 12 (key on) pulls it in. The relay feeds all the window switches, and each switch reverses the polarity on its two motor wires to run the window up or down.',
        states=key5(), default_state='on', controls=[WIN], sheet=(1300, 980), mystery_ctl={'win': 'fl_down'},
        notes=['Only the driver console switches are drawn; the individual door switches on the passenger and rear doors are not.', 'Neither motor wire is a fixed ground: the switch grounds whichever side is not powered.'])
    base(c, gb=(180, 900))
    ign(c, ['15I'])
    c.add('F10', (480, 127)); c.add('F12', (480, 247))
    c.add('WR126', (620, 120), w=110)
    c.splice('SWR', 'Window feed splice (R)', (790, 172), (210, 0, 40))
    c.splice('SG', 'Switch ground splice (SB)', (790, 860), (215, 10, 34))
    rows = (('WS_FL', 'WM_FL'), ('WS_FR', 'WM_FR'), ('WS_RL', 'WM_RL'), ('WS_RR', 'WM_RR'))
    for i, (s, m) in enumerate(rows):
        c.add(s, (880, 60 + i * 200), w=110); c.add(m, (1100, 60 + i * 200), w=120)
    c.add('G_302', (900, 900)); c.add('G_CONS', (620, 400))
    W = c.wire
    W('JB2.out', 'F10.in', 'R', 4.0, id='w_jb_f10', note='Always-hot busbar in the fuse block.', src=('B-390-10',))
    W('IGN3.15I', 'F12.in', 'BL-Y', 4.0, id='w_15i_f12', src=('B-390-10',))
    W('F10.out', 'WR126.30', 'BN', 1.5, id='w_f10', src=('B-390-52', 'H-12-37'))
    W('F12.out', 'WR126.86', 'BL-Y', 1.0, id='w_f12', src=('B-390-52',))
    W('WR126.85', 'G_CONS.lug', 'SB', 0.75, id='w_wr_g', src=('B-390-52',))
    W('WR126.87', 'SWR.j', 'R', 1.5, id='w_87', src=('B-390-52', 'H-12-37'))
    W('SG.j', 'G_302.lug', 'SB', 1.5, id='w_sg', src=('PDF',), conf='ground point estimated')
    for s, m in rows:
        k = s[3:].lower()
        W('SWR.j', f'{s}.in', 'R', 1.5, id=f'w_{k}_in', src=('B-390-52',))
        W(f'{s}.g', 'SG.j', 'SB', 1.0, id=f'w_{k}_g', src=('B-390-52',))
        W(f'{s}.m1', f'{m}.a', 'R', 1.5, id=f'w_{k}_m1', src=('B-390-52', 'H-12-37'), conf='door wire colours simplified')
        W(f'{s}.m2', f'{m}.b', 'SB', 1.5, id=f'w_{k}_m2', src=('B-390-52', 'H-12-37'), conf='door wire colours simplified')
    c.watch = ['WM_FL', 'WM_FR', 'WM_RL', 'WM_RR', 'WR126', 'F10']
    c.labels3d = ['WR126', 'WS_FL', 'WM_FL', 'WM_FR', 'WM_RL', 'WM_RR', 'F10', 'G_302']
    c.trace('t_fl', 'Driver window down: fuse 10 → relay → switch → motor → switch → ground', ['WM_FL', 'WS_FL', 'WR126'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_f10', 'F10', 'w_f10', 'WR126', 'w_87', 'SWR', 'w_fl_in', 'WS_FL', 'w_fl_m2', 'WM_FL', 'w_fl_m1', 'w_fl_g', 'SG', 'w_sg', 'G_302', 'BODY', 'G_BATT'])
    c.trace('t_ctrl', 'Relay coil: key on → fuse 12 → coil → ground', ['WR126'], ['JB2', 'w_jb_ign', 'IGN3', 'w_15i_f12', 'F12', 'w_f12', 'WR126', 'w_wr_g', 'G_CONS'])
    c.mystery = ['F10.blown', 'WR126.dead', 'WS_FL.worn', 'WM_FL.open', 'w_fl_m1.open', 'w_sg.open', 'G_302.corroded', 'w_87.open']
    return c.build()


ALL = [front_wipers, rear_wiper, horn_lighter, instruments, defroster, heated_seats, windows]
