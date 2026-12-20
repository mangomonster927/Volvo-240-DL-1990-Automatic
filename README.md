# Volvo 240 DL 1990 Automatic: interactive wiring diagram

An interactive wiring diagram of a 1990 Volvo 240 DL wagon (US, B230F, LH-Jetronic 2.4, EZ-116K ignition, AW71 automatic), built for diagnosing and repairing electrical problems.

Pick an electrical system, switch between the 2D diagram and the 3D car, set the key position, gear selector and switches, show volts, amps or ohms along a circuit, break parts to see what a fault does, and see how everything connects.

![2D diagram of the fuel pump circuit](docs/screenshot_2d.jpg)
![3D car showing where the fuel pump circuit's parts sit](docs/screenshot_3d.jpg)

## How to use it

No installation is needed. Download [`volvo240_wiring_v2.html`](volvo240_wiring_v2.html) and open it in any web browser, on a computer or a phone. The file works offline, so it is handy in the garage.

What it can do:

- **21 circuits**, plus an "All circuits" view of the whole car: power feeds and starting, charging, fuel pump, ignition, fuel injection, headlights, parking lights, turn signals, brake and reverse lights, interior lights, wipers, horn, gauges, rear defroster, heated seats, power windows, blower and A/C, overdrive, radio and the airbag (SRS) warning lamp.
- **2D diagram and 3D car.** Tap any part or wire and it lights up in both views, so you can see where it is in the car.
- **Live simulation.** Choose a key position (off, I, II, cranking, running) and switch settings, and watch where power flows. Show volts, amps or ohms to know what a meter should read at each point.
- **Common problems.** Each circuit lists real complaints owners report. Pick one and the simulator hides the fault behind it for you to track down.
- **Mystery fault** hides a random fault to practise diagnosing.
- **Shared parts** shows which parts two systems have in common, for when two things fail at once.
- **Find the cause** ranks faults by how many of your symptoms they explain.

## Sources

Wiring was drawn from the Bentley and Haynes manuals and from [CHARM manuals](https://charm.li/Volvo/1990/240%20L4-2.3L%20SOHC%20VIN%2088%20B230F/). The source for each circuit is listed in its description. Parts marked "estimated position" have not been checked on the car yet.

**This likely has some inaccuracies. Use it at your own risk**, and confirm with a meter or test lamp before you cut or splice anything.

## Changing the diagram

The HTML file is built from the files in [`source/`](source/). The circuits are data, not code, so fixing a wire or adding a circuit means editing the generator in `source/gen/`. [`source/DATA_FORMAT.md`](source/DATA_FORMAT.md) describes the format.

You need Python 3, Node.js and Google Chrome (set `CHROME` to its path if it is not at `/usr/bin/google-chrome`).

```
cd source
npm install                 # three.js and puppeteer, for the offline build and the tests
python3 gen/main.py         # regenerate src/circuits/*.json from gen/
python3 validate.py         # check every circuit
python3 build.py --local    # index_local.html for the tests
node test/smoke.js          # load every circuit in headless Chrome and check the simulation
node test/overlap.js        # refresh the "Shared parts" data
node test/faultmap.js       # refresh the "Find the cause" data
python3 build.py --offline  # write ../volvo240_wiring_v2.html, the single offline file
```

## License

[CC0 1.0](LICENSE): public domain.
