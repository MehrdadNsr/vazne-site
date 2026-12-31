<!-- STATUS:START — written by the project-status routine (about every 2 days). It replaces everything between START and END; write your own notes outside this block. -->
# Status — vazne.app website
- **Where it stands:** live on GitHub Pages from `main`. Google Play and App Store links plus the direct APK are on the download pages. The APK is 3.7.0 since 2026-12-28, and the home page says the app is in Arabic too. The privacy page (en + fa) matches app 3.7.
- **Newest commit:** `68cd2e9` 2026-12-29, PR #15 (Arabic on the home page). Before it `822fbb8`, PR #13 (APK 3.7.0 replaces 2.2.0).
- **Open PRs:** #14 (draft), privacy page and terms for app version 4. Hold: merge only on the day version 4 is sent to the stores, after reading it again against the final app commit.
- **Left:** unmerged branches `shots-incoming`, `legal-update`, `tra-terms`, `seo-fa-guides` and older `claude/*`, check before reuse. Site clean-up and new screenshots come after version 4 is approved.
- **Next concrete step:** PR #14 on submission day; then the version 4 APK and its version in the links and test pages (steps in the README).
- **Waits on Mehrdad:** nothing on the site itself.

_Snapshot: 2026-12-29 (UTC), from this repo's commits, branches and open PRs._
<!-- STATUS:END -->

## Notes outside the snapshot
- 2026-12-31: footer line, writer's line under the guides and shared Person / Organization `@id` (CHANGELOG has the details). After PR #14 is
  merged: empty `OLD_FOOTER_LINE` in `tools/build.py` and `tests/test_site.py`, run the build, and `/privacy/` and `/terms/` get the new line too.
