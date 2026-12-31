import { Quaternion, Vector3 } from 'three'
import type { Skin } from './player'

/** What the hands do now: going up, going down, or resting at one end. */
export type Part = 'up' | 'down' | 'top' | 'bottom'
const at = new Vector3()
const turn = new Quaternion()

/** Where a joint is in the frame that stands now. */
export const joint = (skin: Skin, name: string, to = new Vector3()) => (skin.hold(skin.joints.findIndex((j) => j.name === name), to, turn), to)

/** The part of the lift at every frame, read from the height of the hand. */
export function readParts(skin: Skin): Part[] {
  const heights: number[] = []
  for (let i = 0; i < skin.frames; i++) {
    skin.stand(i, { good: 1 })
    heights.push(joint(skin, 'gripR', at).y)
  }
  const n = heights.length
  const speed = heights.map((_, i) => heights[(i + 2) % n] - heights[(i - 2 + n) % n])
  const most = Math.max(...speed.map(Math.abs))
  const middle = (Math.min(...heights) + Math.max(...heights)) / 2
  const rest = (i: number): Part => (heights[i] > middle ? 'top' : 'bottom')
  const parts = speed.map((v, i): Part => (Math.abs(v) > 0.12 * most ? (v > 0 ? 'up' : 'down') : rest(i)))
  // A hand that only settles for a moment is not lifting.
  const long = lengths(parts)
  return parts.map((p, i) => (long[i] < 8 ? rest(i) : p))
}

/** The two feet on the floor in the frame that stands now: the middle of each, and how far forward the toes are. Null when they aren't both on it. */
export function readFeet(skin: Skin): { left: number; right: number; toes: number } | null {
  const p = skin.points
  const sum = [0, 0], count = [0, 0]
  let toes = -Infinity
  for (let i = 0; i < p.length; i += 3) {
    if (p[i + 1] > 0.05) continue
    const s = p[i] > 0 ? 0 : 1
    sum[s] += p[i]
    count[s]++
    toes = Math.max(toes, p[i + 2])
  }
  return count[0] > 20 && count[1] > 20 ? { left: sum[0] / count[0], right: sum[1] / count[1], toes } : null
}

/** How many frames each frame's part goes on for, round the end of the loop too. */
const lengths = (parts: Part[]) => runs(parts).map((r) => r.long)

/** Each frame's place in its part, and that part's length. */
export function runs(parts: Part[]): { place: number; long: number }[] {
  const n = parts.length
  return parts.map((p, i) => {
    let a = 0, b = 0
    while (a < n && parts[(i - a - 1 + n) % n] === p) a++
    while (a + b < n - 1 && parts[(i + b + 1) % n] === p) b++
    return { place: Math.min(a, n - 1), long: Math.min(n, a + b + 1) }
  })
}
