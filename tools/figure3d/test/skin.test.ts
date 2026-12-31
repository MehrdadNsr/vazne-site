import { readFileSync } from 'node:fs'
import { gunzipSync } from 'node:zlib'
import { expect, test } from 'vitest'
import { Skin, readClip } from '../src/player'
import { Asset, type RigHeader } from '../src/player/asset'

const data = '../../3d/data/'
const open = (f: string) => {
  const b = gunzipSync(readFileSync(data + f))
  return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer
}
const clips = [...new Set(Object.values(JSON.parse(readFileSync('picked.json', 'utf8')) as Record<string, string>))]
const [part, of] = (process.env.PART ?? '0/1').split('/').map(Number)

/** No edge of the skin gets more than this longer than at rest, in metres. A flap or a spike does. */
const MOST = 0.09

test('the skin is never torn', { timeout: 3e6 }, () => {
  const rigs = new Map<string, Asset<RigHeader>>()
  const torn: string[] = []
  for (const id of clips.filter((_, i) => i % of === part)) {
    for (const sex of ['male', 'female']) {
      const clip = readClip(open(`clips/${id}-${sex}.bin.gz`))
      const name = clip.header.rig
      if (!rigs.has(name)) rigs.set(name, new Asset(JSON.parse(new TextDecoder().decode(open(`rigs/${name}.json.gz`))), open(`rigs/${name}.bin.gz`)))
      const skin = new Skin(clip, rigs.get(name)!)
      const { points: p, triangles: t } = skin
      const rest = (skin as unknown as { rest: Float32Array }).rest
      const long = (q: Float32Array, a: number, b: number) => Math.hypot(q[a] - q[b], q[a + 1] - q[b + 1], q[a + 2] - q[b + 2])
      let most = 0
      for (let f = 0; f < skin.frames; f += Math.max(1, Math.floor(skin.frames / 14))) {
        skin.pose(f)
        for (let i = 0; i < t.length; i++) {
          const a = 3 * t[i]
          const b = 3 * t[i % 3 === 2 ? i - 2 : i + 1]
          most = Math.max(most, long(p, a, b) - long(rest, a, b))
        }
      }
      if (!(most < MOST)) torn.push(`${id}-${sex} ${most.toFixed(3)}`)
    }
  }
  expect(torn).toEqual([])
})
