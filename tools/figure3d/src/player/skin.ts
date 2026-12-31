import { Matrix4, Quaternion, Vector3 } from 'three'
import type { Asset, ClipHeader, RigHeader } from './asset'
import { Soft } from './soft'

/** Share of each form ("good" or a mistake) in the pose. They add up to 1. */
export type Weights = Record<string, number>

interface Joint {
  name: string
  /** Turning point for blends. Null for joints that blend as plain matrices. */
  pivot: Vector3 | null
  rest: Quaternion
  origin: Vector3
}

interface Path {
  samples: Float32Array
  keys: number
  bar: Float32Array | null
  parts: Float32Array | null
  rigid: Float32Array | null
  /** The twist of every shoulder at each key, in radians, without a jump from half a turn on to half a turn back. */
  twists: Float32Array[]
}

/** A shoulder. The arm's turn is split in a swing, taken over from the chest bit by bit, and a twist, spread along the upper arm. */
interface Shoulder {
  upper: number
  chest: number
  pivot: Vector3
  /** From the shoulder to the elbow, at rest. */
  along: Vector3
  /** The middle of all a shoulder can reach. The swing is counted from here, so that no arm overhead is a turning point. */
  middle: Vector3
  /** From the hanging arm to the middle. */
  start: Quaternion
  /** The swing in STEPS steps and the twist in STEPS steps, both in the world: x, y, z, w. */
  swings: Float32Array
  twists: Float32Array
  /** The twist now, and about what the path says it is. */
  angle: number
  guide: number
  /** The place of the shoulder for a point of the chest (0) to a point of the arm (3). */
  places: Float32Array
}
const LO = 0.2, HI = 0.8
const STEPS = 24
/** Keys of the path from one spot, where the skin's giving in is worked out, to the next. */
const SPOT = 2
/** The turn of a hip, in radians, from which the seat is kept round. */
const FOLD = 2.2
/** The fold of a hip, in radians, from which the pelvis rolls along. */
const TIGHT = 2.1
const soften = (t: number) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t))

/** The angle, give or take whole turns, that is closest to `to`. */
const near = (angle: number, to: number) => angle + 2 * Math.PI * Math.round((to - angle) / (2 * Math.PI))

const matrix = new Matrix4()
const qa = new Quaternion()
const qb = new Quaternion()
const va = new Vector3()
const vb = new Vector3()
const swing = new Quaternion()
const twist = new Quaternion()
const ONE = new Quaternion()

function rotation(m: ArrayLike<number>, k: number, out: Quaternion) {
  matrix.set(m[k], m[k + 1], m[k + 2], 0, m[k + 4], m[k + 5], m[k + 6], 0, m[k + 8], m[k + 9], m[k + 10], 0, 0, 0, 0, 1)
  return out.setFromRotationMatrix(matrix).normalize()
}

function apply(m: ArrayLike<number>, k: number, p: Vector3, out: Vector3) {
  return out.set(
    m[k] * p.x + m[k + 1] * p.y + m[k + 2] * p.z + m[k + 3],
    m[k + 4] * p.x + m[k + 5] * p.y + m[k + 6] * p.z + m[k + 7],
    m[k + 8] * p.x + m[k + 9] * p.y + m[k + 10] * p.z + m[k + 11],
  )
}

/** Blend around the joint centre. A plain lerp of two rotations would shrink the limb. */
function blend(a: ArrayLike<number>, i: number, b: ArrayLike<number>, j: number, t: number, pivot: Vector3, out: Float64Array, k: number) {
  if (t <= 0 || t >= 1) {
    const [from, at] = t <= 0 ? [a, i] : [b, j]
    for (let c = 0; c < 12; c++) out[k + c] = from[at + c]
    return
  }
  rotation(a, i, qa)
  rotation(b, j, qb)
  apply(a, i, pivot, va)
  apply(b, j, pivot, vb)
  qa.slerp(qb, t)
  va.lerp(vb, t).sub(vb.copy(pivot).applyQuaternion(qa))
  const e = matrix.makeRotationFromQuaternion(qa).elements
  for (let r = 0; r < 3; r++) {
    out[k + 4 * r] = e[r]
    out[k + 4 * r + 1] = e[4 + r]
    out[k + 4 * r + 2] = e[8 + r]
    out[k + 4 * r + 3] = va.getComponent(r)
  }
}

/** The turn at t (0 to 1) in a row of STEPS steps. */
function between(row: Float32Array, t: number, out: Quaternion) {
  const x = t * STEPS
  const i = 4 * Math.min(STEPS - 1, Math.floor(x))
  const f = x - i / 4
  return out.set(
    row[i] + f * (row[i + 4] - row[i]),
    row[i + 1] + f * (row[i + 5] - row[i + 1]),
    row[i + 2] + f * (row[i + 6] - row[i + 2]),
    row[i + 3] + f * (row[i + 7] - row[i + 3]),
  )
}

function makeJoint(name: string, rig: string, torso: boolean): Joint {
  const female = rig.endsWith('-female')
  const open = rig.includes('-palm-')
  const height = female ? 1.71 : 1.82
  const s = name.endsWith('L') ? -1 : 1
  const at = (x: number, y: number, z: number) => new Vector3(s * x, y, z).multiplyScalar(height)
  const joint: Joint = { name, pivot: null, rest: new Quaternion(), origin: new Vector3() }
  if (name.startsWith('upper')) joint.pivot = female ? at(0.081, 0.795, -0.039) : at(0.106, 0.782, -0.029)
  if (name.startsWith('fore')) joint.pivot = female ? at(0.132, 0.646, -0.035) : at(0.162, 0.641, -0.032)
  if (name.startsWith('grip')) {
    // Hands are sculpted in their own axes, so they turn about their own origin.
    const along = new Vector3(s * (open ? 0.38 : female ? 0.43 : 0.35), -1, open ? 0.12 : 0.1).normalize()
    const side = new Vector3().crossVectors(along, new Vector3(0, 0, open ? -1 : 1)).normalize()
    joint.rest.setFromRotationMatrix(new Matrix4().makeBasis(side, along, new Vector3().crossVectors(side, along)))
    joint.origin
      .copy(female ? at(0.184, 0.541, 0) : at(0.212, 0.52, -0.004))
      .add(new Vector3(0, 0.09, open ? 0 : 0.015).applyQuaternion(joint.rest))
    joint.pivot = new Vector3()
  }
  if (torso && (name === 'spine' || name === 'pelvis')) joint.origin.y = 0.6 * height
  return joint
}

/**
 * The body of one clip. `pose` moves the skin and the equipment to a frame.
 * It knows nothing about the scene, so it also runs in tests and workers.
 */
export class Skin {
  readonly frames: number
  /** Vertices of the seamless skin, three numbers each. */
  readonly points: Float32Array
  readonly normals: Float32Array
  /** For every drawn vertex, the vertex of the seamless skin below it. */
  readonly weld: Uint16Array
  /** Drawn triangles, with those of each muscle group together. */
  readonly indices: Uint16Array
  /** The same triangles on the seamless skin. */
  readonly triangles: Uint16Array
  /** Position of the bar, for clips with one bar. */
  readonly bar = new Vector3()
  /** Both ends of every moving part, six numbers each. */
  readonly ends: Float32Array
  /** Position and turn of every moving machine part, seven numbers each. */
  readonly places: Float32Array
  readonly propJoints: number[]

  private readonly depth: Float32Array
  private readonly timings = new Map<string, Float32Array>()
  private readonly paths = new Map<string, Path>()
  private readonly ramps = new Map<string, Float32Array>()
  private readonly joints: Joint[]
  private readonly now: Float64Array
  private readonly spans: Uint8Array
  private readonly bones: Uint8Array
  private readonly bind: Float32Array
  private readonly arm: Uint8Array
  /** Skin that a thigh shares with the pelvis or the other thigh. */
  private readonly seat: Uint8Array
  private readonly rest: Float32Array
  private readonly real: Float64Array
  private readonly dual: Float64Array
  private readonly turns: Float32Array
  private readonly soft: Soft
  /** The skin's giving in at spots spread evenly over the good form's path. */
  private readonly settled: (Float32Array | undefined)[]
  private job: { spot: number; step: number; points?: Float32Array; turns?: Float32Array } | null = null
  private last = 0
  private readonly female: boolean
  private readonly pelvis: number
  private readonly hips: number[]
  private readonly shoulders: Shoulder[] = []
  /** The shoulder a vertex hangs on (1 or 2, 0 is none), how far it follows the swing, how far the twist, and its share. */
  private readonly hangs: Uint8Array
  private readonly follow: Float32Array

  constructor(
    readonly clip: Asset<ClipHeader>,
    rig: Asset<RigHeader>,
  ) {
    const h = clip.header
    const names = rig.header.joints
    const n = names.length
    this.joints = names.map((name) => makeJoint(name, h.rig, names.includes('spine')))
    this.propJoints = (h.propJoints ?? []).map((name) => {
      const index = names.indexOf(name)
      if (index < 0) throw new Error(`Unknown joint "${name}"`)
      this.joints[index].pivot ??= new Vector3()
      return index
    })
    this.now = new Float64Array(n * 12)
    this.real = new Float64Array(n * 4)
    this.dual = new Float64Array(n * 4)

    this.depth = clip.floats('depth')
    this.frames = this.depth.length
    for (const [mode, key] of Object.entries(h.timings ?? {})) this.timings.set(mode, clip.floats(key))
    const moving = (h.parts ?? []).filter((p) => p.length === 4).length
    this.ends = new Float32Array(moving * 6)
    this.places = new Float32Array((h.rigid ?? []).length * 7)
    for (const [mode, key] of Object.entries(h.paths)) {
      const samples = clip.floats(key)
      const keys = samples.length / (12 * n)
      if (!Number.isInteger(keys) || keys < 2) throw new Error(`Damaged path "${key}"`)
      this.paths.set(mode, {
        samples,
        keys,
        bar: h.prop && !h.propJoints ? clip.floats(key + 'Bar') : null,
        parts: moving ? clip.floats(key + 'Parts') : null,
        rigid: h.rigid ? clip.floats(key + 'Rigid') : null,
        twists: [],
      })
    }
    for (const mode of h.offsets ?? []) {
      // From no offset, over the steps in between, to the whole offset.
      const middle = clip.has(mode + 'Ramp') ? clip.floats(mode + 'Ramp') : new Float32Array()
      const end = clip.floats(mode)
      const ramp = new Float32Array(end.length + middle.length + end.length)
      ramp.set(middle, end.length)
      ramp.set(end, end.length + middle.length)
      this.ramps.set(mode, ramp)
    }

    this.spans = rig.array('spans', Uint8Array)
    this.bones = rig.array('bones', Uint8Array)
    this.bind = rig.floats('bind')
    this.weld = rig.array('weld', Uint16Array)
    this.points = new Float32Array(this.spans.length * 3)
    this.normals = new Float32Array(this.spans.length * 3)
    this.arm = new Uint8Array(this.spans.length)
    this.rest = new Float32Array(this.spans.length * 3)
    for (let i = 0, c = 0; i < this.spans.length; i++) {
      va.set(0, 0, 0)
      for (let j = 0; j < this.spans[i]; j++, c++) {
        const joint = this.joints[this.bones[c]]
        const w = this.bind[4 * c + 3]
        va.add(vb.fromArray(this.bind, 4 * c).applyQuaternion(joint.rest)).addScaledVector(joint.origin, w)
        if (this.spans[i] > 1 && w > 0 && /^(upper|fore)/.test(joint.name)) this.arm[i] = 1
      }
      va.toArray(this.rest, 3 * i)
    }

    this.hangs = new Uint8Array(this.spans.length)
    this.follow = new Float32Array(this.spans.length * 3)
    this.hang(names)

    const source = rig.array('indices', Uint16Array)
    const faces = clip.array('faces', Uint16Array)
    const used = new Set(faces)
    const order: number[] = []
    for (let f = 0; f < source.length / 3; f++) if (!used.has(f)) order.push(f)
    order.push(...faces)
    this.indices = new Uint16Array(source.length)
    order.forEach((f, i) => this.indices.set(source.subarray(3 * f, 3 * f + 3), 3 * i))
    this.triangles = this.indices.map((i) => this.weld[i])
    const caps = this.caps(names)
    if (caps.length) {
      const drawn = new Uint16Array(this.spans.length)
      this.weld.forEach((v, i) => (drawn[v] = i))
      this.indices = Uint16Array.from([...this.indices, ...caps.map((v) => drawn[v])])
    }
    this.turns = new Float32Array(this.spans.length * 4)
    this.level()
    this.female = h.rig.endsWith('-female')
    this.pelvis = names.indexOf('pelvis')
    this.hips = this.pelvis < 0 ? [] : ['thighL', 'thighR'].map((name) => names.indexOf(name)).filter((i) => i >= 0)
    this.seat = new Uint8Array(this.spans.length)
    for (let i = 0, c = 0; i < this.spans.length; i++) {
      for (const end = c + this.spans[i]; c < end; c++) if (this.spans[i] > 1 && this.hips.includes(this.bones[c])) this.seat[i] = 1
    }
    this.wind()
    this.soft = new Soft(this.rest, Uint16Array.from([...this.triangles, ...caps]), this.give(), 30)
    this.settled = Array.from({ length: Math.ceil((this.paths.get('good')!.keys - 1) / SPOT) + 1 })
  }

  /** Forms this clip can show besides "good". */
  get modes() {
    const { paths, offsets, timings } = this.clip.header
    return [...new Set([...Object.keys(paths), ...(offsets ?? []), ...Object.keys(timings ?? {})])].filter((m) => m !== 'good')
  }

  /** A "tempo" mistake without its own timing is the good form at double speed. */
  get rushes() {
    return this.paths.has('tempo') && !this.timings.has('tempo')
  }

  pose(frame: number, weights: Weights = { good: 1 }) {
    if (Object.keys(weights).length === 1 && weights.good === 1) {
      const x = this.depthAt('good', frame, weights) * (this.settled.length - 1)
      const spot = Math.min(Math.floor(x), this.settled.length - 2)
      const from = this.settle(spot)
      const to = this.settle(spot + 1)
      this.stand(frame, weights)
      this.bend()
      this.soft.add(this.points, this.turns, from, to, x - spot)
      this.last = x
    } else {
      this.job = null
      this.stand(frame, weights)
      this.bend()
      this.soft.flatten(this.points)
      const moves = this.soft.settle(this.points, this.turns)
      this.soft.add(this.points, this.turns, moves, moves, 0)
    }
    this.shade()
  }

  /** One small step towards the spots the good form comes to next. For the time left after drawing a frame. */
  ahead() {
    if (!this.job) {
      let next = -1
      this.settled.forEach((moves, i) => {
        if (!moves && (next < 0 || Math.abs(i - this.last) < Math.abs(next - this.last))) next = i
      })
      if (next < 0) return
      this.job = { spot: next, step: 0 }
    }
    this.work()
  }

  /** What the skin around the shoulders gives in at a spot of the good form's path. Worked out once: it is the slow part. */
  private settle(spot: number) {
    if (this.settled[spot]) return this.settled[spot]
    if (this.job?.spot !== spot) this.job = { spot, step: 0 }
    while (this.job) this.work()
    return this.settled[spot]!
  }

  private work() {
    const job = this.job!
    const { points, turns, soft } = this
    if (job.step === 0) {
      this.stand(0, { good: 1 }, job.spot / (this.settled.length - 1))
      this.bend()
      job.points = points.slice()
      job.turns = turns.slice()
    } else if (job.step === 1) soft.flatten(job.points!)
    else {
      this.settled[job.spot] = soft.settle(job.points!, job.turns!)
      this.job = null
    }
    job.step++
  }

  /** Puts the joints and the equipment in place. `depth` is a place on the path, instead of the one of the frame. */
  private stand(frame: number, weights: Weights, depth?: number) {
    const { joints, now, ends, places } = this
    const n = joints.length
    now.fill(0)
    ends.fill(0)
    places.fill(0)
    for (const s of this.shoulders) s.guide = 0
    this.bar.set(0, 0, 0)
    let total = 0
    for (const [mode, weight] of Object.entries(weights)) {
      if (!(weight > 0)) continue
      const path = this.paths.get(mode) ?? this.paths.get('good')!
      const x = (depth ?? this.depthAt(mode, frame, weights)) * (path.keys - 1)
      const key = Math.min(Math.floor(x), path.keys - 2)
      const t = x - key
      for (let i = 0; i < n; i++) {
        const a = 12 * (n * key + i)
        const b = a + 12 * n
        const k = 12 * i
        const pivot = joints[i].pivot
        if (pivot && total === 0) {
          blend(path.samples, a, path.samples, b, t, pivot, now, k)
        } else if (pivot) {
          blend(path.samples, a, path.samples, b, t, pivot, scratch, 0)
          blend(now, k, scratch, 0, weight / (total + weight), pivot, now, k)
        } else {
          for (let c = 0; c < 12; c++) {
            now[k + c] += weight * (path.samples[a + c] + t * (path.samples[b + c] - path.samples[a + c]))
          }
        }
      }
      total += weight
      this.shoulders.forEach((s, i) => {
        const row = path.twists[i]
        if (row) s.guide += weight * (row[key] + t * (row[key + 1] - row[key]))
      })
      if (path.bar) {
        va.fromArray(path.bar, 3 * key).lerp(vb.fromArray(path.bar, 3 * key + 3), t)
        this.bar.addScaledVector(va, weight)
      }
      if (path.parts) {
        const start = ends.length * key
        for (let c = 0; c < ends.length; c++) {
          const a = path.parts[start + c]
          ends[c] += weight * (a + t * (path.parts[start + ends.length + c] - a))
        }
      }
      if (path.rigid) {
        const start = places.length * key
        for (let c = 0; c < places.length; c++) {
          const a = path.rigid[start + c]
          places[c] += weight * (a + t * (path.rigid[start + places.length + c] - a))
        }
      }
      const ramp = this.ramps.get(mode)
      if (ramp) {
        const size = 12 * n
        const progress = weight * (ramp.length / size - 1)
        const step = Math.min(Math.floor(progress), ramp.length / size - 2)
        for (let c = 0; c < size; c++) {
          const a = ramp[step * size + c]
          now[c] += a + (progress - step) * (ramp[(step + 1) * size + c] - a)
        }
      }
    }
    this.tuck()
  }

  /** Where a hand holds its dumbbell. */
  hold(joint: number, position: Vector3, turn: Quaternion) {
    const k = 12 * joint
    position.set(this.now[k + 3], this.now[k + 7], this.now[k + 11])
    rotation(this.now, k, turn)
  }

  private depthAt(mode: string, frame: number, weights: Weights) {
    const value = this.between(this.timings.get(mode) ?? this.depth, frame)
    // Lift the bar clear of the head before it changes sides.
    const amount = weights[this.clip.header.overheadSwitch ?? ''] ?? 0
    if (amount <= 0 || amount >= 1) return value
    const t = Math.min(1, Math.min(amount, 1 - amount) / 0.29)
    return value * (1 - t * t * (3 - 2 * t))
  }

  /**
   * The depth between two stored frames, so the player can draw more often than the clip was written (30 a second).
   * A walk or a run goes round: its depth jumps from the end of the path to the start, and the last step before the
   * jump is carried on instead of running the whole path backwards.
   */
  private between(track: Float32Array, frame: number) {
    const at = Math.floor(frame)
    const t = frame - at
    if (t === 0) return track[at]
    const a = track[at]
    const b = track[(at + 1) % track.length]
    if (Math.abs(b - a) < 0.5) return a + t * (b - a)
    const end = b < a ? 1 : 0
    const start = 1 - end
    const [left, right] = [Math.abs(end - a), Math.abs(b - start)]
    const way = t * (left + right)
    return way <= left ? a + Math.sign(end - a) * way : start + Math.sign(b - start) * (way - left)
  }

  private bend() {
    const { joints, now, real, dual, spans, bones, bind, arm, seat, rest, points, hangs, follow, shoulders } = this
    for (let i = 0; i < joints.length; i++) {
      const k = 12 * i
      rotation(now, k, qa).multiply(qb.copy(joints[i].rest).conjugate())
      va.set(now[k + 3], now[k + 7], now[k + 11]).sub(vb.copy(joints[i].origin).applyQuaternion(qa))
      qa.toArray(real, 4 * i)
      qb.set(va.x / 2, va.y / 2, va.z / 2, 0).multiply(qa).toArray(dual, 4 * i)
    }
    this.split()
    const fold = this.fold()
    for (let i = 0, c = 0; i < spans.length; i++) {
      const end = c + spans[i]
      let x = 0
      let y = 0
      let z = 0
      if (hangs[i]) {
        const s = shoulders[hangs[i] - 1]
        const t = follow[3 * i]
        between(s.swings, t, swing)
        between(s.twists, follow[3 * i + 1], twist)
        swing.multiply(twist).normalize().toArray(this.turns, 4 * i)
        va.fromArray(rest, 3 * i).sub(s.pivot).applyQuaternion(swing)
        const share = follow[3 * i + 2]
        const { places } = s
        x = share * (va.x + places[0] + t * (places[3] - places[0]))
        y = share * (va.y + places[1] + t * (places[4] - places[1]))
        z = share * (va.z + places[2] + t * (places[5] - places[2]))
        for (; c < end; c++) {
          if (bones[c] === s.upper || bones[c] === s.chest) continue
          const k = 12 * bones[c]
          const bx = bind[4 * c], by = bind[4 * c + 1], bz = bind[4 * c + 2], w = bind[4 * c + 3]
          x += now[k] * bx + now[k + 1] * by + now[k + 2] * bz + now[k + 3] * w
          y += now[k + 4] * bx + now[k + 5] * by + now[k + 6] * bz + now[k + 7] * w
          z += now[k + 8] * bx + now[k + 9] * by + now[k + 10] * bz + now[k + 11] * w
        }
      } else if (arm[i] || (fold > 0 && seat[i])) {
        // Dual quaternions keep the shoulder and elbow round, and the seat in a deep fold.
        const first = c
        let rx = 0, ry = 0, rz = 0, rw = 0, dx = 0, dy = 0, dz = 0, dw = 0
        for (; c < end; c++) {
          const b = 4 * bones[c]
          let w = bind[4 * c + 3]
          if (rx * real[b] + ry * real[b + 1] + rz * real[b + 2] + rw * real[b + 3] < 0) w = -w
          rx += w * real[b]
          ry += w * real[b + 1]
          rz += w * real[b + 2]
          rw += w * real[b + 3]
          dx += w * dual[b]
          dy += w * dual[b + 1]
          dz += w * dual[b + 2]
          dw += w * dual[b + 3]
        }
        const length = Math.hypot(rx, ry, rz, rw) || 1
        qa.set(rx / length, ry / length, rz / length, rw / length)
        qa.toArray(this.turns, 4 * i)
        va.fromArray(rest, 3 * i).applyQuaternion(qa)
        qb.set(dx / length, dy / length, dz / length, dw / length).multiply(qa.conjugate())
        x = va.x + 2 * qb.x
        y = va.y + 2 * qb.y
        z = va.z + 2 * qb.z
        if (!arm[i]) {
          const o = 1 - fold
          x *= fold
          y *= fold
          z *= fold
          for (c = first; c < end; c++) {
            const k = 12 * bones[c]
            const bx = o * bind[4 * c], by = o * bind[4 * c + 1], bz = o * bind[4 * c + 2], w = o * bind[4 * c + 3]
            x += now[k] * bx + now[k + 1] * by + now[k + 2] * bz + now[k + 3] * w
            y += now[k + 4] * bx + now[k + 5] * by + now[k + 6] * bz + now[k + 7] * w
            z += now[k + 8] * bx + now[k + 9] * by + now[k + 10] * bz + now[k + 11] * w
          }
        }
      } else {
        const b = 4 * bones[c]
        for (let j = 0; j < 4; j++) this.turns[4 * i + j] = real[b + j]
        for (; c < end; c++) {
          const k = 12 * bones[c]
          const bx = bind[4 * c]
          const by = bind[4 * c + 1]
          const bz = bind[4 * c + 2]
          const w = bind[4 * c + 3]
          x += now[k] * bx + now[k + 1] * by + now[k + 2] * bz + now[k + 3] * w
          y += now[k + 4] * bx + now[k + 5] * by + now[k + 6] * bz + now[k + 7] * w
          z += now[k + 8] * bx + now[k + 9] * by + now[k + 10] * bz + now[k + 11] * w
        }
      }
      points[3 * i] = x
      points[3 * i + 1] = y
      points[3 * i + 2] = z
    }
  }

  private hang(names: string[]) {
    const { joints, spans, bones, bind, rest, hangs, follow } = this
    for (const k of ['L', 'R']) {
      const [chest, upper, fore] = ['chest', 'upper' + k, 'fore0' + k].map((name) => names.findIndex((n) => n === name || (name === 'chest' && n === 'spine')))
      if (chest < 0 || upper < 0 || fore < 0) continue
      const pivot = joints[upper].pivot!
      const along = joints[fore].pivot!.clone().sub(pivot)
      const reach = along.length()
      along.normalize()
      const side = k === 'L' ? -1 : 1
      const middle = new Vector3(side * 0.664, 0.342, 0.664).normalize()
      const start = new Quaternion().setFromUnitVectors(along, middle)
      const floats = () => new Float32Array(4 * (STEPS + 1))
      this.shoulders.push({ upper, chest, pivot, along, middle, start, swings: floats(), twists: floats(), places: new Float32Array(6), angle: 0, guide: 0 })
      for (let i = 0, c = 0; i < spans.length; i++) {
        let arm = 0
        let trunk = 0
        let below = false
        for (const end = c + spans[i]; c < end; c++) {
          const w = bind[4 * c + 3]
          if (bones[c] === upper) arm += w
          else if (bones[c] === chest) trunk += w
          else if (/^(fore|grip)/.test(names[bones[c]]) && w > 0.001) below = true
        }
        if (below) follow[3 * i] = 1
        if (arm < 0.002 || below) continue
        const t = va.fromArray(rest, 3 * i).sub(pivot).dot(along) / reach
        hangs[i] = this.shoulders.length
        follow[3 * i] = soften((arm / (arm + trunk) - LO) / (HI - LO))
        follow[3 * i + 1] = soften((t + 0.05) / 0.7)
        follow[3 * i + 2] = arm + trunk
      }
    }
  }

  /**
   * Small open slits in the skin (beside the woman's shoulder blade, in the groin) widen when the body bends and show
   * its inside. Returns triangles of the seamless skin that close them.
   */
  private caps(names: string[]) {
    const { triangles, rest, spans, bones } = this
    const count = spans.length
    const edges = new Set<number>()
    for (let i = 0; i < triangles.length; i++) edges.add(triangles[i] * count + triangles[i % 3 === 2 ? i - 2 : i + 1])
    const next = new Map<number, number>()
    for (const e of edges) {
      const a = Math.floor(e / count)
      const b = e % count
      if (a !== b && !edges.has(b * count + a)) next.set(b, a)
    }
    // The two rings of a wrist lie on each other already.
    const hand = new Uint8Array(count)
    for (let i = 0, c = 0; i < count; i++) for (const end = c + spans[i]; c < end; c++) if (/^(grip|carp)/.test(names[bones[c]])) hand[i] = 1
    const far = (a: number, b: number) => Math.hypot(rest[3 * a] - rest[3 * b], rest[3 * a + 1] - rest[3 * b + 1], rest[3 * a + 2] - rest[3 * b + 2])
    const out: number[] = []
    while (next.size) {
      const [first] = next.keys()
      const loop: number[] = []
      let v: number | undefined = first
      while (v !== undefined && next.has(v)) {
        loop.push(v)
        const to: number = next.get(v)!
        next.delete(v)
        v = to
      }
      if (v !== first || loop.length < 3 || loop.length > 40 || loop.some((i) => hand[i])) continue
      // The shortest bridge first: the lips of a slit are joined straight across.
      while (loop.length > 2) {
        const n = loop.length
        let best = 0
        let short = Infinity
        for (let i = 0; i < n; i++) {
          const d = far(loop[(i + n - 1) % n], loop[(i + 1) % n])
          if (d < short) [best, short] = [i, d]
        }
        out.push(loop[(best + n - 1) % n], loop[best], loop[(best + 1) % n])
        loop.splice(best, 1)
      }
    }
    return out
  }

  /** Evens out how far the skin follows the arm, so that no fold starts at a sudden step. */
  private level() {
    const { hangs, follow, triangles, spans } = this
    const sum = new Float32Array(spans.length)
    const n = new Float32Array(spans.length)
    for (let pass = 0; pass < 30; pass++) {
      sum.fill(0)
      n.fill(0)
      for (let i = 0; i < triangles.length; i++) {
        const a = triangles[i]
        const b = triangles[i % 3 === 2 ? i - 2 : i + 1]
        if (!hangs[a] && !hangs[b]) continue
        sum[a] += follow[3 * b]
        sum[b] += follow[3 * a]
        n[a]++
        n[b]++
      }
      for (let i = 0; i < hangs.length; i++) if (hangs[i]) follow[3 * i] = sum[i] / n[i]
    }
    // What stays with the chest does not twist with the arm.
    for (let i = 0; i < hangs.length; i++) follow[3 * i + 1] *= follow[3 * i]
  }

  /** Splits the turn of both upper arms for this pose. */
  /** Follows the twist of each shoulder along every path, so that an arm that goes round (swimming) does not flip its skin. */
  private wind() {
    for (const [mode, path] of this.paths) {
      const rows = this.shoulders.map(() => new Float32Array(path.keys))
      for (let k = 0; k < path.keys; k++) {
        this.stand(0, { [mode]: 1 }, k / (path.keys - 1))
        if (k) this.shoulders.forEach((s, i) => (s.guide = rows[i][k - 1]))
        this.split()
        this.shoulders.forEach((s, i) => (rows[i][k] = s.angle))
      }
      for (const row of rows) {
        const middle = (Math.min(...row) + Math.max(...row)) / 2
        const turns = near(0, middle)
        for (let k = 0; k < row.length; k++) row[k] -= turns
      }
      path.twists = rows
    }
  }

  private split() {
    const { now, joints } = this
    for (const s of this.shoulders) {
      rotation(now, 12 * s.chest, qa)
      rotation(now, 12 * s.upper, qb)
      const turn = qb.premultiply(ONE.copy(qa).conjugate())
      va.copy(s.along).applyQuaternion(turn)
      swing.setFromUnitVectors(s.middle, va).multiply(s.start)
      twist.copy(swing).conjugate().multiply(turn)
      // The twist is about the arm itself. Of its values, a whole turn apart, the one the path is at.
      const angle = 2 * Math.atan2(twist.x * s.along.x + twist.y * s.along.y + twist.z * s.along.z, twist.w)
      const whole = near(angle, s.guide)
      s.angle = whole
      const size = Math.min(1, Math.max(-1, swing.w))
      const half = Math.acos(size)
      const sine = Math.sin(half)
      for (let i = 0; i <= STEPS; i++) {
        const t = i / STEPS
        const a = sine < 1e-5 ? t : Math.sin(t * half) / sine
        const w = sine < 1e-5 ? 1 : Math.cos(t * half)
        qb.set(a * swing.x, a * swing.y, a * swing.z, w).premultiply(qa).toArray(s.swings, 4 * i)
        const h = (t * whole) / 2
        const sin = Math.sin(h)
        qb.set(sin * s.along.x, sin * s.along.y, sin * s.along.z, Math.cos(h)).toArray(s.twists, 4 * i)
      }
      apply(now, 12 * s.chest, joints[s.upper].pivot!, va).toArray(s.places, 0)
      apply(now, 12 * s.upper, joints[s.upper].pivot!, va).toArray(s.places, 3)
    }
  }

  /** Where the skin gives in: around the shoulders. The other joints keep their shape without it. */
  private give() {
    const { joints, rest } = this
    const out = new Float32Array(this.spans.length)
    const spots = joints.filter((j) => j.name.startsWith('upper')).map((j) => j.pivot!)
    for (let i = 0; i < out.length; i++) {
      for (const p of spots) {
        const d = Math.hypot(rest[3 * i] - p.x, rest[3 * i + 1] - p.y, rest[3 * i + 2] - p.z)
        out[i] = Math.max(out[i], 0.9 * soften((0.3 - d) / 0.1))
      }
    }
    return out
  }

  /**
   * Some clips fold the hip further than a body can and leave the pelvis behind, which pulls the seat inside out. Past
   * TIGHT the pelvis rolls along with the thighs, about the line through both hips, and the lower back rounds.
   */
  private tuck() {
    const { now, pelvis, hips } = this
    if (hips.length < 2) return
    const p = 12 * pelvis
    const folds = hips.map((hip) => {
      const k = 12 * hip
      const x = -now[k + 1], y = -now[k + 5], z = -now[k + 9]
      const down = -(x * now[p + 1] + y * now[p + 5] + z * now[p + 9])
      const front = x * now[p + 2] + y * now[p + 6] + z * now[p + 10]
      const a = Math.atan2(front, down)
      return a < -Math.PI / 2 ? a + 2 * Math.PI : a
    })
    const most = Math.max(...folds)
    // With one leg folded and the other straight, no further than the straight one lets it.
    const roll = Math.min(0.7 * Math.max(0, most - TIGHT), Math.max(0, Math.min(...folds) + 0.25), 0.9)
    if (roll <= 0) return
    const [y, z] = this.female ? [0.9, -0.022] : [0.955, -0.015]
    apply(now, p, va.set(0, y, z), vb)
    qa.setFromAxisAngle(va.set(now[p], now[p + 4], now[p + 8]).normalize(), -roll)
    matrix.makeRotationFromQuaternion(qa)
    const e = matrix.elements
    for (let c = 0; c < 4; c++) {
      const o = c === 3 ? vb : va.set(0, 0, 0)
      const x = now[p + c] - o.x, v = now[p + 4 + c] - o.y, w = now[p + 8 + c] - o.z
      now[p + c] = e[0] * x + e[4] * v + e[8] * w + o.x
      now[p + 4 + c] = e[1] * x + e[5] * v + e[9] * w + o.y
      now[p + 8 + c] = e[2] * x + e[6] * v + e[10] * w + o.z
    }
  }

  /** How far both hips are folded: 0 in a squat or a sit-up, 0.75 in a full tuck. More would swell the seat. */
  private fold() {
    if (this.hips.length < 2) return 0
    rotation(this.now, 12 * this.pelvis, qa)
    const least = Math.min(...this.hips.map((i) => qa.angleTo(rotation(this.now, 12 * i, qb))))
    return 0.75 * soften((least - FOLD) / 0.55)
  }

  private shade() {
    const { points: p, normals: n, triangles } = this
    n.fill(0)
    for (let i = 0; i < triangles.length; i += 3) {
      const a = 3 * triangles[i]
      const b = 3 * triangles[i + 1]
      const c = 3 * triangles[i + 2]
      const ux = p[b] - p[a], uy = p[b + 1] - p[a + 1], uz = p[b + 2] - p[a + 2]
      const vx = p[c] - p[a], vy = p[c + 1] - p[a + 1], vz = p[c + 2] - p[a + 2]
      const x = uy * vz - uz * vy
      const y = uz * vx - ux * vz
      const z = ux * vy - uy * vx
      for (const k of [a, b, c]) {
        n[k] += x
        n[k + 1] += y
        n[k + 2] += z
      }
    }
    for (let i = 0; i < n.length; i += 3) {
      const length = Math.hypot(n[i], n[i + 1], n[i + 2]) || 1
      n[i] /= length
      n[i + 1] /= length
      n[i + 2] /= length
    }
  }
}

const scratch = new Float64Array(12)
