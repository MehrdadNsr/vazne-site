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
# The figures we made ourselves (2026-12-30): their makers chose the angle.
OWN |= set('90-90-hip-stretch ab-coaster ab-wheel-rollout back-lever band-calf-press band-face-pull band-hip-thrust band-neck-flexion band-straight-arm-pulldown band-terminal-knee-extension band-triceps-pushdown banded-psoas-march barbell-rollout barbell-step-up bear-plank-hold behind-the-back-barbell-shrug behind-the-back-barbell-wrist-curl behind-the-back-cable-lateral-raise bent-over-plate-row board-press bodyweight-triceps-extension butt-kicks cable-high-row cable-hip-flexion cable-preacher-curl cable-romanian-deadlift cable-shrug cable-skull-crusher childs-pose clap-push-up commando-pull-up couch-stretch cross-body-crunch deficit-push-up depth-jump downward-dog dumbbell-glute-bridge dumbbell-renegade-row dumbbell-spider-curl dumbbell-squeeze-press elevated-pike-push-up feet-elevated-inverted-row flutter-kicks front-lever ghd-sit-up glute-ham-raise heel-taps hindu-push-up hip-airplane hollow-rock inchworm incline-cable-fly incline-skull-crusher jefferson-deadlift kas-glute-bridge kipping-pull-up kneeling-bench-lat-stretch kneeling-hip-flexor-stretch landmine-romanian-deadlift landmine-squat larsen-press lying-cable-curl lying-figure-four-stretch lying-lateral-neck-flexion machine-donkey-calf-raise machine-low-row machine-lying-single-leg-curl neck-harness-extension negative-nordic-curl negative-pull-up one-arm-push-up paused-barbell-bench-press pigeon-stretch pin-press plank-jacks plank-shoulder-tap plank-up-down plate-floor-press plate-neck-curl plate-neck-extension prone-i-y-t-raise prone-y-raise pseudo-planche-push-up reverse-nordic-curl reverse-plank reverse-snow-angel ring-push-up rolling-dumbbell-triceps-extension scissor-kicks seated-calf-extension-machine shrimp-squat side-lying-dumbbell-external-rotation single-arm-cable-curl skin-the-cat sledgehammer-tire-slam smith-machine-jm-press smith-machine-reverse-lunge smith-machine-romanian-deadlift smith-machine-split-squat spanish-squat spiderman-push-up spoto-press stability-ball-crunch stability-ball-knee-tuck stability-ball-pike stability-ball-rollout standing-cable-crunch standing-cable-leg-curl standing-dumbbell-radial-deviation standing-hamstring-stretch standing-quad-stretch stir-the-pot supine-elbow-row suspension-elbow-plank suspension-oblique-knee-tuck suspension-pull-up suspension-standing-fallout tib-bar-raise toe-touch-crunch tuck-front-lever tuck-planche viking-press wall-calf-stretch wall-handstand-hold wall-handstand-push-up wall-push-up wall-walk weighted-crunch weighted-plank wide-stance-leg-press windshield-wipers wrist-and-forearm-stretch'.split())
# Not readable from the front (the check of 2026-12-31).
OWN |= set('90-90-hip-switches abdominals-stretch-variation-one abdominals-stretch-variation-two b-stance-back-extension barbell-standing-calf-raise bench-dragon-flag dumbbell-figure-four-heels-elevated-hip-thrust dumbbell-heels-elevated-hip-thrust dumbbell-single-leg-hip-thrust dumbbell-situp dumbbell-standing-calf-raise frog-rock-backs kettlebell-hip-thrust lunge-sprint neck-curl neck-machine-extension prone-press-up-spinal-extension quadruped-bent-knee-hip-extension romanian-deadlift-hamstring-sweeps seated-chin-tuck-neck-retraction spiderman-stretch stability-ball-feet-elevated-push-up thoracic-extension-over-foam-roller'.split())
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
