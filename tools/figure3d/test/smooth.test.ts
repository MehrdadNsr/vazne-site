import { readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { expect, test } from 'vitest'
import { readClip, Skin } from '../src/player'
import list from '../src/list.json'
import { Asset } from '../src/player/asset'

const data = new URL('../../../3d/data/', import.meta.url)
const bytes = (path: string) => { const b = gunzipSync(readFileSync(new URL(path + '.gz', data))); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer }
const rigs = new Map<string, Asset<never>>()
const [part, of] = (process.env.PART ?? '0/1').split('/').map(Number)

// Halfway between two frames the body has to be between them (1 cm is left for the top of a quick hop).
test('in-between frames stay between their neighbours', () => {
  const bad: string[] = []
  Object.keys(list).forEach((id, n) => {
    if (n % of !== part) return
    for (const sex of ['male', 'female']) {
      const clip = readClip(bytes(`clips/${id}-${sex}.bin`))
      const name = clip.header.rig
      if (!rigs.has(name)) rigs.set(name, new Asset(JSON.parse(new TextDecoder().decode(bytes(`rigs/${name}.json`))), bytes(`rigs/${name}.bin`)) as never)
      const skin = new Skin(clip, rigs.get(name)!)
      // The wrap, the four biggest steps, and two others: a wrong in-between shows at the big steps.
      const depth = clip.floats('depth')
      const jump = (f: number) => Math.abs(depth[(f + 1) % skin.frames] - depth[f])
      const order = [...Array(skin.frames).keys()].sort((x, y) => jump(y) - jump(x))
      const frames = new Set([skin.frames - 1, ...order.slice(0, 4), order[order.length >> 1], order[order.length >> 2]])
      for (const f of frames) {
        skin.pose(f); const a = skin.points.slice()
        skin.pose((f + 1) % skin.frames); const b = skin.points.slice()
        skin.pose(f + 0.5); const m = skin.points
        let gap = 0, off = 0
        for (let i = 0; i < a.length; i += 60) {
          gap = Math.max(gap, Math.hypot(a[i] - b[i], a[i + 1] - b[i + 1], a[i + 2] - b[i + 2]))
          off = Math.max(off, Math.hypot(m[i] - (a[i] + b[i]) / 2, m[i + 1] - (a[i + 1] + b[i + 1]) / 2, m[i + 2] - (a[i + 2] + b[i + 2]) / 2))
        }
        if (!(off <= 0.6 * gap + 0.01)) bad.push(`${id}-${sex} ${f}/${skin.frames} gap ${gap.toFixed(3)} off ${off.toFixed(3)}`)
      }
    }
  })
  console.log(bad.length, bad.slice(0, 25).join('\n'))
  expect(bad).toEqual([])
}, 900_000)
