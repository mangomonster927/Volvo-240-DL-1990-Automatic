from lib import Circuit
from parts import FAN, AC, OD
from c_batch1 import key5
from c_batch2 import base
from c_batch3 import ign, strap


# ------------------------------------------------------------------ heater blower and A/C clutch
def blower_ac():
    c = Circuit('blower_ac', 'Heater blower and A/C compressor', 'Climate',
        'Fuse 3 (ignition X) feeds the fan switch; speeds 1 and 2 run the blower through resistors, speed 3 runs it direct. With the A/C button on, fuse 12 power passes the thermostat and the pressure switch to the A/C relay, which engages the compressor clutch. The A/C knob also feeds fan switch pin 5 (W-R wire), so with the A/C on the fan runs at least on speed 1 even with its knob at 0.',
        states=key5(), default_state='run', controls=[FAN, AC], sheet=(1300, 920), mystery_ctl={'fan': '2', 'ac': 'on'}, mystery_state='run',
        notes=['The A/C relay also tells the LH unit to raise the idle (wire R-GR to LH pin 15). That wire is drawn in the injection circuit, not here.', 'If the A/C system is low on refrigerant the pressure switch stays open and the clutch never engages. That is a refrigerant problem, not a wiring one.'])
    base(c, gb=(180, 840))
    ign(c, ['X', '15I'])
    c.add('F3', (520, 247)); c.add('F12', (520, 427))
    c.add('FSW76', (680, 240), w=110)
    c.add('BRES76', (860, 240), w=100)
    c.add('BLW75', (1040, 240), w=120)
    c.add('ACS', (680, 420), w=110)
    c.add('PS223', (860, 420), w=110)
    c.add('ACR129', (1040, 420), w=110, pins=['30', '86', '85', '87'])
    c.add('CLU105', (1040, 620), w=120)
    c.add('G_CONR', (1210, 320)); c.add('G_CONS', (900, 620)); c.add('G_COMP', (1240, 740), tag_left=True)
    strap(c, (330, 880))
    W = c.wire
    W('IGN3.X', 'F3.in', 'Y', 4.0, id='w_x_f3', src=('B-390-10', 'B-390-50'), note='Drawn straight to fuse 3 for clarity: really the 4.0 Y from switch X into the fuse 2 position, bussed across to fuse 3 inside the block.')
    W('IGN3.15I', 'F12.in', 'BL-Y', 4.0, id='w_15i_f12', src=('B-390-10',), sch=[[460, 292], [460, 442], [520, 442]])
    W('F3.out', 'FSW76.in', 'W-SB', 4.0, id='w_f3', src=('B-390-50',))
    W('FSW76.3', 'BLW75.+', 'BL', 1.0, id='w_blw', src=('B-390-50', 'HAYNES'), sch=[[820, 322], [820, 355], [1000, 355], [1000, 262]])
    W('FSW76.1', 'BRES76.1', 'GN', 1.0, id='w_fs1', conf='colour estimated'); W('FSW76.2', 'BRES76.2', 'BL', 1.0, id='w_fs2', conf='colour estimated')
    W('BRES76.out', 'BLW75.+', 'GN', 1.0, id='w_res', src=('B-390-50',))
    W('BLW75.-', 'G_CONR.lug', 'SB', 1.0, id='w_blw_g', src=('B-390-50', 'B-390-4'))
    W('F12.out', 'ACS.in', 'BL-Y', 1.0, id='w_f12_ac', src=('B-390-50',))
    W('F12.out', 'ACR129.30', 'BL-Y', 1.0, id='w_f12_acr', src=('B-390-52',), sch=[[620, 442], [620, 380], [1020, 380], [1020, 442], [1040, 442]])
    W('ACS.lo', 'FSW76.5', 'W-R', 1.0, id='w_aclo', src=('VF_WR', 'BB_ACMS'), conf='route and pin number estimated', note='A/C low-speed override: live whenever the A/C knob is on (key on only, fuse 12).')
    W('ACS.out', 'PS223.a', 'GN', 1.0, id='w_ac_ps', src=('B-390-52',), conf='colour estimated')
    W('PS223.b', 'ACR129.86', 'GN', 1.0, id='w_ps_acr', src=('B-390-52',))
    W('ACR129.85', 'G_CONS.lug', 'SB', 0.75, id='w_acr_g', src=('B-390-52',), conf='ground point estimated')
    W('ACR129.87', 'CLU105.+', 'BL-W', 1.5, id='w_clu', src=('B-390-52',), conf='colour estimated')
    W('CLU105.-', 'G_COMP.lug', 'MET', 1, id='w_clu_g', note='The clutch coil grounds through the compressor body and its bracket.')
    c.watch = ['BLW75', 'CLU105', 'ACR129', 'F3', 'F12']
    c.labels3d = ['BLW75', 'FSW76', 'BRES76', 'CLU105', 'PS223', 'ACR129', 'F3']
    c.trace('t_fan', 'Blower (speed 2): fuse 3 → fan switch → resistor pack → motor → console ground', ['BLW75', 'FSW76', 'BRES76'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_x_f3', 'F3', 'w_f3', 'FSW76', 'w_fs2', 'BRES76', 'w_res', 'BLW75', 'w_blw_g', 'G_CONR', 'BODY', 'G_BATT'])
    c.trace('t_ac', 'A/C: fuse 12 → button and thermostat → pressure switch → relay → clutch', ['CLU105', 'ACS', 'PS223', 'ACR129'], ['IGN3', 'w_15i_f12', 'F12', 'w_f12_ac', 'ACS', 'w_ac_ps', 'PS223', 'w_ps_acr', 'ACR129', 'w_acr_g', 'G_CONS', 'w_f12_acr', 'w_clu', 'CLU105', 'w_clu_g', 'G_COMP', 'ENGINE', 'w_strap', 'G_STRAP'])
    c.trace('t_aclo', 'A/C low-speed override: fuse 12 → A/C knob microswitch → W-R → fan switch pin 5 → speed 1 → resistors → motor', ['ACS', 'FSW76', 'BLW75'], ['IGN3', 'w_15i_f12', 'F12', 'w_f12_ac', 'ACS', 'w_aclo', 'FSW76', 'w_fs1', 'BRES76', 'w_res', 'BLW75', 'w_blw_g', 'G_CONR', 'BODY', 'G_BATT'])
    c.mystery = ['F3.blown', 'BRES76.r', 'BLW75.open', 'G_CONR.corroded', 'PS223.low', 'ACS.thermo', 'w_clu.open', 'w_blw.open']
    return c.build()


# ------------------------------------------------------------------ overdrive
def overdrive():
    c = Circuit('overdrive', 'Overdrive (AW71 transmission)', 'Power and engine',
        'Fuse 11 feeds the overdrive relay. Pressing the O/D button on the gear selector grounds the relay coil; the relay then powers the overdrive solenoid on the transmission (which turns overdrive off) and the O/D OFF lamp.',
        states=key5(), default_state='run', controls=[OD], mystery_ctl={'od': 'off'}, mystery_state='run',
        notes=['Solenoid powered = overdrive locked out. So a broken wire to the solenoid means overdrive is always available and the lamp may still light.', 'Which relay terminal is 87 or 87a is read from the 1990 drawing and is not certain.'])
    base(c, gb=(180, 820))
    ign(c, ['15'])
    c.add('F11', (520, 247))
    c.add('ODR108', (680, 240), w=110)
    c.add('ODB109', (680, 480), w=110)
    c.add('ODS220', (960, 240), w=120)
    c.add('ODL34', (960, 360))
    c.add('G_TRANS', (1160, 700)); c.add('G_CONS', (1160, 460))
    strap(c, (330, 860))
    W = c.wire
    W('IGN3.15', 'F11.in', 'BL', 2.5, id='w_15_f11', src=('B-390-10',))
    W('F11.out', 'ODR108.5', 'BL-SB', 1.5, id='w_f11', src=('B-390-51',))
    W('ODR108.4', 'ODB109.a', 'GR', 0.5, id='w_btn', src=('B-390-51',), sch=[[650, 292], [650, 502], [680, 502]])
    W('ODB109.g', 'BODY', 'MET', 1, id='w_btn_g', note='Grounds through the gear selector.')
    W('ODR108.3', 'ODS220.+', 'W', 1.5, id='w_sol', src=('B-390-51', 'HAYNES'))
    W('ODS220.-', 'G_TRANS.lug', 'MET', 1, id='w_sol_g', note='The solenoid grounds through the transmission case.')
    W('ODR108.L', 'ODL34.+', 'Y-R', 0.75, id='w_lamp', src=('B-390-51', 'H-12-33'))
    W('ODL34.-', 'G_CONS.lug', 'SB', 0.75, id='w_lamp_g', src=('H-12-33',), conf='ground point estimated')
    c.watch = ['ODS220', 'ODL34', 'ODR108', 'F11']
    c.labels3d = ['ODR108', 'ODB109', 'ODS220', 'ODL34', 'F11', 'G_TRANS']
    c.trace('t_sol', 'Overdrive off: fuse 11 → relay → solenoid → transmission case', ['ODS220', 'ODR108'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_15_f11', 'F11', 'w_f11', 'ODR108', 'w_sol', 'ODS220', 'w_sol_g', 'G_TRANS', 'ENGINE', 'w_strap', 'G_STRAP', 'BODY', 'G_BATT'])
    c.trace('t_btn', 'Button: relay coil → button → ground', ['ODB109'], ['F11', 'w_f11', 'ODR108', 'w_btn', 'ODB109', 'w_btn_g', 'BODY'])
    c.mystery = ['F11.blown', 'w_sol.open', 'w_btn.open', 'w_lamp.open', 'ODL34.bulb', 'F11.clip']
    return c.build()


# ------------------------------------------------------------------ radio
def radio():
    c = Circuit('radio', 'Radio and speakers', 'Body',
        'Fuse 1 (ignition X) powers the radio; fuse 8 (always hot) keeps its memory. The radio drives four speakers.',
        states=key5(), default_state='acc', mystery_state='acc',
        notes=['Speaker wires carry audio, not DC, so meter readings on them mean little. Here they are drawn as simple resistances.', 'Whether the radio is still the original Volvo unit is car check 7. An aftermarket radio may be wired differently.'])
    base(c)
    ign(c, ['X'])
    c.add('F1', (520, 247)); c.add('F8', (520, 127))
    c.add('RAD178', (680, 120), w=210)
    for i, s in enumerate(('SPK_FL', 'SPK_FR', 'SPK_RL', 'SPK_RR')): c.add(s, (1000, 80 + i * 110), w=110)
    c.splice('SRET', 'Speaker return (drawn to the radio ground)', (1180, 300), (190, 0, 70))
    c.add('G_302', (840, 520))
    W = c.wire
    W('IGN3.X', 'F1.in', 'Y', 4.0, id='w_x_f1', src=('B-390-10', 'B-390-50'), note='Drawn straight to fuse 1 for clarity: really the 4.0 Y from switch X into the fuse 2 position, bussed across to fuse 1 inside the block.')
    W('JB2.out', 'F8.in', 'R', 4.0, id='w_jb_f8', note='Always-hot busbar in the fuse block.', src=('B-390-10',))
    W('F1.out', 'RAD178.acc', 'Y-SB', 1.5, id='w_acc', src=('B-390-52',))
    W('F8.out', 'RAD178.mem', 'GN', 0.75, id='w_mem', src=('B-390-52',))
    W('RAD178.g', 'G_302.lug', 'SB', 1.0, id='w_rad_g', src=('B-390-52',), conf='ground point estimated')
    for k, col in (('fl', 'Y-W'), ('fr', 'GR-Y'), ('rl', 'W'), ('rr', 'GR')):
        W(f'RAD178.{k}', f'SPK_{k.upper()}.+', col, 0.75, id=f'w_{k}', src=('B-390-52',), conf=None if k in ('fl', 'fr') else 'colour estimated')
        W(f'SPK_{k.upper()}.-', 'SRET.j', 'SB', 0.75, id=f'w_{k}_ret', conf='simplified: each speaker has its own return wire to the radio')
    W('SRET.j', 'G_302.lug', 'SB', 0.75, id='w_ret', conf='simplified for the simulator; not a real ground', sch=[[1240, 300], [1240, 520], [840, 520]])
    c.watch = ['RAD178', 'SPK_FL', 'SPK_RL', 'F1', 'F8']
    c.labels3d = ['RAD178', 'SPK_FL', 'SPK_FR', 'SPK_RL', 'SPK_RR', 'F1']
    c.trace('t_pwr', 'Power: fuse 1 → radio → ground', ['RAD178'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_x_f1', 'F1', 'w_acc', 'RAD178', 'w_rad_g', 'G_302', 'BODY', 'G_BATT'])
    c.trace('t_mem', 'Memory: fuse 8 → radio', ['RAD178'], ['JB2', 'w_jb_f8', 'F8', 'w_mem', 'RAD178'])
    c.mystery = ['F1.blown', 'w_acc.open', 'w_rad_g.open', 'G_302.corroded', 'w_mem.open', 'F8.blown']
    return c.build()


# ------------------------------------------------------------------ SRS (airbag) warning lamp
def srs():
    c = Circuit('srs', 'Airbag (SRS) warning lamp', 'Body',
        'The SRS unit under the driver seat gets power from ignition X. At key-on it lights the SRS lamp in the cluster for a self-check, then turns it off if the system is OK. It keeps checking the airbag loop (unit → contact reel → airbag → back): if the loop resistance is too high (code 5) or too low (code 4) it keeps the lamp on.',
        states=key5(), default_state='on', mystery_state='on',
        warning='Do not probe anything in the airbag circuit with a meter or test lamp: a test current can fire the airbag. Disconnect the battery and wait at least 10 minutes before touching any SRS connector. The airbag-loop faults here only show what the SRS unit sees; on the car, read the flash code instead of measuring.',
        notes=['On screen the lamp stays on with the key on (the self-check) and goes out once the engine runs. On the car it goes out after a few seconds when the system is OK.', 'A lamp that stays on is a fault the SRS unit has stored. Read the flash code (Volvo Owners Club FAQ): code 5 = loop resistance too high (connector, contact reel or airbag), code 4 = too low. Clearing the code without fixing the cause brings it straight back.'])
    base(c)
    ign(c, ['X', '15I'])
    c.add('F13', (520, 307))
    c.add('SRSL44', (680, 300), w=110)
    c.add('SRS161', (830, 140), w=190)
    c.add('REEL159', (1080, 140), w=110); c.add('BAG160', (1080, 260), w=110)
    c.add('SPU165', (860, 420), w=110)
    c.add('G_SEATL', (1060, 520)); c.add('G_CONS', (680, 520))
    W = c.wire
    W('IGN3.X', 'SRS161.5', 'Y-SB', 1.5, id='w_srs', src=('B-390-52', 'REG'), note='Drawn from ignition X; the fuse it passes through is not shown on the 1990 drawing.')
    W('IGN3.15I', 'F13.in', 'BL-Y', 4.0, id='w_15i_f13', src=('B-390-10',))
    W('F13.out', 'SRSL44.+', 'BL-R', 1.0, id='w_f13', src=('B-390-51',))
    W('SRSL44.-', 'SRS161.3', 'BN-SB', 0.75, id='w_lamp', src=('B-390-52', 'REG'))
    W('SRS161.g', 'G_SEATL.lug', 'SB', 1.5, id='w_srs_g', src=('B-390-52',), conf='ground point estimated')
    W('SRS161.1', 'G_CONS.lug', 'GN', 0.75, id='w_srs1', conf='function of pin 1 not confirmed', src=('B-390-52',))
    W('SRS161.sq', 'REEL159.a', 'Y', 0.75, id='w_sq1', src=('B-390-52', 'HAYNES'), note='Yellow SRS harness. Do not probe.')
    W('REEL159.b', 'BAG160.a', 'Y', 0.75, id='w_sq2', src=('HAYNES',), note='Do not probe.')
    W('BAG160.b', 'SRS161.sqr', 'Y', 0.75, id='w_sq3', conf='simplified: the squib return really runs back through a second track in the reel', note='Do not probe.')
    W('SRS161.5', 'SPU165.a', 'Y-SB', 0.75, id='w_spu', conf='estimate', src=('REG',), sch=[[810, 162], [810, 442], [860, 442]])
    W('SPU165.b', 'G_SEATL.lug', 'SB', 0.75, id='w_spu_g', conf='estimate')
    for w in c.wires:
        if w['id'] in ('w_sq1', 'w_sq2', 'w_sq3', 'w_spu', 'w_srs'): w['no_faults'] = True
    c.watch = ['SRSL44', 'SRS161', 'F13']
    c.labels3d = ['SRS161', 'SRSL44', 'REEL159', 'BAG160', 'G_SEATL', 'F13']
    c.trace('t_lamp', 'Lamp: fuse 13 → lamp → SRS unit pin 3 → unit ground', ['SRSL44', 'SRS161'], ['BAT1', 'w_bat_jb', 'JB2', 'w_jb_ign', 'IGN3', 'w_15i_f13', 'F13', 'w_f13', 'SRSL44', 'w_lamp', 'SRS161', 'w_srs_g', 'G_SEATL', 'BODY', 'G_BATT'])
    c.trace('t_pwr', 'Unit power: ignition X → SRS unit', ['SRS161'], ['IGN3', 'w_srs', 'SRS161'])
    c.trace('t_loop', 'Airbag loop the unit checks: SRS unit → contact reel → airbag → back to the unit', ['REEL159', 'BAG160'], ['SRS161', 'w_sq1', 'REEL159', 'w_sq2', 'BAG160', 'w_sq3'])
    c.mystery = ['SRSL44.bulb', 'F13.blown', 'w_f13.open', 'w_lamp.open', 'G_SEATL.loose', 'REEL159.open', 'REEL159.conn']
    return c.build()


ALL = [blower_ac, overdrive, radio, srs]
