"""The sample as one page that needs no server: python3 sample/pack.py <out.html> (after `npx vite build sample --outDir <dir>`, given second)."""
import base64, json, pathlib, re, sys
out, built = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
data = pathlib.Path(__file__).resolve().parents[3] / '3d/data'
names = ['clips/' + c + '-male.bin' for c in ('barbell-bench-press', 'barbell-squat', 'barbell-deadlift', 'neutral-grip-lat-pulldown', 'barbell-overhead-press')]
for n in ['rigs/body-grip-male', 'rigs/body-overhead-male'] + ['equipment/' + e for e in ('bar', 'bar-heavy', 'gym-olympic-flat-bench', 'gym-lat-pulldown', 'gym-lat-pulldown-1', 'set-5374c0a6544b')]:
    names += [n + '.json', n + '.bin']
files = {'/3d/data/' + n + '.gz': base64.b64encode((data / (n + '.gz')).read_bytes()).decode() for n in names}
skin = base64.b64encode((data / 'skins/male.jpg').read_bytes()).decode()
page = (built / 'index.html').read_text()
css = next(built.glob('assets/*.css')).read_text(); js = next(built.glob('assets/*.js')).read_text().replace('</script', '<\\/script')
page = re.sub(r'\s*<(script|link)[^>]*(assets)[^>]*>(</script>)?', '', page)
shim = '''const FILES=%s;const bytes=(s)=>Uint8Array.from(atob(s),(c)=>c.charCodeAt(0));const web=window.fetch.bind(window);
window.fetch=(u,o)=>{const f=FILES[String(u).split('?')[0]];return f?Promise.resolve(new Response(bytes(f))):web(u,o)};
Object.defineProperty(window,'caches',{value:undefined});
const src=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
Object.defineProperty(HTMLImageElement.prototype,'src',{...src,set(v){src.set.call(this,String(v).endsWith('/skins/male.jpg')?'data:image/jpeg;base64,%s':v)}});''' % (json.dumps(files), skin)
page = page.replace('</head>', '<style>' + css + '</style></head>').replace('</body>', '<script>' + shim + '</script><script type="module">' + js + '</script></body>')
out.write_text(page); print(out.stat().st_size // 1024, 'KB')
