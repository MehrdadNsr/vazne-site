/**
 * Words and an arrow in time with the lift, over the figure of that exercise: what to do now, which way, breathe in or out,
 * and how far apart the feet stand. English in every language (owner, 2026-12-31). The parts come from the clip's own movement
 * (`phases.ts`), the words from `lifts.ts`; the figure keeps the pace the words ask for.
 */
import { Vector3 } from 'three'
import type { Camera } from 'three'
import type { ExercisePlayer, Skin } from './player'
import type { Lift } from './lifts'
import { joint, readFeet, readParts, runs, type Part } from './phases'

const $ = <T extends Element>(id: string) => document.getElementById(id) as unknown as T
const text = (el: Element, s: string) => { if (el.textContent !== s) el.textContent = s }

export class Cues {
  private parts: Part[]
  private runs: ReturnType<typeof runs>
  private feet: ReturnType<typeof readFeet>
  private hands: ['gripL', 'gripR'] | ['gripR', 'gripL'] = ['gripL', 'gripR']
  private half = 1
  private on = true

  constructor(private player: ExercisePlayer, private skin: Skin, private camera: Camera, private lift: Lift) {
    this.parts = readParts(skin)
    this.runs = runs(this.parts)
    skin.pose(0)
    this.feet = lift.feet ? readFeet(skin) : null
    if (lift.feet) text($('feet'), lift.feet.text)
  }

  pace(half: number) { this.half = half; this.frame() }

  show(on: boolean) {
    this.on = on
    document.body.classList.toggle('quiet', !on)
    this.frame()
  }

  /** At every frame drawn: also while it stands still and a finger turns it. */
  frame() {
    const i = this.player.frame % this.parts.length
    const part = this.parts[i]
    const say = this.lift[part]
    this.player.speed = this.half * (this.on && say ? this.runs[i].long / this.player.fps / say.time : 1)
    if (!this.on) return
    this.camera.updateMatrixWorld()
    const moves = part === 'up' || part === 'down'
    $('cue').classList.toggle('show', !!say)
    $('arrow').classList.toggle('show', !!say && moves)
    if (say) {
      text($('word'), say.word)
      text($('more'), say.more)
      for (const id of ['cue', 'arrow']) $(id).classList.toggle('hard', !!say.hard)
      if (moves) {
        text($('air'), say.hard ? 'BREATHE OUT' : 'BREATHE IN')
        // The dot fills like the chest: it grows with the breath in, shrinks with the breath out.
        const t = this.runs[i].place / this.runs[i].long
        $<HTMLElement>('breath').style.setProperty('--lungs', String(0.6 + 0.9 * (say.hard ? 1 - t : t)))
        this.point(part)
      }
      $('breath').classList.toggle('off', !moves)
    }
    this.floor()
  }

  private seen(p: Vector3) {
    p.project(this.camera)
    const { clientWidth: w, clientHeight: h } = this.player.canvas
    return [(p.x + 1) / 2 * w, (1 - p.y) / 2 * h]
  }

  /** The arrow stands beside the body, never on it, by the hand further to the right (it changes sides only when the other is clearly ahead). */
  private point(part: 'up' | 'down') {
    const { skin, player } = this
    const hand = joint(skin, this.hands[0])
    const other = joint(skin, this.hands[1])
    let a = this.seen(hand.clone())
    const b = this.seen(other.clone())
    if (b[0] > a[0] + 24) {
      this.hands.reverse()
      hand.copy(other)
      a = b
    }
    const t = this.seen(hand.setY(hand.y + (part === 'up' ? 0.3 : -0.3)))
    const l = Math.hypot(t[0] - a[0], t[1] - a[1]) || 1
    const [dx, dy] = [(t[0] - a[0]) / l, (t[1] - a[1]) / l]
    const { clientWidth: w, clientHeight: h } = player.canvas
    const size = Math.min(h < 400 ? 64 : 110, Math.max(44, l))
    let edge = a[0]
    const p = new Vector3()
    for (let i = 0; i < skin.points.length; i += 90) {
      const [px, py] = this.seen(p.fromArray(skin.points, i))
      if (Math.abs(py - a[1]) < size * 0.8 && px > edge) edge = px
    }
    const k = h < 400 ? 0.7 : 1
    const x = Math.min(w - 22, edge + 30 * k)
    const y = Math.min(h - size * 0.65 - 20, Math.max(size * 0.65 + 20, a[1]))
    const [x0, y0, x1, y1] = [x - dx * size * 0.35, y - dy * size * 0.35, x + dx * size * 0.65, y + dy * size * 0.65]
    const line = `M${x0} ${y0}L${x1} ${y1}`
    const head = `M${x1 + dx * 18 * k} ${y1 + dy * 18 * k}L${x1 - dy * 14 * k} ${y1 + dx * 14 * k}L${x1 + dy * 14 * k} ${y1 - dx * 14 * k}Z`
    $('line').setAttribute('d', line)
    $('head').setAttribute('d', head)
    $('halo').setAttribute('d', line + head)
  }

  /** The gap between the feet, on the floor in front of them. From the side it says nothing, so it goes. */
  private floor() {
    const { feet, lift } = this
    const mark = $<SVGElement>('stance')
    const name = $<HTMLElement>('feet')
    const z = feet ? feet.toes + 0.07 : 0
    const a = feet ? this.seen(new Vector3(feet.right, 0, z)) : [0, 0]
    const b = feet ? this.seen(new Vector3(feet.left, 0, z)) : [0, 0]
    const across = Math.abs(b[0] - a[0])
    const { clientWidth: w, clientHeight: h } = this.player.canvas
    const face = this.camera.position.z > 0
    const show = !!feet && face && across > 24
    mark.classList.toggle('show', show && !!lift.feet?.line)
    name.classList.toggle('show', show)
    if (!show) return
    const tick = (p: number[]) => `M${p[0]} ${p[1] - 6}V${p[1] + 6}`
    mark.firstElementChild!.setAttribute('d', `M${a[0]} ${a[1]}L${b[0]} ${b[1]}${tick(a)}${tick(b)}`)
    const half = name.offsetWidth / 2 + 6
    name.style.left = `${Math.min(w - half, Math.max(half, (a[0] + b[0]) / 2))}px`
    name.style.top = `${Math.min(h - name.offsetHeight - 2, Math.max(a[1], b[1]) + 9)}px`
  }
}
