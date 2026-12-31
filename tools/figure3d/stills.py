"""PNG stills -> vazne-media: python3 stills.py <png folder> <vazne-media folder>. Cut to the figure, square, 640 px."""
import json, pathlib, sys
from PIL import Image, ImageChops

src, repo = map(pathlib.Path, sys.argv[1:])
picked = json.load(open(pathlib.Path(__file__).parent / 'picked.json'))
manifest = json.load(open(repo / 'manifest.json'))
total = 0
for id in picked:
    im = Image.open(src / f'{id}.png').convert('RGB')
    x0, y0, x1, y1 = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).convert('L').point(lambda v: 255 * (v > 12)).getbbox()
    side = round(max(x1 - x0, y1 - y0) * 1.06)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    cut = Image.new('RGB', (side, side), 'white')
    cut.paste(im, (side // 2 - cx, side // 2 - cy))
    to = repo / 'ex' / id / 'figure.webp'
    to.parent.mkdir(exist_ok=True)
    cut.resize((640, 640), Image.LANCZOS).save(to, 'WEBP', quality=82, method=6)
    total += to.stat().st_size
    entry = {'file': f'ex/{id}/figure.webp', 'bytes': to.stat().st_size, 'w': 640, 'h': 640, 'author': 'Mustafa Cihat Aykaş', 'license': 'MIT',
             'license_url': 'https://github.com/cihataykas/talktofit-3d-exercises/blob/main/LICENSE',
             'source': 'https://github.com/cihataykas/talktofit-3d-exercises', 'figure': True}
    manifest[id] = [entry, *(m for m in manifest.get(id, []) if not m.get('figure'))]
json.dump(manifest, open(repo / 'manifest.json', 'w'), indent=1, ensure_ascii=False)
print(len(picked), 'stills', total // 1000, 'KB')
