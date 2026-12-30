"""Makes 3d/data and src/list.json from a copy of the TalktoFit repo: python3 export.py <copy> <picked.json> <front.json>

picked.json: {bank exercise id: clip id}. front.json: {clip id: {"front": [seen, all], "home": [...]}} in pixels of the body;
a clip that hides its body from the front starts at its own angle ("own" in list.json)."""
import gzip, json, pathlib, shutil, struct, sys

src, picked, front = pathlib.Path(sys.argv[1]) / 'data', json.load(open(sys.argv[2])), json.load(open(sys.argv[3]))
here = pathlib.Path(__file__).resolve().parent
out = here.parents[1] / '3d' / 'data'
catalog = {c['id']: c for c in json.load(open(src / 'catalog.json'))}
# Lying moves that can't be read from the front, chosen by eye from the stills.
OWN = set('archer-push-up b-stance-hip-thrust back-extension band-leg-curl barbell-floor-press barbell-glute-bridge barbell-hip-thrust barbell-skullcrusher bicycle-crunches bodyweight-knee-push-ups burpee cat-camel crunches decline-push-up dumbbell-leg-curl dumbbell-pullover dumbbell-skullcrusher fire-hydrants floor-press frog-pump hollow-body-hold incline-push-up inverted-row kettlebell-floor-press lying-straight-leg-raise machine-hip-thrust nordic-hamstring-curl pike-push-up reverse-crunch reverse-hyperextension seal-row single-leg-hip-thrust sit-up suspension-pike v-up'.split())
shared, listing = set(), {}


def pack(path):
    to = out / (path + '.gz')
    to.parent.mkdir(parents=True, exist_ok=True)
    to.write_bytes(gzip.compress((src / path).read_bytes(), 9, mtime=0))


for clip in sorted(set(picked.values())):
    seen, a, h = *front[clip]['front'], front[clip]['home'][1]
    listing[clip] = {'m': [m['share'] for m in catalog[clip]['muscles']]}
    if clip in OWN or not (seen >= .85 * a and a >= .62 * h):
        listing[clip]['own'] = 1
    for sex in ('male', 'female'):
        raw = (src / f'clips/{clip}-{sex}.bin').read_bytes()
        head = json.loads(raw[8:struct.unpack('<I', raw[4:8])[0]].rstrip(b'\0 ').decode())
        shared.add('rigs/' + head['rig'])
        shared |= {'equipment/' + n for n in [head.get('prop'), head.get('stationary'), *(p[0] for p in head.get('pieces', [])), *head.get('rigid', [])] if n}
        pack(f'clips/{clip}-{sex}.bin')
for name in shared:
    pack(name + '.json')
    pack(name + '.bin')
(out / 'skins').mkdir(exist_ok=True)
for sex in ('male', 'female'):
    shutil.copy(src / f'skins/{sex}.jpg', out / 'skins')
json.dump(listing, open(here / 'src' / 'list.json', 'w'), separators=(',', ':'))
files = [f for f in out.rglob('*') if f.is_file()]
print(len(listing), 'clips,', len(shared), 'shared,', len(files), 'files,', round(sum(f.stat().st_size for f in files) / 1e6), 'MB')
