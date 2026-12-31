<!-- STATUS:START — written by the project-status routine (about every 2 days). It replaces everything between START and END; write your own notes outside this block. -->
# Status — vazne.app website
- **Where it stands:** live on GitHub Pages from `main`. Google Play and App Store links plus the direct APK (3.7.0) are on the download pages. The privacy page (en + fa) matches app 3.7.
- **Newest commit:** `062864c` 2026-12-31, PR #23. The site now introduces Vazne as the complete health, wellbeing and gym app (#21, #22); features of version 4 carry only the mark «coming in version 4».
- **Since 2026-12-29:** What is Vazne, FAQ, Features and about 20 guides in English and Persian (#18); one identity for search, footer line and writer's line (#19); `/3d/`, the exercise figure the app shows, 858 movements (#16, #17), `noindex` and not in the sitemap.
- **How pages are made:** `src/pages/` and one template in `tools/build.py`; run `bash tools/check.sh` (add `--browser` for the full check). `AGENTS.md` rule 14: never lead with plan import.
- **Watch out:** released apps load `/3d/`. Do not remove or rename files there.
- **Open PRs:** #14 (draft), privacy page and terms for app version 4. Hold: merge only on the day version 4 is sent to the stores, after reading it again against the final app commit. Its `CHANGELOG.md` conflicts with `main`.
- **On release day of version 4:** #14, then `V4_LIVE = True` and the new `VERSION` in `tools/build.py`, build, the new APK and its links.
- **Left:** no Arabic speaker has read the Arabic pages. Site clean-up and new screenshots come after version 4 is approved. Old unmerged branches: check before reuse.
- **Next concrete step:** nothing until version 4 is sent to the stores.
- **Waits on Mehrdad:** nothing on the site itself.

_Snapshot: 2026-12-31 (UTC), from this repo's commits, branches and open PRs._
<!-- STATUS:END -->

## Notes outside the snapshot
- 2026-12-31: footer line, writer's line under the guides and shared Person / Organization `@id` (CHANGELOG has the details). After PR #14 is
  merged: empty `OLD_FOOTER_LINE` in `tools/build.py` and `tests/test_site.py`, run the build, and `/privacy/` and `/terms/` get the new line too.
