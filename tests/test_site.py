"""Static checks for the whole site. Dependency-free: python3 tests/test_site.py (tools/check.sh runs it).

Covers: generated pages up to date, sitemap, canonical/hreflang, robots rules, every local link and asset,
download links in sync with assets/links.js, translations complete, no third-party fonts or trackers.
"""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://vazne.app'
LANGS = ['en', 'fa', 'ar', 'es']
HOMES = {'en': '/', 'fa': '/fa/', 'ar': '/ar/', 'es': '/es/'}
failures = []


def check(condition, message):
    if not condition:
        failures.append(message)


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def find(self, tag, **attrs):
        return [a for t, a in self.tags if t == tag and all(a.get(k) == v for k, v in attrs.items())]


def local(path):
    p = ROOT / unquote(path).lstrip('/')
    return p / 'index.html' if path.endswith('/') or path == '' else p


html_files = sorted(p for p in ROOT.rglob('*.html') if not any(part in ('src', 'tools', 'node_modules', '.git') for part in p.relative_to(ROOT).parts))
texts = {p: p.read_text(encoding='utf-8') for p in html_files}
pages = {p: Page(t) for p, t in texts.items()}

# 1. Generated parts are up to date
build = subprocess.run([sys.executable, str(ROOT / 'tools' / 'build.py'), '--check'], capture_output=True, text=True)
check(build.returncode == 0, 'tools/build.py --check: ' + (build.stdout + build.stderr).strip())

# 2. Sitemap: canonical URLs only, each page self-canonical and indexable, hreflang reciprocal
ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9', 'x': 'http://www.w3.org/1999/xhtml'}
sitemap = ET.parse(ROOT / 'sitemap.xml').getroot()
urls = [u.find('s:loc', ns).text for u in sitemap.findall('s:url', ns)]
check(len(urls) == len(set(urls)), 'sitemap has duplicates')
for home in HOMES.values():
    check(SITE + home in urls, f'sitemap misses {home}')
for download in ('/test/', '/fa/test/'):  # the download pages are for search since 2026-12-31
    check(SITE + download in urls, f'sitemap misses {download}')
titles, descriptions = {}, {}
for url in urls:
    path = local(urlsplit(url).path)
    check(path.exists(), f'sitemap URL without a file: {url}')
    if not path.exists():
        continue
    page, text = pages[path], texts[path]
    check(page.find('link', rel='canonical') == [{'rel': 'canonical', 'href': url}], f'{url}: canonical must be itself')
    check(not any('noindex' in a.get('content', '') for a in page.find('meta', name='robots')), f'{url}: indexed page has noindex')
    title = re.search(r'<title>(.*?)</title>', text, re.S).group(1)
    desc = page.find('meta', name='description')[0]['content']
    check(title not in titles, f'{url}: duplicate title with {titles.get(title)}')
    check(desc not in descriptions, f'{url}: duplicate description with {descriptions.get(desc)}')
    titles[title], descriptions[desc] = url, url
    check(page.find('meta', property='og:url') == [] or page.find('meta', property='og:url')[0]['content'] == url, f'{url}: og:url')
    alternates = {a['hreflang']: a['href'] for a in page.find('link', rel='alternate') if 'hreflang' in a}
    for lang, href in alternates.items():
        if lang == 'x-default':
            continue
        other = local(urlsplit(href).path)
        check(other.exists() and any(a.get('href') == url for a in pages[other].find('link', rel='alternate')), f'{url}: hreflang {lang} not reciprocal')
    for graph in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        for node in json.loads(graph)['@graph']:
            check(node['@type'] in ['WebSite', 'SoftwareApplication', 'WebPage', 'BreadcrumbList', 'Article', 'FAQPage', 'Organization', 'CollectionPage', 'ItemList', 'Person'], f'{url}: unexpected JSON-LD {node["@type"]}')
            check(not any(k in node for k in ['aggregateRating', 'review']), f'{url}: no invented ratings')
            # the only price allowed is "free" (owner, 2026-12-03)
            check('offers' not in node or (node['offers'].get('price') == '0' and node['@type'] == 'SoftwareApplication'), f'{url}: offers must be price 0')
for home_lang, home in HOMES.items():
    page = pages[local(home)]
    langs = {a['hreflang'] for a in page.find('link', rel='alternate') if 'hreflang' in a}
    check(langs == set(LANGS) | {'x-default'}, f'{home}: hreflang set {langs}')
    html_tag = page.find('html')[0]
    check(html_tag.get('lang') == home_lang and html_tag.get('dir') == ('rtl' if home_lang in ('fa', 'ar') else 'ltr'), f'{home}: lang/dir')

# 3. Robots rules
robots = (ROOT / 'robots.txt').read_text()
check('Sitemap: ' + SITE + '/sitemap.xml' in robots, 'robots.txt must point to the sitemap')
check('Disallow: /test' not in robots and 'Disallow: /fa/test' not in robots, 'do not Disallow the download pages')
# APKs (69 MB, replaced with every build) are not for search: old ones would show as 404 in Search Console (2026-12-11)
check(re.search(r'^Disallow: /download/$', robots, re.M) is not None, 'robots.txt must Disallow /download/')
check(not any('/download/' in u for u in urls), 'the APK folder must stay out of the sitemap')
# Download pages (/test/, owner 2026-12-16): Google Play + direct APK on both, the Iran-only VPN note on the Persian page only, no beta steps
check(not re.search(r'VPN|class="fix"|class="notice"', texts[ROOT / 'test/index.html']), 'test/: the English page must not carry the Iran-only help')
check('class="apk"' in texts[ROOT / 'test/index.html'], 'test/: the direct APK download is missing (owner, 2026-11-13: on both pages)')
check(all(k in texts[ROOT / 'fa/test/index.html'] for k in ('VPN', 'class="apk"')), 'fa/test/: VPN note or APK missing')
for p in ('test/index.html', 'fa/test/index.html'):
    check('data-link="androidStore"' in texts[ROOT / p], f'{p}: Google Play button missing')
    check(not re.search(r'testflight|apps/testing|groups\.google|data-step', texts[ROOT / p], re.I), f'{p}: beta / closed-testing leftovers')
# Every English page with a Persian twin sends Iran there (AGENTS.md rule 12)
for path, page in pages.items():
    twin = [a['href'][len(SITE):] for a in page.find('link', rel='alternate') if a.get('hreflang') == 'fa']
    rel = str(path.relative_to(ROOT))
    if twin and rel not in ('index.html', 'privacy/index.html', 'terms/index.html', 'delete-account/index.html') and page.find('html')[0].get('lang') == 'en':
        check(f'data-persian-page="{twin[0]}"' in texts[path], f'{rel}: lang.js must carry data-persian-page="{twin[0]}"')
# Persian-only guides (owner, 2026-11-12): self-canonical, fa hreflang only, FAQ + Article schema, linked from /fa/
FA_ONLY = ['beginner-3-day-program', '4-day-hypertrophy-program', 'push-pull-legs', 'home-workout-no-equipment',
           'workout-log-sheet', 'progressive-overload', 'warm-up-before-workout']
for g in FA_ONLY:
    url = f'{SITE}/fa/guides/{g}/'
    page, text = pages[ROOT / f'fa/guides/{g}/index.html'], texts[ROOT / f'fa/guides/{g}/index.html']
    check(url in urls, f'{g}: missing from the sitemap')
    check({a['hreflang']: a['href'] for a in page.find('link', rel='alternate') if 'hreflang' in a} == {'fa': url}, f'{g}: hreflang must be fa → itself only')
    check('"FAQPage"' in text and '"Article"' in text, f'{g}: FAQPage + Article schema')
    check(len(re.search(r'<title>(.*?)</title>', text).group(1)) <= 60, f'{g}: title over 60 characters')
    check(len(page.find('meta', name='description')[0]['content']) <= 155, f'{g}: description over 155 characters')
    check(text.count('<h1') == 1, f'{g}: exactly one h1')
    check(f'href="/fa/guides/{g}/"' in texts[ROOT / 'fa/index.html'], f'{g}: not linked from /fa/')
    check(not re.search(r'[0-9]', re.sub(r'<[^>]+>|https?://\S+|&[#\w]+;', '', text.split('<main', 1)[1].split('</main>')[0])), f'{g}: Latin digit in the body')
# The Persian guide cluster (SEO pass 2, 2026-12-03): every guide is on /fa/guides/ and /fa/, links to 2+ guides in its
# text and 3 in «راهنماهای مرتبط», has a 3-step breadcrumb through /fa/guides/ and an Article with a writer and dates
ALL_FA = sorted(p.name for p in (ROOT / 'fa/guides').iterdir() if p.is_dir())
check(f'{SITE}/fa/guides/' in urls, '/fa/guides/ missing from the sitemap')
for g in ALL_FA:
    text = texts[ROOT / f'fa/guides/{g}/index.html']
    check(f'href="/fa/guides/{g}/"' in texts[ROOT / 'fa/guides/index.html'], f'{g}: not on /fa/guides/')
    body = text.split('<article', 1)[1].split('</article>')[0]
    check(len(set(re.findall(r'href="/fa/guides/([^"/]+)/"', body)) - {g}) >= 2, f'{g}: fewer than 2 links to other guides in the text')
    related_block = re.search(r'<!-- related -->(.*?)<!-- /related -->', text, re.S)
    check(bool(related_block) and len(re.findall(r'<a href="/fa/guides/', related_block.group(1))) >= 2 and related_block.group(1).count('<li>') == 3, f'{g}: «راهنماهای مرتبط» needs 3 links, 2 of them guides')
    graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', text, re.S).group(1))['@graph']
    article = next((n for n in graph if n['@type'] == 'Article'), {})
    check(article.get('datePublished') and article.get('dateModified'), f'{g}: Article needs both dates')
    crumbs = next((n for n in graph if n['@type'] == 'BreadcrumbList'), {}).get('itemListElement', [])
    check([c['item'] for c in crumbs][:2] == [f'{SITE}/fa/', f'{SITE}/fa/guides/'], f'{g}: breadcrumb must go through /fa/guides/')
    check('class="updated"' in text, f'{g}: «آخرین به‌روزرسانی» line missing')
    for img in re.findall(r'<img [^>]*>', body):
        check(all(k in img for k in ('width=', 'height=', 'alt="', 'loading="lazy"')), f'{g}: image without size, alt or lazy loading')
titles = [re.search(r'<title>(.*?)</title>', t, re.S).group(1) for path, t in texts.items() if '<title>' in t]
check(len(titles) == len(set(titles)), 'two pages share a title')
for path in ['404.html']:
    check(any('noindex' in a.get('content', '') for a in pages[ROOT / path].find('meta', name='robots')), f'{path} needs noindex')

# Pages with a source in src/pages/ (2026-12-31): sizes for search, one h1, structured data, honest wording, Persian digits
SOURCES = sorted(p.name[:-5].rsplit('.', 1) for p in (ROOT / 'src/pages').glob('*.html'))
ROOT_PAGES = {'what-is-vazne', 'faq', 'features'}
for slug, lang in SOURCES:
    where = HOMES[lang] + (f'{slug}/' if slug in ROOT_PAGES else f'guides/{slug}/')
    text, page = texts[local(where)], pages[local(where)]
    main = re.sub(r'<[^>]+>', ' ', text.split('<main', 1)[1].split('</main>')[0])
    check(SITE + where in urls, f'{where}: missing from the sitemap')
    check(len(re.search(r'<title>(.*?)</title>', text).group(1).replace('&amp;', '&')) <= 60, f'{where}: title over 60 characters')
    check(len(page.find('meta', name='description')[0]['content']) <= 155, f'{where}: description over 155 characters')
    check(text.count('<h1') == 1, f'{where}: exactly one h1')
    check('"FAQPage"' in text and '"BreadcrumbList"' in text, f'{where}: FAQPage + BreadcrumbList')
    check(not re.search(r'cutting-edge|certified|award-winning|#1\b|ad ?block', main, re.I), f'{where}: a claim we cannot prove')
    check(not re.search(r'\b(Tra|wallet)\b', main), f'{where}: names something the app does not show')
    if lang == 'fa':
        check(not re.search(r'[0-9]', main.replace('Fit4Less', '')), f'{where}: Latin digit in the body')
        check(not re.search(r'[يك]', main), f'{where}: Arabic ye / kaf')
    if slug not in ROOT_PAGES and lang == 'en':
        check(f'href="{where}"' in texts[ROOT / 'guides/index.html'], f'{where}: not on /guides/')

# Who made it (owner, 2026-12-30): one footer line with both names on every page, his line at the end of every guide and nowhere
# else, and the same Person / Organization @id in the structured data as on Mehrdad's other sites
PERSON_ID, ORG_ID = 'https://mehrdadkhani.com/#person', 'https://trafactor.com/#organization'
ME, STUDIO = '<a href="https://mehrdadkhani.com/" rel="author">', '<a href="https://trafactor.com/">'
OLD_FOOTER_LINE = {'privacy/index.html', 'terms/index.html'}  # until PR #14 is merged (tools/build.py has the same set)
for path, text in texts.items():
    rel = str(path.relative_to(ROOT))
    if '<footer' in text and rel not in OLD_FOOTER_LINE:
        foot = text.split('<footer', 1)[1].split('</footer>')[0]
        times = 2 if rel == 'delete-account/index.html' else 1  # that page carries both languages
        check(foot.count(ME) == foot.count(STUDIO) == times, f'{rel}: footer needs one link to Trafactor and one to Mehrdad Khani')
    guide = re.fullmatch(r'(fa/)?guides/[^/]+/index\.html', rel)
    check(text.count('class="byline"') == (1 if guide else 0), f'{rel}: the writer\'s line belongs at the end of a guide, once')
    if guide:
        end = text.split('</article>')[0].rstrip().removesuffix('<!-- /byline -->')
        check(end.endswith('</p>') and '<p class="byline">' in end[-400:] and ME in end[-400:], f'{rel}: the writer\'s line must close the article and link to his site')
    check('vazne.app/#org' not in text, f'{rel}: old Organization @id')
    for graph in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        nodes = json.loads(graph)['@graph']
        for node in nodes:
            if node['@type'] == 'Article':
                check(node['author'].get('@id') == PERSON_ID and node['publisher'].get('@id') == ORG_ID, f'{rel}: Article author / publisher')
            if node['@type'] == 'SoftwareApplication':
                check(node['creator'] == {'@id': PERSON_ID} and node['publisher'] == {'@id': ORG_ID} and {PERSON_ID, ORG_ID} <= {n.get('@id') for n in nodes},
                      f'{rel}: app creator / publisher')

# 4. Every local link and asset exists; fragments exist; external new tabs are safe
for path, page in pages.items():
    rel = path.relative_to(ROOT)
    ids = {a['id'] for _, a in page.tags if 'id' in a}
    check(len(ids) == len([a for _, a in page.tags if 'id' in a]), f'{rel}: duplicate id')
    for tag, attrs in page.tags:
        if tag == 'a' and attrs.get('target') == '_blank':
            check('noopener' in attrs.get('rel', ''), f'{rel}: target=_blank without rel=noopener: {attrs.get("href")}')
        for attr in ('href', 'src'):
            target = attrs.get(attr, '')
            u = urlsplit(target)
            if u.netloc == 'vazne.app' and u.scheme == 'https':
                u = u._replace(scheme='', netloc='')  # our own absolute links are checked like local ones
            if not target or u.scheme or u.netloc:
                continue
            if u.path:
                dest = local(u.path) if u.path.startswith('/') else local(str(path.parent.relative_to(ROOT) / u.path))
                check(dest.exists(), f'{rel}: broken link {target}')
                # a folder without the trailing slash is a 301 on GitHub Pages ("Page with redirect" in Search Console)
                check(not (dest.is_dir() and (dest / 'index.html').exists()), f'{rel}: link to a folder without the trailing slash: {target}')
                if u.fragment and dest.exists() and dest.suffix == '.html':
                    check(f'id="{u.fragment}"' in texts.get(dest, ''), f'{rel}: missing #{u.fragment} in {u.path}')
            elif u.fragment:
                check(u.fragment in ids, f'{rel}: missing #{u.fragment}')
    text = texts[path]
    check('fonts.googleapis' not in text and 'googletagmanager' not in text and 'http://' not in re.sub(r'xmlns(:\w+)?="http://[^"]*"', '', text),
          f'{rel}: third-party font, tracker or plain http')

for css in (ROOT / 'assets').glob('*.css'):
    for url in re.findall(r'url\((/[^)]+)\)', css.read_text()):
        check(local(url.strip('"\'')).exists(), f'{css.name}: missing {url}')

# 5. Download links: the HTML fallbacks match assets/links.js
links = dict(re.findall(r"(\w+): '([^']*)'", (ROOT / 'assets' / 'links.js').read_text()))
for path, page in pages.items():
    for tag, attrs in page.tags:
        key = attrs.get('data-link')
        if not key or key == 'iosAppStore':
            continue
        expected = links['iosAppStore'] if key == 'ios' else links.get(key)
        check(attrs.get('href') == expected, f'{path.relative_to(ROOT)}: data-link={key} href {attrs.get("href")} != links.js {expected}')
for home_lang, home in HOMES.items():
    text = texts[local(home)]
    # Android: Google Play on every home page (production since 2026-12-16)
    android = links['androidStore']
    check(f'class="store" href="{android}"' in text, f'{home}: Android button must go to {android}')
    check('class="store" data-link="ios"' in text, f'{home}: iPhone button must use the ios link')

# 6. Translations complete (same keys in every language)
def keys(d, prefix=''):
    out = set()
    for k, v in d.items():
        out |= keys(v, prefix + k + '.') if isinstance(v, dict) else {prefix + k}
    return out
strings = {lang: json.loads((ROOT / 'src' / 'i18n' / f'{lang}.json').read_text(encoding='utf-8')) for lang in LANGS}
for lang in LANGS[1:]:
    check(keys(strings[lang]) - {'_note'} == keys(strings['en']) - {'_note'}, f'src/i18n/{lang}.json keys differ from en.json')
    check(len(strings[lang]['faq']['items']) == len(strings['en']['faq']['items']), f'{lang}: FAQ count')

# 7. Repository hygiene: nothing published that should not be
for bad in ['.env', 'node_modules', 'secrets', '.pem', '.p8', 'service-account']:
    check(not any(bad in str(p) for p in ROOT.rglob('*') if '.git' not in p.parts), f'unexpected file matching {bad}')

if failures:
    print('FAIL\n- ' + '\n- '.join(failures))
    sys.exit(1)
print(f'PASS: {len(html_files)} pages, {len(urls)} sitemap URLs, links, hreflang, robots, download links, translations')
