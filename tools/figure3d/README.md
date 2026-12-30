# The 3D exercise figure (`/3d/`)

The player is `src/player/` from [talktofit-3d-exercises](https://github.com/cihataykas/talktofit-3d-exercises) (MIT, see `../../3d/LICENSES.txt`),
changed: no turning by itself, first view from the front, in-between frames (`skin.ts` `between`), files gzipped and kept in the browser's store.

| File | What |
|---|---|
| `picked.json` | the app's exercise id → the clip. **Only moves that are surely the same**; look at the still before adding one |
| `export.py` | clips, rigs, equipment → `3d/data`, and `src/list.json` (muscle shares; `own` = starts at the clip's own angle) |
| `src/main.ts`, `index.html`, `src/page.css` | the page; `npm run build` writes `3d/index.html`, `figure.js`, `figure.css` |
| `stills.cjs`, `stills.html`, `src/stills.ts`, `stills.py` | the still of every exercise → `vazne-media` `ex/<id>/figure.webp` |
| `test/smooth.test.ts` | in-between frames stay between their neighbours (`PART=0/4 npx vitest run` … `3/4`) |

`npm i` once. After new exercises: `export.py`, `npm run build`, stills (`npx vite --port 5320`, `python3 -m http.server 5321` in the site's root,
`node stills.cjs <png folder>`, `python3 stills.py <png folder> <vazne-media>`), then `scripts/dev/figure-map.py` in the app's repo.
A changed file under an old name needs a new number in `STORE` (`src/player/asset.ts`). Released apps ask for clips by name: never remove one.
