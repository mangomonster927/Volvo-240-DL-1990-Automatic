"""Bundle every circuit into index.html.  python3 build.py [--local | --offline]
--offline writes ../volvo240_wiring_v2.html (the copy at the top of the repository): one file with three.js inlined, no internet needed."""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
local = '--local' in sys.argv
offline = '--offline' in sys.argv
order = json.load(open(os.path.join(H, 'src/circuits/order.json'), encoding='utf-8'))
circ = [json.load(open(os.path.join(H, 'src/circuits', o + '.json'), encoding='utf-8')) for o in order]
bundle = {'circuits': circ}
ov = os.path.join(H, 'src/circuits/overlap.json')   # made by test/overlap.js: what each shared part's faults do in every system
if os.path.exists(ov): bundle['overlap'] = json.load(open(ov, encoding='utf-8'))
fm = os.path.join(H, 'src/circuits/faultmap.json')   # made by test/faultmap.js: what every fault does to each system's outputs
if os.path.exists(fm): bundle['faultmap'] = json.load(open(fm, encoding='utf-8'))
s = json.dumps(bundle, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
h = open(os.path.join(H, 'src/app.html'), encoding='utf-8').read().replace('/*__DATA__*/', s).replace('/*__CAR3D__*/', open(os.path.join(H, 'src/car3d.js'), encoding='utf-8').read())
if local:
    h = h.replace('https://cdn.jsdelivr.net/npm/three@0.147.0/', 'node_modules/three/')
    h = h.replace('<link href="https://fonts.googleapis.com', '<link data-x href="about:blank')
if offline:
    for url, f in (('https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js', 'node_modules/three/build/three.min.js'),
                   ('https://cdn.jsdelivr.net/npm/three@0.147.0/examples/js/controls/OrbitControls.js', 'node_modules/three/examples/js/controls/OrbitControls.js')):
        tag = f'<script src="{url}"></script>'; assert tag in h, url
        js = open(os.path.join(H, f), encoding='utf-8').read().replace('</script', '<\\/script')
        h = h.replace(tag, '<script>' + js + '</script>')
    import re
    h = re.sub(r'<link[^>]*fonts\.(googleapis|gstatic)\.com[^>]*>', '', h)
    assert 'cdn.jsdelivr' not in h
out = os.path.join('..', 'volvo240_wiring_v2.html') if offline else ('index_local.html' if local else 'index.html')
open(os.path.join(H, out), 'w', encoding='utf-8', newline='').write(h)
print(len(circ), 'circuits,', len(h) // 1024, 'KB')
