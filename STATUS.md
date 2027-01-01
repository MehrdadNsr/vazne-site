<!-- STATUS:START — written by the project-status routine (about every 2 days). It replaces everything between START and END; write your own notes outside this block. -->
# Status — vazne.app website
- **Where it stands:** live on GitHub Pages from `main`. Google Play and App Store links plus the direct APK (3.7.0) are on the download pages. The privacy page (en + fa) matches app 3.7.
- **Newest commit:** `cdab083` 2027-01-01, PR #30, natural fingers and thumb on the 3D figure.
- **Since the evening of 2026-12-31:** the 3D figure's skin sits right around shoulders, arms, wrists and hips (#24), cues in time with 34 heavy lifts: arrow, word, breath, feet (#29), fingers in real sizes (#30, rig version 3, so phones fetch the rigs again). Privacy page: the one exception in Partner Mode (#26) and shorter wording (#27). Not tried on a real phone.
- **Earlier, 2026-12-31:** the site introduces Vazne as the complete health, wellbeing and gym app (#21 to #23); features of version 4 carry only the mark «coming in version 4».
- **Since 2026-12-29:** What is Vazne, FAQ, Features and about 20 guides in English and Persian (#18); one identity for search, footer line and writer's line (#19); `/3d/`, the exercise figure the app shows, 858 movements (#16, #17), `noindex` and not in the sitemap.
- **How pages are made:** `src/pages/` and one template in `tools/build.py`; run `bash tools/check.sh` (add `--browser` for the full check). `AGENTS.md` rule 14: never lead with plan import.
- **Watch out:** released apps load `/3d/`. Do not remove or rename files there.
- **Open PRs (drafts, hold):** #25, the legal pages for version 4 (privacy, terms, delete account), with the FAQ, Features, What is Vazne and one guide brought in line. It contains #14 and takes its place; #14 is still open, do not merge both. Merging puts it live at once: only on the day version 4 is sent to the stores, on the owner's word, after reading it again against the final app commit.
- **On release day of version 4:** #25 (set the «Last updated» date on the three pages and take «HELD» out of the CHANGELOG entry), then `V4_LIVE = True` and the new `VERSION` in `tools/build.py`, build, the new APK and its links.
- **Left:** no Arabic speaker has read the Arabic pages. Site clean-up and new screenshots come after version 4 is approved. Old unmerged branches: check before reuse.
- **Next concrete step:** nothing until version 4 is sent to the stores.
- **Waits on Mehrdad:** nothing on the site itself.

_Snapshot: 2027-01-01 (UTC), from this repo's commits, branches and open PRs._
<!-- STATUS:END -->

## Notes outside the snapshot
- 2026-12-31: footer line, writer's line under the guides and shared Person / Organization `@id` (CHANGELOG has the details). After PR #14 is
  merged: empty `OLD_FOOTER_LINE` in `tools/build.py` and `tests/test_site.py`, run the build, and `/privacy/` and `/terms/` get the new line too.
