# Changelog — vazne.app

Newest first. Each entry: what changed, why, how it was checked.

## 2026-12-31 — legal pages after the legal review (HELD: publish only when version 4 is sent and the owner says yes)

- What: `/privacy/`, `/terms/` and `/delete-account/` (fa + en) brought in line with version 4.
  Privacy: Vazne is a health, wellbeing and gym app; "Help improve Vazne" is on to begin with and the European question stops PostHog only;
  ill / injured / travel days, the health questions and logged cardio go to the AI; two cloud backup copies; a record per AI call with no fixed
  end date; names spelled by Google Gemini; Partner Mode's shared program sends a profile
  summary with injuries to the partner's phone and to Anthropic; Resend, Kavenegar, GitHub, App Attest / Play Integrity and
  huggingface.co named; the voice coach (beta); news by push, groups, the league, shared programs and the connector as "where it is offered";
  what deletion does not erase; no more "train" in section 5. Terms: not a medical device, estimates, food and allergies, alarms; the voice coach
  beta; a licence section; liability with the carve-outs and no flat "not liable for injuries";
  ending; changes: using the app means accepting the current text, going on after an update means accepting the new one (owner, 2026-12-31),
  except where the law wants a separate permission; local consumer rights. Sections 1 to 9 keep their numbers, section 8 is untouched, the age stays 18. Delete page: the full
  list of what goes and what stays. All three dated 31 December 2026 (change the date on the day of publishing).
  Also features, FAQ, What is Vazne (+ ar) and the beginner guide for women: what goes to the AI with a question, what Partner Mode sends, what the
  account copy holds, where voice logging may send sound, how long deletion takes. No legal page in Arabic or Spanish exists yet; they come after the
  owner approves this text.
- Why: owner, 2026-12-31: a legal team rewrites every legal text for version 4. The pages describe what the app and server do today, not a
  planned change.
- Checked: `bash tools/check.sh`; the English read against the code check (app `main` e057963), the Persian against the English. Not checked:
  the live server settings.

## 2026-12-29 — privacy and terms for app version 4 (publish when version 4 is sent to the stores)

- What: `/privacy/` (fa + en): period and mood logs stay on the phone; what is never in a backup; food diary and typed
  cardio in the cloud copy; working with a coach (what they see, ending it, 180 days); food totals to the AI coach; barcode and food search
  through our server; voice logging, speech recognition, Bluetooth strap, Face ID; the new Apple Health / Health Connect
  data. `/terms/` §9: coaches are independent. New dates.
- Why: owner, 2026-12-29 — version 4 goes straight to both stores with everything added.
- Checked: against the app's code (backup classes, coach routes, cleanup job, permission texts); `bash tools/check.sh`.
## 2026-12-31 (night) — `/3d/`: natural fingers on the figure

- What: the gripping hands of the man and the woman have fingers in their real sizes, taken from the open hand and bent round the bar, and a thumb that lies over them.
  In the old fist the first finger was 55 mm and the little one 59. Phones fetch the six new files by themselves (`RIGS` 3).
- Why: owner, 2026-12-31: the little finger looked bigger than all the others.
- Checked: close-ups on bar, dumbbell, kettlebell, cable rope, pulldown handle and EZ bar; the skin and smoothness tests in four parts; the built page;
  `bash tools/check.sh`. Not on a real phone.

## 2026-12-31 (night) — `/3d/`: cues in time with 34 heavy lifts

- What: bench presses, squats, deadlifts, hip hinges, overhead presses and pulldowns show an arrow, a word (SLOW, FAST, PUSH, PULL, HOLD), the breath and the
  feet's width, each on its own figure; the figure lowers in about 2 s and lifts in 1 s. On the whole screen there is a short tip too, and a «Cues» button.
- Why: owner, 2026-12-31: a cue on each exercise's own figure, with breathing and the feet, first of all where a wrong rep is dangerous.
- Checked: pictures of all 34 lifts, man and woman, small and whole screen; the built page; `bash tools/check.sh`. Not on a real phone.

## 2026-12-31 (night) — Privacy: shorter wording for services that receive no personal data

- What: `/privacy/` (fa + en): the search service and the files the app downloads are described by what they do. Every company that receives
  personal data is still named.
- Why: owner, 2026-12-31. Checked: `bash tools/check.sh`.

## 2026-12-31 (night) — Privacy: one exception for the shared program in Partner Mode

- What: `/privacy/` (fa + en), Partner Mode: a partner does not see history or health information, except the short summary that a shared AI
  program needs. New date.
- Why: owner, 2026-12-31. The rest of the version 4 legal text still waits for version 4.
- Checked: `bash tools/check.sh`; the sentence against the app's code.

## 2026-12-31 (night) — The 3D figure's muscles sit right

- What: skin around shoulder, armpit, elbow, wrist, thumb and hip no longer sticks out in tongues, tears or thins, in all 860 exercises, man and
  woman: a new skin step in the player (`tools/figure3d/src/player/soft.ts`, `skin.ts`), repaired wrists and thumbs in the rigs, and four moves made
  again (plank shoulder tap, plate neck extension, wall shoulder opening stretch, suspension pull-up). No clip was removed or renamed.
- Why: the owner (2026-12-31): the muscles looked like tongues sticking out and the arms small against the body.
- Checked: every exercise looked at from four sides, the ones with a deep hip fold twice; new test for torn skin (`test/skin.test.ts`) and the
  smoothness test over all 1,716 clips; drawing a frame takes as long as before (3 ms here), the slow part is worked out once per clip; `bash tools/check.sh`. Not seen on a real phone. Left: a few close-up folds in floor hip stretches.

## 2026-12-31 (later) — One short version 4 mark, less hedging

- What: the only mark is «coming in version 4» / «به‌زودی در نسخهٔ ۴», once per feature. Out: «today» and «until then» sentences around it, the
  «who should pick something else» line about calorie counting, doubled «estimates / not a medical device» lines on the home FAQ (they stay on Features,
  FAQ and What is Vazne). Why: owner, 2026-12-31. Checked: `tools/check.sh` with the switch off and on.

## 2026-12-31 — The complete health, wellbeing and gym app, on every page; version 4 written ahead

- What: every page now introduces Vazne as the complete health, wellbeing and gym app: the four home pages (first line, title, a new section
  «Everything in one app» with 12 parts), What is Vazne, Features (new sections on health, food and recovery), FAQ (calorie counter, period
  tracker, recovery and mood), the download pages, the guide lists, one line at the end of all 52 guides, the structured data and the link preview.
- Version 4 is written already, with a small «coming in version 4» beside each part that is not public yet. On the day version 4 is in both stores:
  `V4_LIVE = True` in `tools/build.py`, a new `VERSION`, build. The marks go and the sentences change by themselves (`[[v4|today|then]]`).
- Why: the owner (2026-12-31): Vazne is a complete health and gym app with food plans, a calorie counter, sleep, gym, health and a period tracker; write all of
  it now so the work is not done twice.
- Checked: `bash tools/check.sh --browser`, once as it is and `check.sh` once with `V4_LIVE = True`; each part looked up in the app's code
  (public 3.7.1, and `main` for version 4). No Arabic or Spanish speaker has read the new texts.

## 2026-12-31 — Vazne described as what it is: a coach and a log, with sleep and food

- What: the home page (four languages), What is Vazne, Features, FAQ, the structured data and the comparison guides now lead with the AI coach
  (program, 3 to 12 month path, answers), then logging, progress, sleep, food and the watch. Reading a plan from a photo or PDF is one small line
  near the end; its own guide stays. The home chapter «From a screenshot» became «A coach in your pocket», and the home FAQ has a question about
  the coach. Features starts with the coach (`/features/#coach`). «Bring your plan» is the last group on `/guides/`.
- Why: the owner (2026-12-31): the texts had reduced the whole app to turning a PDF into a program, one of its smallest parts. Rule from now on:
  never introduce Vazne by plan import.
- Checked: `bash tools/check.sh --browser`; claims against the 3.7.1 code and the store texts. No Arabic speaker has read the Arabic.

## 2026-12-31 — Who made it: footer line, a small writer's line under the guides, one identity for search

- What: the footer says «Built by Trafactor · Founded by Mehrdad Khani» in four languages, each name linked to its own site (before: «Made by
  Mehrdad Khani»). All 52 guides (22 English, 30 Persian) end with one small line: written by Mehrdad Khani, AI architect and founder of
  Trafactor. «By the Vazne team» left the top of the guides, because it would contradict that line; the information pages keep it.
  Structured data: guides have him as author and Trafactor as publisher, the app and the site have them as creator and publisher, with the
  same `@id` as on mehrdadkhani.com and trafactor.com (before: a separate TRAFACTOR node with this site's address).
  Links in the footer stand 14px apart on computers (before 24px), so the longer line does not add a row.
- Not changed: `/privacy/` and `/terms/` keep the old footer line, so that PR #14 stays free of this change (`OLD_FOOTER_LINE`).
- Why: the owner wants his name to lead to the same person on all his sites, without changing how they look (2026-12-30).
- Checked: `bash tools/check.sh` (with new rules for the footer line, the writer's line and the `@id` values). No Arabic speaker has read the new Arabic
  footer line.

## 2026-12-31 — New Year: what Vazne is, FAQ, features, 20 new guides, and the download page in search

- What: `/what-is-vazne/` and `/faq/` (English, Persian, Arabic), `/features/` (English, Persian), the English list `/guides/`, 19 new guides in
  English and Persian (starting the gym, ChatGPT plans, gym prices in Canada, app comparisons, Ramadan, kg / lb, Apple Watch…), one Persian
  only (12 weeks to Nowruz), and the three old English guides rewritten. The home pages say in four languages that the app is free, has no
  ads and no subscription, logs offline and brings a plan from a photo, PDF or ChatGPT. `/test/` and `/fa/test/` are indexed now. Structured
  data has Google Play and the Apple Watch. Top bar and footer link to the new pages.
- How: pages come from `src/pages/` through one template in `tools/build.py`; `tests/test_site.py` checks them; the browser check reads the sitemap.
- Why: the owner wants Vazne found in New Year searches and by AI assistants (2026-12-31).
- Checked: `bash tools/check.sh --browser` (phone and computer), prices and app facts at their sources on 2026-12-31, app claims against the
  3.7.1 code, a second reader over every page. No Arabic speaker has read the Arabic pages.

## 2026-12-31 — /3d/: 858 movements instead of 297

- What: 561 more clips for the app's exercises, 224 of them written by us in the same motion code, with their equipment; `3d/data` is 172 MB now
  (a visitor still loads only the exercise that is opened). More lying moves start from the side. No file that was there changed or went away.
- Why: the owner wants a figure on every exercise of the app's bank (2026-12-30).
- Checked: `tools/check.sh`; in-between frames of every clip on both bodies; every still by eye, the figures at two to four moments by a second reader.

## 2026-12-30 — /3d/: the exercise figure the app shows on top of an exercise

- What: `/3d/?x=<exercise>` plays one of 297 exercises as a 3D figure: from the front, never turning by itself, a finger turns it, two
  zoom and move it, pause / half speed / back to the front. In-between frames are computed, so it moves at the screen's own rate (60 a
  second) from 30-a-second clips. Data in `3d/data` (82 MB, gzipped; a visitor loads about 2 MB the first time, then 0.1–0.2 MB an exercise and
  sometimes 1 MB more). Source, export and stills: `tools/figure3d/` (its README). Not linked from any page, `noindex`, not in the sitemap.
- Why: the owner wants the figure as the main picture of each exercise in the app (2026-12-30); a web page needs no new build of the app.
- Off for everyone: put `off` in the `<title>` of `3d/index.html`; the app then keeps its still picture.
- Licence: movements and figure MIT, © 2026 Mustafa Cihat Aykaş (talktofit-3d-exercises, commit 8fc05f3); equipment MIT, © 2026 devteamdrew
  (gym3d). Texts in `3d/LICENSES.txt`.
- Checked: the in-between frames of all 297 (both bodies), every start picture by eye, the page at phone size in Chromium;
  `bash tools/check.sh`. Not yet on a real phone.

## 2026-12-29 — The app is in Arabic too

- What: the language lines on the home pages (all four languages), the page descriptions and the app's structured data now say
  English, Persian and Arabic. Spanish stays a website language only.
- Why: 3.7.0 has Arabic and is live on Google Play, on this site and now on the App Store.
- Checked: `python3 tools/build.py`, `bash tools/check.sh`.

## 2026-12-28 — download: APK 3.7.0 replaces 2.2.0

- What: `download/vazne-3.7.0.apk` (app 3.7.0, versionCode 30, EAS `1f225678`, same commit `1dd5dd9b` as the store build, 84 MB);
  2.2.0 removed; link and size updated on `/test/`, `/fa/test/` and in `assets/links.js`.
- Why: 3.7.0 is live on Google Play since 2026-12-28; every new Android build replaces the site's file. The language lines keep
  «English and Persian» until the iPhone version with Arabic is live too.
- Checked: package, version and signer (same as 2.2.0, so it installs as an update), SHA-256 `71c6b30e…6e5d`, no keys
  inside; `bash tools/check.sh`.

## 2026-12-25 — Video for Google Play: why the app records at night

- What: `download/sleep-microphone.mp4` (48 s, 3 MB): starting sleep tracking, the microphone sheet and permission, the running
  notification, the report. Not linked from any page.
- Why: Google Play's foreground service form asks for a public video link (app 3.7.0).
- Checked: frames across the whole video, no personal data; `bash tools/check.sh`.

## 2026-12-25 — Privacy: sleep, Camera Coach, habits, widgets, watch, music browser, recipe search

- What: `/privacy/` (English and Persian): the microphone line («the app does not use your microphone») is replaced by when and
  why it is used; new short parts for sleep tracking, Camera Coach, habits and widgets, the music section's browser; the Apple Watch
  readings, iOS alarms, Apple Music and motion under permissions; recipe search and Brave Search. New date.
- Why: owner, 2026-12-25 — app version 3.7 goes to both stores with these parts, and the page must say what the app does.
- Checked: against the app's code (backup tables, device-only keys, permission texts); `bash tools/check.sh`.

## 2026-12-21 — Privacy: what the meal plan v2 sends to the AI

- What: `/privacy/` meal-plan bullet (English and Persian) now also names the foods liked / never eaten, favourite
  dishes, budget level, the foods already at home, messages to the meal-plan coach with the current plan, and the shopping list's meals and number
  of people.
- Why: the app's meal plan v2 (app repo PR 143) sends these when the person uses those parts.
- Checked: `bash tools/check.sh`.

## 2026-12-16 — Google Play is live: Android links go to Play, beta sections removed

- What: every Android button (all four home pages, Persian included) now opens the Google Play listing. `/test/` and
  `/fa/test/` became plain download pages: Google Play button + direct APK (`/download/vazne-2.2.0.apk`) for Android,
  App Store for iPhone. Removed: the 3 closed-testing steps (Google group, opt-in, 403 help), TestFlight box and code,
  and their links in `assets/links.js` (`androidGroup`, `androidOptIn`, `iosTestFlight`, `testFlightApp`). Nav / footer
  «Become a tester / Testers» → «Download Vazne / Download» in all four languages; the closing section's tester link →
  «Android file (APK) and all download links». «In testing» lines in the import-plan guide (en + fa) updated.
  The Persian page keeps a short Iran note (Google Play needs a VPN, or take the APK). Same addresses, so old links
  and QR codes still work.
- Why: owner, 2026-12-16 — Vazne is in production on Google Play; give Android users Play and the direct file only.
  Myket and Cafe Bazaar listings come later.
- Checked: `bash tools/check.sh --browser` (tests updated: Play button + no beta leftovers on both download pages).

## 2026-12-11 (sleep) — privacy: self-reported sleep answers in the coach summary

- What: `/privacy/` §1 summary bullet and §7 Apple Health / Health Connect bullet (fa + en): under the same «weekly Health
  summary for the AI coach» permission, the person's own answers to «دیشب چطور خوابیدی؟» from the last 28 days (good /
  so-so / poor, date, the workout's feel, no hours) are also sent, even without Health connected; used only to explain a
  weak workout; they stay on the phone and are not in backups (vazne PRs #119, #125).
- Why: owner, 2026-12-11 — the Worker flag `HEALTH_SUMMARIES_ENABLED` goes on only after this page says so.
- Checked: `bash tools/check.sh`; Fable review against the app code (wording: «we instruct the AI», up to 8 answers, no ask
  without Health, saved only on the phone) applied.

## 2026-12-11 (meal plan, review) — privacy: the meal-plan bullet completed

- What: `/privacy/` §4 meal-plan bullet (fa + en) now also lists meal names, day and meal targets and what a one-meal
  swap sends (that meal, the other dishes of the day, the optional wish); the health line is scoped to «not sent to the
  AI for the meal plan»; the plan and its form stay on the phone and are not in backups (vazne `DEVICE_KEYS`, PR #123).
  Persian «آشپزی» → «سبک غذایی».
- Why: Fable review of the first entry (owner's rule, 2026-12-11: review before merge).
- Checked: `bash tools/check.sh`.

## 2026-12-11 (meal plan) — privacy: what the meal plan sends to the AI

- What: `/privacy/` §4 (Persian and English) lists the new «Meal plan» AI feature and what it sends (country, cuisine,
  foods avoided / allergies, diet style, cooking time, usual foods, goal, training days, the app-computed targets);
  health answers and the medical box are never sent. «Last updated» → 11 December 2026.
- Why: owner, 2026-12-11 — the app's meal plan (vazne PR #123, #117) sends new data to the model; the Worker flag
  `MEAL_PLAN_ENABLED` is turned on only after this page says so.
- Checked: `bash tools/check.sh`.

## 2026-12-11 (later) — Android is public on Google Play; /cdn-cgi/ out of search

- What: hero status, FAQ «iPhone and Android?», closing Android button and line in all four languages now say Vazne is
  on the App Store and Google Play (no more «in testing»); the FAQ keeps the direct Android download on /test/ for
  anyone Google Play doesn't open for. The closing Android button goes to Google Play on en / ar / es; on fa it stays on
  /fa/test/ (Google Play + direct APK, since Google Play doesn't open in Iran). `robots.txt`: `Disallow: /cdn-cgi/`.
- Why: owner, 2026-12-11 — production on Google Play is open and 2.2 is out (public listing checked). Search Console's
  only 404 was `/cdn-cgi/l/email-protection`, a link Cloudflare's email obfuscation writes into pages since the DNS
  moved to Cloudflare. Also: Cloudflare «Always Use HTTPS» turned on for the zone (http://vazne.app/ was answering 200).
- Checked: `python3 tools/build.py`, `bash tools/check.sh` (the Android-button test now expects Google Play outside fa).

## 2026-12-11 — SEO: robots for /download/, checks for 404 and redirect sources (Duet)
- What: `robots.txt` gets `Disallow: /download/` (tester pages stay allowed, rule 8). `tests/test_site.py` now also checks
  absolute `https://vazne.app/…` links, fails on a link to a page folder without the trailing `/`, and requires the robots
  rule and no `/download/` in the sitemap. README «Search» line updated. Work log in `DUET.md`.
- Why: Search Console mails — «Not found (404)» (2026-12-09), «Excluded by 'noindex' tag» (2026-11-09), «Page with redirect»
  (2026-10-15). Full history scan (`git log --diff-filter=DR`): no HTML page was ever deleted or renamed; the gone public
  paths are the replaced APKs (1.1.9, 1.4.0, 1.5.0, 1.6.0, 1.7.0, 2.0.0), the six October guide screenshots and the
  pre-2026-10-30 root CSS/JS files. No current link, sitemap URL, canonical or hreflang points to a missing or redirecting
  path. The noindex report is /test/, /fa/test/ and 404.html, as intended.
- Checked: `python3 tools/build.py`, `bash tools/check.sh` (all pass; `--browser` not run, no browser here); the new folder
  check was tried with a broken link on purpose and failed as it should.

## 2026-12-10 — download: APK 2.2.0 replaces 2.0.0
- What: `download/vazne-2.2.0.apk` (app 2.2.0, versionCode 26, EAS `cf9bf484`, same commit `b1d67a7f` as the store builds)
  replaces 2.0.0; `androidApk` in `assets/links.js` and the fallback links on /test/ and /fa/test/ point to it (still ~69 MB).
- Why: rule «with every new Android build, replace the site APK»; 2.2.0 has the Health Connect fix (no body fat / distance)
  and bugs #132–#158. 2.1.0 never went on the site.
- Checked: bundle scanned for API keys (none); `bash tools/check.sh`.

## 2026-12-04 — privacy: Health summaries for the AI coach, body fat and distance removed
- What: privacy §1 and §7 (fa + en) — with the user's separate in-app opt-in, weekly Health summaries (average sleep, average steps, weight trend, average resting heart rate; never raw records) go with program builder / optimizer requests to our server and Anthropic to personalize the program; not sold, not for ads; can be turned off any time. Body-fat percentage and walking/running distance removed from the list of Health reads.
- Why: owner, 2026-12-04 — Google Play rejected the 2.0.0 Android update (Health Connect policy, 2026-12-03); app 2.1.0 drops those two reads, and the coach's Health summaries go on after Apple approves 2.0.0.
- Checked: `bash tools/check.sh`.

## 2026-12-03 (later) — October app screenshots taken out of the guides

Why (owner, 2026-12-03): the app looks different now (new look, themes); no old screenshots on the site. The 6 WebP shots
of SEO pass 2 are removed from import-workout-plan, workout-log-sheet, workout-tracker and track-workout-progress; new
ones from the Mac test session (vazne-mac, mailbox #141) go in a follow-up. `.shots` CSS stays for them.
Checked: `bash tools/check.sh --browser`.

## 2026-12-03 (later) — privacy: the real Health permission path

Why: the Health paragraph said the permission sheet also opens «once after the first finished workout»; the app asks only
from Settings › Training › Apple Health / Health Connect («Connect», `src/app/health.tsx` → `requestHealthConnect`;
vazne-desk, mailbox #143). The §4 AI paragraph and the dates are desk's commit 0f3b553 (merged here). Meaning unchanged
otherwise. Two `<h1>` per legal page (fa + en halves) stay. Sitemap lastmod for /, /ar/, /es/, /privacy/, /delete-account/.
Checked: `bash tools/check.sh --browser`.

## 2026-12-03 (later) — price «free» in the app schema, shorter home titles / descriptions

Why (owner, 2026-12-03): the app is free; Search Console cuts titles over ~60 and descriptions over ~155 characters.

- App node (home pages' JSON-LD): `offers` = price 0 (USD, free). The test now allows `offers` only with price 0, still no ratings.
- en description 161 → 151, ar 165 → 149, es title 71 → 54 and description 186 → 157 (same meaning, shorter). fa unchanged.
- Checked: `python3 tools/build.py`, `bash tools/check.sh` (all pass).

## 2026-12-03 — SEO pass 2: the Persian guide cluster, two winners, speed

Why (owner, Search Console 28 days): the Persian guides are indexed but bring little traffic; best signals are
import-workout-plan (~4) and workout-log-sheet (~6). English untouched this round.

- **import-workout-plan:** title «وارد کردن برنامه تمرینی به گوشی از عکس، PDF یا متن | وزنه», matching H1 and description;
  step-by-step section (6 steps), example table (coach's text → exercise names exactly as in the app's bank), 5 more FAQ
  (10), two app screenshots (WebP, Persian alt), the old «iOS و Android در مرحلهٔ آزمایش» line now says iPhone is on the App Store.
- **workout-log-sheet:** title «جدول ثبت تمرین باشگاه: نمونهٔ آماده و فایل چاپی | وزنه», new H1/description; steps, a blank
  table with a print button (prints only the table) and an xlsx download (`assets/guides/vazne-workout-log.xlsx`, RTL),
  a two-session comparison table, 4 more FAQ (10), two screenshots.
- **Cluster:** new `/fa/guides/` (CollectionPage + ItemList, in the sitemap and the Persian footer); «راهنماهای تمرین» on
  `/fa/` moved right after the hero with a line per guide and a link to the list; every Persian guide: breadcrumb through
  `/fa/guides/`, «آخرین به‌روزرسانی» line, 2+ links to other guides in the text, generated «راهنماهای مرتبط» (3 guides),
  CTA to `/fa/#get` (App Store / Android) instead of the tester page. workout-tracker and track-workout-progress got an
  Article node, a short new section with links and a screenshot.
- **Structured data:** Article author/publisher = TRAFACTOR (Organization) with datePublished/dateModified on every Persian
  guide; FAQPage rebuilt from the visible questions; the app node got the App Store link (downloadUrl / installUrl /
  sameAs), applicationSubCategory «Health & Fitness», author/publisher. No offers or ratings (nothing invented). schema.org
  validator: 0 errors on all 15 changed pages.
- **Speed:** three.js is fetched on the first touch / scroll / key / mouse move instead of during load (the drawn barbell
  shows until then); Estedad is preloaded on the Persian/Arabic pages and the guides. Lighthouse mobile, same local server,
  median of 3: /fa/ performance 73 → 98 (TBT 1247 → 1 ms, CLS 0.008 → 0); workout-log-sheet 98 → 99 (CLS 0.035 → 0).
- sitemap lastmod 2026-12-03 for the changed pages; tests: the cluster rules above, unique titles; AGENTS.md rule 12
  exception now names `/fa/guides/`.
- Checked: `tools/check.sh --browser`, mobile screenshots at 390 px (RTL, no horizontal scroll, no console errors).
## 2026-12-03 — privacy section 4 matches app 2.0; delete-account date (en + fa)
- What: `/privacy/` section 4 gains one list item in both halves: the AI coach, program builder, long-term path and program changes also receive the compact table of logged lifts and a short summary of past programs, the starting weights, the standing instructions saved for the coach, the answers about other sports and gym preference, the ratings of recent workouts and the check-in answers; date 3 December 2026. `/delete-account/`: only the date line, 14 November → 1 December 2026 (its 30-day text changed that day).
- Why: app 2.0 with the server features `history_first`, `coach_memory`, `starting_weights`, `person_profile_v2`, `checkin_v2` live sends these to the AI features; the list was last written for the November app (checked in the app repo: `src/ai/build.ts`, `coach.ts`, `optimize.ts`, `path.ts`, `person.ts`, `src/lib/coachMemory.ts`). Owner's word, 2026-12-03. Health data still stays on the phone (`health_summaries` off), no push, no purchases: unchanged.
- Checked: `bash tools/check.sh`; both halves read side by side.

## 2026-12-02 — direct APK 2.0.0
- What: `download/vazne-2.0.0.apk` replaces 1.7.0 (EAS `website-apk` build `92cc3698`, app commit `5a52a753` — the same commit as the iOS 2.0.0 build 34 and the Play build; 69 MB); links in `assets/links.js`, `/test/`, `/fa/test/`.
- Why: Vazne 2.0 (public release); the site APK follows every Android build.
- Checked: `bash tools/check.sh`; APK opens as a zip.

## 2026-12-01 — 30-day account deletion grace (privacy + delete-account, en + fa)
- What: deleting an account now takes 30 days (every device signed out, data unused; signing in again restores it; email support for sooner deletion); retention lines for account data and the cloud backup say «and for 30 days after that»; privacy adds «we do not use your data to train AI models». From branch `delete-grace` (7d9929c), re-applied on today's pages.
- Why: the server's 30-day grace went live on 2026-12-01 (app repo, Worker migration 0006, app 2.0).
- Checked: `bash tools/check.sh`.

## 2026-11-26 — direct APK 1.7.0
- What: `download/vazne-1.7.0.apk` replaces 1.6.0 (EAS `website-apk` build `38e4d620`, app commit `d646828`, 69 MB); links in `assets/links.js`, `/test/`, `/fa/test/`.
- Why: new Android build 1.7.0 (build 33 line); the site APK follows every Android build.
- Checked: `bash tools/check.sh`; APK opens as a zip.

## 2026-11-24 — direct APK 1.6.0
- `download/vazne-1.6.0.apk` (EAS `website-apk` build 0bec2831, versionCode 17, from app commit 8a9fbb3 — the same commit as the Play and iOS 1.6.0 builds) replaces 1.5.0; links in `assets/links.js`, `test/index.html`, `fa/test/index.html` (still 69 MB). Why: the site always offers the latest Android build. Checked: `tools/check.sh`, arm64 only, no keys found in the bundle.

## 2026-11-24 — privacy: Vazne reads Apple Health / Health Connect data
- `/privacy/` (en + fa), summary bullet and section 7: the page said Vazne writes workouts and reads nothing; app 1.6.0 also reads sleep, steps, distance, body weight, body fat, heart rate, resting heart rate, active energy, height (and date of birth on iOS), shown only in the app and kept on the phone. The permission is asked from Settings > Workout or once after the first finished workout. «Last updated» 24 Nov 2026. Why: App Review 5.1.3 and Google Play's Health Connect policy require the policy to match what the app reads; owner's OK 2026-11-24. Checked: `tools/check.sh`.

## 2026-11-20 — direct APK 1.5.0
- `download/vazne-1.5.0.apk` (EAS `website-apk` build eca64655, versionCode 13, from app commit 0e354dd — the same commit as the Play and iOS 1.5.0 builds) replaces 1.4.0; links in `assets/links.js`, `test/index.html`, `fa/test/index.html` (still 69 MB). Why: owner, 2026-11-20 — the site always offers the latest Android build. Checked: `tools/check.sh`, no keys in the APK (only Expo's public `expo-root.pem`, as before).

## 2026-11-20 — Tra removed from the legal pages
- Terms: section 14 «Tra (in-app credit)» removed in en + fa, «Contact» renumbered 15 → 14; delete-account: «any Tra balance» dropped (en + fa). Why: owner, 2026-11-20 — nothing in the app is paid for now and Tra is not offered; the Tra terms come back (branch `tra-terms`) when it launches. Checked: `tools/check.sh`.

## 2026-11-16 — direct APK 1.4.0
- `download/vazne-1.4.0.apk` (EAS `website-apk` build 9a77dc77, from app commit 6cbff59, same as the Play build) replaces 1.1.9; links in `assets/links.js`, `test/index.html`, `fa/test/index.html` (69 MB). Why: owner — the site always offers the latest Android build. Checked: `tools/check.sh`, no keys in the APK assets.

## 2026-11-16 — privacy policy for app 1.4.0 (en + fa)

- Privacy page (`/privacy/`, both languages; there are no ar / es legal pages): PostHog product analytics (PostHog Inc., US,
  random analytics id kept apart from the account id, session replay off, off with the «help improve» switch, EU / EEA / UK / CH
  asked first); the old «no third-party analytics» wording replaced by «no advertising tracking, no selling, analytics only as
  described and switchable off» (summary, sections 5, 8, 10, 11); Apple Health / Health Connect write-only (section 7);
  Partner Mode (section 7); two-way sync between a user's own phones (section 3). Last updated 2026-11-16.
- Why: the data practices of app 1.4.0 (app repo, branch `integrate`: `docs/store/*`, change notes 2026-11-14..16).
- Checked: `bash tools/check.sh`.

## 2026-11-14 — legal pages: owner's legal name, new AI features, logs / backups, Tra terms
- Privacy, Terms, Delete account (en + fa): the owner's legal name «Mehrdad Nasrollah Khani» / «مهرداد نصرالله خانی» everywhere;
  privacy lists the AI features added since (second look, long-term path, coach changing today's workout, imported-program
  review) and media.vazne.app (exercise animations, © Gym visual); server logs 3 days; daily encrypted backups 14 days +
  D1 Time Travel 30 days. Terms §14 «Tra»: no cash value, store refunds, base of 70 Tra never expires, the rest expires 1 year
  after purchase (2 years if over US$10 bought in total). Delete account: Tra balance deleted, new log / backup times.
- Why: the owner's decisions of 2026-11-14 after a legal review (app repo `docs/legal/2026-11-14-legal-review.fa.md`).
- Checked: `bash tools/check.sh` (12 pass).

## 2026-11-13 — Direct APK on the English tester page

- `/test/` now has the same «Couldn’t install it?» box as `/fa/test/` (direct APK, 63 MB, the after-download steps), owner. VPN and error-403 help stay Persian-only. AGENTS.md rule 12, README and the site test updated.
- Checked: `tools/check.sh --browser`.

## 2026-11-13 — App Store QR code

- Home pages (all four languages): «Show the QR code» under the download buttons (a `<details>`, works without JS) with an inline SVG QR of the App Store link and a one-line hint (owner: a button that shows the QR). Made with segno, same style as the /test/ QR; decoded back to the link with OpenCV.
- Hero status line and closing line: «iPhone on the App Store · Android in testing» instead of «iOS + Android · Currently in testing».
- Checked: `tools/check.sh`, screenshots of /fa/ and / at phone width.

## 2026-11-13 — App Store link

- Vazne is live on the App Store (https://apps.apple.com/app/id6815885757, owner). `assets/links.js` `iosAppStore` filled: every iPhone button on the home pages goes to the App Store; /test/ and /fa/test/ show «Install from the App Store» with TestFlight as a small secondary link. HTML fallbacks updated.
- FAQ «Can I download it now?» in all four languages: yes on iPhone (App Store), Android still in closed testing. The Arabic/Spanish answers no longer say the tester page is in Persian.
- Region-neutral link (no `/us/`), so each visitor lands on their own country's store.
- Checked: `tools/check.sh --browser`; the script test now replaces any `iosAppStore` value.

## 2026-11-12 — Seven Persian guides for Persian search, «راهنماها» on /fa/, Vaznib in the FAQ

- Owner, 2026-11-12 (Search Console: 245 impressions / 5 clicks in 90 days; English guides rank ~40): Persian-first content.
  New Persian-only pages, each for one search intent: `/fa/guides/beginner-3-day-program/` (برنامه بدنسازی ۳ روزه برای
  مبتدی), `4-day-hypertrophy-program` (برنامه حجمی ۴ روزه), `push-pull-legs` (برنامه پوش پول لگ),
  `home-workout-no-equipment` (برنامه تمرینی خانگی بدون دستگاه), `workout-log-sheet` (جدول ثبت تمرین باشگاه),
  `progressive-overload` (اضافه‌بار تدریجی), `warm-up-before-workout` (گرم کردن قبل از تمرین بدنسازی). ~1000–1300 words each,
  a program table with the app's exercise names (checked against `src/bank/exercises.ts` of the app repo), FAQ with
  FAQPage + Article JSON-LD, a coach/doctor line, CTA «همین برنامه رو توی وزنه باز کن» → `/fa/test/`, 2–3 related links.
  Self-canonical, `hreflang="fa"` only (exception to rule 12, written into AGENTS.md). Drafts by other assistants
  (Muse, DeepSeek, Gemini / Opus), edited here: names fixed to the bank, invented claims removed, half-spaces and digits.
- `/fa/guides/import-workout-plan/` rewritten and expanded (scan / file / text / manual, photo tips, review, supersets;
  ~970 words, FAQ); its English twin and hreflang unchanged.
- `/fa/` gets a «راهنماها» list (id `guides`; `FA_GUIDES` in `tools/build.py`); the Persian footer's «راهنماها» link goes there.
- Home FAQ, first answer, all four languages: «sometimes searched as Vaznib».
- `sitemap.xml`: the seven new URLs; `<lastmod>` for the pages changed today (`LASTMOD`). robots.txt unchanged.
- CSS: tables, h3, lists and FAQ in guides (`page.css`, `?v=20261112` on the changed pages); the list on `/fa/`
  (`experience.css`, `VERSION` 20261112).
- Tests: JSON-LD may be Article / FAQPage; each Persian-only guide is in the sitemap, fa-only hreflang, ≤ 60 / ≤ 155
  characters, one h1, no Latin digits in the body, linked from `/fa/`. `tools/browser_check.cjs` loads the seven pages.
- Checked: `bash tools/check.sh --browser` (all pages as Android / iPhone / computer, no sideways scroll); screenshots of a
  guide table, FAQ and the /fa/ list at 390 px.

## 2026-11-10 — Publishing through the gh-pages branch

- Owner, 2026-11-10: `actions/deploy-pages` got stuck at "syncing_files" on every run today (3 failures), so nothing
  after 1 November reached the live site. `.github/workflows/pages.yml` now builds `_site` (public files only: no `*.md`,
  `.claude/`, `.github/`, `src/`, `tools/`, `tests/`, package files), refuses to publish if any of those slip in, and
  force-pushes it to the `gh-pages` branch. GitHub Pages serves that branch (Settings → Pages → Deploy from a branch →
  `gh-pages` → `/ (root)`, set by the owner). `main` stays the source; never edit `gh-pages` by hand.
- Checked: the same filtering run locally on `HEAD` (output: the site files, `CNAME`, `.nojekyll`; no `.md`, no `.claude`).

## 2026-11-10 — Tester page: the TestFlight code copies in full everywhere

- Owner, 2026-11-10: testers said only 4 characters of the TestFlight code got copied. The copy button used only
  `navigator.clipboard`, which in-app browsers (Telegram, Instagram) and older iPhones lack, so it did nothing there and
  people selected the code by hand, where a long press on iPhone picks only part of it. Now (`assets/testers.js`): the
  clipboard API, else a hidden field and `execCommand('copy')`, else the whole code is selected and the button says
  «انتخاب شد، کپی کن» / "Selected, now copy"; tapping the code itself selects all of it; `-webkit-user-select: all` for
  Safari. Same on `/test/` and `/fa/test/`. Asset version `20261110`.
- Checked: `tools/check.sh --browser`; Chromium as iPhone 14: normal clipboard → `9g8auNhk`, no clipboard API → the hidden
  field copies `9g8auNhk`, nothing works → `9g8auNhk` selected; tapping the code selects `9g8auNhk`. Not tried on a real
  iPhone or inside Telegram.

## 2026-11-10 — Privacy policy: the server is on Cloudflare, not Hetzner

- What: `/privacy/` §8 and §10 (both languages): the server runs on Cloudflare, the database in Western Europe (D1,
  region WEUR), each request handled in the nearest Cloudflare data centre; «Last updated» 10 November 2026. Nothing else
  in the policy changed.
- Why: the app's server moved from Hetzner (Germany) to Cloudflare on 2026-11-09 (owner, 2026-11-10).
- Checked: `bash tools/check.sh`; no «Hetzner» / «Germany» / «آلمان» left on the site.

## 2026-10-31 — Hero button opens testing and installation

- What: the hero CTA uses the shared tester URL: `/fa/test/` on Persian, `/test/` on English, Arabic and Spanish.
- Why: the owner asked for “Explore the experience” to open the app testing and installation page.
- Checked: `bash tools/check.sh`; generated links verified in all four home pages.

## 2026-10-31 — Privacy policy and delete-account page match app 1.2.0

- What: privacy (fa + en): the cloud backup of signed-in accounts (contents, latest copy only, kept until the account is
  deleted, deleted with it); the country check (at start and every few minutes, kept only in anonymous usage stats); the
  in-app path Settings › Manage account › Delete account; developer name «مهرداد نصراله‌خانی» / Mehrdad Nasrollahkhani;
  progress photos never leave the phone. Delete-account page (fa + en): the same path, name and the cloud backup.
- Why: owner, 2026-10-31 — the App Privacy / Data Safety audit found these differences from the app's code.
- Checked: `bash tools/check.sh` (all passed).

## 2026-10-31 — AGENTS.md rule 13 (no page change)

- Owner: a big job gets a one-line heads-up first, then every question for him in one early message, so he can answer
  once and leave. Checked: `bash tools/check.sh` passes; no page touched.

## 2026-10-30 — Tester page: TestFlight steps and the invite code

- Owner, 2026-10-30: iPhone testers install TestFlight, then don't know what to do next. The iPhone box (`/test/` and
  `/fa/test/`) now says: 1) install TestFlight from the App Store if you don't have it, 2) come back and tap «Install with
  TestFlight» again, then Accept and Install; and if TestFlight asks for a code (Redeem), the code with a copy button. The
  code is not typed by hand: `assets/testers.js` takes it from the end of `iosTestFlight` in `assets/links.js`
  (`[data-tf-code]`, `[data-copy-tf]`); `tests/test_site.py` checks the HTML fallback against links.js.
- Checked: `tools/check.sh` (all passed); Chromium (iPhone 14 and 1280 px, en and fa): code shown, copy puts it on the
  clipboard, button says «کپی شد» / "Copied"; screenshots.

## 2026-10-30 — Rule 12: Persian and English on every page; Iran goes to Persian

- Owner, 2026-10-30: every page in both Persian and English, the language menu at the top, and visitors in Iran see Persian,
  everyone else English. Written down as AGENTS.md rule 12. The English guides now send Iran's time zone (or a saved
  Persian choice) to their Persian twins, like `/test/` (`data-persian-page` on the lang.js tag; replaces
  `data-tester-language`). Persian addresses never move. The 404 page gained a Persian line. The English tester page keeps
  the three Android steps and the iPhone step; only the Iran-only help (VPN, error 403, direct APK) is Persian-only.
- Checked: `tools/check.sh --browser` (new: every English page with a Persian twin carries `data-persian-page`; lang.js unit
  tests for guides); Chromium: Tehran → `/fa/guides/workout-tracker/` and `/fa/test/`, Toronto stays, `?lang=en` stays,
  `/fa/test/` never moves; 404 screenshot at 390 px.

## 2026-10-30 — Tester page in English; Persian only for Iran

- Owner, 2026-10-30: friends abroad saw the tester page in Persian only. `/test/` is now English (same steps, no VPN /
  error-403 / APK help, which only applies to Iran) and the Persian page moved to `/fa/test/` with all of it. `assets/lang.js`
  (`data-tester-language` on `/test/`) sends Iran's time zone (`Asia/Tehran`) or a visitor who picked Persian on this site to
  `/fa/test/`; everyone else stays on English; `?lang=en` and crawlers never move. Time zone rather than IP address: GitHub
  Pages can't see the IP without a third-party service, and Iranians on a VPN would get English by IP.
- Language menu on both pages; the Persian home, its FAQ, nav and footer link straight to `/fa/test/`; the English summary
  box at the bottom of the Persian page is gone. LTR arrows on the English page. Asset version `20261031`.
- Checked: `tools/check.sh --browser` (new tests: tester redirect rules in `tests/scripts.test.cjs`; English page without
  the Iran-only help, Persian page with it, both `noindex`); Chromium with time zones Tehran → `/fa/test/`, Toronto / London /
  Riyadh → `/test/`, Tehran + `?lang=en` → `/test/`, `#iphone` kept; screenshots at 390 px and 1280 px.

## 2026-10-30 — Tester page: direct APK download

- `/test/` (owner, 2026-10-30): at the end of the Android steps, «موفق نشدی نصبش کنی؟» with a direct download of the app
  (`/download/vazne-1.1.9.apk`, 63 MB, arm64 only, Android build `75c6f4b3`, versionCode 9, channel `production`, runtime
  `9b9c59c0…`, so it gets the same OTA updates as the Google Play build). After the click (remembered in this browser) the
  box says how to install, that small updates arrive inside the app and new full versions are here, and that moving to
  Google Play later means uninstalling (backup first: this file is signed with the upload key, Play installs with
  Google's key). Link in `assets/links.js` (`androidApk`); English summary updated.
- With each new Android build: build the `website-apk` profile too (app repo `eas.json`), replace the file here, update
  the name in `assets/links.js` and `test/index.html`, keep only the newest file (each one adds ~60 MB to the repo history).
- Checked: APK contents (arm64 only; runtime `9b9c59c0…` in `assets/fingerprint`; API `api.vazne.app`; no key or private-key
  patterns); `tools/check.sh --browser`; screenshots of the box before and after the click at 390 px and 1280 px.

## 2026-10-30 — Tester page: what to do on error 403 at step 2

- `/test/` (owner, 2026-10-30): under step 2, a closed «خطای ۴۰۳ دیدی؟» box with the owner's steps: VPN on with a server
  outside Iran (Europe or Canada), restart the browser or use a private tab so the cached 403 page isn't shown, open the
  testing link again (`data-link="androidOptIn"`), install with the VPN still on; still 403 → change the server or VPN.
  Same steps in the English summary. Cache version `20261030c`.
- Checked: `tools/check.sh --browser` (all passed); screenshots with the box open at 390 px and 1280 px; the extra link does
  not mark step 2 as done.

## 2026-10-30 — Tester page: VPN note for Android testers in Iran

- `/test/` (owner, 2026-10-30): a note at the top of the Android steps: from Iran, without a VPN you can't join the Google
  group and Google Play doesn't open, so turn a VPN on first and then do all three steps. Same sentence added to the
  English summary. New `.notice` style in `assets/test.css` (existing crimson tint and `--red`), cache version `20261030b`.
- Checked: `tools/check.sh --browser` (all passed); screenshots of the Android section at 390 px and 1280 px.

## 2026-10-30 — Tester page step 3; who is who in the terms

- `/test/`: «۳. نصب از Google Play» stays grey until steps 1 and 2 were opened in this browser, with «اول مرحله‌ی ۱ و ۲ رو بزن…» and
  a «قبلاً انجامشون دادم» link past it (not a lock: Google Play itself refuses non-testers). New line under it: without joining
  the group and turning the test on, Google Play won't install.
- Terms §8 (owner, 2026-10-30): Vazne is a product of TrAfactor AI Studio, owned by Mehrdad Khani; presented in collaboration
  with IFA Group (CEO Seyed Abbas Nazari), advice and consultation only, no rights in the app. One name, no brackets.

## 2026-10-30 — Terms: TrAfactor AI Studio

- Terms §8 (owner, 2026-10-30): Vazne is presented by TrAfactor AI Studio («استودیو هوش مصنوعی ترافکتور») in collaboration
  with IFA Tech Group; the collaboration is not direct, only advice and consultation on general matters. Same wording as
  the app's new credit line (app OTA 1.1.7).

## 2026-10-30 — IFA in the terms, barbell on the tester page

- Terms: new section 8 «Ownership and partners» / «مالکیت و همکاران» (owner's wording, 2026-10-30): Vazne is owned by
  Mehrdad Khani (Mehrdad Nasrollah Khani); IFA Tech Group (گروه ایفاتک) and its CEO are an indirect partner that advises
  on general matters, with no ownership or official/legal rights in the app. Sections 8–13 became 9–14; updated date.
- `/test/`: a small 3D barbell at the top (slowly turning, can be dragged) with a «وزنه چیه؟» link to the home page.
  The barbell code moved to `assets/barbell.js`, shared with the home page (home verified pixel-identical).
- Checked: `tools/check.sh --browser`, home before/after style and pixel comparison, barbell framing at 320–1920 px.

## 2026-10-30 — Cleanup, Arabic and Spanish, first-visit language

- **One look for every page.** Guides, privacy, terms, delete-account and 404 now share the home page's top bar,
  footer, colours and fonts (before: four different designs, Google Fonts on some pages, a blue favicon and social card
  left from an old theme). Shared styles in `assets/base.css`; `assets/page.css` for content pages.
- **Home page in four languages** (`/`, `/fa/`, `/ar/`, `/es/`) generated from one template (`src/home.html` +
  `src/i18n/*.json`, `tools/build.py`), so a layout change can no longer drift between languages.
- **Persian page fixed:** it had no `dir="rtl"`, English labels (nav, footer, demo, links), monospace Persian text with
  broken letters and arrows pointing the wrong way.
- **Mobile bug fixed:** on phones the hero's "Explore the experience" button and status line were pushed off-screen
  (a later CSS layer overrode the mobile one-column layout). The home CSS is now one clean layer; every other
  computed style was verified identical to before at 390–1600 px.
- **Language menu** on every page; **first visit to `/`** goes to the visitor's language by device time zone (Iran →
  Persian, Arab countries → Arabic, Spain/Latin America → Spanish), never for crawlers or after a manual choice.
  Legal pages open in Persian for Persian readers.
- Guides: the "try the demo" links (`#demo`) work again; each guide has a "become a tester" button.
- Data: three.js (the 3D barbell) is skipped for visitors in data-saver mode or on 2G; the drawn barbell stays.
- Sitemap generated with hreflang alternates (13 URLs). Removed dead files (old `style.css`, `motion.css`, `seo.css`,
  `legal.css`, `site.js` and its stale tests, unused `barbell.webp`). New checks: `tools/check.sh`, `tests/`.
- Docs: README rewritten, rules in AGENTS.md (CLAUDE.md points to it), this changelog.
- Review fixes: Arabic / Spanish / Persian wording, no letter-spacing on Persian or Arabic anywhere, crawler list
  narrowed (Telegram's in-app browser is a person), language links to `/` carry `?lang=en` so the choice holds even
  without browser storage, link-preview text localised.
- Checked: `bash tools/check.sh --browser` (33 page loads, Android / iPhone / desktop), region tests in Chromium
  (Tehran, Kabul, Riyadh, Cairo, Madrid, Mexico City, Toronto, Berlin, Googlebot), independent review before deploy.

## 2026-10-30 — Tester page

- `/test/` (Persian, `noindex`): Android closed-testing steps (Google group → Become a tester → Google Play), iPhone
  TestFlight, visitor's platform first, QR code on computers, opened steps ticked. All links in `assets/links.js`
  (App Store slot empty until launch).
- Home: the "beta access" email button became Android (→ `/test/`) and iPhone (→ TestFlight) buttons plus a tester link.
- Checked: Playwright on Android / iPhone / desktop, QR decoded, independent review; deployed and verified live.
