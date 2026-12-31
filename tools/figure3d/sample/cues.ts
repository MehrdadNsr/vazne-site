/**
 * A sample, apart from the live page: an arrow and a word in time with the lift. Not in 3d/, nothing in the app opens it.
 * The words come from the clip's own movement (which way the hands go now), the pace from the coach: down under control.
 */
import { Quaternion, Vector3 } from 'three'
import { ExercisePlayer } from '../src/player'
import list from '../src/list.json'

interface Say { word: string; more: string; fast?: 1; /** How long this part takes, in seconds. */ time: number }
interface Lift { name: string; up: Say; down: Say; /** What to say where the hands rest at the top or the bottom. */ top?: Say; bottom?: Say }
const LIFTS: Record<string, Lift> = {
  'barbell-bench-press': { name: 'Bench press', down: { word: 'SLOW', more: 'down to your chest', time: 2 }, up: { word: 'FAST', more: 'press up', fast: 1, time: 0.9 } },
  'barbell-squat': { name: 'Squat', down: { word: 'SLOW', more: 'knees over toes', time: 2 }, up: { word: 'FAST', more: 'drive up, chest high', fast: 1, time: 1 } },
  'barbell-deadlift': { name: 'Deadlift', up: { word: 'PUSH', more: 'the floor away, back flat', fast: 1, time: 1.3 }, down: { word: 'SLOW', more: 'bar close to your legs', time: 1.8 } },
  'neutral-grip-lat-pulldown': { name: 'Lat pulldown', down: { word: 'PULL', more: 'elbows to your sides', fast: 1, time: 1 }, bottom: { word: 'HOLD', more: 'one second', time: 0.9 }, up: { word: 'SLOW', more: 'let your arms go long', time: 2 } },
  'barbell-overhead-press': { name: 'Overhead press', up: { word: 'FAST', more: 'press straight up', fast: 1, time: 1 }, down: { word: 'SLOW', more: 'down to your shoulders', time: 2 } },
}

const $ = <T extends Element>(id: string) => document.getElementById(id) as unknown as T
const icon = (d: string) => `<svg viewBox="0 0 24 24"><path d="${d}"/></svg>`
const clips = list as Record<string, { m: number[]; own?: 1 }>
const cue = $<HTMLElement>('cue')
const arrow = $<SVGElement>('arrow')
const box = $<HTMLElement>('stage')
const player = new ExercisePlayer($<HTMLCanvasElement>('figure'), { data: '/3d/data', accent: '#f5304f', background: '#ffffff', front: (id) => !clips[id].own, onFrame: () => follow() })
const inner = player as unknown as { loaded: { skin: any }; camera: any; renderer: any; scene: any; clock: number }

type Part = 'up' | 'down' | 'top' | 'bottom'
let lift: Lift
let parts: Part[] = []
let lengths: number[] = []
let hands: number[] = []
let half = 1
let words = true
let shown = 0
const hand = new Vector3(), tip = new Vector3(), other = new Vector3(), turn = new Quaternion()
let side = 0

/** Which way the hands go at every frame, from the clip itself. */
function read() {
  const { skin } = inner.loaded
  hands = ['gripL', 'gripR'].map((name) => skin.joints.findIndex((j: { name: string }) => j.name === name))
  const heights: number[] = []
  for (let i = 0; i < player.frames; i++) {
    skin.stand(i, { good: 1 })
    skin.hold(hands[1], hand, turn)
    heights.push(hand.y)
  }
  const n = heights.length
  const speed = heights.map((_, i) => heights[(i + 2) % n] - heights[(i - 2 + n) % n])
  const most = Math.max(...speed.map(Math.abs))
  const middle = (Math.min(...heights) + Math.max(...heights)) / 2
  parts = speed.map((v, i) => (Math.abs(v) > 0.12 * most ? (v > 0 ? 'up' : 'down') : heights[i] > middle ? 'top' : 'bottom'))
  lengths = parts.map((p, i) => {
    let a = i, b = i
    while (parts[(a - 1 + n) % n] === p && i - a < n) a--
    while (parts[(b + 1) % n] === p && b - i < n) b++
    return b - a + 1
  })
  player.seek(0)
}

function follow() {
  if (!parts.length) return
  const i = player.frame % parts.length
  const part = parts[i]
  const say = lift[part]
  // The figure keeps the pace the words ask for.
  player.speed = half * (say ? lengths[i] / player.fps / say.time : 1)
  const on = words && !!say
  cue.classList.toggle('show', on)
  arrow.classList.toggle('show', on && (part === 'up' || part === 'down'))
  if (!say) return
  if (cue.firstElementChild!.textContent !== say.word) cue.firstElementChild!.textContent = say.word
  if (cue.lastElementChild!.textContent !== say.more) cue.lastElementChild!.textContent = say.more
  cue.classList.toggle('fast', !!say.fast)
  arrow.classList.toggle('fast', !!say.fast)
  draw()
}

const seen = (p: Vector3) => { p.project(inner.camera); return [(p.x + 1) / 2 * box.clientWidth, (1 - p.y) / 2 * box.clientHeight] }

/** The arrow stands outside the hand that is further to the right (it changes sides only when the other one is clearly ahead). */
function draw() {
  if (!parts.length) return
  const part = parts[player.frame % parts.length]
  if (part !== 'up' && part !== 'down') return
  const { skin } = inner.loaded
  skin.hold(hands[side], hand, turn)
  skin.hold(hands[1 - side], other, turn)
  inner.camera.updateMatrixWorld()
  tip.copy(hand); const a = seen(tip); tip.copy(other); const b = seen(tip)
  if (b[0] > a[0] + 24) { side = 1 - side; hand.copy(other); a[0] = b[0]; a[1] = b[1] }
  tip.copy(hand).setY(hand.y + (part === 'up' ? 0.3 : -0.3))
  const t = seen(tip)
  let [dx, dy] = [t[0] - a[0], t[1] - a[1]]
  const l = Math.hypot(dx, dy) || 1
  const size = Math.min(110, Math.max(54, l))
  dx /= l; dy /= l
  // Beside the body, never on it: past everything of the body that is at the arrow's height.
  let edge = a[0]
  for (let i = 0; i < skin.points.length; i += 90) {
    const [px, py] = seen(tip.fromArray(skin.points, i))
    if (Math.abs(py - a[1]) < size * 0.8 && px > edge) edge = px
  }
  const x = Math.min(box.clientWidth - 26, edge + 30)
  const [x0, y0, x1, y1] = [x - dx * size * 0.35, a[1] - dy * size * 0.35, x + dx * size * 0.65, a[1] + dy * size * 0.65]
  const line = `M${x0} ${y0}L${x1} ${y1}`
  const head = `M${x1 + dx * 18} ${y1 + dy * 18}L${x1 - dy * 14} ${y1 + dx * 14}L${x1 + dy * 14} ${y1 - dx * 14}Z`
  $('line').setAttribute('d', line)
  $('head').setAttribute('d', head)
  $('halo').setAttribute('d', line + head)
}

async function open(id: string) {
  const at = ++shown
  parts = []
  cue.classList.remove('show'); arrow.classList.remove('show')
  $<HTMLElement>('load').hidden = false
  document.querySelectorAll<HTMLElement>('#lifts button').forEach((b) => b.classList.toggle('on', b.dataset.id === id))
  if (!(await player.load(id, 'male', clips[id].m)) || at !== shown) return
  lift = LIFTS[id]
  read()
  $<HTMLElement>('load').hidden = true
}

for (const [id, { name }] of Object.entries(LIFTS)) {
  const b = document.createElement('button')
  b.textContent = name
  b.dataset.id = id
  b.onclick = () => void open(id).catch(fail)
  $('lifts').append(b)
}
const fail = () => ($('load').textContent = 'The figure did not load. Tap the lift again.')
const show = () => ($('play').innerHTML = icon(player.playing ? 'M9 6v12M15 6v12' : 'M8 5.5v13l10-6.5z'))
$<HTMLElement>('play').onclick = () => { if (player.playing) player.pause(); else player.play(); show() }
$<HTMLElement>('slow').onclick = () => { half = half === 1 ? 0.5 : 1; $('slow').classList.toggle('on', half !== 1); follow() }
$('home').innerHTML = icon('M4 12a8 8 0 1 0 2.6-5.9M4 4v4.5h4.5')
$<HTMLElement>('home').onclick = () => player.reset()
$<HTMLElement>('words').onclick = () => { words = !words; $('words').classList.toggle('on', words); follow() }
// Turned by hand while paused: the arrow stays with the hand.
;(player as unknown as { controls: any }).controls.addEventListener('change', () => draw())
show()
Object.assign(window, { player, open })
void open(Object.keys(LIFTS)[0]).catch(fail)
