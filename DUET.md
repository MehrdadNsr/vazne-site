# DUET — work log by Claude (Duet)

Date: 2026-12-11

## Where it started

Google Search Console sent three page-indexing notices for vazne.app, without URLs:

- **Not found (404)** (2026-12-09): Google asked for an address that no longer exists.
- **Excluded by 'noindex' tag** (2026-11-09): pages that ask not to be indexed.
- **Page with redirect** (2026-10-15): Google found an address that forwards to another one.

## What I changed

- Read the whole history of the site's repository. No HTML page was ever deleted or renamed, so no redirect pages are
  needed. The addresses that are gone are old Android APK files (each new build replaces the previous one), six guide
  screenshots taken out on 2026-12-03, and a few early CSS/JS files from before the redesign. These are the likely 404s.
- Checked every link, sitemap entry, canonical and hreflang on the current site: none points to a missing page or to a
  page folder without its trailing `/` (which GitHub Pages answers with a redirect).
- `robots.txt` now has `Disallow: /download/`, so search engines stop fetching the large APK files and stop reporting the
  replaced ones as missing. The sitemap never listed them.
- The site's own test now fails if a link to a page folder misses the trailing `/`, if one of our own full
  `https://vazne.app/…` links is broken, or if the robots rule or sitemap rule above is lost.
- No text changes: nothing on the pages was out of date that I could confirm.

## Where it ended

- The 'noindex' report is expected: the tester pages (`/test/`, `/fa/test/`) and the 404 page are noindex on purpose and
  stay that way.
- The 'Page with redirect' report most likely lists `http://` or `www.` addresses, which GitHub Pages forwards to
  `https://vazne.app/`. That is normal and needs no fix.
- All checks pass.

## What only Mehrdad can do

- In Search Console, open the **Not found (404)** report and press **Validate fix**.
- If old APK addresses are listed there, they can be left to drop out on their own, or removed with the Removals tool.
- Look at the URLs in the **Page with redirect** report: if any is not an `http://` or `www.` address, send it over.

## Later the same night (2026-12-11)

- Search Console showed the real URLs: the only 404 was `https://vazne.app/cdn-cgi/l/email-protection` (Cloudflare's
  email obfuscation), now `Disallow: /cdn-cgi/` in robots.txt; "Page with redirect"/"Alternate page" are `?lang=` and
  `http://` variants that canonical to the clean page, which is by design. Cloudflare «Always Use HTTPS» is now on.
- Android is public on Google Play: the site no longer says «in testing» in any language; the Android button goes to
  Google Play (fa keeps the tester page with the direct APK).

## 2026-12-11: Bing, Yandex and IndexNow

- Bing Webmaster Tools: site imported from Google Search Console; sitemap https://vazne.app/sitemap.xml submitted.
- Yandex Webmaster: site added. Verification: file /yandex_2d22e7ccc5886b47.html. The Verify button in Yandex is Mehrdad's to press (it accepts Yandex's user agreement).
- IndexNow: key file `/47cf6a436b549232062caab0739e6308.txt` (same key on all of Mehrdad's sites; IndexNow keys are public by design). Ping changed URLs with
  `https://api.indexnow.org/indexnow?url=<URL>&key=47cf6a436b549232062caab0739e6308` (Bing, Yandex, Seznam, Naver all share IndexNow).
