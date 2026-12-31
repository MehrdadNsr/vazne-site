# vazne.app — the Vazne website

Static website for Vazne (وزنه), the strength-training app. Plain HTML, CSS and JavaScript, published by **GitHub
Pages from the `main` branch, repository root**: a push to `main` is live within about a minute. Rules for anyone
(person or AI) changing it: [AGENTS.md](AGENTS.md). History: [CHANGELOG.md](CHANGELOG.md).

## Pages

| URL | What | Language |
|---|---|---|
| `/`, `/fa/`, `/ar/`, `/es/` | Home page (3D barbell, demo, FAQ, download buttons) | English, Persian, Arabic, Spanish |
| `/test/`, `/fa/test/` | Download page (the tester page until 2026-12-16; the address stays for old links and QR codes): small 3D barbell, Android = Google Play button + direct APK, iPhone = App Store, QR code on computers. The Persian page alone adds the Iran note (Google Play needs a VPN, or take the APK). `/test/` sends Iran's time zone (or a saved Persian choice) to `/fa/test/` (`assets/lang.js`, `data-persian-page`; AGENTS.md rule 12) | English, Persian |
| `/what-is-vazne/`, `/faq/`, `/features/` | What Vazne is (facts table), 40 questions, every public feature with its limits; sources in `src/pages/` | English + Persian; the first two also Arabic |
| `/guides/` | List of the English guides, grouped (`EN_GROUPS` in `tools/build.py`) | English |
| `/guides/…`, `/fa/guides/…` | 22 guides in both languages: starting the gym, bringing a plan, logging, choosing an app; sources in `src/pages/` (three Persian ones are hand-written) | English + Persian |
| `/fa/guides/…` (7 more) | Persian-only guides written for Persian search (owner, 2026-11-12): 3-day beginner program, 4-day upper/lower, push-pull-legs, home bodyweight, workout log sheet, progressive overload, warm-up. Each has a program table, an FAQ (FAQPage + Article schema) and a CTA to `/fa/#get`; listed in «راهنماهای تمرین» on `/fa/` (`FA_GUIDES` in `tools/build.py`) | Persian |
| `/fa/guides/` | List of all ten Persian guides with a line each (owner, 2026-12-03); the list and every guide's «راهنماهای مرتبط» are generated from `FA_GUIDES` / `RELATED` in `tools/build.py` (`<!-- guides-list -->`, `<!-- related -->` markers). Every Persian guide: breadcrumb through `/fa/guides/`, «آخرین به‌روزرسانی» line, Article by Mehrdad Khani, 2+ links to other guides in the text (checked by `tests/test_site.py`) | Persian |
| `/privacy/`, `/terms/`, `/delete-account/` | Legal pages; both languages in one file, English is binding. Linked from the app and the stores: never move them | English + Persian (`?lang=fa`) |
| `/3d/?x=…` | The 3D exercise figure inside the app's exercise page: no text, no language, no top bar; built from `tools/figure3d/` (never edit `3d/` by hand, except its title: `off` switches the figure off) | none — `noindex` |
| `404.html` | Page not found | English + links to every language |

## Languages and the first visit

Every page has a language menu (globe icon) with the languages that page exists in. On the **English home page only**,
a first-time visitor is sent to their language (`assets/lang.js`):

1. the language they picked before on this site (saved when they click a language link), else
2. their **region**, read from the device's time zone: Iran / Afghanistan → Persian, Arab countries → Arabic, Spain and
   Spanish-speaking America → Spanish (no IP lookup: nothing is sent to a third party, it works on GitHub Pages and it
   stays right for visitors in Iran on a VPN), else
3. their browser's first language if the site has it, else English.

Crawlers, visitors coming from another page of the site and people who already chose are never redirected, so Google
indexes every language at its own URL (hreflang). **To test:** open `https://vazne.app/?tz=Asia/Riyadh` (pretend time
zone; also `Asia/Tehran`, `Europe/Madrid`, `America/Toronto`), or a private window from the real place.

The app itself is in English, Persian and Arabic (since 3.7.0); the Spanish page says so.

## Version 4 texts

Parts of the app that arrive with version 4 are on the site already, marked `[[v4]]` («coming in version 4») or `[[v4|text today|text then]]` in
`src/`. When version 4 is in both stores (and `COACH_MODE_ENABLED` is on in the app’s Worker, or drop «Your own coach» first): `V4_LIVE = True` in `tools/build.py`, a new `VERSION`, `python3 tools/build.py`.

## Files

```
index.html, fa/ ar/ es/index.html   home pages — GENERATED from src/ (do not edit by hand)
src/home.html                       home page template
src/i18n/{en,fa,ar,es}.json         all home-page text + top bar / footer text (English is the source)
src/partials/poster.svg             drawn barbell shown before / instead of the 3D one
guides/, fa/guides/, privacy/, terms/, delete-account/, 404.html, test/   hand-written pages; their top bar and
                                    footer (between <!-- nav --> and <!-- footer --> markers) are generated
assets/base.css                     colours, fonts, top bar, language menu, footer — every page
assets/experience.css, experience.js   home page
assets/barbell.js                   the 3D barbell (home + the small one on /test/); three.js loads only if the visitor is not saving data
assets/page.css                     guides, legal pages, 404
assets/guides/                      app screenshots for the guides (WebP, 540 × 1170, from the app repo's docs/store/screenshots/raw) and the blank workout-log sheet (xlsx)
assets/test.css, testers.js         download page and the download buttons
assets/links.js                     EVERY download link (see below)
download/vazne-<version>.apk         direct Android download on /test/ (only the newest file; see below)
assets/lang.js                      language menu, saved choice, first-visit language
assets/legal.js                     picks English or Persian on the legal pages
assets/three-0.160.1.min.js         three.js (MIT, assets/THREE-LICENSE.txt)
assets/Estedad.woff2                Persian/Arabic font (OFL, assets/Estedad-OFL.txt); English uses Arial
sitemap.xml                         GENERATED (with hreflang alternates); 404 and /3d/ are left out on purpose
tools/build.py                      builds the generated parts;  tools/check.sh  runs every check
tools/make_qr.py, render_social_card.py   QR code on /test/, social-card.png (link previews)
tests/                              test_site.py (links, SEO, translations), scripts.test.cjs (lang.js, testers.js)
```

## Common changes

- **A download link**: edit `assets/links.js` (Google Play, APK, App Store; Myket / Cafe Bazaar to be added later). Also update the same link in the HTML
  (it is the fallback without JavaScript; `tests/test_site.py` fails until they match). If the tester page's address
  changes, regenerate its QR code: `python3 tools/make_qr.py`.
- **New Android build → new APK on /test/:** in the app repo build the `website-apk` profile too
  (`npx eas-cli@latest build -p android --profile website-apk`; arm64-only APK, channel `production`). Check it (no keys
  inside), put it in `download/` as `vazne-<version>.apk`, delete the old file, update `androidApk` in `assets/links.js`,
  the fallback `href` and the size on the button in `fa/test/index.html` and `test/index.html`. OTA updates reach it on their
  own; only a new build needs a new file.
- **Home page text:** edit `src/i18n/<lang>.json` (keep the same keys in all four), then `python3 tools/build.py`.
- **Home page layout:** `src/home.html` (+ `assets/experience.css`), then build.
- **Who made it:** the footer line («Built by Trafactor · Founded by Mehrdad Khani») is `chrome.credit` in `src/i18n/*.json`; the small line at
  the end of every guide is `byline()` in `tools/build.py` (hand-written guides: between `<!-- byline -->` markers). `PERSON` and `ORG` there
  are the short structured-data form with the same `@id` on all of Mehrdad's sites: don't change them on this site alone. Information
  pages (What is Vazne, FAQ, Features), lists and legal pages carry no writer's line. `/privacy/` and `/terms/` keep the old footer line until
  PR #14 is merged: then empty `OLD_FOOTER_LINE` in `tools/build.py` and `tests/test_site.py` and build.
- **Top bar / footer / language menu:** `tools/build.py` (`nav()`, `footer()`) + `assets/base.css`, then build.
- **A Persian-only guide:** copy one of the seven, keep the structure (one h1, `.table-wrap` tables with exercise names exactly
  as in the app's bank, `.faq-block` + the FAQPage JSON-LD with the same questions), add it to `PAGES`, `SITEMAP`, `LASTMOD`
  and `FA_GUIDES` in `tools/build.py` and to `FA_ONLY` in `tests/test_site.py`, build. Title ≤ 60, description ≤ 155,
  both starting with the main keyword; Persian digits; no invented numbers or medical claims.
- **A guide or legal page:** edit the HTML directly (outside the markers). Legal text comes from the owner; keep the
  English and Persian versions saying the same thing and update "Last updated".
- **A new page:** write it in English and Persian (AGENTS.md rule 12): copy a guide pair, add both to `PAGES` (and
  `SITEMAP` if they should be indexed) in `tools/build.py`, put `data-persian-page="/fa/…"` on the English page's lang.js
  tag, add the pair to the twin check in `tests/test_site.py`, build.

## Checking and publishing

```bash
python3 tools/build.py          # regenerate
bash tools/check.sh             # build up to date, links, SEO, translations, script tests
bash tools/check.sh --browser   # + every page in Chromium as Android / iPhone / computer (needs Playwright)
```

Work on a branch or a separate folder, never directly on `main`. When everything passes, push to `main`, wait about a
minute and open the changed pages on https://vazne.app. Website changes never touch the app repository, the app server
or DNS records other than the website's own (the `api` record belongs to the app server).

### A guide or information page

`src/pages/<slug>.<lang>.html`: an HTML comment with one JSON object (`title` up to 60 characters, `description` up to 155, `h1`, `crumb`, `lead`,
`list_title`, `list_desc`, `updated`, optional `published`, `faq` as [question, answer] pairs, `related` = 3 slugs, `cta`), then the body HTML.
`python3 tools/build.py` makes the whole page, its structured data, the lists and the sitemap. A new English guide also goes in `EN_GROUPS`.
Edit the source, never the generated file; raise `updated` when the text changes.

Search: the sitemap is at https://vazne.app/sitemap.xml (submit it in Google Search Console after big changes). `robots.txt` has `Disallow: /download/` (the APKs are replaced with every build; old ones would show as 404s) and must never Disallow the `noindex` pages (AGENTS.md rule 8). Internal links to a page folder always end in `/`: without it GitHub Pages answers with a 301 ("Page with redirect"); `tests/test_site.py` checks both. Do not invent prices, ratings,
reviews, store links or download counts in the structured data; the app is in testing.

## Publishing

A push to `main` runs `.github/workflows/pages.yml`: it copies the public files into `_site` (no `*.md`, `.claude/`,
`src/`, `tools/`, `tests/`), stops if an internal file slipped in, and force-pushes the result to the `gh-pages` branch.
GitHub Pages serves `gh-pages` (Settings → Pages → Deploy from a branch → `gh-pages` → `/ (root)`). Never edit
`gh-pages` by hand; it is rebuilt from `main` on every push.
