import { defineConfig } from 'vitest/config'

// `npm run build` writes the page to /3d/ of the site. The data beside it (3d/data) is made by export.py and stays.
export default defineConfig({
  base: './',
  publicDir: false,
  // For stills.cjs: the data comes from the site's own folder (python3 -m http.server 5321 in the root).
  server: { proxy: { '/3d': 'http://127.0.0.1:5321' } },
  build: { outDir: '../../3d', emptyOutDir: false, rollupOptions: { output: { entryFileNames: 'figure.js', assetFileNames: 'figure[extname]' } } },
  test: { testTimeout: 110_000 },
})
