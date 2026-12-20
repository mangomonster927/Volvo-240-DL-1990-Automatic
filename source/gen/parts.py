"""Shared parts library: every part once, with its location, pins, behaviour, faults and tests.
Circuits pick parts from here, so a part reads the same in every circuit it appears in."""
from lib import P, T, fuse, ground, lamp, motor, LAMP_FAULT, MOTOR_FAULT

# ======================================================== power distribution
P('BAT1', 'battery', 'Battery', 'Battery', 'Engine bay, front left (driver side)', (55, 44, 72),
  [('pos', '+', 'Battery positive', 'R'), ('neg', '−', 'Battery negative', 'R')], vnum='1',
  internal=[{'type': 'source', 'id': 'cell', 'pos': 'pos', 'neg': 'neg', 'rint': 0.015}],
  faults=[{'id': 'weak', 'label': 'Weak battery (10.5 V rested)', 'effect': {'element': 'cell', 'emf_scale': 0.85}}],
  tests=[T('rest', 'Resting voltage', 'Key off, engine off for an hour. Meter across the battery posts.', 'Full 12.7 V · half 12.3 V · flat 11.6 V (CHARM B3)', 'BAT1.pos', 'BAT1.neg', 'off', ('C-CHG',)),
         T('crankv', 'Voltage while cranking', 'Meter across the posts while someone cranks for up to 10 s.', 'Stays at 9.5 V or more (CHARM B5). Under 9 V and slow = battery, cables or solenoid contacts.', 'BAT1.pos', 'BAT1.neg', 'crank', ('C-CHG', 'HAYNES')),
         T('drain', 'Parasitic drain', 'Everything off, doors shut. Meter on the 10 A range in series with the − cable.', 'Under about 0.05 A. The clock alone draws about 5 mA (CHARM B2).', src=('C-CHG',))],
  sources=['PDF', 'B-390-4', 'C-CHG'])

P('JB2', 'junction', 'Junction box', 'Junction box', 'Front left inner fender next to the battery (probably the slim black box behind the step relay)', (84, 64, 84),
  [('in', 'in', '6.0 R from battery +', 'L'), ('out', 'out', 'Studs: 4.0 R to ignition switch 30, 4.0 R to the fuse block, 1.0 R to the delay relay', 'R')], vnum='2',
  internal=[{'type': 'resistor', 'id': 'bus', 'a': 'in', 'b': 'out', 'ohms': 0.002}],
  faults=[{'id': 'loose', 'label': 'Loose or corroded junction box stud', 'effect': {'element': 'bus', 'ohms_add': 0.5}}],
  tests=[T('v', 'Feed on both studs', 'Cover off. Red on each stud, black on body.', 'Battery voltage', 'JB2.out', 'BODY', 'off', ('B-390-10',))],
  sources=['B-390-10', 'B-390-50', 'OWNER'], w=70)

P('IGN3', 'switch', 'Ignition switch', 'Ignition switch', 'Behind the steering column shroud', (188, 34, 79),
  [('30', '30', 'Battery feed (4.0 R from the junction box)', 'L'), ('X', 'X', 'Load-relief circuit, live at I and II, off while cranking (4.0 Y)', 'R'),
   ('15', '15', 'Run and start (2.5 BL): LH 35, EZK 6, coil, power stage, fuse 5', 'R'), ('15I', '15I', 'Run only (4.0 BL-Y): fuses 12 and 13', 'R'), ('50', '50', 'Start (1.5 P) to the starter via the inhibitor', 'R')],
  vnum='3', part='Volvo 9447805 (1990–93)',
  internal=[{'type': 'switch', 'id': 'x', 'a': '30', 'b': 'X', 'ohms': 0.01, 'states': ['acc', 'on', 'run'], 'label': 'X'},
            {'type': 'switch', 'id': 's15', 'a': '30', 'b': '15', 'ohms': 0.01, 'states': ['on', 'crank', 'run', 'prime'], 'label': '15'},
            {'type': 'switch', 'id': 's15i', 'a': '30', 'b': '15I', 'ohms': 0.01, 'states': ['on', 'run', 'prime'], 'label': '15I'},
            {'type': 'switch', 'id': 's50', 'a': '30', 'b': '50', 'ohms': 0.02, 'states': ['crank'], 'label': '50'}],
  faults=[{'id': 'worn15', 'label': 'Worn contacts on 15 (intermittent stalling)', 'effect': {'element': 's15', 'ohms_add': 0.8}},
          {'id': 'dead50', 'label': 'Start contact (50) worn out', 'effect': {'element': 's50', 'open': True}}],
  tests=[T('t50', 'Terminal 50 while cranking', 'Back-probe the P wire at the switch plug while someone turns the key to start.', 'Battery voltage (about 10 V while cranking).', 'IGN3.50', 'BODY', 'crank', ('H-12-29',)),
         T('t15', 'Terminal 15 key on', 'Back-probe the BL wire, key on.', 'Battery voltage, also while cranking.', 'IGN3.15', 'BODY', 'on', ('B-390-10',))],
  notes='Key positions (Bentley 390-10, 1990 on): I = X · II = X, 15I, 15 · III (start) = 15, 50. X and 15I drop out while cranking.',
  sources=['B-390-10', 'B-390-50', 'T-240'], w=90)

fuse(1, 8, 'cigar lighter, rear wiper, radio', 'ignition X (key at I or II)', '1.5 Y-SB + 1.0 Y-SB', 0)
fuse(2, 16, 'windshield wipers and washer, horns', 'ignition X, 4.0 Y', '1.5 Y ×3', 0)
fuse(3, 16, 'heater blower', 'ignition X (estimate)', '4.0 W-SB to the fan switch', 0)
fuse(4, 8, 'tank pump, O2 sensor heater', 'pump output of main relay 217 (Y-R)', 'Y-R', 0)
fuse(5, 16, 'turn signals, reverse lights', 'ignition 15 (BL)', '1.5 BL ×3', 0)
fuse(6, 16, 'not used on 1990 US cars', 'always hot, 2.5 R from the junction box', '—', 0)
fuse(7, 8, 'brake lights', 'always hot', '1.5 GN-R', 0)
fuse(8, 8, 'interior and cargo lights, clock, glove box light, radio memory', 'always hot', 'GN', 0)
fuse(9, 8, 'hazard flashers', 'always hot', '1.5 GN-W (CHARM: W-GN)', 0)
fuse(10, 16, 'power windows', 'always hot', '1.5 BN to the window relay', 0)
fuse(11, 16, 'overdrive, heated rear window', 'ignition 15 (run and start)', '2.5 BL-SB + 1.5 BL-SB', 0)
fuse(12, 8, 'window relay, A/C relay, seat-belt warning, defroster switch', 'ignition 15I', '1.0 BL-Y', 0)
fuse(13, 16, 'instruments and warning lamps, heated seats, turn signals', 'ignition 15I, 4.0 BL-Y', '1.5 BL-R ×2', 0)
fuse(14, 8, 'spare', '—', '1.5 BL-W', 0)
fuse(15, 8, 'left parking and tail lights, license plate lights', 'light switch 58 (W)', 'W', 0)
fuse(16, 8, 'right parking and tail lights, instrument lighting', 'light switch 58', 'GR', 0)

P('F212', 'fuse', 'In-line fuse 25A (fuel and ignition system)', '25A in-line fuse', 'Left inner fender, engine bay, near the battery (red holder)', (70, 64, 82),
  [('in', 'in', 'From battery + (4.0 R)', 'L'), ('out', 'out', 'To main relay 217, LH pin 4, EZK pin 5', 'R')], vnum='212',
  internal=[{'type': 'fuse', 'id': 'elem', 'a': 'in', 'b': 'out', 'rating_a': 25, 'ohms': 0.004}],
  faults=[{'id': 'blown', 'label': 'Fuse blown', 'effect': {'element': 'elem', 'open': True}},
          {'id': 'clip', 'label': 'Corroded holder', 'effect': {'element': 'elem', 'ohms_add': 1.2}}],
  tests=[T('both', 'Both sides', 'Key off. Meter from each end of the fuse to body.', 'Battery voltage on both. Check this first in any no-start.', 'F212.out', 'BODY', 'off', ('C-PINS',))],
  sources=['B-390-52', 'B-280-11', 'PDF'], rating_a=25)

# ======================================================== grounds
ground('G_BATT', 'Battery ground to body', 'Left front wheelhousing, next to the battery', (70, 58.5, 66))
ground('G_STRAP', 'Engine ground strap', 'Between the engine and the body, left side (exact spot not confirmed)', (110, 42, 56), conf='estimate')
ground('G_MAN1', 'Intake manifold ground stud 1', 'Intake manifold, stud 1 of 3 (LH control unit, air mass meter, coolant sensor)', (118, 22, 78), base='ENGINE', src=('B-390-4', 'HAYNES'),
       notes='Haynes calls this area ground point D. First place to check for LH or EZK faults (Bentley 280-11).')
ground('G_MAN2', 'Intake manifold ground stud 2', 'Intake manifold, stud 2 of 3 (EZK unit, O2 heater, throttle switch)', (124, 22, 78), base='ENGINE', src=('B-390-4', 'HAYNES'))
ground('G_MAN3', 'Intake manifold ground stud 3', 'Intake manifold, stud 3 of 3 (ignition power stage)', (130, 22, 78), base='ENGINE', src=('B-390-4',))
ground('G_RELAYL', 'Left relay-panel grounds', 'Left inner fender, the two studs at the ends of the relay row', (72, 66, 80), src=('B-390-4',))
ground('G_WHR', 'Right front wheelhousing ground', 'Right front inner wheelhousing', (60, -66, 78), src=('B-390-4',))
ground('G_CONS', 'Floor ground left of the gear lever', 'Passenger compartment floor, left of the gear lever, under the dash harness', (205, 12, 30), src=('B-390-4',),
       notes='Headlight relay, bulb-failure sensor, wiper relay, instruments, flasher, defroster, tailgate wiper switch, radio, window switches, horn, cigar lighter, speedometer all ground here.')
ground('G_CONR', 'Console right-support grounds', 'Centre console, right-side support (2 points)', (205, -14, 34), src=('B-390-4',),
       notes='A/C relay, window relay, overdrive relay and the heater blower motor.')
ground('G_FW', 'Firewall ground (engine side)', 'Engine side of the bulkhead', (148, 0, 88), src=('B-390-4',))
ground('G_SEATL', 'Ground beneath the left front seat', 'Floor beneath the driver seat', (240, 40, 28), src=('B-390-4',))
ground('G_RS', 'Ground under the rear seat', 'Floor beneath the rear seat cushion', (300, 20, 28), src=('B-390-4',))
ground('G_CARGO', 'Cargo floor ground', 'Cargo floor, wagon (5-door)', (425, 45, 49), src=('B-390-4',))
ground('G_TAILL', 'Tail-light ground, left', 'Cargo area side panel by the left tail light', (470, 70, 70), src=('B-390-4',))
ground('G_TAILR', 'Tail-light ground, right', 'Cargo area side panel by the right tail light', (470, -70, 70), src=('B-390-4',))
ground('G_TGATE', 'Tailgate ground', 'Inside the tailgate', (482, 0, 115), src=('B-390-4',))
ground('G_ALT', 'Alternator case to engine', 'Alternator mounting bolts and bracket', (95, -30, 55), base='ENGINE', src=('H-12-29',))
ground('G_STC', 'Starter case to engine', 'Starter mounting bolts on the bellhousing', (150, -22, 42), base='ENGINE', src=('H-12-29',))
ground('G_WIPER', 'Wiper motor ground', 'Wiper motor mounting, right side of the firewall (G123)', (145, -40, 96), src=('PDF',))

# ======================================================== starting
P('M7', 'load', 'Starter motor with solenoid', 'Starter', 'Lower right of the engine, bolted to the transmission bellhousing', (150, -25, 45),
  [('30', '30', 'Battery cable (25 mm² R)', 'L'), ('50', '50', 'Solenoid trigger (1.5 BL-Y from the inhibitor)', 'L'), ('case', 'case', 'Case, grounds through the engine', 'R')],
  vnum='7', icon='motor', active='motor', part='Bosch SR437X (owner fitted)', conf='documented', size3=14,
  internal=[{'type': 'coil', 'id': 'sol', 'a': '50', 'b': 'case', 'ohms': 1.1, 'pull_in_v': 7.0},
            {'type': 'contact', 'id': 'main', 'a': '30', 'b': 'm', 'coil': 'sol', 'ohms': 0.004, 'label': 'Solenoid contacts'},
            {'type': 'load', 'id': 'motor', 'a': 'm', 'b': 'case', 'ohms': 0.065, 'min_run_v': 6}],
  faults=[{'id': 'contacts', 'label': 'Burnt solenoid contacts (click, no crank)', 'effect': {'element': 'main', 'ohms_add': 0.5}},
          {'id': 'solopen', 'label': 'Solenoid winding open (nothing happens)', 'effect': {'element': 'sol', 'open': True}},
          {'id': 'brushes', 'label': 'Worn brushes / dead spot on the commutator', 'effect': {'element': 'motor', 'open': True}}],
  tests=[T('v50', 'Voltage at terminal 50 while cranking', 'Back-probe the small BL-Y wire at the solenoid while someone cranks.', 'Within about 1.5 V of battery voltage. The Bosch solenoid pulls in at about 8 V.', 'M7.50', 'BODY', 'crank', ('C-CHG',)),
         T('v30', 'Voltage drop, battery + to terminal 30', 'Red on battery +, black on the big starter stud, while cranking.', 'Under 0.5 V. More = cable or terminal problem (or fit the owner-mod cable).', 'BAT1.pos', 'M7.30', 'crank', ('C-VDROP',))],
  notes='Owner fitted a remanufactured Bosch SR437X (0 986 013 607). Wiring matches the factory starter.', sources=['H-12-29', 'B-390-50', 'OWNER', 'C-CHG'], w=110)

P('INH24', 'switch', 'Start inhibitor and reverse-light switch (automatic)', 'Start inhibitor', 'At the gear selector, under the shift lever cover', (232, 4, 42),
  [('in', 'a', 'Start signal in (1.5 P)', 'L'), ('out', 'b', 'Back to the bridge connector and starter (1.5 BL-Y)', 'R'),
   ('rin', 'R in', 'Reverse-light feed from fuse 5 (1.5 BL)', 'L'), ('rout', 'R out', 'To the reverse lights (1.0 SB)', 'R')], vnum='24',
  internal=[{'type': 'switch', 'id': 'pn', 'a': 'in', 'b': 'out', 'ohms': 0.02, 'when': {'gear': ['P', 'N']}, 'label': 'P/N'},
            {'type': 'switch', 'id': 'rev', 'a': 'rin', 'b': 'rout', 'ohms': 0.02, 'when': {'gear': ['R']}, 'label': 'R'}],
  faults=[{'id': 'misadj', 'label': 'Out of adjustment (no crank in P, sometimes works in N)', 'effect': {'element': 'pn', 'open': True}},
          {'id': 'revdead', 'label': 'Reverse contact worn', 'effect': {'element': 'rev', 'open': True}}],
  tests=[T('pn', 'Crank in N if it will not crank in P', 'Move the selector to N and try again, or wiggle the lever in P.', 'If it cranks in N only, adjust or replace the switch (two bolts under the shift cover).', src=('HAYNES',)),
         T('out', 'Switch output while cranking', 'Back-probe the return BL-Y wire at the switch, selector in P, key at start.', 'Battery voltage.', 'INH24.out', 'BODY', 'crank', ('H-12-29',))],
  sources=['H-12-29', 'HAYNES', 'B-390-50'], w=100)

P('B112', 'connector', 'Bridge connector (start circuit)', 'Bridge connector 112', 'Engine bay, in the harness near the left side of the firewall (estimate)', (146, 46, 76), [], vnum='112', conf='estimate',
  sides=['dash', 'engine'], sources=['B-390-50', 'H-12-29'])
P('SS113', 'load', 'Starter service socket', 'Service socket', 'Rear of the engine bay on the firewall (for a remote start button)', (148, -20, 86),
  [('a', '1', 'Start signal (1.0 P)', 'L')], vnum='113', icon='sensor', conf='estimate',
  internal=[{'type': 'resistor', 'id': 'open', 'a': 'a', 'b': 'a', 'ohms': 1e6}],
  tests=[T('remote', 'Crank from the engine bay', 'A remote starter button between this socket and battery + cranks the engine (selector in P).', 'Engine cranks. Handy for compression and timing checks.', src=('H-12-29',))],
  sources=['B-390-50', 'H-12-29'], w=110)

# ======================================================== charging
P('ALT8', 'alternator', 'Alternator (Denso-style, owner fitted)', 'Alternator', 'Front right of the engine, belt driven', (95, -36, 60),
  [('B', 'B+', 'Output stud to battery +', 'L'), ('L', 'L', 'Warning-lamp terminal (takes the Bosch D+/61 wire)', 'L'), ('IG', 'IG', 'Switched + sense (estimate; Denso plug)', 'L'), ('case', 'case', 'Case, grounded through the bracket', 'R')],
  vnum='8', conf='documented', part='Denso-style, about 100 A (owner, unconfirmed)',
  internal=[{'type': 'source', 'id': 'gen', 'pos': 'B', 'neg': 'case', 'rint': 0.06, 'emf': 14.3, 'states': ['run']},
            {'type': 'load', 'id': 'ldrv', 'a': 'L', 'b': 'case', 'ohms': 8, 'states': ['acc', 'on', 'crank'], 'note': 'Regulator grounds L while not charging, lighting the lamp'},
            {'type': 'load', 'id': 'igs', 'a': 'IG', 'b': 'case', 'ohms': 2000}],
  faults=[{'id': 'nocharge', 'label': 'Not charging (regulator, brushes or belt)', 'effect': [{'element': 'gen', 'open': True}, {'element': 'ldrv', 'stuck': True}]},
          {'id': 'lowout', 'label': 'Weak output (one diode open)', 'effect': {'element': 'gen', 'emf_scale': 0.9}}],
  tests=[T('b6', 'Charging voltage at 2000 rpm', 'Engine at 2000 rpm, loads off. Meter across the battery posts.', '13.5–14.5 V (CHARM B6). Over 15 V = regulator.', 'BAT1.pos', 'BAT1.neg', 'run', ('C-CHG',)),
         T('b8p', 'Voltage drop on the + side', 'At 2000 rpm with headlights and blower on: red on alternator B+, black on battery +.', 'Under 0.3 V (0.4 V max under load).', 'ALT8.B', 'BAT1.pos', 'run', ('C-CHG', 'C-VDROP')),
         T('b8n', 'Voltage drop on the − side', 'Same load: red on the alternator case, black on battery −.', 'Under 0.1 V.', 'ALT8.case', 'BAT1.neg', 'run', ('C-CHG', 'C-VDROP'))],
  notes='The Bosch alternator and capacitor 120 drawn in the manuals are replaced by a Denso-style unit with a B+ stud and a small plug (usually IG, L, S). CHARM\'s Bosch brush and D+/DF tests do not apply. The plug pin-out is not confirmed yet.',
  sources=['OWNER', 'H-12-29', 'C-CHG', 'INV'], w=120)

P('CL40', 'load', 'Charge warning lamp (in the cluster)', 'Charge lamp', 'Instrument cluster, warning-lamp row', (190, 32, 95),
  [('+', '32/A', 'Feed from fuse 13 (BL-R)', 'L'), ('-', '31/11', 'To alternator L (R)', 'R')], vnum='40', icon='lamp', size3=1.5,
  internal=lamp(2), faults=LAMP_FAULT,
  tests=[T('on', 'Lamp at key on', 'Key on, engine off.', 'Lamp lit. Not lit = bulb, fuse 13, the R wire, or the alternator not grounding L (CHARM symptom 2).', src=('C-CHG',)),
         T('run', 'Lamp with engine running', 'Start the engine.', 'Lamp goes out. Glowing or flickering = belt, regulator or voltage drop (CHARM symptoms 4–5).', src=('C-CHG',))],
  notes='TSB 28-202: a diode kit at cluster connector 31 position 11 fixes a constantly flashing EZK diagnostic LED caused by the alternator field.',
  sources=['H-12-29', 'H-12-33', 'C-CHG', 'C-LH'], w=110)

P('CE8', 'connector', 'Engine harness 8-pin connector', '8-pin engine connector', 'Left side of the engine bay, near the firewall', (140, 50, 78),
  [], sides=['dash', 'engine'], conf='estimate', sources=['INV'])

# ======================================================== ignition (EZ-116K)
P('EZK211', 'module', 'EZ-116K ignition control unit', 'EZK unit', 'Below the glove box, behind the trim panel (right side)', (172, -50, 50),
  [('5', '5', 'Battery +30 memory (from the 25A fuse)', 'L'), ('6', '6', 'Ignition +15 power', 'L'), ('20', '20', 'Signal ground (BN, intake manifold)', 'L'),
   ('16', '16', 'Trigger out to power stage pin 5', 'R'), ('17', '17', 'Rpm signal out to LH pin 1 (BN)', 'R'), ('23', '23', 'Rpm sensor signal', 'R'), ('10', '10', 'Rpm sensor return', 'R'),
   ('13', '13', 'Knock sensor signal', 'R'), ('12', '12', 'Knock sensor ground', 'R'), ('2', '2', 'Coolant temperature', 'R'), ('7', '7', 'Throttle idle contact', 'R'),
   ('8', '8', 'Load signal from LH 25', 'R'), ('4', '4', 'Knock enrichment to LH 28 (BN-W)', 'R'), ('1', '1', 'Diagnostic socket 6', 'R')],
  vnum='211',
  internal=[{'type': 'resistor', 'id': 'g20', 'a': '20', 'b': 'gnd', 'ohms': 0.01},
            {'type': 'load', 'id': 'keepalive', 'a': '5', 'b': 'gnd', 'ohms': 500},
            {'type': 'load', 'id': 'ignsense', 'a': '6', 'b': 'gnd', 'ohms': 300},
            {'type': 'resistor', 'id': 'trigpull', 'a': '16', 'b': 'gnd', 'ohms': 10000},
            {'type': 'coil', 'id': 'rpmdet', 'a': '6', 'b': '23', 'ohms': 1000, 'pull_in_v': 3, 'note': 'Stands in for the EZK seeing rpm-sensor pulses: needs the sensor circuit intact'},
            {'type': 'contact', 'id': 'rpmok', 'a': '6', 'b': 'n1', 'coil': 'rpmdet', 'ohms': 0.01},
            {'type': 'logic_switch', 'id': 'drv16', 'a': 'n1', 'b': '16', 'ohms': 1500, 'states': ['crank', 'run'], 'needs': {'supply': '6', 'gnd': 'gnd', 'min_v': 8},
             'note': 'Stands in for the trigger pulses: only present when the engine turns'},
            {'type': 'logic_switch', 'id': 'drv17', 'a': 'n1', 'b': '17', 'ohms': 1000, 'states': ['crank', 'run'], 'needs': {'supply': 'n1', 'gnd': 'gnd', 'min_v': 8},
             'note': 'Stands in for the rpm pulses to the LH unit: only present when the engine turns and the rpm sensor circuit is intact'},
            {'type': 'load', 'id': 'rpmout', 'a': '17', 'b': 'gnd', 'ohms': 5000}, {'type': 'load', 'id': 'pin23', 'a': '23', 'b': 'gnd', 'ohms': 20000},
            {'type': 'resistor', 'id': 'r10', 'a': '10', 'b': 'gnd', 'ohms': 1}, {'type': 'resistor', 'id': 'r12', 'a': '12', 'b': 'gnd', 'ohms': 1},
            {'type': 'load', 'id': 'pin13', 'a': '13', 'b': 'gnd', 'ohms': 100000}, {'type': 'load', 'id': 'pin2', 'a': '2', 'b': 'gnd', 'ohms': 10000},
            {'type': 'load', 'id': 'pin7', 'a': '7', 'b': '6', 'ohms': 10000}, {'type': 'load', 'id': 'pin8', 'a': '8', 'b': 'gnd', 'ohms': 20000},
            {'type': 'load', 'id': 'pin4', 'a': '4', 'b': 'gnd', 'ohms': 20000}, {'type': 'load', 'id': 'pin1', 'a': '1', 'b': '6', 'ohms': 2000}],
  faults=[{'id': 'dead', 'label': 'Unit dead (no trigger to the power stage)', 'effect': {'element': 'drv16', 'open': True}}],
  tests=[T('p5', 'Pin 5, key off', 'Unplug or back-probe. Pin 5 to pin 20, key off.', 'Battery voltage (30 feed through the 25A fuse).', 'EZK211.5', 'EZK211.20', 'off', ('C-LH',)),
         T('p6', 'Pin 6, key on and cranking', 'Pin 6 to pin 20.', 'Battery voltage, also while cranking.', 'EZK211.6', 'EZK211.20', 'crank', ('C-LH',)),
         T('p16', 'Pin 16 while cranking', 'Pin 16 to pin 20 while cranking.', 'At least 250 mV (pulsing). Zero = unit or rpm sensor.', 'EZK211.16', 'EZK211.20', 'crank', ('C-LH',)),
         T('p20', 'Ground pin 20', 'Ohmmeter, key off, pin 20 to bare metal.', 'About 0 Ω. Check this before anything else (CHARM P4).', src=('C-PINS',)),
         T('codes', 'Read codes on socket 6', 'Diagnostic unit behind the left strut tower: lead in socket 6, key on, press 1 s, count flashes.', '1-1-1 = no codes. Write down every code before clearing.', src=('C-PINS',))],
  notes='Pin 17 wire is BN on the Bentley 1990 diagram (Haynes Fig. 6.12e draws Y-GR, probably a 1991–93 drawing). Pin 20 ground is also BN: tell them apart by position. Pin 4 BN-W to LH 28 is treated as live.',
  sources=['B-280-10', 'B-390-52', 'C-PINS', 'C-LH', 'H-5-7'], w=150)

P('PS216', 'module', 'Ignition power stage (amplifier)', 'Power stage', 'Left front fender, behind the headlight', (40, 62, 78),
  [('4', '4', '+15 feed (BL)', 'L'), ('5', '5', 'Trigger from EZK pin 16 (GR)', 'L'), ('2', '2', 'Ground (SB) to manifold stud 3', 'L'), ('1', '1', 'Switches coil terminal 1 (R-W)', 'R')],
  vnum='216',
  internal=[{'type': 'load', 'id': 'self', 'a': '4', 'b': '2', 'ohms': 400},
            {'type': 'logic_switch', 'id': 'drive', 'a': '1', 'b': '2', 'ohms': 1.6, 'states': ['crank', 'run'], 'needs': {'supply': '4', 'ign': '5', 'gnd': '2', 'min_v': 0.2},
             'note': 'Averages the switching: roughly half the coil current'},
            {'type': 'load', 'id': 'trigin', 'a': '5', 'b': '2', 'ohms': 4700}],
  faults=[{'id': 'dead', 'label': 'Power stage failed (no spark)', 'effect': {'element': 'drive', 'open': True}}],
  tests=[T('p2', 'Pin 2 ground', 'Plug off. Ohmmeter pin 2 (harness) to ground.', '0 Ω (manifold ground).', src=('C-LH',)),
         T('p4', 'Pin 4 key on', 'Key on. Pin 4 to ground.', 'Battery voltage.', 'PS216.4', 'BODY', 'on', ('C-LH',)),
         T('p5', 'Pin 5 key on', 'Key on, engine stopped. Pin 5 to ground.', 'About 0.1 V; pulses while cranking.', 'PS216.5', 'BODY', 'on', ('C-LH',))],
  sources=['B-390-52', 'C-LH', 'HAYNES'], w=120)

P('COIL4', 'load', 'Ignition coil', 'Coil', 'Front of the left strut tower', (104, 56, 86),
  [('15', '15', '+15 feed (BL)', 'L'), ('1', '1', 'To the power stage (R-W), also the tach lead', 'L')], vnum='4', icon='solenoid', active='prim',
  internal=[{'type': 'load', 'id': 'prim', 'a': '15', 'b': '1', 'ohms': 0.8, 'min_run_v': 2}],
  faults=[{'id': 'open', 'label': 'Primary winding open', 'effect': {'element': 'prim', 'open': True}}],
  tests=[T('prim', 'Primary resistance', 'Key off, coil wires off. Ohmmeter across 15 and 1.', '0.6–1.0 Ω (Haynes).', src=('HAYNES',)),
         T('sec', 'Secondary resistance', 'Ohmmeter from 15 (or 1) to the centre HT tower.', '6.5–8.5 kΩ (Haynes).', src=('HAYNES',)),
         T('f15', 'Feed key on', 'Key on. Coil 15 to ground.', 'Battery voltage.', 'COIL4.15', 'BODY', 'on', ('C-LH',))],
  notes='No ballast resistor on this system.', sources=['B-390-50', 'HAYNES'], w=110)

P('RPM_S', 'load', 'Rpm (impulse) sensor', 'Rpm sensor', 'Rear of the engine block, reading the flywheel teeth', (150, 18, 46),
  [('a', '+', 'Signal to EZK 23', 'L'), ('b', '−', 'Return to EZK 10', 'L')], icon='sensor', conf='estimate',
  internal=[{'type': 'resistor', 'id': 'coil', 'a': 'a', 'b': 'b', 'ohms': 1100}],
  faults=[{'id': 'open', 'label': 'Sensor open (no start, no pump)', 'effect': {'element': 'coil', 'open': True}}],
  tests=[T('ohm', 'Resistance', 'Unplug at the firewall connector. Ohmmeter across the sensor side.', '950–1,250 Ω (Haynes).', src=('HAYNES',)),
         T('ac', 'Signal while cranking', 'AC volts across EZK 23 and 10 while cranking.', 'About 1.6–2.3 V AC at idle (less while cranking).', src=('C-PINS',))],
  sources=['C-PINS', 'HAYNES', 'H-5-7'], w=110)

P('KNOCK224', 'load', 'Knock sensor', 'Knock sensor', 'Engine block, under the no. 2 intake runner', (115, 20, 60),
  [('s', 'sig', 'Signal (screened)', 'L'), ('g', 'gnd', 'Ground', 'L')], vnum='224', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'pz', 'a': 's', 'b': 'g', 'ohms': 500000}],
  tests=[T('torque', 'Mounting torque', 'The sensor works by contact with the block.', 'Tighten to 20 N·m (15 ft-lb). A loose sensor sets code 1-4-3.', src=('EST',))],
  sources=['B-390-52', 'C-PINS'], w=110)

P('CTS221', 'load', 'Coolant temperature sensor (dual, for both control units)', 'Coolant sensor', 'Left side of the cylinder head, below the no. 3 intake port', (120, 22, 70),
  [('lh', 'LH', 'To LH pin 13 (BL-R)', 'L'), ('ezk', 'EZK', 'To EZK pin 2 (BL-R)', 'L'), ('g', 'gnd', 'Ground', 'L')], vnum='221', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'ntc1', 'a': 'lh', 'b': 'g', 'ohms': 330}, {'type': 'resistor', 'id': 'ntc2', 'a': 'ezk', 'b': 'g', 'ohms': 330}],
  faults=[{'id': 'open', 'label': 'Sensor or plug open (hard cold start, code 1-2-3)', 'effect': {'element': 'ntc1', 'open': True}}],
  tests=[T('ohm', 'Resistance vs temperature', 'Unplug, ohmmeter across the LH side.', '−10 °C 8.3–10.6 kΩ · 0 °C 5.8–6 kΩ · 40 °C 1.05–1.2 kΩ · 80 °C 290–364 Ω.', src=('C-LH',))],
  sources=['B-390-52', 'C-LH'], w=120)

P('DIAG131', 'load', 'Diagnostic unit (sockets 1–6)', 'Diagnostic unit', 'Behind the left strut tower', (130, 58, 84),
  [('2', 's2', 'Socket 2: LH 2.4 (pin 12)', 'L'), ('6', 's6', 'Socket 6: EZK (pin 1)', 'L'), ('p', '+', 'Supply', 'L'), ('g', 'gnd', 'Ground', 'L')], vnum='131', icon='sensor',
  internal=[{'type': 'load', 'id': 'led', 'a': 'p', 'b': 'g', 'ohms': 3000}],
  tests=[T('read', 'Read codes', 'Lead in socket 2 (fuel) or 6 (ignition). Key on, press the button 1 s, count the LED flashes in three groups.', '1-1-1 = no codes. Clear only after all codes are shown.', src=('C-PINS',))],
  sources=['B-390-52', 'C-PINS'], w=110)

P('SPARK', 'load', 'Distributor, HT leads and spark plugs', 'Distributor and plugs', 'Distributor at the left front of the engine; plugs in the head', (100, 22, 84),
  [('ht', 'HT', 'High tension from the coil', 'L')], vnum='5', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'ht', 'a': 'ht', 'b': 'ht', 'ohms': 1}],
  tests=[T('spark', 'Spark test', 'Test plug in a lead, clipped to the block. Crank.', 'Bright blue spark. Firing order 1-3-4-2. Timing 12° ± 2° BTDC at 750 rpm (check only).', src=('C-LH',))],
  notes='The distributor only distributes: no weights, no Hall switch. Timing comes from the EZK unit.', sources=['B-390-50', 'C-LH'], w=130)

# ======================================================== LH 2.4 fuel injection
LHP = {
 '1': 'Rpm signal from EZK 17', '2': 'Throttle idle contact', '3': 'Throttle full-load contact', '4': 'Battery +30 memory', '5': 'Signal ground',
 '6': 'Air mass meter ground', '7': 'Air mass meter signal', '8': 'Air mass meter burn-off', '9': 'Power from main relay 87/1', '12': 'Diagnostic socket 2',
 '13': 'Coolant temperature', '14': 'A/C compressor running', '15': 'A/C switch on', '17': 'Power ground', '18': 'Injector driver (all 4)',
 '19': 'Ground', '20': 'Pump relay control', '21': 'Main relay control', '22': 'CHECK ENGINE lamp', '24': 'O2 sensor signal', '25': 'Load signal to EZK 8',
 '28': 'Knock enrichment from EZK 4', '29': 'Signal ground', '30': 'Start signal / park-neutral', '32': 'Cold-start injector', '33': 'Idle air valve',
 '34': 'Speed signal', '35': 'Ignition +15'}
P('LH214', 'module', 'LH 2.4 fuel injection control unit', 'LH control unit', 'Behind the right (passenger) kick panel', (170, -66, 42),
  [(k, k, v, 'L' if k in ('4', '9', '35', '5', '17', '19', '29', '6') else 'R') for k, v in LHP.items()], vnum='214',
  internal=[{'type': 'resistor', 'id': 'g5', 'a': '5', 'b': 'gnd', 'ohms': 0.01}, {'type': 'resistor', 'id': 'g17', 'a': '17', 'b': 'gnd', 'ohms': 0.01},
            {'type': 'resistor', 'id': 'g19', 'a': '19', 'b': 'gnd', 'ohms': 0.01}, {'type': 'resistor', 'id': 'g29', 'a': '29', 'b': 'gnd', 'ohms': 0.01},
            {'type': 'resistor', 'id': 'g6', 'a': '6', 'b': 'gnd', 'ohms': 0.05},
            {'type': 'load', 'id': 'keepalive', 'a': '4', 'b': 'gnd', 'ohms': 400}, {'type': 'load', 'id': 'ignsense', 'a': '35', 'b': 'gnd', 'ohms': 1000},
            {'type': 'logic_switch', 'id': 'inj', 'a': '18', 'b': 'gnd', 'ohms': 16, 'states': ['crank', 'run'], 'needs': {'supply': '9', 'ign': '35', 'gnd': 'gnd', 'min_v': 8, 'sig': ['1', 3, ['crank', 'run']]},
             'note': 'Averages the injector pulses (about 4 % duty at idle)'},
            {'type': 'logic_switch', 'id': 'iac', 'a': '33', 'b': 'gnd', 'ohms': 9, 'states': ['on', 'crank', 'run'], 'needs': {'supply': '9', 'ign': '35', 'gnd': 'gnd', 'min_v': 8}},
            {'type': 'load', 'id': 'csi', 'a': '32', 'b': 'gnd', 'ohms': 1e6},
            {'type': 'load', 'id': 'p2', 'a': '2', 'b': '9', 'ohms': 10000}, {'type': 'load', 'id': 'p3', 'a': '3', 'b': '9', 'ohms': 10000},
            {'type': 'load', 'id': 'p7', 'a': '7', 'b': 'gnd', 'ohms': 20000}, {'type': 'load', 'id': 'p8', 'a': '8', 'b': 'gnd', 'ohms': 20000},
            {'type': 'load', 'id': 'p13', 'a': '13', 'b': '9', 'ohms': 4700}, {'type': 'load', 'id': 'p24', 'a': '24', 'b': 'gnd', 'ohms': 100000},
            {'type': 'load', 'id': 'p25', 'a': '25', 'b': 'gnd', 'ohms': 20000}, {'type': 'load', 'id': 'p28', 'a': '28', 'b': 'gnd', 'ohms': 20000},
            {'type': 'load', 'id': 'p30', 'a': '30', 'b': 'gnd', 'ohms': 5000}, {'type': 'load', 'id': 'p34', 'a': '34', 'b': 'gnd', 'ohms': 20000},
            {'type': 'load', 'id': 'p1', 'a': '1', 'b': 'gnd', 'ohms': 20000}, {'type': 'load', 'id': 'p12', 'a': '12', 'b': '9', 'ohms': 3000},
            {'type': 'load', 'id': 'p14', 'a': '14', 'b': 'gnd', 'ohms': 3}, {'type': 'load', 'id': 'p15', 'a': '15', 'b': 'gnd', 'ohms': 35},
            {'type': 'logic_switch', 'id': 'cel', 'a': '22', 'b': 'gnd', 'ohms': 5, 'states': ['on', 'prime'], 'needs': {'supply': '9', 'ign': '35', 'gnd': 'gnd', 'min_v': 8},
             'note': 'Bulb check at key on; goes out once running with no lamp-type codes'},
            {'type': 'logic_switch', 'id': 'drvMain', 'a': '21', 'b': 'gnd', 'ohms': 8, 'states': ['prime', 'on', 'crank', 'run'], 'needs': {'supply': '4', 'ign': '35', 'gnd': 'gnd', 'min_v': 8}},
            {'type': 'logic_switch', 'id': 'drvPump', 'a': '20', 'b': 'gnd', 'ohms': 7, 'states': ['prime', 'crank', 'run'], 'needs': {'supply': '9', 'ign': '35', 'gnd': 'gnd', 'min_v': 8, 'sig': ['1', 3, ['crank', 'run']]},
             'note': 'Primes the pump for a moment at key on; after that it needs the rpm signal on pin 1 (from EZK 17), so a dead rpm sensor stops the pump'}],
  faults=[{'id': 'noinj', 'label': 'Not pulsing the injectors', 'effect': {'element': 'inj', 'open': True}},
          {'id': 'dead', 'label': 'Module dead (no relay control)', 'effect': {'element': 'drvMain', 'open': True}}],
  tests=[T('p9', 'Pin 9 key on', 'Back-probe the plug from the side. Pin 9 to pin 5, key on.', 'Battery voltage (main relay output).', 'LH214.9', 'LH214.5', 'on', ('C-PINS',)),
         T('p35', 'Pin 35 key on', 'Pin 35 to pin 5.', 'Battery voltage.', 'LH214.35', 'LH214.5', 'on', ('C-PINS',)),
         T('p18', 'Injector driver pin 18, key on', 'Pin 18 to pin 17, key on, engine stopped.', 'Battery voltage (the injectors pull it up). Idling: 250–350 mV average.', 'LH214.18', 'LH214.17', 'on', ('C-PINS',)),
         T('inj', 'All four injectors from the plug', 'Key off, plug off. Ohmmeter pin 9 to pin 18.', '4 Ω (four 16 Ω in parallel). 5.3 Ω = one open, 8 Ω = two, 16 Ω = three.', src=('C-LH',)),
         T('codes', 'Read codes on socket 2', 'Diagnostic unit behind the left strut tower: lead in socket 2, key on, press 1 s.', '1-1-1 = no codes. Only 1-1-2, 1-1-3, 1-2-1, 1-2-3, 2-1-2 and 2-2-1 light the CHECK ENGINE lamp.', src=('C-PINS', 'HAYNES'))],
  notes='Probe the plug from the side, never the terminal faces. Pin 1 is top right of the plug face, 18 top left, 19 bottom right, 35 bottom left.',
  sources=['C-PINS', 'T-240', 'B-390-52', 'H-4A-25'], w=150)

P('R217', 'relay', 'Main relay (fuel system relay)', 'Main relay', 'Right side under the dash, just above the LH control unit', (168, -60, 64),
  [('3', '30', 'Battery feed from the 25A fuse (2.5 R)', 'L'), ('1', '87/1', 'Main output (2.5 OR): LH pin 9, injectors, idle valve, air mass meter', 'R'),
   ('5', '87/2', 'Pump output (2.5 Y-R)', 'R'), ('4', '86/1', 'Main coil, grounded by LH pin 21 (Y-SB)', 'R'), ('6', '85', 'Pump coil, grounded by LH pin 20 (BL-GN)', 'R')],
  vnum='217', part='Volvo 3523608 (dual relay)',
  internal=[{'type': 'coil', 'id': 'coilMain', 'a': '3', 'b': '4', 'ohms': 80, 'pull_in_v': 6.5},
            {'type': 'contact', 'id': 'contMain', 'a': '3', 'b': '1', 'coil': 'coilMain', 'ohms': 0.01, 'label': 'Main'},
            {'type': 'coil', 'id': 'coilPump', 'a': '1', 'b': '6', 'ohms': 80, 'pull_in_v': 6.5},
            {'type': 'contact', 'id': 'contPump', 'a': '3', 'b': '5', 'coil': 'coilPump', 'ohms': 0.01, 'label': 'Pump'}],
  faults=[{'id': 'solder', 'label': 'Cracked solder joints (relay dead)', 'effect': {'element': 'coilMain', 'open': True},
           'note': 'The classic 240/740 fault: solder joints crack and it stops working, often only when hot or on bumps.'}],
  tests=[T('bridge', 'Bridge 30 to 87/2', 'Pull the relay. Jumper socket 30 to 87/2 with a fused (15 A) jumper.', 'Both pumps run.', src=('C-LH',)),
         T('tap', 'Tap test', 'Engine idling. Tap the relay with a screwdriver handle.', 'No stumble. If it dies, resolder or replace the relay.')],
  sources=['B-390-52', 'B-390-3', 'T-240', 'C-PINS'], w=110)

P('INJ225', 'load', 'Fuel injectors ×4 (shown as one)', 'Injectors ×4', 'Intake manifold, one per cylinder', (124, 26, 84),
  [('+', 'feed', 'Feed from relay 87/1 (1.0 OR)', 'L'), ('-', 'drv', 'To LH pin 18 (1.0 GN-W)', 'L')], vnum='225', icon='solenoid', active='inj',
  internal=[{'type': 'load', 'id': 'inj', 'a': '+', 'b': '-', 'ohms': 4.0, 'min_run_v': 0.15}],
  faults=[{'id': 'one', 'label': 'One injector open (runs on 3)', 'effect': {'element': 'inj', 'ohms': 5.33}}, {'id': 'all', 'label': 'Common feed broken (no injection)', 'effect': {'element': 'inj', 'open': True}}],
  tests=[T('feed', 'Feed at an injector, key on', 'Key on. Back-probe the OR wire at any injector.', 'Battery voltage. Missing = main relay 217 (CHARM HA2/HC).', 'INJ225.+', 'BODY', 'on', ('C-LH',)),
         T('pulse', 'Pulses while cranking', 'Meter across one injector\'s terminals while cranking.', '200–700 mV average (200–400 warm, 400–900 cold).', 'INJ225.+', 'INJ225.-', 'crank', ('C-LH', 'C-PINS')),
         T('ohm', 'Each injector', 'Plug off, ohmmeter across the injector.', '16 Ω each.', src=('C-LH',))],
  notes='The four injectors are wired in parallel and all fire together from LH pin 18. They are drawn as one part: 4 Ω total.', sources=['B-390-52', 'C-LH'], w=120)

P('IAC132', 'load', 'Idle air control valve', 'Idle valve', 'Under the throttle body', (122, 30, 76),
  [('+', '+', 'Feed from relay 87/1 (OR)', 'L'), ('-', 'drv', 'To LH pin 33 (GN-R)', 'L')], vnum='132', icon='solenoid', active='coil',
  internal=[{'type': 'load', 'id': 'coil', 'a': '+', 'b': '-', 'ohms': 8, 'min_run_v': 4}],
  faults=[{'id': 'open', 'label': 'Valve winding open (idle hunts or stalls)', 'effect': {'element': 'coil', 'open': True}}],
  tests=[T('ohm', 'Resistance', 'Plug off, ohmmeter across pins 1–2.', 'About 8 Ω.', src=('C-LH',)),
         T('duty', 'Pin 33 at idle', 'Back-probe LH pin 33 to pin 5, idling.', '7.5–9.5 V average (about 42 % duty).', src=('C-PINS',))],
  sources=['B-390-52', 'C-LH', 'C-PINS'], w=110)

P('AMM215', 'load', 'Air mass meter (hot wire)', 'Air mass meter', 'Between the air cleaner and the throttle body', (62, 32, 86),
  [('5', '5', 'Supply from relay 87/1 (1.5 OR)', 'L'), ('3', '3', 'Signal to LH 7', 'R'), ('2', '2', 'Ground to LH 6', 'R'), ('4', '4', 'Burn-off from LH 8', 'R'), ('1', '1', 'Ground', 'L')], vnum='215', icon='sensor', active='heat',
  internal=[{'type': 'load', 'id': 'heat', 'a': '5', 'b': '1', 'ohms': 40, 'min_run_v': 8}, {'type': 'resistor', 'id': 'sig', 'a': '5', 'b': '3', 'ohms': 40000},
            {'type': 'resistor', 'id': 'sg', 'a': '3', 'b': '2', 'ohms': 5000}],
  faults=[{'id': 'dead', 'label': 'Meter failed (code 1-2-1, limp mode)', 'effect': {'element': 'sig', 'open': True}}],
  tests=[T('r23', 'Resistance 2–3', 'Plug off. Ohmmeter across meter pins 2 and 3.', '2.5–4.0 Ω (CHARM).', src=('C-LH',)),
         T('p7', 'Signal at LH pin 7', 'Back-probe LH 7 to 5.', 'About 1.4 V key on, about 2.3 V idling.', src=('C-PINS',))],
  sources=['B-390-52', 'C-LH', 'C-PINS'], w=110)

P('TPS218', 'switch', 'Throttle switch (idle and full-load contacts)', 'Throttle switch', 'End of the throttle shaft, on the throttle body', (118, 34, 88),
  [('2', '2', 'Idle contact to LH 2 and EZK 7 (BL-W)', 'L'), ('3', '3', 'Full-load contact to LH 3 (Y-W)', 'L'), ('18', '18', 'Common ground', 'R')], vnum='218',
  internal=[{'type': 'switch', 'id': 'idle', 'a': '2', 'b': '18', 'ohms': 0.5, 'when': {'throttle': ['idle']}, 'label': 'Idle'},
            {'type': 'switch', 'id': 'full', 'a': '3', 'b': '18', 'ohms': 0.5, 'when': {'throttle': ['full']}, 'label': 'Full'}],
  faults=[{'id': 'stuck', 'label': 'Idle contact never closes (idle too high)', 'effect': {'element': 'idle', 'open': True}}],
  tests=[T('idle', 'Idle contact click', 'Key on. Open the throttle slowly from closed.', 'A click just off idle. LH pin 2 is low at idle, over 10 V off idle.', 'LH214.2', 'LH214.5', 'on', ('C-PINS', 'C-LH')),
         T('unplug', 'No-start check', 'With no injector pulses but a good spark: unplug the switch and crank.', 'If it starts, replace the switch (CHARM HA4).', src=('C-LH',))],
  sources=['B-390-52', 'C-LH'], w=110)

P('CSI95', 'load', 'Cold-start injector (check if fitted)', 'Cold-start injector', 'Intake manifold near the throttle body (if fitted)', (126, 26, 90),
  [('+', '+', 'Feed', 'L'), ('-', '−', 'To LH pin 32 (W-SB)', 'L')], vnum='95', icon='solenoid', active='coil', conf='estimate',
  internal=[{'type': 'load', 'id': 'coil', 'a': '+', 'b': '-', 'ohms': 4, 'min_run_v': 6}],
  tests=[T('look', 'Is it there?', 'Look for a small injector with a 2-pin plug and its own fuel line on the intake manifold.', 'All three manuals draw it for LH 2.4; Chris has not seen one yet.', src=('REG',))],
  notes='Only grounds below about −16 °C (LH pin 32).', sources=['B-390-52', 'REG'], w=120)

P('O2_162', 'load', 'Heated oxygen sensor', 'O2 sensor', 'Exhaust pipe near the catalytic converter; connector on the firewall', (138, -24, 42),
  [('hpos', 'H+', 'Heater feed from fuse 4 (Y-R)', 'L'), ('hneg', 'H−', 'Heater ground (SB)', 'L'), ('s', 'sig', 'Signal to LH 24 (GN)', 'R')], vnum='162', icon='heater', active='heater',
  internal=[{'type': 'load', 'id': 'heater', 'a': 'hpos', 'b': 'hneg', 'ohms': 13, 'states': ['prime', 'on', 'crank', 'run'], 'min_run_v': 6}, {'type': 'resistor', 'id': 'cell', 'a': 's', 'b': 'hneg', 'ohms': 50000}],
  tests=[T('heat', 'Heater resistance', 'Unplug at the firewall, ohmmeter across the heater pins.', '3 Ω cold, 13 Ω hot.', src=('C-LH',)),
         T('sig', 'Signal at LH 24, warm idle', 'Back-probe LH 24 to 5.', 'Switching 0.1–0.9 V, average 0.3–0.7 V.', src=('C-PINS',))],
  sources=['B-390-52', 'C-LH'], w=110)

P('CEL110', 'load', 'CHECK ENGINE lamp', 'CHECK ENGINE lamp', 'Instrument cluster', (190, 26, 95),
  [('+', '+', 'Feed from fuse 13 (cluster)', 'L'), ('-', '−', 'To LH pin 22 (P)', 'R')], vnum='110', icon='lamp', size3=1.5,
  internal=lamp(1.2), faults=LAMP_FAULT,
  tests=[T('bulb', 'Bulb check', 'Key on, engine off.', 'Lamp lit. Goes out once the engine runs, unless a lamp-type code is stored.', src=('HAYNES',))],
  sources=['B-390-51', 'HAYNES'], w=120)

P('C214', 'connector', 'LH control unit plug (35-pin)', 'LH plug', 'Behind the right kick panel, on the LH unit', (172, -60, 44), [], sides=['harness', 'unit'], sources=['C-PINS'])
P('CFW', 'connector', 'Firewall connector B (rpm sensor)', 'Connector B', 'On the firewall (3-pin: BL-Y, R-Y, SB screen)', (150, 36, 82), [], sides=['engine', 'sensor'], sources=['HAYNES'])

# ======================================================== lighting
LIGHTS = {'id': 'lights', 'label': 'Light switch', 'default': 'off', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'park', 'label': 'Parking'}, {'id': 'head', 'label': 'Headlights'}]}
P('LSW11', 'switch', 'Light switch (US version)', 'Light switch', 'Dashboard, left of the steering column', (190, 52, 80),
  [('30', '30', 'Always hot (1.0 GN-R from the fuse block hot side)', 'L'), ('15I', '15I', 'Ignition run feed (1.5 BL-R)', 'L'),
   ('58', '58', 'Parking/tail out (1.0 W to fuses 15 and 16)', 'R'), ('56', '56', 'Headlights out (1.5 BL-W to the headlight relay)', 'R')], vnum='11',
  internal=[{'type': 'switch', 'id': 'park', 'a': '30', 'b': '58', 'ohms': 0.02, 'when': {'lights': ['park', 'head']}, 'label': '58'},
            {'type': 'switch', 'id': 'head', 'a': '15I', 'b': '56', 'ohms': 0.02, 'when': {'lights': ['head']}, 'label': '56'}],
  faults=[{'id': 'p58', 'label': 'Worn parking contact (no tail or panel lights)', 'effect': {'element': 'park', 'open': True}},
          {'id': 'p56', 'label': 'Worn headlight contact', 'effect': {'element': 'head', 'open': True}}],
  tests=[T('t56', 'Output 56 with headlights on', 'Key on, switch at headlights. Back-probe the BL-W wire.', 'Battery voltage. Nothing = switch or its 15I feed.', 'LSW11.56', 'BODY', 'on', ('B-390-50',)),
         T('t58', 'Output 58 with parking lights on', 'Switch at parking. Back-probe the W wire.', 'Battery voltage, key on or off.', 'LSW11.58', 'BODY', 'off', ('B-390-50',))],
  notes='Headlights only work with the key on: the 56 contact is fed from ignition 15I. Parking lights work with the key off.', sources=['B-390-50', 'T-240', 'H-12-30'], w=110)

P('R124', 'relay', 'Main headlight relay', 'Headlight relay', 'Under the left dash, by the kick panel', (180, 60, 60),
  [('30', '30', 'Feed from the junction box (R)', 'L'), ('86', '86', 'Coil + from light switch 56 (BL-W)', 'L'), ('85', '85', 'Coil ground (1.0 SB)', 'R'), ('87', '87', 'Out to the step relay (2.5 Y)', 'R')], vnum='124',
  internal=[{'type': 'coil', 'id': 'coil', 'a': '86', 'b': '85', 'ohms': 80, 'pull_in_v': 7},
            {'type': 'contact', 'id': 'cont', 'a': '30', 'b': '87', 'coil': 'coil', 'ohms': 0.01, 'label': '30–87'}],
  faults=[{'id': 'dead', 'label': 'Relay coil open', 'effect': {'element': 'coil', 'open': True}},
          {'id': 'burnt', 'label': 'Burnt contacts (dim headlights)', 'effect': {'element': 'cont', 'ohms_add': 0.6}}],
  tests=[T('out', 'Output 87 with headlights on', 'Key on, headlights on. Back-probe the 2.5 Y wire.', 'Within 0.3 V of battery voltage.', 'R124.87', 'BODY', 'on', ('C-VDROP',))],
  notes='Terminal layout follows the Haynes 1987-on headlight diagram; the feed colour at 30 is not legible on the photos.', sources=['B-390-50', 'B-390-3', 'H-12-30'], w=110)

P('STEP13', 'switch', 'Step relay (high/low beam)', 'Step relay', 'Left inner fender: the square beige box with a metal bracket, beside the power steering reservoir', (75, 62, 82),
  [('56', '56', 'Feed from the headlight relay (2.5 Y)', 'L'), ('56a', '56a', 'High beams (1.5 R) and indicator (R-W)', 'R'), ('56b', '56b', 'Low beams (1.5 BL)', 'R')], vnum='13',
  internal=[{'type': 'switch', 'id': 'hi', 'a': '56', 'b': '56a', 'ohms': 0.02, 'when': {'beam': ['high']}, 'label': 'High'},
            {'type': 'switch', 'id': 'lo', 'a': '56', 'b': '56b', 'ohms': 0.02, 'when': {'beam': ['low']}, 'label': 'Low'}],
  faults=[{'id': 'stuck', 'label': 'Stuck on low (no high beams)', 'effect': {'element': 'hi', 'open': True}},
          {'id': 'lowdead', 'label': 'Low-beam contact burnt', 'effect': {'element': 'lo', 'open': True}}],
  tests=[T('click', 'Click test', 'Headlights on, pull the stalk toward you.', 'A loud click from the left inner fender each pull, and the beams change.', src=('EST',))],
  notes='A latching relay: each pull of the stalk toggles it between high and low. The "Beams" switch above stands in for the stalk.', sources=['B-390-50', 'OWNER', 'H-12-30'], w=110)

def headlamp(id, side, pos, g):
    P(id, 'load', f'{side} headlamp (high and low beam)', f'{side} headlamp', f'{side} front, in the grille surround. Composite headlamp: the bulb plugs in from the back (owner confirmed).', pos,
      [('hi', 'high', 'High beam feed (1.5 R)', 'L'), ('lo', 'low', 'Low beam feed (1.5 BL)', 'L'), ('g', 'gnd', f'Ground (1.5 SB) to {g}', 'R')], vnum='14/15', icon='lamp', active='low', size3=4,
      internal=[{'type': 'load', 'id': 'high', 'a': 'hi', 'b': 'g', 'ohms': 2.4, 'min_run_v': 6}, {'type': 'load', 'id': 'low', 'a': 'lo', 'b': 'g', 'ohms': 2.6, 'min_run_v': 6}],
      faults=[{'id': 'lowout', 'label': 'Low-beam filament burnt', 'effect': {'element': 'low', 'open': True}}, {'id': 'hiout', 'label': 'High-beam filament burnt', 'effect': {'element': 'high', 'open': True}}],
      tests=[T('drop', 'Ground voltage drop', 'Low beams on. Red on the headlamp ground pin, black on battery −.', 'Under 0.1 V. Dim lights usually mean a bad ground here.', f'{id}.g', 'BAT1.neg', 'on', ('C-VDROP',))],
      sources=['B-390-50', 'H-12-30'], w=120)
headlamp('HL_L', 'Left', (4, 54, 67), 'the left relay-panel ground')
headlamp('HL_R', 'Right', (4, -54, 67), 'the right wheelhousing ground')

P('HB42', 'load', 'High-beam indicator (cluster)', 'High-beam lamp', 'Instrument cluster', (190, 28, 96),
  [('+', '31/3', 'From step relay 56a (R-W)', 'L'), ('-', '−', 'Ground', 'R')], vnum='42', icon='lamp', size3=1.5, internal=lamp(1.2), faults=LAMP_FAULT, sources=['H-12-33', 'B-390-51'], w=120)

P('BFS12', 'module', 'Bulb-failure warning sensor', 'Bulb-failure sensor', 'Under the left dash, near the kick panel', (182, 50, 58),
  [('1', '1', 'Low beam in (1.5 BL)', 'L'), ('8', '8', 'Brake lights in (BL-R)', 'L'), ('15', '15', 'Left tail in (W)', 'L'), ('16', '16', 'Right tail in (GR)', 'L'), ('31', '31', 'Ground (SB)', 'L'),
   ('2', '2', 'Low beam out (1.5 BL)', 'R'), ('10', '10', 'Left brake out (1.5 Y-GR)', 'R'), ('11', '11', 'Right brake out (Y)', 'R'), ('5', '5', 'High-level brake out (BL-SB)', 'R'),
   ('17', '17', 'Left tail out (R)', 'R'), ('BN', 'BN', 'Right tail out (BN; pin number not legible)', 'R'), ('7', '7', 'Warning lamp output (BL-Y)', 'R')], vnum='12',
  internal=[{'type': 'resistor', 'id': 'reedLow', 'a': '1', 'b': '2', 'ohms': 0.01},
            {'type': 'resistor', 'id': 'reedBL', 'a': '8', 'b': '10', 'ohms': 0.02}, {'type': 'resistor', 'id': 'reedBR', 'a': '8', 'b': '11', 'ohms': 0.02}, {'type': 'resistor', 'id': 'reedBH', 'a': '8', 'b': '5', 'ohms': 0.02},
            {'type': 'resistor', 'id': 'reedTL', 'a': '15', 'b': '17', 'ohms': 0.02}, {'type': 'resistor', 'id': 'reedTR', 'a': '16', 'b': 'BN', 'ohms': 0.02},
            {'type': 'load', 'id': 'wout', 'a': '7', 'b': '31', 'ohms': 100000},
            {'type': 'logic_switch', 'id': 'warn', 'a': '7', 'b': '31', 'ohms': 4, 'needs': {'supply': '7', 'gnd': '31', 'min_v': 6,
             'imbalance': [['BR_L:lamp', 'BR_R:lamp'], ['TL_L:lamp', 'TL_R:lamp'], ['HL_L:low', 'HL_R:low']]},
             'note': 'Grounds the warning lamp when the left and right currents of a monitored pair differ (one bulb out)'}],
  faults=[{'id': 'brake', 'label': 'Brake reed coil burnt open (no brake lights at all)', 'effect': [{'element': 'reedBL', 'open': True}, {'element': 'reedBR', 'open': True}, {'element': 'reedBH', 'open': True}]},
          {'id': 'low', 'label': 'Low-beam reed coil open', 'effect': {'element': 'reedLow', 'open': True}},
          {'id': 'false', 'label': 'Sensor faulty: warning lamp on with every bulb working', 'effect': {'element': 'warn', 'stuck': True}}],
  tests=[T('lamp', 'Warning lamp output', 'Key on, lights on. Back-probe pin 7.', 'Battery voltage (lamp off). Near 0 V with the lamp lit = the sensor sees a bulb out.', 'BFS12.7', 'BFS12.31', 'on', ('EST',)),
         T('bypass', 'Bypass test', 'Unplug the sensor and bridge the brake in and out terminals (8 to 10 and 11) with fused jumpers.', 'Brake lights work = sensor fault. Haynes calls it "very sensitive": wrong bulb wattage or a poor bulb ground trips the warning.', src=('HAYNES',))],
  notes='The brake, low-beam and tail current runs through reed coils in the sensor; it lights the warning lamp when the left and right currents differ. Pin assignments are read from the Bentley 1990 drawing; some are not fully legible.',
  sources=['B-390-50', 'B-390-51', 'HAYNES'], w=150)

def bulb(id, name, short, loc, pos, w, feed, gnd, vnum=None, src=('B-390-51',), conf='documented', notes=None):
    P(id, 'load', name, short, loc, pos, [('+', '+', feed, 'L'), ('-', '−', gnd, 'R')], vnum=vnum, icon='lamp', internal=lamp(w), faults=LAMP_FAULT, sources=list(src), conf=conf, notes=notes,
      tests=[T('v', 'Voltage at the socket', 'Circuit on. Meter across the bulb socket terminals.', 'Battery voltage. Voltage but no light = bulb. Voltage to body but not across the socket = bad ground.', f'{id}.+', f'{id}.-', None, ('C-VDROP',))], w=120, size3=2.5)

bulb('PK_L', 'Left front parking light', 'L front park', 'Left front corner lamp unit', (5, 76, 69), 5, 'Feed (W) from fuse 15', 'Ground to the left relay-panel stud', '16', src=('B-390-50', 'H-12-31'))
bulb('PK_R', 'Right front parking light', 'R front park', 'Right front corner lamp unit', (5, -76, 69), 5, 'Feed (GR) from fuse 16', 'Ground to the right wheelhousing', '16', src=('B-390-50', 'H-12-31'))
bulb('SM_L', 'Left front side marker', 'L side marker', 'Left front fender, side', (20, 86, 67), 3.8, 'Feed from the parking circuit', 'Ground', '150', src=('B-390-50', 'REG'),
     notes='US marker. On many US cars the marker also shares the turn-signal feed so it flashes; the 1990 drawing shows GN on the left marker.')
bulb('SM_R', 'Right front side marker', 'R side marker', 'Right front fender, side', (20, -86, 67), 3.8, 'Feed from the parking circuit', 'Ground', '150', src=('B-390-50', 'REG'), conf='estimate',
     notes='Drawn dashed on the 1990 diagram.')
bulb('TL_L', 'Left tail light', 'L tail', 'Left rear cluster (wagon "TYP 245")', (484, 74, 84), 5, 'Feed (R) from the bulb-failure sensor', 'Cluster ground (SB)', '18', src=('B-390-51', 'REG'))
bulb('TL_R', 'Right tail light', 'R tail', 'Right rear cluster (wagon "TYP 245")', (484, -74, 84), 5, 'Feed (BN) from the bulb-failure sensor', 'Cluster ground (SB)', '18', src=('B-390-51', 'REG'))
bulb('PL20', 'License plate lights (pair, shown as one)', 'Plate lights', 'Tailgate, above the plate', (486, 0, 65), 10, 'Feed from fuse 15 (W in the body, GR in the tailgate)', 'Ground (SB) in the tailgate', '20', src=('B-390-1', 'B-390-51', 'REG'))
bulb('BR_L', 'Left brake lights (outer and inner bulb)', 'L brake', 'Left rear cluster', (484, 74, 88), 42, 'Feed (1.0 Y-GR) from the bulb-failure sensor', 'Cluster ground (SB)', '22', src=('B-390-51', 'REG'),
     notes='Two 21 W bulbs, drawn as one. The owner confirmed both bulbs light when braking.')
bulb('BR_R', 'Right brake lights (outer and inner bulb)', 'R brake', 'Right rear cluster', (484, -74, 88), 42, 'Feed (Y) from the bulb-failure sensor', 'Cluster ground (SB)', '22', src=('B-390-51', 'REG'),
     notes='Two 21 W bulbs, drawn as one. The owner confirmed both bulbs light when braking.')
bulb('BR_H', 'High-level brake light', '3rd brake light', 'Top of the tailgate window, inside', (476, 0, 140), 21, 'Feed (1.0 BL-SB) from sensor pin 5', 'Ground (SB) in the tailgate', '19', src=('B-390-52', 'REG'))
bulb('RV_L', 'Left reverse light', 'L reverse', 'Left rear cluster, bottom', (484, 74, 64), 21, 'Feed (1.0 SB) from the inhibitor switch', 'Cluster ground (SB)', '25', src=('B-390-51', 'REG'),
     notes='Feed and ground are both SB on the drawing: tell them apart by position in the bulb holder.')
bulb('RV_R', 'Right reverse light', 'R reverse', 'Right rear cluster, bottom', (484, -74, 64), 21, 'Feed (1.0 SB) from the inhibitor switch', 'Cluster ground (SB)', '25', src=('B-390-51', 'REG'))
bulb('TF_L', 'Left front turn signal', 'L front turn', 'Left front corner lamp unit', (5, 76, 63), 21, 'Feed (GN) from the stalk', 'Ground to the left relay-panel stud', '29', src=('B-390-50', 'B-390-51'))
bulb('TF_R', 'Right front turn signal', 'R front turn', 'Right front corner lamp unit', (5, -76, 63), 21, 'Feed (BL) from the stalk', 'Ground to the right wheelhousing', '29', src=('B-390-50', 'B-390-51'))
bulb('TR_L', 'Left rear turn signal', 'L rear turn', 'Left rear cluster', (484, 74, 75), 21, 'Feed (GN)', 'Cluster ground (SB)', '30', src=('B-390-51', 'REG'))
bulb('TR_R', 'Right rear turn signal', 'R rear turn', 'Right rear cluster', (484, -74, 75), 21, 'Feed (BL)', 'Cluster ground (SB)', '30', src=('B-390-51', 'REG'))
bulb('TI_L', 'Left turn indicator (cluster)', 'L arrow', 'Instrument cluster', (190, 38, 96), 1.2, 'GN at cluster pin 31/8', 'Cluster ground', '43', src=('H-12-33',))
bulb('TI_R', 'Right turn indicator (cluster)', 'R arrow', 'Instrument cluster', (190, 22, 96), 1.2, 'BL at cluster pin 31/7', 'Cluster ground', '43', src=('H-12-33',))
bulb('GSL49', 'Gear selector (shifter) light, P R N D 3 2 1 strip', 'Shifter light', 'Under the gear selector gate in the centre console; lights the position strip', (232, -3, 45.2), 1.2, 'R-W from the dimmer (58a) per the register (BN / R-W listed for 48 / 49)', 'Ground (SB) to the console', '49', src=('REG', 'B-390-50'), conf='estimate')
bulb('ASH48', 'Ashtray light', 'Ashtray light', 'Behind the ashtray drawer at the bottom of the centre stack', (192, -3, 59.5), 1.2, 'BN from the dimmer (58a)', 'Ground (SB) to the console', '48', src=('REG', 'B-390-50'), conf='estimate')
bulb('PNL51', 'Instrument lights (3 bulbs behind the cluster, shown as one)', 'Instrument lights', 'Back of the instrument cluster (twist-out holders)', (190, 30, 92), 6, 'BN from the dimmer (58a)', 'Ground (SB) through the cluster', '51', src=('B-390-50', 'H-12-32', 'REG'))
bulb('PNL52', 'Panel lights (heater controls and switch panel, 3 bulbs shown as one)', 'Panel lights', 'Behind the climate control panel and centre switch row', (191, 0, 76), 4.5, 'BN from the dimmer (58a)', 'Ground (SB) to the console', '52', src=('B-390-50', 'H-12-32', 'REG'))
bulb('BFL41', 'Bulb-failure warning lamp', 'Bulb-failure lamp', 'Instrument cluster, warning-lamp row', (190, 26, 96), 1.2, 'Cluster feed (BL-R) from fuse 13', 'BL-Y (cluster 31/12) to bulb-failure sensor pin 7, which grounds it', '41', src=('B-390-51', 'REG'))
bulb('PLI234', 'Parking-light indicator lamp', 'Parking-light lamp', 'Instrument cluster', (190, 40, 96), 1.2, 'From the parking-light circuit (estimate)', 'Ground (SB) through the cluster', '234', src=('REG',), conf='estimate',
     notes='On the 1990 drawing as lamp 234; whether this cluster has it is to be checked on the car.')
bulb('RBL135', 'Rear seat-belt reminder lamp', 'Rear belt lamp', 'Instrument cluster area (estimate)', (190, 22, 97), 1.2, 'Y from the belt relay (shared with lamp 45)', 'Ground (SB)', '135', src=('B-390-52', 'REG'), conf='estimate')

P('RHEO50', 'load', 'Panel light dimmer (rheostat)', 'Dimmer', 'Dashboard, by the light switch', (188, 50, 82),
  [('58b', '58b', 'In (GR) from fuse 16', 'L'), ('58a', '58a', 'Out (BN) to the panel bulbs', 'R')], vnum='50', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'pot', 'a': '58b', 'b': '58a', 'ohms': 3}],
  faults=[{'id': 'open', 'label': 'Rheostat track worn open (no panel lights)', 'effect': {'element': 'pot', 'open': True}}],
  sources=['B-390-50', 'H-12-32'], w=110)

P('BRSW21', 'switch', 'Brake light switch', 'Brake switch', 'At the brake pedal bracket', (186, 44, 52),
  [('1', '1', 'In (1.5 GN-R) from fuse 7', 'L'), ('2', '2', 'Out (BL-R) to the bulb-failure sensor', 'R')], vnum='21',
  internal=[{'type': 'switch', 'id': 'sw', 'a': '1', 'b': '2', 'ohms': 0.02, 'when': {'brake': ['on']}, 'label': 'Pedal'}],
  faults=[{'id': 'misadj', 'label': 'Out of adjustment (lights stay off)', 'effect': {'element': 'sw', 'open': True}},
          {'id': 'stuckon', 'label': 'Stuck closed (lights always on, flat battery)', 'effect': {'element': 'sw', 'stuck': True}}],
  tests=[T('gap', 'Adjustment', 'Pedal at rest. Measure between the switch body and the pedal stop.', '4.0 mm gap (Haynes ch. 9).', src=('HAYNES',)),
         T('out', 'Output with pedal pressed', 'Press the pedal. Back-probe pin 2.', 'Battery voltage, key on or off.', 'BRSW21.2', 'BODY', 'off', ('H-12-39',))],
  sources=['B-390-50', 'H-12-39', 'HAYNES'], w=110)

P('FL28', 'relay', 'Turn-signal flasher', 'Flasher', 'Lower left side of the centre console', (205, 15, 55),
  [('49', '49', 'In (1.5 Y) from the hazard switch', 'L'), ('31', '31', 'Ground (SB)', 'L'), ('49a', '49a', 'Pulsed out to the hazard switch and stalk', 'R')], vnum='28',
  # The oscillator needs its own ground to run, so it is modelled as a coil from 49 to 31 that the pulse contact follows.
  # fast_below: the flasher senses load current; with one bulb out (under about 2.5 A) it flashes at double rate.
  internal=[{'type': 'coil', 'id': 'osc', 'a': '49', 'b': '31', 'ohms': 800, 'pull_in_v': 6},
            {'type': 'contact', 'id': 'pulse', 'a': '49', 'b': '49a', 'coil': 'osc', 'ohms': 0.05, 'blink': True, 'fast_below': 2.5, 'label': 'Pulse'}],
  faults=[{'id': 'dead', 'label': 'Flasher dead (signals stay on or off)', 'effect': {'element': 'pulse', 'open': True}},
          {'id': 'gnd', 'label': 'Flasher ground open (no flashing at all)', 'effect': {'element': 'osc', 'open': True}}],
  tests=[T('fast', 'Fast flashing on one side', 'Turn signal on.', 'Fast flashing = a burnt bulb or bad ground on that side (the flasher senses load).', src=('EST',)),
         T('in', 'Feed at 49', 'Key on. Back-probe the Y wire at 49.', 'Battery voltage.', 'FL28.49', 'BODY', 'on', ('B-390-51',))],
  sources=['B-390-51', 'H-12-31', 'B-390-3'], w=110)

P('HAZ27', 'switch', 'Hazard warning switch', 'Hazard switch', 'Centre of the dashboard', (180, 5, 85),
  [('30', '30', 'Always hot (1.5 GN-W from fuse 9)', 'L'), ('15', '15', 'Ignition (BL from fuse 5)', 'L'), ('49a', '49a', 'Pulse back from the flasher (W)', 'L'),
   ('49', '49', 'To the flasher 49 (Y)', 'R'), ('Y', 'Y', 'To the turn stalk (Y)', 'R'), ('L', 'L', 'Left side (GN) when hazards are on', 'R'), ('R', 'R', 'Right side (BL) when hazards are on', 'R')], vnum='27',
  internal=[{'type': 'switch', 'id': 'n15', 'a': '15', 'b': '49', 'ohms': 0.02, 'when': {'hazard': ['off']}, 'label': '15→49'},
            {'type': 'switch', 'id': 'h30', 'a': '30', 'b': '49', 'ohms': 0.02, 'when': {'hazard': ['on']}, 'label': '30→49'},
            {'type': 'switch', 'id': 'nY', 'a': '49a', 'b': 'Y', 'ohms': 0.02, 'when': {'hazard': ['off']}, 'label': '→stalk'},
            {'type': 'switch', 'id': 'hL', 'a': '49a', 'b': 'L', 'ohms': 0.02, 'when': {'hazard': ['on']}, 'label': '→L'},
            {'type': 'switch', 'id': 'hR', 'a': '49a', 'b': 'R', 'ohms': 0.02, 'when': {'hazard': ['on']}, 'label': '→R'}],
  faults=[{'id': 'worn', 'label': 'Worn contact: turn signals dead, hazards work', 'effect': {'element': 'n15', 'open': True},
           'note': 'A classic: the turn signals feed through the hazard switch, so a worn switch kills them.'}],
  sources=['B-390-51', 'H-12-31'], w=110)

P('STK26', 'switch', 'Turn-signal stalk', 'Turn stalk', 'Steering column, left stalk', (195, 38, 82),
  [('Y', 'Y', 'In (1.5 Y) from the hazard switch', 'L'), ('L', 'L', 'Left out (GN)', 'R'), ('R', 'R', 'Right out (BL)', 'R')], vnum='26',
  internal=[{'type': 'switch', 'id': 'l', 'a': 'Y', 'b': 'L', 'ohms': 0.03, 'when': {'turn': ['left']}, 'label': 'Left'},
            {'type': 'switch', 'id': 'r', 'a': 'Y', 'b': 'R', 'ohms': 0.03, 'when': {'turn': ['right']}, 'label': 'Right'}],
  faults=[{'id': 'left', 'label': 'Left contact worn', 'effect': {'element': 'l', 'open': True}}], sources=['B-390-51', 'H-12-31'], w=110)

# interior lights
bulb('DOME54', 'Front courtesy (dome) light', 'Dome light', 'Headliner, centre front', (230, 0, 140), 10, 'Feed (GN) from fuse 8', 'Grounded by the door switches (BL-SB / W-SB)', '54', src=('B-390-50', 'B-390-52'))
bulb('CARGO130', 'Cargo area light', 'Cargo light', 'Cargo area side panel', (440, 60, 118), 10, 'Feed (GN) from fuse 8', 'Grounded by the tailgate switch', '130', src=('B-390-51', 'OWNER'))
bulb('GLOVE53', 'Glove-box light', 'Glove-box light', 'Inside the glove box, top of the opening', (186, -46, 73), 2, 'Feed (GN) from fuse 8', 'Through its own switch', '53', src=('B-390-51',))
def doorsw(id, name, pos, ctl, vnum, col):
    P(id, 'switch', name, name, f'{name.split(" door")[0]} door pillar (plunger switch)', pos, [('a', 'a', f'From the light ({col})', 'L'), ('g', 'g', 'Grounds through the body when the door opens', 'R')], vnum=vnum,
      internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'g', 'ohms': 0.05, 'when': ctl, 'label': 'Open'}],
      faults=[{'id': 'dirty', 'label': 'Corroded plunger (light won\'t come on from this door)', 'effect': {'element': 'sw', 'open': True}}],
      tests=[T('jump', 'Jumper test', 'Pull the switch out and touch its wire to bare metal.', 'Light comes on = switch or its ground contact is bad.', src=('EST',))], sources=['B-390-50', 'B-390-52'], w=110)
P('R167', 'relay', 'Delayed courtesy-light relay', 'Courtesy delay relay', 'Behind the dash, above the steering column', (196, 37, 90),
  [('3', '3', 'Feed (1.0 R) from the junction box', 'L'), ('D', 'door', 'From the door switches (BL-SB / W-SB): grounded when a door opens', 'L'),
   ('L', 'lamp', 'To the dome light ground side', 'R'), ('31', '31', 'Ground (SB)', 'R')], vnum='167', conf='estimate',
  internal=[{'type': 'coil', 'id': 'coil', 'a': '3', 'b': 'D', 'ohms': 120, 'pull_in_v': 7},
            {'type': 'contact', 'id': 'cont', 'a': 'L', 'b': '31', 'coil': 'coil', 'ohms': 0.05, 'label': 'Lamp'}],
  faults=[{'id': 'dead', 'label': 'Relay dead (dome light never comes on from the doors)', 'effect': {'element': 'coil', 'open': True}},
          {'id': 'stuck', 'label': 'Contacts stuck (dome light stays on, drains the battery)', 'effect': {'element': 'cont', 'stuck': True}}],
  tests=[T('door', 'Door input', 'Door open, back-probe the door-switch wire at the relay.', 'Near 0 V with a door open, battery voltage with all doors shut.', 'R167.D', 'BODY', 'off', ('EST',))],
  notes='Keeps the dome light on after the last door shuts (the delay is not simulated). The owner confirmed the relay is fitted: the dome light goes off a minute or two after the door closes. Pin layout is still an estimate from the register: 1.0 R from the junction box to pin 3, BL-SB and W-SB from the door switches, SB ground.',
  sources=['REG', 'B-390-52', 'HAYNES'], w=120)
doorsw('DS55', 'Driver door switch', (160, 84, 60), {'doors': ['driver', 'all']}, '55', 'BL-SB')
doorsw('DS56', 'Passenger door switch', (160, -84, 60), {'doors': ['pass', 'all']}, '56', 'W-SB')
doorsw('DS85', 'Rear door switches (pair, shown as one)', (262, 84, 58), {'doors': ['rear', 'all']}, '85', 'BL-SB')
doorsw('TGS', 'Tailgate light switch', (482, 30, 60), {'doors': ['tailgate', 'all']}, '130', 'GN')
doorsw('GBS', 'Glove-box light switch', (189, -38, 70), {'glove': ['open']}, '53', 'GN')
P('CLOCK91', 'load', 'Clock', 'Clock', 'Instrument cluster', (190, 30, 98), [('+', '+', 'Always hot (GN) from fuse 8', 'L'), ('-', '−', 'Ground', 'R')], vnum='91', icon='gauge',
  internal=[{'type': 'load', 'id': 'mech', 'a': '+', 'b': '-', 'ohms': 2500, 'min_run_v': 9}],
  tests=[T('drain', 'Clock drain', 'It runs all the time from fuse 8.', 'About 5 mA (CHARM B2). Pull fuse 8 to rule it out in a drain test.', src=('C-CHG',))], sources=['B-390-50', 'H-12-35', 'OWNER'], w=110)

# ======================================================== body circuits (batches 3–4)
ground('G_302', 'Ground G302, left side of the centre console', 'Left side of the centre console', (215, 14, 34), src=('PDF', 'B-390-4'))
ground('G_101', 'Ground G101, right front fender', 'Front of the right front fender (washer pump)', (30, -70, 60), src=('PDF',))
ground('G_TRANS', 'Transmission case to engine', 'Transmission case (bolted to the engine)', (190, 10, 32), base='ENGINE', src=('HAYNES',))
ground('G_COMP', 'A/C compressor body to engine', 'Compressor mounting bracket', (98, -30, 48), base='ENGINE', src=('EST',), conf='estimate')

def mot(id, name, short, loc, pos, ohms, pins, vnum, src, notes=None, tests=(), conf='documented', extra_int=(), active='motor'):
    P(id, 'load', name, short, loc, pos, pins, vnum=vnum, icon='motor', active=active, conf=conf, notes=notes,
      internal=[{'type': 'load', 'id': 'motor', 'a': pins[0][0], 'b': pins[-1][0], 'ohms': ohms, 'min_run_v': 5}] + list(extra_int),
      faults=MOTOR_FAULT, tests=list(tests) or [T('v', 'Voltage at the motor', 'Switch on. Back-probe the motor plug, red on the feed, black on the other terminal.', 'Battery voltage = motor fault if it does not run. No voltage = work back toward the switch and fuse.', f'{id}.{pins[0][0]}', f'{id}.{pins[-1][0]}', None, ('C-VDROP',))],
      sources=list(src), w=120, size3=8)

# front wipers
WIPER = {'id': 'wiper', 'label': 'Wiper stalk', 'default': 'low', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'int', 'label': 'Interval'}, {'id': 'low', 'label': 'Low'}, {'id': 'high', 'label': 'High'}]}
P('WSTK77', 'switch', 'Wash/wipe stalk', 'Wiper stalk', 'Steering column, right stalk', (195, 22, 82),
  [('15', '15', 'Feed (1.5 Y) from fuse 2', 'L'), ('53', '53', 'Low speed out (1.5 GN)', 'R'), ('53b', '53b', 'High speed out (1.5 GN)', 'R'), ('I', 'I', 'Interval request to the relay (1.5 R)', 'R'), ('W', 'W', 'Washer out (1.5 BL-Y)', 'R')], vnum='77',
  internal=[{'type': 'switch', 'id': 'lo', 'a': '15', 'b': '53', 'ohms': 0.03, 'when': {'wiper': ['low']}, 'label': 'Low'},
            {'type': 'switch', 'id': 'hi', 'a': '15', 'b': '53b', 'ohms': 0.03, 'when': {'wiper': ['high']}, 'label': 'High'},
            {'type': 'switch', 'id': 'int', 'a': '15', 'b': 'I', 'ohms': 0.03, 'when': {'wiper': ['int']}, 'label': 'Int'},
            {'type': 'switch', 'id': 'wash', 'a': '15', 'b': 'W', 'ohms': 0.03, 'when': {'washer': ['on']}, 'label': 'Wash'}],
  faults=[{'id': 'low', 'label': 'Low-speed contact worn', 'effect': {'element': 'lo', 'open': True}}], sources=['B-390-51', 'H-12-36'], w=110)
P('IR148', 'relay', 'Windshield wiper interval relay', 'Wiper interval relay', 'Left kick panel, behind the black metal panel (upper relay)', (170, 72, 58),
  [('15', '15', 'Feed (1.5 Y) from fuse 2', 'L'), ('I', 'I', 'Interval request from the stalk (R)', 'L'), ('31', '31', 'Ground (0.75 SB)', 'L'), ('S', 'S', 'Pulsed out to motor 53', 'R')], vnum='148',
  internal=[{'type': 'coil', 'id': 'coil', 'a': 'I', 'b': '31', 'ohms': 120, 'pull_in_v': 7},
            {'type': 'contact', 'id': 'pulse', 'a': '15', 'b': 'S', 'coil': 'coil', 'ohms': 0.05, 'blink': True, 'label': 'Pulse'}],
  faults=[{'id': 'dead', 'label': 'Interval relay dead (no interval, other speeds fine)', 'effect': {'element': 'pulse', 'open': True}}],
  tests=[T('swap', 'Interval only fails', 'If low and high work but interval does not, the relay or its ground (SB) is the suspect.', 'Swap in a known good relay.', src=('EST',))],
  notes='Simplified: the real relay also gives a few sweeps after washing and returns the motor to park.', sources=['B-390-51', 'H-12-36', 'B-390-3'], w=110)
mot('WM78', 'Windshield wiper motor', 'Wiper motor', 'Right side of the firewall, under the cowl', (148, -40, 95), 3.0,
    [('53', '53', 'Low speed (GN)', 'L'), ('53b', '53b', 'High speed (GN)', 'L'), ('31', '31', 'Ground (G123)', 'R')], '78', ('B-390-51', 'H-12-36', 'PDF'),
    notes='The park switch (53a/31b) is not drawn. TSB: the motor ground lead is a known weak spot.', active=['motor', 'high'], extra_int=[{'type': 'load', 'id': 'high', 'a': '53b', 'b': '31', 'ohms': 2.0, 'min_run_v': 5}])
mot('WP79', 'Windshield washer pump', 'Washer pump', 'On the washer reservoir, right front of the engine bay', (30, -60, 60), 4.0,
    [('+', '+', 'Feed (1.5 BL-Y) from the stalk', 'L'), ('-', '−', 'Ground (1.5 SB, G101)', 'R')], '79', ('B-390-51', 'H-12-36', 'PDF'))

# rear wiper
RWIPER = {'id': 'rwiper', 'label': 'Rear wiper switch', 'default': 'on', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'Wipe'}, {'id': 'wash', 'label': 'Wash'}]}
P('RWS82', 'switch', 'Tailgate wash/wipe switch', 'Rear wiper switch', 'Centre of the dashboard', (183, -8, 80),
  [('15', '15', 'Feed (Y-SB) from fuse 1', 'L'), ('I', 'I', 'Wipe request to the relay (Y)', 'R'), ('W', 'W', 'Washer out (BL-R)', 'R')], vnum='82',
  internal=[{'type': 'switch', 'id': 'wipe', 'a': '15', 'b': 'I', 'ohms': 0.03, 'when': {'rwiper': ['on', 'wash']}, 'label': 'Wipe'},
            {'type': 'switch', 'id': 'wash', 'a': '15', 'b': 'W', 'ohms': 0.03, 'when': {'rwiper': ['wash']}, 'label': 'Wash'}],
  sources=['B-390-52', 'PDF'], w=110)
P('IR163', 'relay', 'Tailgate wiper interval relay', 'Rear wiper relay', 'Left kick panel, below the windshield wiper relay', (170, 72, 52),
  [('15', '15', 'Feed (Y-SB) from fuse 1', 'L'), ('I', 'I', 'Request from the switch (Y)', 'L'), ('31', '31', 'Ground (SB)', 'L'), ('53', '53', 'Pulsed out to the motor (BN)', 'R')], vnum='163',
  internal=[{'type': 'coil', 'id': 'coil', 'a': 'I', 'b': '31', 'ohms': 120, 'pull_in_v': 7},
            {'type': 'contact', 'id': 'pulse', 'a': '15', 'b': '53', 'coil': 'coil', 'ohms': 0.05, 'blink': True, 'label': 'Pulse'}],
  faults=[{'id': 'dead', 'label': 'Relay dead', 'effect': {'element': 'pulse', 'open': True}}, {'id': 'coil', 'label': 'Relay ground open', 'effect': {'element': 'coil', 'open': True}}],
  tests=[T('order', 'Intermittent rear wiper: check in this order', '1. Motor ground leads in the tailgate. 2. The tailgate hinge harness (wires break as the gate opens). 3. This relay.', 'Haynes 19.6 order.', src=('HAYNES',))],
  sources=['B-390-52', 'HAYNES', 'B-390-3'], w=110)
mot('RWM83', 'Tailgate wiper motor', 'Rear wiper motor', 'Inside the tailgate, centred just under the window, behind the trim panel; its spindle comes out below the glass', (482, 0, 91), 4.0,
    [('53', '53', 'Feed (2.5 BN) from the relay', 'L'), ('31', '31', 'Own ground leads at the motor (SB)', 'R')], '83', ('B-390-52', 'HAYNES'),
    notes='In park the arm rests about 25 mm above the lower edge of the glass.')
mot('RWP84', 'Tailgate washer pump', 'Rear washer pump', 'Rear washer reservoir, cargo area', (450, -62, 60), 4.0,
    [('+', '+', 'Feed (BL-R)', 'L'), ('-', '−', 'Ground (SB)', 'R')], '84', ('B-390-52',), conf='estimate')
P('CTG', 'connector', 'Tailgate hinge harness', 'Tailgate harness', 'Rubber boot between the roof and the tailgate, at the hinge', (470, 20, 138), [], sides=['body', 'gate'], sources=['HAYNES', 'INV'])

# horn and lighter
HORN = {'id': 'horn', 'label': 'Horn pad', 'default': 'on', 'options': [{'id': 'off', 'label': 'Released'}, {'id': 'on', 'label': 'Pressed'}]}
def horn(id, side, pos):
    P(id, 'load', f'Horn, {side}', f'Horn {side}', 'Bolted to the brace in front of the radiator', pos, [('+', '+', 'Feed (1.5 Y) from fuse 2', 'L'), ('-', '−', 'To the horn switch (1.5 SB)', 'R')], vnum='72', icon='horn',
      internal=[{'type': 'load', 'id': 'coil', 'a': '+', 'b': '-', 'ohms': 3.0, 'min_run_v': 7}], active='coil',
      faults=[{'id': 'dead', 'label': 'Horn dead (seized diaphragm)', 'effect': {'element': 'coil', 'open': True}}], sources=['H-12-34', 'B-390-50'], w=110)
horn('HORN_L', 'left', (12, 20, 55)); horn('HORN_R', 'right', (12, -20, 55))
P('HSW73', 'switch', 'Horn switch (steering wheel pad, via slip ring)', 'Horn switch', 'Steering wheel pad; contact through the slip ring in the column', (205, 37, 88),
  [('a', 'a', 'From the horns (1.5 SB)', 'L'), ('g', 'g', 'Ground through the column', 'R')], vnum='73',
  internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'g', 'ohms': 0.05, 'when': {'horn': ['on']}, 'label': 'Press'}],
  faults=[{'id': 'ring', 'label': 'Worn slip ring (horn cuts out as you turn the wheel)', 'effect': {'element': 'sw', 'ohms_add': 2.0}}],
  tests=[T('jump', 'Ground the horn wire', 'Key on. Ground the SB horn wire at the column connector with a jumper.', 'Horns sound = switch or slip ring fault.', src=('H-12-34',))], sources=['H-12-34', 'B-390-50'], w=110)
LIGHTER = {'id': 'lighter', 'label': 'Cigar lighter', 'default': 'out', 'options': [{'id': 'out', 'label': 'Out'}, {'id': 'in', 'label': 'Pushed in'}]}
P('CIG74', 'load', 'Cigar lighter', 'Cigar lighter', 'Centre console', (200, 0, 62), [('+', '+', 'Feed (1.5 Y-SB) from fuse 1', 'L'), ('-', '−', 'Ground (1.5 SB)', 'R')], vnum='74', icon='heater', active='el',
  internal=[{'type': 'load', 'id': 'el', 'a': '+', 'b': '-', 'ohms': 1.8, 'min_run_v': 6, 'when': {'lighter': ['in']}}],
  faults=[{'id': 'short', 'label': 'Coin in the socket (blows fuse 1)', 'effect': {'element': 'el', 'ohms': 0.05}}],
  notes='A dead radio and rear wiper together usually means fuse 1, often blown at the lighter socket.', sources=['B-390-51', 'B-390-1'], w=110)

# instruments
PBRAKE = {'id': 'pbrake', 'label': 'Parking brake', 'default': 'on', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'Pulled'}]}
BELT = {'id': 'belt', 'label': 'Driver belt', 'default': 'off', 'options': [{'id': 'off', 'label': 'Unbuckled'}, {'id': 'on', 'label': 'Buckled'}]}
FUEL = {'id': 'fuel', 'label': 'Fuel level', 'default': 'half', 'options': [{'id': 'empty', 'label': 'Empty'}, {'id': 'half', 'label': 'Half'}, {'id': 'full', 'label': 'Full'}]}
P('VS71', 'module', 'Voltage stabilizer (10 V, in the cluster)', 'Voltage stabilizer', 'Back of the instrument cluster', (190, 30, 93),
  [('in', 'in', 'Cluster feed (BL-R) from fuse 13', 'L'), ('g', 'gnd', 'Ground', 'L'), ('out', '10 V', 'Regulated feed to the fuel and temperature gauges', 'R')], vnum='71',
  internal=[{'type': 'resistor', 'id': 'reg', 'a': 'in', 'b': 'out', 'ohms': 6}, {'type': 'load', 'id': 'self', 'a': 'in', 'b': 'g', 'ohms': 2000}],
  faults=[{'id': 'open', 'label': 'Stabilizer failed (both gauges dead)', 'effect': {'element': 'reg', 'open': True}}],
  tests=[T('both', 'Both gauges wrong together', 'If fuel and temperature both read zero or both read high, suspect the stabilizer before the senders.', 'Output averages about 10 V (it pulses).', 'VS71.out', 'BODY', 'on', ('H-12-33',))],
  notes='Shown as a simple series resistance; the real part pulses to average 10 V.', sources=['H-12-33', 'B-390-51'], w=120)
P('SPD228', 'module', 'Electronic speedometer (in the cluster)', 'Speedometer', 'Instrument cluster, behind the speedometer dial (cluster connector 233)', (189.5, 38, 92.5),
  [('+', '15', 'Cluster feed (BL-R) from fuse 13', 'L'), ('in', 'sig', 'Pulses from the rear-axle sender (GN-W)', 'L'), ('ref', 'ref', 'Sender return (SB)', 'L'), ('out', 'out', 'Road-speed signal to the LH unit pin 34 (BL-SB)', 'R'), ('31', '31', 'Ground (SB)', 'R')], vnum='228',
  internal=[{'type': 'load', 'id': 'self', 'a': '+', 'b': '31', 'ohms': 400, 'note': 'The electronics draw current whether or not the car moves'},
            {'type': 'coil', 'id': 'sdet', 'a': '+', 'b': 'in', 'ohms': 1000, 'pull_in_v': 3, 'note': 'Stands in for the speedometer seeing sender pulses: needs the sender loop (GN-W, coil, SB) intact'},
            {'type': 'resistor', 'id': 'refg', 'a': 'ref', 'b': '31', 'ohms': 10},
            {'type': 'contact', 'id': 'sok', 'a': '+', 'b': 'n1', 'coil': 'sdet', 'ohms': 0.01},
            {'type': 'load', 'id': 'elec', 'a': 'n1', 'b': '31', 'ohms': 150, 'min_run_v': 8, 'note': 'The needle and odometer drive'},
            {'type': 'resistor', 'id': 'spout', 'a': 'n1', 'b': 'out', 'ohms': 4700, 'note': 'Road-speed output to the LH unit, present only while pulses arrive'}],
  active='elec',
  faults=[{'id': 'dead', 'label': 'Speedometer electronics dead (needle stays at zero)', 'effect': {'element': 'elec', 'open': True}},
          {'id': 'noout', 'label': 'Road-speed output to the LH unit failed (needle fine)', 'effect': {'element': 'spout', 'open': True}}],
  tests=[T('feed', 'Speedometer feed', 'Key on. Back-probe the cluster plug 233 feed to ground.', 'Battery voltage.', 'SPD228.+', 'BODY', 'on', ('EST',)),
         T('loop', 'Sender loop from the cluster', 'Key off. Unplug the cluster plug 233. Ohmmeter between the GN-W and SB sender wires.', 'Same as the sender itself (a few hundred ohms to about 1 kΩ). Open = broken wire or the plug at the differential.', None, 'BODY', None, ('EST',)),
         T('ac', 'Sender signal while a rear wheel turns', 'Rear wheels off the ground, in neutral. Meter on AC volts across GN-W and SB at the cluster plug. Turn a wheel by hand.', 'A small AC voltage that rises with speed (well under 1 V by hand). Nothing = sender, plug or wire.', None, None, None, ('EST',))],
  notes='Electronic speedometer: counts pulses from the rear-axle sender and passes a road-speed signal on to the LH unit. The sim stands in for the pulses with a small DC current through the sender loop, so any break in the loop stops the needle.', sources=['REG', 'B-390-50'], w=120)
P('SS229', 'load', 'Rear-axle speed sender', 'Speed sender', 'On the rear axle (differential housing), an inductive pickup with a 2-wire lead', (338, 4, 38),
  [('a', 'sig', 'Signal to the speedometer (GN-W)', 'L'), ('b', 'ret', 'Return (SB)', 'R')], vnum='229', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'coil', 'a': 'a', 'b': 'b', 'ohms': 900}],
  faults=[{'id': 'open', 'label': 'Sender coil open (speedometer dead, LH loses road speed)', 'effect': {'element': 'coil', 'open': True}},
          {'id': 'lead', 'label': 'Sender lead rotted at the differential clip (high resistance)', 'effect': {'element': 'coil', 'ohms_add': 20000}}],
  tests=[T('ohm', 'Sender coil resistance', 'Unplug the sender. Ohmmeter across its two pins.', 'A few hundred ohms to about 1 kΩ (estimate). Open = replace the sender.', None, 'BODY', None, ('EST',))],
  sources=['REG'], conf='estimate')
P('FG69', 'load', 'Fuel gauge', 'Fuel gauge', 'Instrument cluster', (190, 36, 95), [('+', '+', '10 V from the stabilizer', 'L'), ('-', 's', 'To the fuel sender (GR)', 'R')], vnum='69', icon='gauge', active='coil',
  internal=[{'type': 'load', 'id': 'coil', 'a': '+', 'b': '-', 'ohms': 55, 'min_run_v': 3}], sources=['H-12-33'], w=110)
P('TG70', 'load', 'Temperature gauge', 'Temp gauge', 'Instrument cluster', (190, 24, 95), [('+', '+', '10 V from the stabilizer', 'L'), ('-', 's', 'To the temperature sender (Y)', 'R')], vnum='70', icon='gauge', active='coil',
  internal=[{'type': 'load', 'id': 'coil', 'a': '+', 'b': '-', 'ohms': 55, 'min_run_v': 3}], sources=['H-12-33'], w=110,
  notes='TSB: a false-hot reading is often the sender or a ground, not the engine.')
P('FS57', 'load', 'Fuel level sender', 'Fuel sender', 'Top of the fuel tank, under the cargo floor access', (400, 0, 30), [('s', 's', 'From the gauge (GR)', 'L'), ('g', 'g', 'Ground', 'R')], vnum='57', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'e', 'a': 's', 'b': 'g', 'ohms': 180, 'when': {'fuel': ['empty']}}, {'type': 'resistor', 'id': 'h', 'a': 's', 'b': 'g', 'ohms': 70, 'when': {'fuel': ['half']}},
            {'type': 'resistor', 'id': 'f', 'a': 's', 'b': 'g', 'ohms': 12, 'when': {'fuel': ['full']}}],
  faults=[{'id': 'open', 'label': 'Sender wiper worn through (gauge stuck on empty)', 'effect': [{'element': 'e', 'open': True}, {'element': 'h', 'open': True}, {'element': 'f', 'open': True}]}],
  notes='Resistance values are typical for this type of sender (EST); check on the car.', sources=['B-390-50', 'EST'], conf='estimate', w=110)
P('TS58', 'load', 'Temperature sender (gauge)', 'Temp sender', 'Cylinder head (engine)', (115, 10, 82), [('s', 's', 'From the gauge (Y)', 'L'), ('g', 'g', 'Ground through its thread', 'R')], vnum='58', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'ntc', 'a': 's', 'b': 'g', 'ohms': 60}], sources=['B-390-50', 'H-12-33'], w=110)
P('OPS59', 'switch', 'Oil pressure switch', 'Oil switch', 'Engine block, left side', (120, 20, 50), [('a', 'a', 'From the oil lamp (SB)', 'L'), ('g', 'g', 'Grounds through the block when there is no pressure', 'R')], vnum='59',
  internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'g', 'ohms': 0.1, 'states': ['off', 'acc', 'on', 'crank'], 'label': 'No pressure'}],
  faults=[{'id': 'stuck', 'label': 'Switch shorted (lamp stays on running)', 'effect': {'element': 'sw', 'stuck': True}}],
  tests=[T('lamp', 'Lamp on running', 'If the oil lamp stays on with the engine running, check real oil pressure with a gauge before blaming the switch.', 'Lamp out within a second or two of starting.', src=('EST',))], sources=['B-390-50', 'H-12-33'], w=110)
P('PBS61', 'switch', 'Parking brake warning switch', 'Parking brake switch', 'Under the parking brake console', (230, 0, 35), [('a', 'a', 'From the lamp (BN, cluster 32/2)', 'L'), ('g', 'g', 'Ground when the lever is up', 'R')], vnum='61',
  internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'g', 'ohms': 0.1, 'when': {'pbrake': ['on']}, 'label': 'Pulled'}], sources=['B-390-51', 'H-12-33', 'HAYNES'], w=110)
P('BFW62', 'switch', 'Brake failure warning switch', 'Brake failure switch', 'On the brake master cylinder / valve', (140, 55, 85), [('a', 'a', 'From the lamp (GR, cluster 31/1)', 'L'), ('g', 'g', 'Ground when one brake circuit loses pressure', 'R')], vnum='62',
  internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'g', 'ohms': 0.1, 'when': {'pbrake': []}, 'label': 'Fault'}],
  faults=[{'id': 'tripped', 'label': 'Tripped (one brake circuit lost pressure)', 'effect': {'element': 'sw', 'stuck': True}}], sources=['B-390-51', 'H-12-33'], w=110)
bulb('OIL35', 'Oil pressure warning lamp', 'Oil lamp', 'Instrument cluster', (190, 34, 96), 1.2, 'Cluster feed from fuse 13', 'To the oil pressure switch (SB, 31/5)', '35', src=('H-12-33',))
bulb('PBL37', 'Parking brake warning lamp', 'Parking brake lamp', 'Instrument cluster', (190, 32, 96), 1.2, 'Cluster feed', 'To the parking brake switch (BN, 32/2)', '37', src=('H-12-33',))
bulb('BFL38', 'Brake failure warning lamp', 'Brake failure lamp', 'Instrument cluster', (190, 30, 96), 1.2, 'Cluster feed', 'To the brake failure switch (GR, 31/1)', '38', src=('H-12-33',))
bulb('BLT45', 'Fasten-belts reminder lamp', 'Belt lamp', 'Instrument cluster / dash', (190, 26, 96), 1.2, 'From the belt relay (Y)', 'Ground', '45', src=('B-390-52',))
P('BR94', 'module', 'Seat-belt reminder relay with chime (USA)', 'Belt relay', 'Under the left dash', (182, 40, 60),
  [('15', '15', 'Feed (BL-Y) from fuse 12', 'L'), ('8', '8', 'From the driver belt switch (BL)', 'L'), ('31', '31', 'Ground (SB)', 'L'), ('L', 'L', 'To the reminder lamp (Y)', 'R')], vnum='94',
  internal=[{'type': 'logic_switch', 'id': 'lamp', 'a': '15', 'b': 'L', 'ohms': 2, 'states': ['on', 'crank', 'run'], 'when': {'belt': ['off']}, 'needs': {'supply': '15', 'gnd': '31', 'min_v': 8}},
            {'type': 'load', 'id': 'self', 'a': '15', 'b': '31', 'ohms': 2000}, {'type': 'load', 'id': 'sense', 'a': '8', 'b': '31', 'ohms': 5000}],
  notes='The owner confirmed it chimes with the driver belt unbuckled and buckling stops it; there is no light in the buckle. Simplified: the real relay times the lamp and chime for a few seconds after key-on. The key-in chime (ignition switch S, R-W) and door switch input are not drawn.', sources=['B-390-52', 'INV'], w=120)
P('BS65', 'switch', 'Driver seat-belt switch', 'Belt switch', 'In the driver belt buckle', (240, 10, 40), [('a', 'a', 'To the belt relay (BL)', 'L'), ('g', 'g', 'Ground when unbuckled (SB)', 'R')], vnum='65',
  internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'g', 'ohms': 0.1, 'when': {'belt': ['off']}, 'label': 'Unbuckled'}], sources=['B-390-52'], w=110)

# rear defroster
DEFROST = {'id': 'defrost', 'label': 'Rear defroster', 'default': 'on', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'On'}]}
P('DSW176', 'switch', 'Rear defroster switch (with lamp)', 'Defroster switch', 'Centre panel', (182, 0, 80),
  [('15', '15', 'Feed (BL-Y) from fuse 12', 'L'), ('out', 'out', 'To the timer relay', 'R')], vnum='176',
  internal=[{'type': 'switch', 'id': 'sw', 'a': '15', 'b': 'out', 'ohms': 0.05, 'when': {'defrost': ['on']}, 'label': 'Push'}],
  notes='A momentary push button: the relay 175 timer keeps the grid on for about 10 minutes (car check 11).', sources=['B-390-52', 'H-12-40'], w=110)
P('DR175', 'relay', 'Heated rear window timer relay (USA)', 'Defroster relay', 'Under the dash, right of the steering column (CHARM: below the left dash)', (182, 10, 62),
  [('30', '30', 'Feed (2.5 BL-SB) from fuse 11', 'L'), ('86', '86', 'Trigger from the switch', 'L'), ('85', '85', 'Ground (SB)', 'R'), ('87', '87', 'Out (2.5 Y) to the grid', 'R')], vnum='175',
  internal=[{'type': 'coil', 'id': 'coil', 'a': '86', 'b': '85', 'ohms': 80, 'pull_in_v': 7}, {'type': 'contact', 'id': 'cont', 'a': '30', 'b': '87', 'coil': 'coil', 'ohms': 0.01, 'label': '30–87'}],
  faults=[{'id': 'dead', 'label': 'Timer relay dead', 'effect': {'element': 'coil', 'open': True}}], sources=['B-390-52', 'B-390-3'], w=110)
P('GRID88', 'load', 'Heated rear window (tailgate glass grid)', 'Rear window grid', 'Tailgate glass', (478, 0, 118), [('+', '+', 'Feed (Y) through the tailgate harness', 'L'), ('-', '−', 'Ground (1.5 SB) in the tailgate', 'R')], vnum='88', icon='heater', active='grid',
  internal=[{'type': 'load', 'id': 'grid', 'a': '+', 'b': '-', 'ohms': 1.3, 'min_run_v': 6}],
  faults=[{'id': 'tab', 'label': 'Broken feed tab on the glass', 'effect': {'element': 'grid', 'open': True}}, {'id': 'lines', 'label': 'Several grid lines broken (clears in stripes)', 'effect': {'element': 'grid', 'ohms': 2.2}}],
  tests=[T('amps', 'Grid current', 'Defroster on, engine running. Clamp meter on the Y feed.', 'About 10–12 A. Much less = broken lines or a tab.', src=('C-CHG',)),
         T('mid', 'Find a broken line', 'Defroster on. Touch the meter probe along each line, black on ground.', 'About half battery voltage at the middle of each good line. Full voltage past a point = break just after it.', src=('EST',))],
  sources=['B-390-51', 'B-390-52', 'H-12-40'], w=120)

# heated seats
SEATL = {'id': 'seatl', 'label': 'Driver seat heat', 'default': 'on', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'On'}]}
SEATR = {'id': 'seatr', 'label': 'Passenger seat heat', 'default': 'off', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'On'}]}
SEATT = {'id': 'seatt', 'label': 'Cushion', 'default': 'cold', 'options': [{'id': 'cold', 'label': 'Cold'}, {'id': 'warm', 'label': 'Warm (thermostat open)'}]}
def seatsw(id, side, ctlid, pos, out):
    P(id, 'switch', f'Heated seat switch, {side}', f'{side.capitalize()} seat switch', 'Parking-brake console', pos, [('15', '15', 'Feed (1.5 BL-R) from fuse 13', 'L'), ('out', 'out', f'To the seat ({out})', 'R')], vnum='155',
      internal=[{'type': 'switch', 'id': 'sw', 'a': '15', 'b': 'out', 'ohms': 0.05, 'when': {ctlid: ['on']}, 'label': 'On'}], sources=['B-390-51', 'PDF'], w=110)
seatsw('HSS_L', 'driver', 'seatl', (225, 6, 40), '1.5 BL-Y'); seatsw('HSS_R', 'passenger', 'seatr', (225, -6, 40), '1.5 BL-SB')
def seatpad(id, side, pos, vnum):
    P(id, 'load', f'{side} seat heater (cushion with thermostat + backrest)', f'{side} seat heater', f'{side} front seat, under the cover', pos,
      [('+', '+', 'Feed from the switch', 'L'), ('-', '−', 'Ground (SB)', 'R')], vnum=vnum, icon='heater', active='pads',
      internal=[{'type': 'switch', 'id': 'thermo', 'a': '+', 'b': 'x', 'ohms': 0.05, 'when': {'seatt': ['cold']}, 'label': 'Thermostat'},
                {'type': 'load', 'id': 'pads', 'a': 'x', 'b': '-', 'ohms': 2.6, 'min_run_v': 6}],
      faults=[{'id': 'pad', 'label': 'Heating element broken (common in worn seats)', 'effect': {'element': 'pads', 'open': True}},
              {'id': 'thermo', 'label': 'Thermostat stuck open', 'effect': {'element': 'thermo', 'open': True}}],
      tests=[T('ohm', 'Pad resistance', 'Unplug under the seat. Ohmmeter across the seat connector, cushion cold.', 'A few ohms (EST). Open = broken element or thermostat.', src=('EST',))],
      notes='The cushion pad has a built-in thermostat; the backrest pad is separate (Haynes).', sources=['B-390-51', 'HAYNES'], w=120)
seatpad('SEAT_L', 'Driver', (245, 38, 45), '89/90'); seatpad('SEAT_R', 'Passenger', (245, -38, 45), '122/123')

# power windows
WIN = {'id': 'win', 'label': 'Window switch', 'default': 'fl_down', 'options': [{'id': 'none', 'label': 'None'}, {'id': 'fl_up', 'label': 'Driver ↑'}, {'id': 'fl_down', 'label': 'Driver ↓'},
       {'id': 'fr_up', 'label': 'Passenger ↑'}, {'id': 'fr_down', 'label': 'Passenger ↓'},
       {'id': 'rl_up', 'label': 'Rear L ↑'}, {'id': 'rl_down', 'label': 'Rear L ↓'}, {'id': 'rr_up', 'label': 'Rear R ↑'}, {'id': 'rr_down', 'label': 'Rear R ↓'}]}
P('WR126', 'relay', 'Power window relay', 'Window relay', 'Behind the centre air louvers', (175, 0, 88),
  [('30', '30', 'Feed (1.5 BN) from fuse 10', 'L'), ('86', '86', 'Coil + (BL-Y) from fuse 12', 'L'), ('85', '85', 'Coil ground (SB)', 'R'), ('87', '87', 'Out (1.5 R) to the switches', 'R')], vnum='126',
  internal=[{'type': 'coil', 'id': 'coil', 'a': '86', 'b': '85', 'ohms': 80, 'pull_in_v': 7}, {'type': 'contact', 'id': 'cont', 'a': '30', 'b': '87', 'coil': 'coil', 'ohms': 0.01, 'label': '30–87'}],
  faults=[{'id': 'dead', 'label': 'Relay dead (no windows at all)', 'effect': {'element': 'coil', 'open': True}}], sources=['B-390-52', 'H-12-37', 'B-390-3'], w=110)
def winsw(id, name, up, down, pos, vnum):
    P(id, 'switch', name, name, 'Centre console switch panel (driver controls all four)', pos,
      [('in', '+', 'Feed (R) from the relay', 'L'), ('g', '−', 'Ground (SB)', 'L'), ('m1', 'M1', 'Motor wire 1', 'R'), ('m2', 'M2', 'Motor wire 2', 'R')], vnum=vnum,
      internal=[{'type': 'switch', 'id': 'u1', 'a': 'in', 'b': 'm1', 'ohms': 0.05, 'when': {'win': up}, 'label': 'Up'}, {'type': 'switch', 'id': 'u2', 'a': 'm2', 'b': 'g', 'ohms': 0.05, 'when': {'win': up}},
                {'type': 'switch', 'id': 'd1', 'a': 'in', 'b': 'm2', 'ohms': 0.05, 'when': {'win': down}, 'label': 'Down'}, {'type': 'switch', 'id': 'd2', 'a': 'm1', 'b': 'g', 'ohms': 0.05, 'when': {'win': down}}],
      faults=[{'id': 'worn', 'label': 'Switch contacts burnt (window slow or dead one way)', 'effect': {'element': 'd1', 'ohms_add': 2.5}}],
      tests=[T('rev', 'Motor wires reverse', 'Back-probe both motor wires while pressing the switch each way.', 'Battery voltage one way, then the polarity flips. Neither wire is a fixed ground.', src=('H-12-37',))], sources=['B-390-52', 'H-12-37'], w=110)
winsw('WS_FL', 'Driver window switch', ['fl_up'], ['fl_down'], (215, 4, 40), '184'); winsw('WS_FR', 'Passenger window switch', ['fr_up'], ['fr_down'], (215, -4, 40), '184/185')
winsw('WS_RL', 'Rear left window switch', ['rl_up'], ['rl_down'], (218, 4, 40), '184/137'); winsw('WS_RR', 'Rear right window switch', ['rr_up'], ['rr_down'], (218, -4, 40), '184/139')
for id, name, pos, vnum in (('WM_FL', 'Driver window motor', (170, 84, 70), '186'), ('WM_FR', 'Passenger window motor', (170, -84, 70), '187'),
                            ('WM_RL', 'Rear left window motor', (265, 84, 65), '138'), ('WM_RR', 'Rear right window motor', (265, -84, 65), '140')):
    mot(id, name, name.replace(' window motor', ' motor'), 'Inside the door', pos, 2.0, [('a', 'R', 'Motor wire (R)', 'L'), ('b', 'SB', 'Motor wire (SB)', 'L')], vnum, ('B-390-52', 'H-12-37'),
        notes='Wired R and SB, but the switch reverses them, so either can be + or −. Door wires break in the hinge boot.')

# blower and A/C
FAN = {'id': 'fan', 'label': 'Fan speed', 'default': '2', 'options': [{'id': '0', 'label': '0'}, {'id': '1', 'label': '1'}, {'id': '2', 'label': '2'}, {'id': '3', 'label': '3'}]}
AC = {'id': 'ac', 'label': 'A/C button', 'default': 'on', 'options': [{'id': 'off', 'label': 'Off'}, {'id': 'on', 'label': 'On'}]}
P('FSW76', 'switch', 'Heater fan switch', 'Fan switch', 'Centre panel, left knob of the climate controls', (183, 0, 75),
  [('in', 'in', 'Feed (4.0 W-SB) from fuse 3', 'L'), ('5', '5', 'A/C low-speed feed (W-R) from the A/C knob microswitch', 'L'), ('1', '1', 'Speed 1 out to the resistor pack', 'R'), ('2', '2', 'Speed 2 out to the resistor pack', 'R'), ('3', '3', 'Speed 3 out, straight to the blower', 'R')], vnum='76',
  internal=[{'type': 'switch', 'id': 's0', 'a': '5', 'b': '1', 'ohms': 0.02, 'when': {'fan': ['0']}, 'label': 'A/C low'},
            {'type': 'switch', 'id': 's1', 'a': 'in', 'b': '1', 'ohms': 0.02, 'when': {'fan': ['1']}, 'label': '1'},
            {'type': 'switch', 'id': 's2', 'a': 'in', 'b': '2', 'ohms': 0.02, 'when': {'fan': ['2']}, 'label': '2'},
            {'type': 'switch', 'id': 's3', 'a': 'in', 'b': '3', 'ohms': 0.02, 'when': {'fan': ['3']}, 'label': '3'}],
  tests=[T('out', 'Switch outputs', 'Key on, back-probe each output at the switch while turning the knob.', 'Battery voltage on the output for the selected speed only.', 'FSW76.3', 'BODY', None, ('EST',))],
  sources=['B-390-50', 'HAYNES'], w=110)
P('BRES76', 'load', 'Blower resistor pack', 'Blower resistors', 'Inside the heater box, in the air stream next to the blower (dash must come apart on a 240)', (172, -8, 62),
  [('1', '1', 'Speed 1 in from the fan switch', 'L'), ('2', '2', 'Speed 2 in from the fan switch', 'L'), ('out', 'out', 'Out to the blower motor', 'R')], vnum='76', icon='sensor', conf='estimate',
  internal=[{'type': 'resistor', 'id': 'r1', 'a': '1', 'b': '2', 'ohms': 1.2}, {'type': 'resistor', 'id': 'r2', 'a': '2', 'b': 'out', 'ohms': 0.6}],
  faults=[{'id': 'r', 'label': 'Resistor burnt open (only speed 3 works)', 'effect': {'element': 'r2', 'open': True}},
          {'id': 'r1', 'label': 'First coil open (speed 1 dead)', 'effect': {'element': 'r1', 'open': True}}],
  tests=[T('only3', 'Only high speed works', 'Fan works on 3 only.', 'Classic burnt blower resistor. Measure across the pack: about 0.6 Ω and 1.8 Ω (estimate).', src=('HAYNES',))],
  notes='Wire colours between the switch, resistors and motor are estimates (the drawing shows 1.0 BL and 1.0 GN at the motor).', sources=['B-390-50', 'HAYNES'], w=110)
mot('BLW75', 'Heater blower motor', 'Blower', 'Heater box, middle of the dash', (170, 0, 62), 1.1, [('+', '+', 'Feed (1.0 BL / GN) from the fan switch', 'L'), ('-', '−', 'Ground (1.0 SB) at the console right support', 'R')], '75', ('B-390-50', 'HAYNES'),
    notes='To bench-test, power the terminals through fused jumpers (Haynes).')
import lib as _lib
_lib.PARTS['BLW75']['internal'][0]['min_run_v'] = 3.5  # speed 1 runs at about 5 V through both resistors
P('ACS', 'switch', 'A/C button and thermostat', 'A/C switch', 'Centre panel; thermostat 107 at the evaporator', (183, -6, 78),
  [('in', 'in', 'Feed (1.0 BL-Y) from fuse 12', 'L'), ('lo', 'lo', 'Low-speed feed (W-R) to fan switch pin 5', 'L'), ('out', 'out', 'To the pressure switch', 'R')], vnum='107',
  internal=[{'type': 'switch', 'id': 'btn', 'a': 'in', 'b': 'x', 'ohms': 0.05, 'when': {'ac': ['on']}, 'label': 'A/C'},
            {'type': 'switch', 'id': 'stat', 'a': 'x', 'b': 'out', 'ohms': 0.05, 'label': 'Thermostat'},
            {'type': 'switch', 'id': 'micro', 'a': 'in', 'b': 'lo', 'ohms': 0.05, 'when': {'ac': ['on']}, 'label': 'Microswitch'}],
  faults=[{'id': 'thermo', 'label': 'Thermostat stuck open (no compressor)', 'effect': {'element': 'stat', 'open': True}},
          {'id': 'micro', 'label': 'Microswitch on the A/C knob stuck closed (fan forced on low, compressor stays off)', 'effect': {'element': 'micro', 'stuck': True}},
          {'id': 'knob', 'label': 'A/C knob turned past its off detent (fan forced on low and the compressor runs)', 'effect': [{'element': 'micro', 'stuck': True}, {'element': 'btn', 'stuck': True}]}],
  notes='From 1986 on, turning the A/C on also feeds the fan switch through a microswitch on the A/C knob and a W-R wire, so the fan runs at least on speed 1 even with its knob at 0. That stops the evaporator icing up. The feed comes from fuse 12, so it only works with the key on. One write-up says the W-R wire comes from the A/C relay instead; the forum sources say the knob microswitch.', sources=['B-390-50', 'REG', 'BB_ACMS', 'VF_WR'], w=110, conf='estimate')
P('PS223', 'switch', 'Receiver-drier pressure switch', 'Pressure switch', 'On the receiver-drier, right front of the engine bay', (40, -55, 70),
  [('a', 'a', 'From the A/C switch', 'L'), ('b', 'b', 'To the A/C relay (GN)', 'R')], vnum='223',
  internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'b', 'ohms': 0.05, 'label': 'Pressure OK'}],
  faults=[{'id': 'low', 'label': 'Open: refrigerant low (compressor never engages)', 'effect': {'element': 'sw', 'open': True}}],
  tests=[T('jump', 'Bridge the switch', 'Key on, A/C and fan on. Unplug and bridge the two wires briefly.', 'Clutch clicks in = switch open, usually because the system is low on refrigerant. Get it checked before running it bridged.', src=('EST',))], sources=['B-390-52'], w=110)
P('ACR129', 'relay', 'A/C relay (with delay)', 'A/C relay', 'Right side of the centre console, under the dash', (200, -15, 50),
  [('30', '30', 'Feed (1.0 BL-Y) from fuse 12', 'L'), ('86', '86', 'Trigger from the pressure switch (GN)', 'L'), ('85', '85', 'Ground (SB)', 'R'), ('87', '87', 'Out to the compressor clutch', 'R'), ('L15', 'L15', 'A/C-on signal to LH 15 (R-GR)', 'R')], vnum='129',
  internal=[{'type': 'coil', 'id': 'coil', 'a': '86', 'b': '85', 'ohms': 80, 'pull_in_v': 7}, {'type': 'contact', 'id': 'cont', 'a': '30', 'b': '87', 'coil': 'coil', 'ohms': 0.02, 'label': '30–87', 'states': ['run']},
            {'type': 'resistor', 'id': 'sig', 'a': '86', 'b': 'L15', 'ohms': 10}],
  faults=[{'id': 'dead', 'label': 'Relay dead', 'effect': {'element': 'coil', 'open': True}},
          {'id': 'welded', 'label': 'Contacts welded (compressor clutch stays engaged with the A/C off)', 'effect': {'element': 'cont', 'stuck': True}}],
  notes='Delays the compressor until the LH unit has opened the idle valve. Simplified here: the clutch only engages with the engine running.', sources=['B-390-52', 'REG', 'B-390-3'], w=110)
P('CLU105', 'load', 'A/C compressor clutch', 'Compressor clutch', 'Compressor, low on the right front of the engine', (86, -32, 40), [('+', '+', 'Feed from the A/C relay', 'L'), ('-', '−', 'Ground through the compressor body', 'R')], vnum='105', icon='clutch', active='coil',
  internal=[{'type': 'load', 'id': 'coil', 'a': '+', 'b': '-', 'ohms': 3.6, 'min_run_v': 7}],
  faults=[{'id': 'open', 'label': 'Clutch coil open', 'effect': {'element': 'coil', 'open': True}}],
  tests=[T('ohm', 'Clutch coil', 'Unplug. Ohmmeter from the clutch wire to the compressor body.', 'About 3–4 Ω (typical; EST).', src=('EST',))], sources=['B-390-52', 'HAYNES'], w=120)

# overdrive
OD = {'id': 'od', 'label': 'O/D button', 'default': 'off', 'options': [{'id': 'on', 'label': 'O/D on (normal)'}, {'id': 'off', 'label': 'O/D off (pressed)'}]}
P('ODR108', 'relay', 'Overdrive relay', 'O/D relay', 'Behind the centre air louvers', (175, 5, 88),
  [('5', '5', 'Feed (1.5 BL-SB) from fuse 11', 'L'), ('4', '4', 'Coil, grounded by the O/D button (GR)', 'L'), ('3', '3', 'Out (1.5 W) to the O/D solenoid', 'R'), ('L', 'L', 'Out (Y-R) to the O/D lamp', 'R')], vnum='108',
  internal=[{'type': 'coil', 'id': 'coil', 'a': '5', 'b': '4', 'ohms': 80, 'pull_in_v': 7}, {'type': 'contact', 'id': 'sol', 'a': '5', 'b': '3', 'coil': 'coil', 'ohms': 0.02, 'label': 'Solenoid'},
            {'type': 'contact', 'id': 'lamp', 'a': '5', 'b': 'L', 'coil': 'coil', 'ohms': 0.02, 'label': 'Lamp'}],
  faults=[{'id': 'dead', 'label': 'Relay dead (O/D can\'t be switched off)', 'effect': {'element': 'coil', 'open': True}}],
  notes='Pin functions are read from the 1990 drawing; which contact is 87 or 87a is not certain. Behaviour follows the AW71: solenoid powered = overdrive off.', sources=['B-390-51', 'HAYNES'], w=110)
P('ODB109', 'switch', 'O/D button (on the gear selector)', 'O/D button', 'Side of the gear selector knob', (230, 2.7, 61.5), [('a', 'a', 'From the relay (0.5 GR)', 'L'), ('g', 'g', 'Ground', 'R')], vnum='109',
  internal=[{'type': 'switch', 'id': 'sw', 'a': 'a', 'b': 'g', 'ohms': 0.1, 'when': {'od': ['off']}, 'label': 'Pressed'}],
  faults=[{'id': 'wire', 'label': 'Wire broken in the selector (common)', 'effect': {'element': 'sw', 'open': True}}], sources=['B-390-51'], w=110)
P('ODS220', 'load', 'AW71 overdrive solenoid', 'O/D solenoid', 'Left side of the transmission, with its connector and a harness clip', (190, 12, 30), [('+', '+', 'Feed (1.5 W) from the relay', 'L'), ('-', '−', 'Ground through the transmission case', 'R')], vnum='220', icon='solenoid', active='coil',
  internal=[{'type': 'load', 'id': 'coil', 'a': '+', 'b': '-', 'ohms': 13, 'min_run_v': 7}],
  faults=[{'id': 'open', 'label': 'Solenoid open', 'effect': {'element': 'coil', 'open': True}}],
  tests=[T('ohm', 'Solenoid resistance', 'Unplug at the transmission. Ohmmeter from the terminal to the case.', '13 Ω. It should pass air only when powered (Haynes 7B).', src=('HAYNES',))], sources=['B-390-51', 'HAYNES'], w=110)
bulb('ODL34', 'O/D OFF indicator lamp', 'O/D lamp', 'Instrument cluster (connector 34)', (190, 20, 96), 1.2, 'From the O/D relay (Y-R)', 'Ground', '111', src=('H-12-33', 'B-390-51'))

# radio
P('RAD178', 'module', 'Radio', 'Radio', 'Centre console (check whether it is the original Volvo unit: car check 7)', (185, 0, 70),
  [('acc', '+', 'Switched feed (1.5 Y-SB) from fuse 1', 'L'), ('mem', 'mem', 'Memory (GN) from fuse 8', 'L'), ('g', '−', 'Ground (SB, pin 9)', 'L'),
   ('fl', 'FL', 'Front left speaker (Y-W / W)', 'R'), ('fr', 'FR', 'Front right speaker (GR-Y / GR)', 'R'), ('rl', 'RL', 'Rear left speaker', 'R'), ('rr', 'RR', 'Rear right speaker', 'R')], vnum='178',
  internal=[{'type': 'load', 'id': 'amp', 'a': 'acc', 'b': 'g', 'ohms': 6, 'min_run_v': 9}, {'type': 'load', 'id': 'keep', 'a': 'mem', 'b': 'g', 'ohms': 3000},
            {'type': 'resistor', 'id': 'o1', 'a': 'acc', 'b': 'fl', 'ohms': 200}, {'type': 'resistor', 'id': 'o2', 'a': 'acc', 'b': 'fr', 'ohms': 200},
            {'type': 'resistor', 'id': 'o3', 'a': 'acc', 'b': 'rl', 'ohms': 200}, {'type': 'resistor', 'id': 'o4', 'a': 'acc', 'b': 'rr', 'ohms': 200}],
  faults=[{'id': 'dead', 'label': 'Radio dead', 'effect': {'element': 'amp', 'open': True}}],
  tests=[T('acc', 'Switched feed', 'Key at I. Back-probe the Y-SB wire at the radio plug.', 'Battery voltage. Dead radio + dead rear wiper = fuse 1.', 'RAD178.acc', 'BODY', 'acc', ('B-390-1',)),
         T('mem', 'Memory feed', 'Key off. Back-probe the GN wire.', 'Battery voltage. Missing = presets lost every time.', 'RAD178.mem', 'BODY', 'off', ('B-390-52',))],
  notes='Speaker outputs are audio, not DC: the meter values on them mean nothing. 9-pin radio plug: 1 fuse 8 (GN), 2 fuse 1, 3 antenna, 4/7 FL ±, 5/8 FR ±, 9 ground (CHARM). TSB: mirror popping in the audio.', sources=['B-390-52', 'INV'], w=130)
for id, name, pos, vnum in (('SPK_FL', 'Front left speaker', (175, 62, 88), '116'), ('SPK_FR', 'Front right speaker', (175, -62, 88), '117'),
                            ('SPK_RL', 'Rear left speaker (side trim beside the rear seat)', (338, 70, 80), '103'), ('SPK_RR', 'Rear right speaker (side trim beside the rear seat)', (338, -70, 80), '104')):
    P(id, 'load', name, name.split(' (')[0], name, pos, [('+', '+', 'From the radio', 'L'), ('-', '−', 'Return', 'R')], vnum=vnum, icon='sensor', conf='estimate',
      internal=[{'type': 'resistor', 'id': 'cone', 'a': '+', 'b': '-', 'ohms': 4}], sources=['B-390-52', 'OWNER'], w=110)

# SRS
P('SRS161', 'module', 'SRS control and sensor unit', 'SRS unit', 'Under the driver seat (with the standby power unit)', (240, 38, 25),
  [('5', '5', 'Feed (1.5 Y-SB) from ignition X', 'L'), ('1', '1', 'GN', 'L'), ('3', '3', 'Warning lamp (BN-SB)', 'R'), ('sq', 'sq+', 'Squib circuit out to the airbag (through the contact reel)', 'R'), ('sqr', 'sq−', 'Squib circuit back from the airbag', 'R'), ('g', 'g', 'Ground', 'L')], vnum='161',
  internal=[{'type': 'load', 'id': 'self', 'a': '5', 'b': 'g', 'ohms': 200}, {'type': 'logic_switch', 'id': 'lamp', 'a': '3', 'b': 'g', 'ohms': 5, 'states': ['acc', 'on'], 'needs': {'supply': '5', 'gnd': 'g', 'min_v': 8}},
            {'type': 'logic_switch', 'id': 'loop', 'a': '3', 'b': 'g', 'ohms': 5, 'needs': {'supply': '5', 'gnd': 'g', 'min_v': 8, 'loop_ohms': ['sq', 'sqr', 10000, 1.0, 4.0]}},
            {'type': 'resistor', 'id': 'g1', 'a': '1', 'b': 'g', 'ohms': 100000}, {'type': 'resistor', 'id': 'mon', 'a': '5', 'b': 'sq', 'ohms': 10000}, {'type': 'resistor', 'id': 'ret', 'a': 'sqr', 'b': 'g', 'ohms': 0.05}],
  notes='The lamp lights at key-on for a self-check and goes out when the system is OK. The unit also watches the resistance of the airbag loop (unit, contact reel, airbag and back) with a tiny current. Too high (over about 4 ohms here) stores code 5 and keeps the lamp on; too low stores code 4. Do not test anything in this circuit with a meter or test lamp.', sources=['B-390-52', 'REG', 'HAYNES'], w=130)
P('SRSL44', 'load', 'SRS warning lamp', 'SRS lamp', 'Instrument cluster', (190, 18, 96), [('+', '+', 'Cluster feed from fuse 13', 'L'), ('-', '−', 'To SRS unit pin 3 (BN-SB)', 'R')], vnum='44', icon='lamp', size3=1.5,
  internal=lamp(1.2), faults=LAMP_FAULT, sources=['B-390-51', 'REG'], w=110)
P('REEL159', 'load', 'Contact reel (clock spring)', 'Contact reel', 'Steering column, behind the wheel', (200, 37, 85), [('a', 'in', 'From the SRS unit', 'L'), ('b', 'out', 'To the airbag module', 'R')], vnum='159', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'r', 'a': 'a', 'b': 'b', 'ohms': 0.3}],
  faults=[{'id': 'open', 'label': 'Contact reel (clock spring) ribbon broken (SRS code 5)', 'effect': {'element': 'r', 'open': True}},
          {'id': 'worn', 'label': 'Contact reel ribbon cracking: high resistance (SRS code 5, may come and go)', 'effect': {'element': 'r', 'ohms_add': 3}},
          {'id': 'conn', 'label': 'Orange SRS connector under the column dirty or loose (SRS code 5)', 'effect': {'element': 'r', 'ohms_add': 2.5}}],
  tests=[T('code', 'SRS flash code', 'Key on, wait 15 s, ground the SRS test point (second fuse holder from the left in the fuse box on 1992 and earlier cars) for 2 seconds and count the lamp flashes.', 'Code 5 = airbag loop resistance too high: connector, contact reel or the airbag itself. Code 4 = too low (a short).', src=('VOC_SRS',)),
         T('safe', 'Before touching anything', 'Disconnect the battery negative and wait at least 10 minutes.', 'Never put an ohmmeter or test lamp on the airbag or its yellow wiring while connected.', src=('VOC_SRS',))],
  sources=['B-390-52', 'HAYNES'], w=110)
P('BAG160', 'load', 'Driver airbag module', 'Airbag', 'Steering wheel hub', (206, 37, 88), [('a', '+', 'Squib +', 'L'), ('b', '−', 'Squib −', 'R')], vnum='160', icon='sensor',
  internal=[{'type': 'resistor', 'id': 'sq', 'a': 'a', 'b': 'b', 'ohms': 2.1}],
  faults=[{'id': 'short', 'label': 'Airbag or its wiring shorted (SRS code 4)', 'effect': {'element': 'sq', 'ohms': 0.2}}],
  notes='Igniter resistance about 1.8 to 2.4 ohms (forum figure). Never measure it on the car.', sources=['B-390-52', 'HAYNES', 'BB_SRS5'], w=110)
P('SPU165', 'load', 'SRS standby power unit (probable)', 'Standby power', 'Under the driver seat', (245, 38, 25), [('a', '+', 'From the SRS unit', 'L'), ('b', '−', 'Ground', 'R')], vnum='165', icon='sensor', conf='estimate',
  internal=[{'type': 'resistor', 'id': 'c', 'a': 'a', 'b': 'b', 'ohms': 100000}], notes='Holds enough charge to fire the airbag for a while after the battery is disconnected.', sources=['B-390-52', 'REG'], w=110)

# ---- positions checked against the 1990 owner's manual controls key and the rebuilt 3D dashboard (Dec 8) ----
_LOC = {
 'HAZ27': ((192.5, 4.5, 82), 'Centre stack switch row, below the centre air vents'),
 'DSW176': ((192.5, -1.5, 82), 'Centre stack switch row, below the centre air vents (lamp in the switch)'),
 'RWS82': ((192.5, -7.5, 82), 'Centre stack switch row, below the centre air vents'),
 'FSW76': ((192.5, 8, 75), 'Climate panel on the centre stack, left knob; the resistors sit in the heater box'),
 'ACS': ((192.5, -11, 77.5), 'Climate panel on the centre stack, right end; thermostat 107 at the evaporator'),
 'RAD178': ((185, 0, 66), 'Centre stack, below the climate panel (check whether it is the original Volvo unit: car check 7)'),
 'CIG74': ((194.5, 8, 58), 'Bottom of the centre stack, beside the ashtray'),
 'HSS_L': ((217, 5, 49.2), 'Switch plate on the centre console, ahead of the gear selector (left switch)'),
 'HSS_R': ((217, -5, 49.2), 'Switch plate on the centre console, ahead of the gear selector (right switch)'),
 'WS_FL': ((217, 70.4, 77.2), "Driver door armrest switch pod (driver controls all four; 1990 owner's manual)"),
 'WS_FR': ((220.5, 70.4, 77.2), "Driver door armrest switch pod (driver controls all four; 1990 owner's manual)"),
 'WS_RL': ((224, 70.4, 77.2), "Driver door armrest switch pod (driver controls all four; 1990 owner's manual)"),
 'WS_RR': ((227.5, 70.4, 77.2), "Driver door armrest switch pod (driver controls all four; 1990 owner's manual)"),
 'BS65': ((246, 13.5, 47.5), 'In the driver belt buckle, beside the console'),
 'G_TGATE': ((481, 12, 86), 'Inside the tailgate, lower panel behind the trim'),
 'CTG': ((472, 40, 141.5), 'Rubber boot between the roof and the tailgate, at the left hinge'),
 'CARGO130': ((440, 73.5, 86), 'Cargo area left side panel, just below the side window'),
}
import lib
for _k, (_p, _t) in _LOC.items():
    lib.PARTS[_k]['location']['pos'] = list(_p)
    if _t: lib.PARTS[_k]['location']['text'] = _t
lib.PARTS['GRID88']['term3'] = {'+': [481.5, 57, 100], '-': [481.5, -57, 100]}  # bus-bar tabs at the lower corners of the glass
