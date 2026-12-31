/** The most steps to find a turn. Most need two or three; stopping the slow ones early makes the armpit twitch. */
const TURNS = 60

const move = new Float32Array(3)

/** The vector x, y, z turned by a quaternion. */
function turned(qx: number, qy: number, qz: number, qw: number, x: number, y: number, z: number, out: Float32Array, k: number) {
  const tx = 2 * (qy * z - qz * y)
  const ty = 2 * (qz * x - qx * z)
  const tz = 2 * (qx * y - qy * x)
  out[k] = x + qw * tx + qy * tz - qz * ty
  out[k + 1] = y + qw * ty + qz * tx - qx * tz
  out[k + 2] = z + qw * tz + qx * ty - qy * tx
}

/**
 * Keeps the skin round where a joint bends far.
 *
 * Blended bones alone fold and stretch the skin around a raised arm: flaps at the armpit, a pinched shoulder. Here the
 * bent skin is evened out along itself, and the relief of the muscles, stored once from the rest pose, is laid back on it
 * ("delta mush", Mancewicz et al. 2014). The turn of each spot comes from its own surroundings, not from a bone.
 */
export class Soft {
  /** How many vertices are evened out. */
  readonly size: number
  private readonly ids: Uint32Array
  private readonly starts: Uint32Array
  private readonly near: Uint32Array
  private readonly share: Float64Array
  private readonly keep: Float64Array
  private readonly spokes: Float64Array
  private readonly relief: Float64Array
  private readonly a: Float64Array
  private readonly b: Float64Array
  private flat: Float64Array = new Float64Array()

  /** `amount` is how much each vertex gives in, 0 (stays) to 1. */
  constructor(rest: Float32Array, triangles: Uint16Array, amount: Float32Array, private readonly passes: number) {
    const count = amount.length
    const rings = Array.from({ length: count }, () => new Set<number>())
    for (let i = 0; i < triangles.length; i += 3) {
      const [p, q, r] = [triangles[i], triangles[i + 1], triangles[i + 2]]
      rings[p].add(q).add(r)
      rings[q].add(p).add(r)
      rings[r].add(p).add(q)
    }
    const ids: number[] = []
    const starts = [0]
    const near: number[] = []
    for (let i = 0; i < count; i++) {
      if (!(amount[i] > 0) || rings[i].size < 3) continue
      ids.push(i)
      near.push(...rings[i])
      starts.push(near.length)
    }
    // Everything below counts in its own short lists: first the vertices that move, then the still ones beside them.
    const place = new Map(ids.map((i, n) => [i, n]))
    const all = [...ids]
    for (const i of near) {
      if (place.has(i)) continue
      place.set(i, all.length)
      all.push(i)
    }
    this.ids = Uint32Array.from(all)
    this.size = ids.length
    this.starts = Uint32Array.from(starts)
    this.near = Uint32Array.from(near, (i) => 3 * place.get(i)!)
    this.keep = Float64Array.from(ids, (i) => 1 - amount[i])
    this.share = Float64Array.from(ids, (i, n) => amount[i] / (starts[n + 1] - starts[n]))
    this.a = new Float64Array(3 * all.length)
    this.b = new Float64Array(3 * all.length)
    this.spokes = new Float64Array(3 * near.length)
    this.relief = new Float64Array(3 * ids.length)
    const flat = this.even(rest)
    ids.forEach((i, n) => {
      for (let c = 0; c < 3; c++) {
        this.relief[3 * n + c] = rest[3 * i + c] - flat[3 * n + c]
        for (let e = starts[n]; e < starts[n + 1]; e++) this.spokes[3 * e + c] = flat[this.near[e] + c] - flat[3 * n + c]
      }
    })
  }

  /** The points without their relief: each pass moves a point towards the middle of its neighbours. */
  private even(points: Float32Array) {
    const { ids, starts, near, share, keep, size } = this
    let from = this.a
    let to = this.b
    for (let n = 0; n < ids.length; n++) {
      const i = 3 * ids[n]
      for (let c = 0; c < 3; c++) from[3 * n + c] = to[3 * n + c] = points[i + c]
    }
    for (let pass = 0; pass < this.passes; pass++) {
      let e = 0
      for (let n = 0, k = 0; n < size; n++, k += 3) {
        let x = 0
        let y = 0
        let z = 0
        for (const end = starts[n + 1]; e < end; e++) {
          const j = near[e]
          x += from[j]
          y += from[j + 1]
          z += from[j + 2]
        }
        const s = share[n]
        const o = keep[n]
        to[k] = o * from[k] + s * x
        to[k + 1] = o * from[k + 1] + s * y
        to[k + 2] = o * from[k + 2] + s * z
      }
      const last = from
      from = to
      to = last
    }
    return from
  }

  /** First half of the work: the points without their relief. `settle` needs the result before the next call. */
  flatten(points: Float32Array) {
    this.flat = this.even(points)
  }

  /**
   * How far each vertex has to move, seen from its bones' turn, so that it holds for the poses close by too.
   * `turns` has that turn of every vertex (x, y, z, w); it is also the first guess.
   */
  settle(points: Float32Array, turns: Float32Array) {
    const { ids, starts, near, spokes, relief, size, flat } = this
    const moves = new Float32Array(3 * size)
    for (let n = 0; n < size; n++) {
      const i = ids[n]
      const p = 3 * n
      const o = 3 * i
      const fx = flat[p], fy = flat[p + 1], fz = flat[p + 2]
      let a0 = 0, a1 = 0, a2 = 0, b0 = 0, b1 = 0, b2 = 0, c0 = 0, c1 = 0, c2 = 0
      for (let e = starts[n], g = 3 * e; e < starts[n + 1]; e++, g += 3) {
        const k = near[e]
        const x = flat[k] - fx, y = flat[k + 1] - fy, z = flat[k + 2] - fz
        const u = spokes[g], v = spokes[g + 1], w = spokes[g + 2]
        a0 += x * u; a1 += y * u; a2 += z * u
        b0 += x * v; b1 += y * v; b2 += z * v
        c0 += x * w; c1 += y * w; c2 += z * w
      }
      let qx = turns[4 * i], qy = turns[4 * i + 1], qz = turns[4 * i + 2], qw = turns[4 * i + 3]
      let r00 = 1, r01 = 0, r02 = 0, r10 = 0, r11 = 1, r12 = 0, r20 = 0, r21 = 0, r22 = 1
      // The turn that fits the neighbours best (Müller et al. 2016).
      for (let step = 0; step <= TURNS; step++) {
        r00 = 1 - 2 * (qy * qy + qz * qz); r01 = 2 * (qx * qy - qz * qw); r02 = 2 * (qx * qz + qy * qw)
        r10 = 2 * (qx * qy + qz * qw); r11 = 1 - 2 * (qx * qx + qz * qz); r12 = 2 * (qy * qz - qx * qw)
        r20 = 2 * (qx * qz - qy * qw); r21 = 2 * (qy * qz + qx * qw); r22 = 1 - 2 * (qx * qx + qy * qy)
        if (step === TURNS) break
        const s = 1 / (Math.abs(r00 * a0 + r10 * a1 + r20 * a2 + r01 * b0 + r11 * b1 + r21 * b2 + r02 * c0 + r12 * c1 + r22 * c2) + 1e-9)
        const wx = s * (r10 * a2 - r20 * a1 + r11 * b2 - r21 * b1 + r12 * c2 - r22 * c1)
        const wy = s * (r20 * a0 - r00 * a2 + r21 * b0 - r01 * b2 + r22 * c0 - r02 * c2)
        const wz = s * (r00 * a1 - r10 * a0 + r01 * b1 - r11 * b0 + r02 * c1 - r12 * c0)
        const angle = Math.hypot(wx, wy, wz)
        if (angle < 5e-4) break
        const h = Math.sin(angle / 2) / angle
        const px = wx * h, py = wy * h, pz = wz * h, pw = Math.cos(angle / 2)
        const x = pw * qx + px * qw + py * qz - pz * qy
        const y = pw * qy - px * qz + py * qw + pz * qx
        const z = pw * qz + px * qy - py * qx + pz * qw
        const w = pw * qw - px * qx - py * qy - pz * qz
        const l = 1 / Math.hypot(x, y, z, w)
        qx = x * l; qy = y * l; qz = z * l; qw = w * l
      }
      const x = relief[3 * n], y = relief[3 * n + 1], z = relief[3 * n + 2]
      const mx = fx + r00 * x + r01 * y + r02 * z - points[o]
      const my = fy + r10 * x + r11 * y + r12 * z - points[o + 1]
      const mz = fz + r20 * x + r21 * y + r22 * z - points[o + 2]
      turned(-turns[4 * i], -turns[4 * i + 1], -turns[4 * i + 2], turns[4 * i + 3], mx, my, mz, moves, p)
    }
    return moves
  }

  /** Moves the points by a share `t` (0 to 1) between two results of `settle`. */
  add(points: Float32Array, turns: Float32Array, from: Float32Array, to: Float32Array, t: number) {
    for (let n = 0; n < this.size; n++) {
      const p = 3 * n
      const i = this.ids[n]
      const x = from[p] + t * (to[p] - from[p])
      const y = from[p + 1] + t * (to[p + 1] - from[p + 1])
      const z = from[p + 2] + t * (to[p + 2] - from[p + 2])
      turned(turns[4 * i], turns[4 * i + 1], turns[4 * i + 2], turns[4 * i + 3], x, y, z, move, 0)
      points[3 * i] += move[0]
      points[3 * i + 1] += move[1]
      points[3 * i + 2] += move[2]
    }
  }
}
