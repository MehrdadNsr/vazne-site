// The main picture of every exercise: node stills.cjs <out folder> [part/of]. Needs vite here on 5320 and the site on 5321.
const { chromium } = require('playwright')
const { mkdirSync, writeFileSync } = require('node:fs')
const picked = require('./picked.json')
// Halfway these stand between two legs' turns.
const EARLY = /reverse-lunge/
const [out, slice = '0/1'] = process.argv.slice(2)
const [part, of] = slice.split('/').map(Number)
;(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] })
  const page = await browser.newPage({ viewport: { width: 720, height: 720 } })
  await page.goto('http://127.0.0.1:5320/stills.html')
  await page.waitForFunction(() => document.title === 'ready')
  mkdirSync(out, { recursive: true })
  const ids = Object.keys(picked).filter((_, i) => i % of === part)
  for (const id of ids) {
    const png = await page.evaluate(([clip, at]) => window.shoot(clip, undefined, at), [picked[id], EARLY.test(picked[id]) ? 0.25 : 0.5])
    writeFileSync(`${out}/${id}.png`, Buffer.from(png.split(',')[1], 'base64'))
  }
  await browser.close()
  console.log(slice, ids.length)
})()
