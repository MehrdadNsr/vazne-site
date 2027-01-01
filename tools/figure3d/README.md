# The 3D exercise figure (`/3d/`)

The player is `src/player/` from [talktofit-3d-exercises](https://github.com/cihataykas/talktofit-3d-exercises) (MIT, see `../../3d/LICENSES.txt`),
changed: no turning by itself, first view from the front, in-between frames (`skin.ts` `between`), files gzipped and kept in the browser's store,
and since 2026-12-31 its own skin around the joints (below).

| File | What |
|---|---|
| `picked.json` | the app's exercise id → the clip. **Only moves that are surely the same**; look at the still before adding one |
| `export.py` | clips, rigs, equipment → `3d/data`, and `src/list.json` (muscle shares; `own` = starts at the clip's own angle) |
| `src/main.ts`, `index.html`, `src/page.css` | the page; `npm run build` writes `3d/index.html`, `figure.js`, `figure.css` |
| `stills.cjs`, `stills.html`, `src/stills.ts`, `stills.py` | the still of every exercise → `vazne-media` `ex/<id>/figure.webp` |
| `test/smooth.test.ts` | in-between frames stay between their neighbours (`PART=0/4 npx vitest run` … `3/4`) |
| `test/skin.test.ts` | no torn or spiky skin in any clip, man and woman (same `PART`) |

**The skin around the joints** (`skin.ts`, `soft.ts`). The clips turn the upper arm with no shoulder blade and fold the hip with a still pelvis, which
pulled the skin into tongues. So the player shares a big arm lift with the shoulder, spreads the twist along the limb, rolls the pelvis along in a deep
fold (`tuck`), rounds the seat (`fold`), then lets the skin around shoulder and armpit settle (`soft.ts`, «delta mush»). It works for every clip, a new one too.
After changing any number there: both tests in all four parts, then look at a pull-up, an overhead press, a sit-up, a burpee and the pigeon stretch from four sides.

`npm i` once. After new exercises: `export.py`, `npm run build`, stills (`npx vite --port 5320`, `python3 -m http.server 5321` in the site's root,
`node stills.cjs <png folder>`, `python3 stills.py <png folder> <vazne-media>`), then `scripts/dev/figure-map.py` in the app's repo.
A changed file under an old name needs a new number in `src/player/asset.ts` (`RIGS` for all rigs, `CLIPS` for one clip), or phones keep the old one.
The rigs' wrists and thumbs were repaired once with `motions/seal.py`, then `motions/thumb.py`, then `motions/fingers.py` (fingers and thumb of the gripping hands in the sizes of the open hand); never twice. They and `arms_light.py` (arm shading of the skin pictures) run inside the copy of the TalktoFit project that has our motion code (project files, `exercises-3d/`). Released apps ask for clips by name: never remove one.

**Cues** (`cues.ts`, words in `lifts.ts`, `phases.ts`). 34 heavy lifts say what to do in time with the movement, each on its own figure: an arrow, a word,
the breath (in on the way down, out on the hard part) and how far apart the feet stand (written on the floor, measured from the figure's own feet).
English in every language. The parts of the lift are read from the height of the hands; the figure keeps the pace the words ask for: about 2 s down, 1 s up.
A clip joins by a line in `lifts.ts`; holds, stretches, kegels and moves where the hands don't rise and fall need words of their own first. «Cues» on the whole screen turns them off.
