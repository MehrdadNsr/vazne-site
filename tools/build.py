"""Build the generated parts of vazne.app. Dependency-free; run from the repo root after editing src/:

    python3 tools/build.py          # write the pages
    python3 tools/build.py --check  # exit 1 if any page is out of date (tests run this)

What it writes:
- The home page in every language (/, /fa/, /ar/, /es/) from src/home.html + src/i18n/<lang>.json.
- The shared top bar and footer of every other page, between the markers <!-- nav --> … <!-- /nav -->
  and <!-- footer --> … <!-- /footer --> (and the writer's line of the hand-written guides, <!-- byline -->). Everything outside the markers is hand-written: edit it in place.
- Every page that has a source in src/pages/<slug>.<lang>.html (guides, What is Vazne, FAQ, Features): the whole page is
  generated from the JSON in its first comment + the HTML below it (format: README «A guide or information page»).
- /guides/ (the English list) and sitemap.xml (with hreflang alternates).
"""
import html as html_lib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
SITE = 'https://vazne.app'
VERSION = '2026123103'  # bump to make browsers fetch changed CSS/JS

# App version 4 (owner, 2026-12-31: write all of it now). On the day version 4 is in both stores: V4_LIVE = True, a new VERSION, build. Texts use
#   [[v4]]                       a small «coming in version 4» after a feature; gone when V4_LIVE
#   [[v4|text today|text then]]  two wordings of the same spot
V4_LIVE = False
V4_MARK = {'en': '(coming in version 4)', 'fa': '(به‌زودی در نسخهٔ ۴)', 'ar': '(قريبًا في الإصدار 4)', 'es': '(próximamente en la versión 4)'}

LANGS = ['en', 'fa', 'ar', 'es']  # order of the language menu
RTL = {'fa', 'ar'}
HOME = {'en': '/', 'fa': '/fa/', 'ar': '/ar/', 'es': '/es/'}
TESTER = {'en': '/test/?lang=en', 'fa': '/fa/test/'}
PLAY_STORE = 'https://play.google.com/store/apps/details?id=com.vazne.app'
APP_STORE = 'https://apps.apple.com/app/id6815885757'  # the same link as iosAppStore in assets/links.js
# Who made it (owner, 2026-12-30), in the short form shared by all of Mehrdad's sites: author / publisher of the guides, creator /
# publisher of the app and the site. The @id values are the same everywhere; the full versions are only on those two sites.
PERSON = {'@type': 'Person', '@id': 'https://mehrdadkhani.com/#person', 'name': 'Mehrdad Khani', 'url': 'https://mehrdadkhani.com/'}
ORG = {'@type': 'Organization', '@id': 'https://trafactor.com/#organization', 'name': 'Trafactor', 'url': 'https://trafactor.com/'}
MADE_BY = {'creator': {'@id': PERSON['@id']}, 'publisher': {'@id': ORG['@id']}}
# These two pages keep the footer line they had until PR #14 (privacy and terms for app version 4) is merged; then empty this set and build.
OLD_FOOTER_LINE = {'privacy/index.html', 'terms/index.html'}

# Pages other than the home pages. path -> languages it exists in (language -> URL path).
# 'bilingual' pages hold English and Persian in one HTML (legal.js shows one); their chrome carries both.
PAGES = {
    'fa/guides/workout-tracker/index.html': {'lang': 'fa', 'alt': {'en': '/guides/workout-tracker/', 'fa': '/fa/guides/workout-tracker/'}},
    'fa/guides/import-workout-plan/index.html': {'lang': 'fa', 'alt': {'en': '/guides/import-workout-plan/', 'fa': '/fa/guides/import-workout-plan/'}},
    'fa/guides/track-workout-progress/index.html': {'lang': 'fa', 'alt': {'en': '/guides/track-workout-progress/', 'fa': '/fa/guides/track-workout-progress/'}},
    # Persian-only guides (owner, 2026-11-12: written for Persian search; exception to AGENTS.md rule 12)
    'fa/guides/beginner-3-day-program/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/beginner-3-day-program/'}},
    'fa/guides/4-day-hypertrophy-program/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/4-day-hypertrophy-program/'}},
    'fa/guides/push-pull-legs/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/push-pull-legs/'}},
    'fa/guides/home-workout-no-equipment/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/home-workout-no-equipment/'}},
    'fa/guides/workout-log-sheet/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/workout-log-sheet/'}},
    'fa/guides/progressive-overload/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/progressive-overload/'}},
    'fa/guides/warm-up-before-workout/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/warm-up-before-workout/'}},
    # The list of the Persian guides (owner, 2026-12-03; Persian-only like the guides it lists)
    'fa/guides/index.html': {'lang': 'fa', 'alt': {'fa': '/fa/guides/'}},
    'privacy/index.html': {'lang': 'bilingual', 'alt': {'en': '/privacy/?lang=en', 'fa': '/privacy/?lang=fa'}},
    'terms/index.html': {'lang': 'bilingual', 'alt': {'en': '/terms/?lang=en', 'fa': '/terms/?lang=fa'}},
    'delete-account/index.html': {'lang': 'bilingual', 'alt': {'en': '/delete-account/?lang=en', 'fa': '/delete-account/?lang=fa'}},
    '404.html': {'lang': 'en', 'alt': HOME},
    # Download page (was the tester page until 2026-12-16): English at /test/; lang.js sends Iran's time zone (or a
    # saved Persian choice) to /fa/test/, which alone has the Iran (VPN) note. Both have the direct APK.
    'test/index.html': {'lang': 'en', 'alt': TESTER, 'tester_page': True},
    'fa/test/index.html': {'lang': 'fa', 'alt': TESTER, 'tester_page': True},
}
# Pages in the sitemap besides the home pages (404 is left out on purpose; the pages of src/pages/ and the download page are added below).
SITEMAP = [
    {'fa': '/fa/guides/'},
    {'fa': '/fa/guides/beginner-3-day-program/'},
    {'fa': '/fa/guides/4-day-hypertrophy-program/'},
    {'fa': '/fa/guides/push-pull-legs/'},
    {'fa': '/fa/guides/home-workout-no-equipment/'},
    {'fa': '/fa/guides/workout-log-sheet/'},
    {'fa': '/fa/guides/progressive-overload/'},
    {'fa': '/fa/guides/warm-up-before-workout/'},
    {'en': '/privacy/'}, {'en': '/terms/'}, {'en': '/delete-account/'},
]
# <lastmod> for pages changed since the sitemap got dates (2026-11-12); bump a page's date when its content changes.
LASTMOD = {path: '2026-11-12' for path in list(HOME.values()) + ['/fa/guides/import-workout-plan/'] + [f'/fa/guides/{g}/' for g in (
    'beginner-3-day-program', '4-day-hypertrophy-program', 'push-pull-legs', 'home-workout-no-equipment',
    'workout-log-sheet', 'progressive-overload', 'warm-up-before-workout')]}
# SEO pass 2 (2026-12-03): the Persian home, the new guides list and the guides whose text changed
LASTMOD.update({path: '2026-12-03' for path in ['/fa/', '/fa/guides/'] + [f'/fa/guides/{g}/' for g in (
    'import-workout-plan', 'workout-log-sheet', 'workout-tracker', 'track-workout-progress', 'progressive-overload',
    'home-workout-no-equipment', 'warm-up-before-workout')]})
# 2026-12-03 (later): en/ar/es home titles / descriptions, the privacy AI paragraph; delete-account date line (text of 1 Dec)
LASTMOD.update({path: '2026-12-03' for path in ['/', '/ar/', '/es/', '/privacy/']})
LASTMOD['/delete-account/'] = '2026-12-01'

# The Persian guides, in the order shown on /fa/ («راهنماها») and on /fa/guides/: (url, title, one-line description).
# The guides are written for Persian search; the other home pages have no such list.
FA_GUIDES = [
    ('/fa/guides/workout-log-sheet/', 'جدول ثبت تمرین باشگاه با نمونهٔ آماده',
     'ستون‌های لازم، یک روز پرشده، فایل خالی برای چاپ و راه خواندن دفتر قبل از جلسهٔ بعد.'),
    ('/fa/guides/workout-tracker/', 'ثبت دقیق تمرین بدنسازی، ست به ست',
     'برای هر حرکت چه بنویسی و چرا ست انجام‌شده را جدا از ست برنامه نگه داری.'),
    ('/fa/guides/track-workout-progress/', 'خواندن پیشرفت تمرین با توجه به شرایط',
     'تاریخچه، گزارش هفتگی و اندازه‌های بدن را درست کنار هم بگذار و زود نتیجه نگیر.'),
    ('/fa/guides/progressive-overload/', 'اضافه‌بار تدریجی به زبان ساده',
     'کی وزنه را بیشتر کنی، کی تکرار را، و کی تمرین را سبک کنی؛ با قانون دو مرحله‌ای.'),
    ('/fa/guides/beginner-3-day-program/', 'برنامه بدنسازی ۳ روزه برای مبتدی‌ها',
     'جدول کامل سه روز کل بدن، انتخاب وزنهٔ اول و راه پیشرفت هفته به هفته.'),
    ('/fa/guides/4-day-hypertrophy-program/', 'برنامه حجمی ۴ روزه بالاتنه و پایین‌تنه',
     'چهار روز تمرین برای عضله‌سازی، با شدت مناسب هر ست و روش پیشرفت.'),
    ('/fa/guides/push-pull-legs/', 'برنامه پوش پول لگ، سه یا شش روزه',
     'روزهای فشاری، کششی و پا با جدول کامل، فاصلهٔ بین روزها و اشتباه‌های رایج.'),
    ('/fa/guides/home-workout-no-equipment/', 'برنامه تمرینی خانگی بدون دستگاه',
     'سه روز تمرین با وزن بدن، از نسخهٔ آسان تا سخت هر حرکت، بدون هیچ وسیله‌ای.'),
    ('/fa/guides/warm-up-before-workout/', 'گرم کردن قبل از تمرین بدنسازی',
     'روتین ۸ تا ۱۲ دقیقه‌ای: حرکت‌های عمومی، تحرک مفصل‌ها و ست‌های سبک قبل از وزنهٔ اصلی.'),
    ('/fa/guides/import-workout-plan/', 'وارد کردن برنامه تمرینی از عکس، PDF یا متن',
     'برنامهٔ کاغذی یا پیامی مربی را بدون تایپ دوباره به گوشی بیاور و قبل از ذخیره چکش کن.'),
]
FA_GUIDE_TITLE = {url: title for url, title, _ in FA_GUIDES}
# «راهنماهای مرتبط» at the end of each Persian guide (generated between <!-- related --> markers): three guides each.
RELATED = {
    'import-workout-plan': ['workout-log-sheet', 'workout-tracker', 'beginner-3-day-program'],
    'workout-log-sheet': ['progressive-overload', 'workout-tracker', 'import-workout-plan'],
    'workout-tracker': ['workout-log-sheet', 'track-workout-progress', 'import-workout-plan'],
    'track-workout-progress': ['progressive-overload', 'workout-log-sheet', 'workout-tracker'],
    'progressive-overload': ['beginner-3-day-program', 'workout-log-sheet', 'track-workout-progress'],
    'beginner-3-day-program': ['progressive-overload', 'warm-up-before-workout', 'workout-log-sheet'],
    '4-day-hypertrophy-program': ['push-pull-legs', 'progressive-overload', 'beginner-3-day-program'],
    'push-pull-legs': ['4-day-hypertrophy-program', 'progressive-overload', 'warm-up-before-workout'],
    'home-workout-no-equipment': ['beginner-3-day-program', 'warm-up-before-workout', 'progressive-overload'],
    'warm-up-before-workout': ['beginner-3-day-program', 'progressive-overload', 'home-workout-no-equipment'],
}

ICON = {
    'logo': '<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="4" aria-hidden="true"><path d="M4 14v12m7-17v22m18-22v22m7-17v12M11 20h18"/></svg>',
    'arrow': '<svg class="icon arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>',
    'check': '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="m5 12 4 4 10-10"/></svg>',
    'globe': '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3Z"/></svg>',
    'android': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="M5 17V12a7 7 0 0 1 14 0v5H5Z"/><path d="m7.5 6.5-1.5-2.5m10.5 2.5 1.5-2.5"/><circle cx="9" cy="11" r=".6" fill="currentColor"/><circle cx="15" cy="11" r=".6" fill="currentColor"/></svg>',
    'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><rect x="6.5" y="2.5" width="11" height="19" rx="2.5"/><path d="M10.5 5h3"/></svg>',
}

def v4(lang, value):
    """Resolve the version 4 marks in a text, or in every text of a list / dict."""
    if isinstance(value, dict):
        return {k: v4(lang, v) for k, v in value.items()}
    if isinstance(value, list):
        return [v4(lang, v) for v in value]
    if not isinstance(value, str):
        return value
    value = re.sub(r'\[\[v4\|(.*?)\|(.*?)\]\]', lambda m: m.group(2 if V4_LIVE else 1), value, flags=re.S)
    return re.sub(r' ?\[\[v4\]\]', '' if V4_LIVE else f' <small class="v4">{V4_MARK[lang]}</small>', value)


STRINGS = {lang: v4(lang, json.loads((SRC / 'i18n' / f'{lang}.json').read_text(encoding='utf-8'))) for lang in LANGS}


def get(lang, key):
    value = STRINGS[lang]
    for part in key.split('.'):
        value = value[part]
    return value


def digits(lang, text):
    """Persian pages use Persian digits; the others keep 0-9."""
    text = str(text)
    return text.translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')) if lang == 'fa' else text


def esc(text):
    return text.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


# ---------- shared chrome ----------

def t(lang, key):
    """Chrome string; for bilingual pages, both English and Persian (CSS shows the one in use)."""
    if lang == 'bilingual':
        return f'<span data-only="en">{get("en", key)}</span><span data-only="fa">{get("fa", key)}</span>'
    return get(lang, key)


def legal(lang, path):
    """Links to the legal pages open in the visitor's language when it exists there."""
    return path if lang in ('en', 'bilingual') else f'{path}?lang={"fa" if lang == "fa" else "en"}'


ANDROID_STORE = PLAY_STORE


def android_url(lang):
    """Android button: Google Play on every page (production since 2026-12-16, owner). The direct APK for visitors in
    Iran, where Google Play doesn't open, is on the download page (/test/, /fa/test/), linked under the buttons."""
    return ANDROID_STORE


def tester_url(lang):
    """Download page (Google Play, direct APK, App Store; formerly the tester page). Persian pages link straight to the
    Persian one; the rest to /test/ (English, or Persian for Iran)."""
    return '/fa/test/' if lang == 'fa' else '/test/'


def lang_menu(lang, alternates):
    if not alternates:
        return ''
    current = 'en' if lang == 'bilingual' else lang
    items = []
    for code in LANGS:
        if code not in alternates:
            continue
        here = ' aria-current="true"' if code == current and lang != 'bilingual' else ''
        href = '/?lang=en' if alternates[code] == '/' else alternates[code]
        items.append(f'<li><a href="{href}" hreflang="{code}" lang="{code}" data-set-lang="{code}"{here}>{STRINGS[code]["name"]}</a></li>')
    if lang == 'bilingual':
        summary = f'<span data-only="en">EN</span><span data-only="fa">FA</span>'
        label = 'Language / زبان'
    else:
        summary = f'<span>{STRINGS[lang]["short"]}</span>'
        label = f'{get(lang, "chrome.language")}: {STRINGS[lang]["name"]}'
    return (f'<details class="lang-menu"><summary aria-label="{esc(label)}">{ICON["globe"]}{summary}</summary>'
            f'<ul>{"".join(items)}</ul></details>')


def nav(lang, alternates, home_page=False, tester_page=False):
    base = 'fa' if lang == 'bilingual' else lang
    home = HOME[base] if lang != 'bilingual' else '/'
    if home_page:
        links = (f'<a href="#experience">{t(lang, "chrome.experience")}</a><a href="#progress">{t(lang, "chrome.progress")}</a>'
                 f'<a href="#faq">{t(lang, "chrome.faq")}</a>')
    elif lang == 'bilingual':
        links = ''.join(f'<a href="{HOME[c]}{anchor}" data-only="{c}">{get(c, key)}</a>'
                        for anchor, key in (('', 'chrome.about'), ('#faq', 'chrome.faq')) for c in ('en', 'fa'))
    else:
        info = lang if lang in ('fa', 'ar') else 'en'
        links = f'<a href="{page_url("what-is-vazne", info)}">{t(lang, "chrome.about")}</a><a href="{page_url("faq", info)}">{t(lang, "chrome.faq")}</a>'
        if info != 'ar':
            links += f'<a href="{HOME[info]}guides/">{t(lang, "chrome.guides")}</a>'
    tester = '' if tester_page else f'<a class="tag tester-tag" href="{tester_url(lang)}">{t(lang, "chrome.tester")}</a>'
    label = get('en' if lang == 'bilingual' else lang, 'chrome.nav_label')
    home_label = get('en' if lang == 'bilingual' else lang, 'chrome.home_label')
    return (f'<nav class="topbar" aria-label="{esc(label)}">'
            f'<a href="{home}" class="brand" aria-label="{esc(home_label)}">{ICON["logo"]}vazne<span class="tagline" lang="en">YOUR GYM BUDDY</span></a>'
            f'<div class="navlinks">{links}</div>'
            f'<div class="navright">{lang_menu(lang, alternates)}{tester}</div></nav>')


def credit(lang):
    """The footer line «Built by Trafactor · Founded by Mehrdad Khani», each name linked to its own site."""
    if lang == 'bilingual':
        return ''.join(f'<span data-only="{c}">{credit(c)}</span>' for c in ('en', 'fa'))
    return (get(lang, 'chrome.credit')
            .replace('{trafactor}', f'<a href="{ORG["url"]}">{get(lang, "chrome.trafactor")}</a>')
            .replace('{mehrdad}', f'<a href="{PERSON["url"]}" rel="author">{get(lang, "chrome.mehrdad")}</a>'))


def byline(lang):
    """The end of a guide: one line on the whole app (owner, 2026-12-31), then the writer's line. Who he is, never a trainer or medical title (owner, 2026-12-30)."""
    about = f'<p class="about-app">{v4(lang, CHROME[lang]["about"])}</p>'
    return about + f'<p class="byline">{CHROME[lang]["byline"].replace("{mehrdad}", f"""<a href="{PERSON["url"]}" rel="author">{get(lang, "chrome.mehrdad")}</a>""")}</p>'


def footer(lang, home_page=False, old_line=False):
    base = 'en' if lang == 'bilingual' else lang
    guide = '/fa/guides/' if lang == 'fa' else '/guides/'
    info = lang if lang in ('fa', 'ar') else 'en'
    info_attr = ' hreflang="en"' if lang == 'es' else ''
    guide_attr = ' hreflang="en"' if lang in ('ar', 'es') else ''
    motion = (f'<button class="plain" id="motion" type="button" aria-pressed="true" data-on="{esc(get(lang, "chrome.motion_on"))}" '
              f'data-off="{esc(get(lang, "chrome.motion_off"))}">{get(lang, "chrome.motion_on")}</button>') if home_page else ''
    old_credit = ('<a href="https://mehrdadkhani.com/" rel="author"><span data-only="en">Made by Mehrdad Khani</span>'
                  '<span data-only="fa">ساختهٔ مهرداد خانی</span></a>')
    languages = ''.join(f'<a href="{"/?lang=en" if c == "en" else HOME[c]}" hreflang="{c}" lang="{c}" data-set-lang="{c}">{STRINGS[c]["name"]}</a>' for c in LANGS)
    return (f'<footer class="site-footer"><span lang="en">VAZNE © 2026 &nbsp;/&nbsp; YOUR GYM BUDDY</span>'
            f'<div class="footer-links" aria-label="{esc(get(base, "chrome.footer_label"))}">{motion}'
            f'<a href="{legal(lang, "/privacy/")}">{t(lang, "chrome.privacy")}</a>'
            f'<a href="{legal(lang, "/terms/")}">{t(lang, "chrome.terms")}</a>'
            f'<a href="{legal(lang, "/delete-account/")}">{t(lang, "chrome.delete")}</a>'
            f'<a href="{page_url("what-is-vazne", info)}"{info_attr}>{t(lang, "chrome.about")}</a>'
            f'<a href="{page_url("faq", info)}"{info_attr}>{t(lang, "chrome.faq")}</a>'
            f'<a href="{guide}"{guide_attr}>{t(lang, "chrome.guides")}</a>'
            f'<a href="{tester_url(lang)}">{t(lang, "chrome.testers")}</a>'
            f'<a href="mailto:support@vazne.app">support@vazne.app</a>'
            f'{old_credit if old_line else f"<span>{credit(lang)}</span>"}</div>'
            f'<div class="footer-langs">{languages}</div></footer>')


# ---------- home pages ----------

def head_links(lang):
    url = SITE + HOME[lang]
    out = [f'<link rel="canonical" href="{url}">']
    out += [f'<link rel="alternate" hreflang="{c}" href="{SITE}{HOME[c]}">' for c in LANGS]
    out.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}/">')
    out += [f'<meta property="og:locale:alternate" content="{STRINGS[c]["meta"]["og_locale"]}">' for c in LANGS if c != lang]
    return '\n'.join(out)


V4_FEATURES = ['Food diary and calorie counter with barcode scan', 'Period tracker', 'Mood log', 'Recovery, breathing and stretching', 'Health numbers from your watch']


def app_node():
    """The app as structured data. Free on both stores (owner, 2026-12-03); no ratings (tests: nothing invented)."""
    return {
        '@type': 'SoftwareApplication', '@id': SITE + '/#app', 'name': 'Vazne', 'alternateName': 'وزنه', 'url': SITE + '/',
        # HealthApplication is schema.org's value; "Health & Fitness" is the App Store's own category name
        'applicationCategory': 'HealthApplication', 'applicationSubCategory': 'Health & Fitness',
        'operatingSystem': 'iOS, watchOS, Android', 'inLanguage': ['en', 'fa', 'ar'] + ['es'] * V4_LIVE,
        'downloadUrl': SITE + '/test/', 'installUrl': [APP_STORE, PLAY_STORE], 'sameAs': [APP_STORE, PLAY_STORE],
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'category': 'free'},
        **MADE_BY,
        'description': plain(v4('en', 'Complete health, wellbeing and gym app, free on iPhone, Android and Apple Watch: an AI coach that plans your training, a workout log, meal plans with calories, sleep tracking, habits and progress[[v4|. Coming in version 4: calorie counter, period tracker, mood log and recovery.|, calorie counter, period tracker, mood log and recovery.]]')),
        'image': SITE + '/social-card.png',
        'featureList': V4_FEATURES * V4_LIVE + ['AI coach that builds programs and a long-term path', 'Weight and repetition logging, offline', 'Next weight suggested from your last workouts',
                        'Rest timer', 'Weekly report with sets per muscle', 'Records, charts and workout history', 'Sleep tracking', 'Weekly meal plan with calories and protein', 'Recipes and shopping list', 'Habit counters', 'Body measurements and progress photos',
                        'Apple Watch app', 'Camera Coach (beta)', 'Exercise library and articles', 'Kilograms and pounds',
                        'Workout plan and history import'],
    }


def json_ld(lang):
    url = SITE + HOME[lang]
    graph = [
        {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'Vazne', 'alternateName': ['وزنه', 'Vazne App'], 'inLanguage': LANGS, **MADE_BY},
        PERSON,
        ORG,
        app_node(),
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': re.sub('&amp;', '&', get(lang, 'meta.title')),
         'description': get(lang, 'meta.description'), 'inLanguage': lang,
         'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#app'}},
    ]
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)


# Root page only: send a first-time visitor to their region's language (assets/lang.js decides; never for crawlers).
AUTO_LANGUAGE = '<script src="/assets/lang.js?v={v}" data-auto-language></script>'


HOME_GUIDES = {  # the guides shown on the home page (all of them are on /guides/ and /fa/guides/)
    'en': ['first-week-at-the-gym', 'how-many-days-a-week', 'beginner-machine-workout', 'beginner-workout-for-women', 'track-workout-progress',
           'gym-membership-cost-canada', 'free-workout-app', 'workout-app-comparison'],
    'fa': ['first-week-at-the-gym', 'ramadan-workout', 'how-many-days-a-week', 'workout-app-comparison'],
}


def guides_section(lang):
    """Guides on the English and Persian home pages, right after the hero. /fa/ also keeps its ten first guides."""
    if lang not in HOME_GUIDES:
        return ''
    rows = [(page_url(s, lang), SOURCES[s][lang]['list_title'], SOURCES[s][lang]['list_desc']) for s in HOME_GUIDES[lang]]
    if lang == 'fa':
        rows += [g for g in FA_GUIDES if g[0].split('/')[3] in HAND_FA]
    links = ''.join(f'<li><a href="{url}"><b>{title}</b><small>{desc}</small></a></li>' for url, title, desc in rows)
    title, text, every = {'en': ('Training guides', 'Start the gym, train well and see your progress. In plain words.', 'All guides'),
                          'fa': ('راهنماهای تمرین', 'برنامهٔ آماده، ثبت تمرین و پیشرفت؛ به زبان ساده و با مثال.', 'همهٔ راهنماهای وزنه')}[lang]
    return (f'<section class="guides" id="guides" aria-labelledby="guides-title">\n<h2 id="guides-title">{title}</h2>\n'
            f'<p>{text}</p>\n<ul>{links}</ul>\n<a class="all-guides" href="{HOME[lang]}guides/">{every} {ICON["arrow"]}</a>\n</section>\n')


def everything_section(lang):
    """«Everything in one app» on the home page, right after the hero: the whole breadth, one card per part."""
    words = get(lang, 'everything')
    cards = ''.join(f'<li><b>{title}</b><small>{text}</small></li>' for title, text in words['items'])
    return (f'<section class="guides everything" id="everything" aria-labelledby="everything-title">\n<h2 id="everything-title">{words["title"]}</h2>\n'
            f'<p>{words["text"]}</p>\n<ul>{cards}</ul>\n<a class="all-guides" href="{words["href"]}"{words["attrs"]}>{words["more"]} {ICON["arrow"]}</a>\n</section>\n')


def guides_index():
    """The list on /fa/guides/ (between <!-- guides-list --> markers)."""
    return '<ul class="guide-list">' + ''.join(
        f'<li><a href="{url}"><h2>{title}</h2><p>{desc}</p></a></li>' for url, title, desc in FA_GUIDES) + '</ul>'


def related(slug):
    """«راهنماهای مرتبط» at the end of a Persian guide (between <!-- related --> markers)."""
    links = ''.join(f'<li><a href="/fa/guides/{g}/">{FA_GUIDE_TITLE[f"/fa/guides/{g}/"]}</a></li>' for g in RELATED[slug])
    return f'<nav class="related" aria-labelledby="related-title"><h2 id="related-title">راهنماهای مرتبط</h2><ul>{links}</ul></nav>'


def render_home(lang):
    template = (SRC / 'home.html').read_text(encoding='utf-8')
    template = re.sub(r'\{\{> ([\w.-]+)\}\}', lambda m: (SRC / 'partials' / m.group(1)).read_text(encoding='utf-8').strip(), template)
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in get(lang, 'faq.items'))
    values = {
        'lang': lang, 'dir': 'rtl' if lang in RTL else 'ltr', 'url': SITE + HOME[lang], 'v': VERSION,
        'head_links': head_links(lang), 'json_ld': json_ld(lang), 'faq_items': faq,
        'auto_language': AUTO_LANGUAGE.format(v=VERSION) if lang == 'en' else f'<script src="/assets/lang.js?v={VERSION}"></script>',
        'nav': nav(lang, HOME, home_page=True), 'footer': footer(lang, home_page=True),
        'arrow': ICON['arrow'], 'arrow_icon': ICON['arrow'], 'check_icon': ICON['check'],
        'android_icon': ICON['android'], 'phone_icon': ICON['phone'], 'tester_url': tester_url(lang), 'android_url': android_url(lang),
        'everything_section': everything_section(lang), 'guides_section': guides_section(lang),
        # Persian / Arabic text is drawn in Estedad: fetch it with the CSS, not after it (no late font swap)
        'font_preload': '<link rel="preload" href="/assets/Estedad.woff2" as="font" type="font/woff2" crossorigin>\n' if lang in RTL else '',
        'hero.plates_4': get(lang, 'hero.plates').replace('{n}', digits(lang, 4)),
    }
    for n in ['01', '02', '03', '8', '10', '20', '50', '60', '100']:
        values['n' + n] = digits(lang, n)

    def fill(match):
        key = match.group(1)
        if key in values:
            return values[key]
        value = get(lang, key)
        if not isinstance(value, str):
            raise KeyError(key)
        return value
    html = re.sub(r'\{\{([\w.]+)\}\}', fill, template)
    leftover = re.findall(r'\{\{[^}]*\}\}', html)
    assert not leftover, leftover
    return html


def home_path(lang):
    return ROOT / ('index.html' if lang == 'en' else f'{lang}/index.html')


# ---------- other pages: replace the marked regions ----------

def render_page(path, spec):
    html = (ROOT / path).read_text(encoding='utf-8')
    lang = spec['lang']
    regions = {
        'nav': nav(lang, spec['alt'], tester_page=spec.get('tester_page', False)),
        'footer': footer(lang, old_line=path in OLD_FOOTER_LINE),
    }
    if '<!-- guides-list -->' in html:
        regions['guides-list'] = guides_index()
    if '<!-- byline -->' in html:
        regions['byline'] = byline(lang)
    if '<!-- related -->' in html:
        regions['related'] = related(path.split('/')[2])
    if '<!-- barbell -->' in html:  # optional: the small turning barbell (tester page)
        poster = (SRC / 'partials' / 'poster.svg').read_text(encoding='utf-8').strip()
        label = get('fa' if lang in ('fa', 'bilingual') else lang, 'hero.poster_label')
        regions['barbell'] = (f'<div class="mini" data-barbell="idle" role="img" aria-label="{esc(label)}">'
                              f'<div class="poster">{poster.replace("{{hero.poster_label}}", esc(label))}</div></div>')
    for name, content in regions.items():
        pattern = re.compile(rf'<!-- {name} -->.*?<!-- /{name} -->', re.S)
        if not pattern.search(html):
            raise SystemExit(f'{path}: missing <!-- {name} --> … <!-- /{name} --> markers')
        html = pattern.sub(lambda m: f'<!-- {name} -->{content}<!-- /{name} -->', html, count=1)
    return html


# ---------- pages with a source in src/pages/ ----------

ROOT_PAGES = {'what-is-vazne', 'faq', 'features'}  # at /<slug>/; every other source is a guide at /guides/<slug>/
FIRST_PUBLISHED = '2026-12-31'
CHROME = {  # the few words the page template itself needs
    'en': {'trail': 'Breadcrumb', 'home': 'Home', 'guides': 'Guides', 'updated': 'Last updated', 'faq': 'Common questions', 'related': 'Keep reading',
           'skip': 'Skip to content', 'get': 'Get Vazne, free', 'more': 'What is Vazne?', 'by': 'By the Vazne team',
           'byline': 'Written by {mehrdad}, AI architect and founder of Trafactor',
           'about': '<strong>Vazne is a complete health, wellbeing and gym app, and it is free.</strong> It has an AI coach, a workout log, meal plans with calories, sleep, '
                    'habits and progress in one place[[v4|. A calorie counter, period tracker, mood log and recovery come with version 4.|, plus a calorie counter, period tracker, mood log and recovery.]] '
                    '<a href="/features/">See everything it does</a>.'},
    'fa': {'trail': 'مسیر صفحه', 'home': 'صفحهٔ اصلی', 'guides': 'راهنماها', 'updated': 'آخرین به‌روزرسانی', 'faq': 'سؤال‌های رایج', 'related': 'راهنماهای مرتبط',
           'skip': 'رفتن به محتوا', 'get': 'دانلود رایگان وزنه', 'more': 'وزنه چیست؟', 'by': 'تیم وزنه',
           'byline': 'نوشته‌ی {mehrdad}، معمار هوش مصنوعی و بنیان‌گذار ترافکتور',
           'about': '<strong>وزنه اپ کامل و رایگان سلامت، تندرستی و باشگاه است.</strong> مربی هوش مصنوعی، ثبت تمرین، برنامهٔ غذایی با کالری، خواب، عادت‌ها و پیشرفتت را یک‌جا دارد'
                    '[[v4|. کالری‌شمار، ثبت پریود، حال‌وهوا و ریکاوری هم با نسخهٔ ۴ می‌آیند.|؛ کالری‌شمار، ثبت پریود، حال‌وهوا و ریکاوری هم در آن هست.]] '
                    '<a href="/fa/features/">همهٔ امکانات وزنه</a>.'},
    'ar': {'trail': 'مسار الصفحة', 'home': 'الصفحة الرئيسية', 'guides': 'الأدلة', 'updated': 'آخر تحديث', 'faq': 'أسئلة شائعة', 'related': 'اقرأ أيضًا',
           'skip': 'انتقل إلى المحتوى', 'get': 'حمّل Vazne مجانًا', 'more': 'ما هو Vazne؟', 'by': 'فريق Vazne'},
}


def page_url(slug, lang):
    return HOME[lang] + (f'{slug}/' if slug in ROOT_PAGES else f'guides/{slug}/')


def load_sources():
    """src/pages/<slug>.<lang>.html → {slug: {lang: meta + 'body'}}. The file starts with <!-- {json} -->."""
    out = {}
    for path in sorted((SRC / 'pages').glob('*.html')):
        slug, lang = path.name[:-5].rsplit('.', 1)
        text = path.read_text(encoding='utf-8')
        match = re.match(r'\s*<!--\s*(\{.*?\})\s*-->\n(.*)', text, re.S)
        if not match:
            raise SystemExit(f'{path.name}: must start with <!-- {{json}} -->')
        try:
            meta = json.loads(match.group(1))
        except ValueError as error:
            raise SystemExit(f'{path.name}: {error}')
        missing = {'title', 'description', 'h1', 'crumb', 'lead', 'list_title', 'list_desc', 'updated', 'faq', 'related', 'cta'} - set(meta)
        if missing:
            raise SystemExit(f'{path.name}: missing {sorted(missing)}')
        meta['body'] = match.group(2).strip()
        out.setdefault(slug, {})[lang] = v4(lang, meta)
    return out


SOURCES = load_sources()
# Persian guides written by hand before src/pages/ existed (their English twin may be a source)
HAND_FA = {path.split('/')[2] for path in PAGES if path.startswith('fa/guides/') and path.count('/') == 3}


def alternates(slug):
    """Languages a page exists in → URL, in the order of the language menu."""
    langs = set(SOURCES.get(slug, {})) | ({'fa'} if slug in HAND_FA else set())
    return {c: page_url(slug, c) for c in LANGS if c in langs}


for _slug in SOURCES:
    SITEMAP.append(alternates(_slug))
    for _lang, _meta in SOURCES[_slug].items():
        LASTMOD[page_url(_slug, _lang)] = _meta['updated']
SITEMAP.append({'en': '/guides/'})
SITEMAP.append({'en': '/test/', 'fa': '/fa/test/'})
LASTMOD.update({path: '2026-12-31' for path in list(HOME.values()) + ['/guides/', '/fa/guides/', '/test/', '/fa/test/']})
FA_GUIDES += [(page_url(s, 'fa'), m['fa']['list_title'], m['fa']['list_desc'])
              for s, m in SOURCES.items() if 'fa' in m and s not in ROOT_PAGES]

JALALI_MONTHS = ['فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور', 'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند']
EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def show_date(lang, iso):
    year, month, day = map(int, iso.split('-'))
    if lang == 'en':
        return f'{EN_MONTHS[month - 1]} {day}, {year}'
    if lang == 'ar':
        return f'{day} {AR_MONTHS[month - 1]} {year}'
    # Gregorian → Jalali (the usual arithmetic algorithm)
    before = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy = year + 1 if month > 2 else year
    days = 355666 + 365 * year + (gy + 3) // 4 - (gy + 99) // 100 + (gy + 399) // 400 + day + before[month - 1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    jm, jd = (1 + days // 31, 1 + days % 31) if days < 186 else (7 + (days - 186) // 30, 1 + (days - 186) % 30)
    return digits('fa', f'{jd} {JALALI_MONTHS[jm - 1]} {jy}')


def plain(text):
    return html_lib.unescape(re.sub(r'<[^>]+>', '', text)).strip()


def link_title(slug, lang):
    if lang in SOURCES.get(slug, {}):
        return SOURCES[slug][lang]['list_title']
    return FA_GUIDE_TITLE[page_url(slug, 'fa')]


def render_source(slug, lang):
    meta, words, alt = SOURCES[slug][lang], CHROME[lang], alternates(slug)
    url, guide = SITE + page_url(slug, lang), slug not in ROOT_PAGES
    title, desc = meta['title'], meta['description']
    links = [f'<link rel="canonical" href="{url}">']
    links += [f'<link rel="alternate" hreflang="{c}" href="{SITE}{u}">' for c, u in alt.items()]
    if 'en' in alt:
        links.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{alt["en"]}">')
    crumbs = [(words['home'], HOME[lang])]
    if guide:
        crumbs.append((words['guides'], HOME[lang] + 'guides/'))
    crumbs.append((meta['crumb'], page_url(slug, lang)))
    # PERSON and ORG are written out in Article, as on the hand-written guides: the page has no other node with their names
    main = {'@type': 'Article' if guide else {'faq': 'FAQPage'}.get(slug, 'WebPage'), '@id': url + ('#article' if guide else '#page'),
            'url': url, 'inLanguage': lang, 'description': desc, 'isPartOf': {'@id': SITE + '/#website'}, 'about': {'@id': SITE + '/#app'},
            'datePublished': meta.get('published', FIRST_PUBLISHED), 'dateModified': meta['updated']}
    questions = [{'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in meta['faq']]
    if guide:
        main.update({'headline': plain(meta['h1']), 'mainEntityOfPage': url, 'image': SITE + '/social-card.png', 'author': PERSON, 'publisher': ORG})
    else:
        main['name'] = plain(meta['h1'])
    graph = [main]
    if not guide:
        graph += [app_node(), PERSON, ORG]
    if slug == 'faq':
        main['mainEntity'] = questions
    elif questions:
        graph.append({'@type': 'FAQPage', '@id': url + '#faq', 'inLanguage': lang, 'mainEntity': questions})
    graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': name, 'item': SITE + path} for i, (name, path) in enumerate(crumbs, 1)]})
    trail = ''.join(f'<a href="{path}">{name}</a><span aria-hidden="true">/</span>' for name, path in crumbs[:-1])
    faq = ''
    if questions and slug != 'faq':
        faq = (f'<section class="faq-block" id="questions">\n<h2>{words["faq"]}</h2>\n'
               + '\n'.join(f'<h3>{q}</h3>\n<p>{a}</p>' for q, a in meta['faq']) + '\n</section>')
    elif slug == 'faq':
        faq = '<section class="faq-block" id="questions">\n' + '\n'.join(
            (f'<h2>{q}</h2>\n<p>{a}</p>') for q, a in meta['faq']) + '\n</section>'
    more = ''.join(f'<li><a href="{page_url(s, lang)}">{link_title(s, lang)}</a></li>' for s in meta['related'])
    persian = f' data-persian-page="{alt["fa"]}"' if lang == 'en' and 'fa' in alt else ''
    second = 'faq' if slug == 'what-is-vazne' else 'what-is-vazne'
    second_label = words['faq'] if slug == 'what-is-vazne' else words['more']
    preload = '<link rel="preload" href="/assets/Estedad.woff2" as="font" type="font/woff2" crossorigin>\n' if lang in RTL else ''
    new_line = '\n'
    return f'''<!doctype html>
<!-- Generated by tools/build.py from src/pages/{slug}.{lang}.html. Edit that, then run: python3 tools/build.py -->
<html lang="{lang}" dir="{'rtl' if lang in RTL else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f3f4f6">
<title>{html_lib.escape(title, quote=False)}</title>
<meta name="description" content="{html_lib.escape(desc)}">
{new_line.join(links)}
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="{'article' if guide else 'website'}">
<meta property="og:site_name" content="Vazne">
<meta property="og:title" content="{html_lib.escape(title)}">
<meta property="og:description" content="{html_lib.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{get(lang, 'meta.og_locale')}">
<meta property="og:image" content="{SITE}/social-card.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(get(lang, 'meta.og_image_alt'))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
{preload}<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>
<link rel="stylesheet" href="/assets/base.css?v={VERSION}">
<link rel="stylesheet" href="/assets/page.css?v={VERSION}">
<script src="/assets/lang.js?v={VERSION}"{persian}></script>
</head>
<body>
<a class="skip" href="#main">{words['skip']}</a>
<div class="noise" aria-hidden="true"></div>
{nav(lang, alt)}
<main id="main" class="page guide">
<nav class="breadcrumb" aria-label="{words['trail']}">{trail}<span aria-current="page">{meta['crumb']}</span></nav>
<h1>{meta['h1']}</h1>
<p class="updated">{'' if guide else words['by'] + ' | '}{words['updated']}: <time datetime="{meta['updated']}">{show_date(lang, meta['updated'])}</time></p>
<p class="lead">{meta['lead']}</p>
<article class="guide-body">
{meta['body']}
{faq}{new_line + byline(lang) if guide else ''}
</article>
<aside class="guide-cta">
<p>{meta['cta']}</p>
<div class="cta-buttons"><a class="btn" href="{tester_url(lang)}">{words['get']}</a><a class="btn ghost" href="{page_url(second, lang)}">{second_label}</a></div>
</aside>
<!-- related --><nav class="related" aria-labelledby="related-title"><h2 id="related-title">{words['related']}</h2><ul>{more}</ul></nav><!-- /related -->
</main>
{footer(lang)}
</body>
</html>
'''


EN_GROUPS = [  # /guides/: heading → slugs, in this order
    ('Start the gym', ['first-week-at-the-gym', 'first-month-at-the-gym', 'how-many-days-a-week', 'beginner-machine-workout', 'beginner-workout-for-women',
                       'gym-bag-and-etiquette', 'gym-membership-cost-canada', 'why-people-quit-the-gym', 'ramadan-workout']),
    ('Log and progress', ['workout-tracker', 'track-workout-progress', 'supersets-and-warm-up-sets', 'gym-log-kg-and-lb', 'apple-watch-gym-log']),
    ('Choose an app', ['workout-app-comparison', 'free-workout-app', 'hevy-alternative', 'strong-app-alternative', 'is-fitbod-free']),
    ('Bring your plan', ['import-workout-plan', 'chatgpt-workout-plan', 'switch-from-hevy-or-strong']),
]


def render_guides_en():
    """/guides/: every English guide, grouped."""
    listed = [s for _, slugs in EN_GROUPS for s in slugs]
    exist = [s for s, m in SOURCES.items() if 'en' in m and s not in ROOT_PAGES]
    if sorted(listed) != sorted(exist):
        raise SystemExit(f'EN_GROUPS and src/pages differ: {sorted(set(listed) ^ set(exist))}')
    url, title = SITE + '/guides/', 'Gym guides: start, plan, log and choose an app | Vazne'
    desc = 'Plain guides from Vazne: your first week at the gym, how many days to train, logging sets, reading your progress, gym prices in Canada and app comparisons.'
    items = [{'@type': 'ListItem', 'position': i, 'name': SOURCES[s]['en']['list_title'], 'url': SITE + page_url(s, 'en')} for i, s in enumerate(listed, 1)]
    graph = [{'@type': 'CollectionPage', '@id': url + '#page', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'en',
              'isPartOf': {'@id': SITE + '/#website'}}, {'@type': 'ItemList', 'itemListElement': items},
             {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
                                                             {'@type': 'ListItem', 'position': 2, 'name': 'Guides', 'item': url}]}]
    groups = ''.join(f'<section><h2 class="group">{name}</h2><ul class="guide-list">' + ''.join(
        f'<li><a href="{page_url(s, "en")}"><h3>{SOURCES[s]["en"]["list_title"]}</h3><p>{SOURCES[s]["en"]["list_desc"]}</p></a></li>' for s in slugs)
        + '</ul></section>' for name, slugs in EN_GROUPS)
    return f'''<!doctype html>
<!-- Generated by tools/build.py (render_guides_en). -->
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f3f4f6">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Vazne">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="en_US">
<meta property="og:image" content="{SITE}/social-card.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<' + chr(92) + '/')}</script>
<link rel="stylesheet" href="/assets/base.css?v={VERSION}">
<link rel="stylesheet" href="/assets/page.css?v={VERSION}">
<script src="/assets/lang.js?v={VERSION}"></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="noise" aria-hidden="true"></div>
{nav('en', {'en': '/guides/'})}
<main id="main" class="page guide">
<nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><span aria-current="page">Guides</span></nav>
<h1>Gym guides</h1>
<p class="lead">Short, plain guides from Vazne, the complete health, wellbeing and gym app: starting the gym, logging your sets, reading your progress and choosing an app. Prices and app facts carry the date we checked them.</p>
{groups}
</main>
{footer('en')}
</body>
</html>
'''


def sitemap():
    rows = []
    groups = [dict(HOME)] + SITEMAP
    for group in groups:
        for lang, path in group.items():
            alts = ''
            if len(group) > 1:
                alts = ''.join(f'\n    <xhtml:link rel="alternate" hreflang="{c}" href="{SITE}{p}"/>' for c, p in group.items())
                alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{group.get("en", path)}"/>'
            lastmod = f'\n    <lastmod>{LASTMOD[path]}</lastmod>' if path in LASTMOD else ''
            rows.append(f'  <url>\n    <loc>{SITE}{path}</loc>{lastmod}{alts}\n  </url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + '\n'.join(rows) + '\n</urlset>\n')


def outputs():
    out = {home_path(lang): render_home(lang) for lang in LANGS}
    out.update({ROOT / path: render_page(path, spec) for path, spec in PAGES.items()})
    for slug, langs in SOURCES.items():
        for lang in langs:
            out[ROOT / page_url(slug, lang).lstrip('/') / 'index.html'] = render_source(slug, lang)
    out[ROOT / 'guides/index.html'] = render_guides_en()
    out[ROOT / 'sitemap.xml'] = sitemap()
    return out


def main():
    check = '--check' in sys.argv
    stale = []
    for path, content in outputs().items():
        current = path.read_text(encoding='utf-8') if path.exists() else None
        if current != content:
            stale.append(path.relative_to(ROOT))
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding='utf-8')
    if check and stale:
        raise SystemExit('Out of date (run python3 tools/build.py): ' + ', '.join(map(str, stale)))
    print(('Up to date' if check else f'Wrote {len(stale)} file(s)') + (': ' + ', '.join(map(str, stale)) if stale and not check else ''))


if __name__ == '__main__':
    main()
