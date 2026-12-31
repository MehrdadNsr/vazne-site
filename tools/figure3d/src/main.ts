/**
 * One exercise as a 3D figure, for the top of the app's exercise page.
 *   ?x=<clip>&s=m|f     the exercise and the body
 *   &bg= &ink= &accent= six hex digits: ground, buttons, working muscles
 *   &full=1             the whole screen is the figure's: a finger turns it every way (else up / down scrolls the app's page)
 * It never turns by itself. The app follows document.title: loading → ready, or failed / off.
 */
import { ExercisePlayer } from './player'
import { Cues } from './cues'
import { LIFTS } from './lifts'
import list from './list.json'

const q = new URLSearchParams(location.search)
const hex = (key: string, or: string) => (/^[0-9a-f]{6}$/i.test(q.get(key) ?? '') ? '#' + q.get(key) : or)
const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T
const clips = list as Record<string, { m: number[]; own?: 1 }>
const id = q.get('x') ?? 'barbell-squat'
const icon = (d: string) => `<svg viewBox="0 0 24 24"><path d="${d}"/></svg>`
const PAUSE = icon('M9 6v12M15 6v12')
const PLAY = icon('M8 5.5v13l10-6.5z')

document.documentElement.style.setProperty('--bg', hex('bg', '#ffffff'))
document.documentElement.style.setProperty('--ink', hex('ink', '#171d25'))

const remembered = () => { try { return localStorage.getItem('cues') } catch { return null } }

async function start() {
  if (document.title === 'off') return
  if (!Object.hasOwn(clips, id)) throw new Error('unknown exercise')
  const full = q.get('full') === '1'
  document.body.classList.toggle('full', full)
  let cues: Cues | null = null
  const canvas = $<HTMLCanvasElement>('figure')
  const player = new ExercisePlayer(canvas, {
    data: new URL('data', location.href).href,
    accent: hex('accent', '#f5304f'),
    background: hex('bg', '#ffffff'),
    front: (clip) => !clips[clip].own,
    onFrame: () => cues?.frame(),
  })
  // In the app's page a finger going up or down scrolls that page; left and right turns the figure.
  if (!full) canvas.style.touchAction = 'pan-y'
  // Set before the figure is framed: the room for the words is taken off its height.
  document.body.classList.toggle('cued', Object.hasOwn(LIFTS, id))
  await player.load(id, q.get('s') === 'f' ? 'female' : 'male', clips[id].m)
  if (Object.hasOwn(LIFTS, id)) cues = new Cues(player, player.skin!, player.camera, LIFTS[id])
  // Off on one page is off on every page of this phone, until it is tapped on again.
  let words = remembered() !== 'off'
  cues?.show(words)
  $('cues').classList.toggle('on', words)
  $('cues').onclick = () => {
    words = !words
    cues?.show(words)
    $('cues').classList.toggle('on', words)
    try { localStorage.setItem('cues', words ? 'on' : 'off') } catch { /* private page */ }
  }

  if (location.hostname === '127.0.0.1') Object.assign(window, { __p: player })
  const play = $('play')
  const slow = $('slow')
  const show = () => (play.innerHTML = player.playing ? PAUSE : PLAY)
  play.onclick = () => {
    if (player.playing) player.pause()
    else player.play()
    show()
  }
  slow.onclick = () => {
    const half = slow.classList.toggle('on')
    if (cues) cues.pace(half ? 0.5 : 1)
    else player.speed = half ? 0.5 : 1
  }
  $('home').innerHTML = icon('M4 12a8 8 0 1 0 2.6-5.9M4 4v4.5h4.5')
  $('home').onclick = () => player.reset()
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) player.pause()
  show()
  canvas.addEventListener('webglcontextlost', () => (document.title = 'failed'))
  requestAnimationFrame(() => requestAnimationFrame(() => {
    document.body.classList.add('ready')
    document.title = 'ready'
  }))
}

start().catch((e) => { console.error(e); document.title = 'failed' })
