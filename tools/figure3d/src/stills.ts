/** Only for stills.cjs: `window.shoot(clip, own, moment)` draws one still and gives it as a PNG data address. */
import { ExercisePlayer } from './player'
import list from './list.json'

const canvas = document.getElementById('c') as HTMLCanvasElement
const clips = list as Record<string, { m: number[]; own?: 1 }>
let own: boolean | undefined
const player = new ExercisePlayer(canvas, { data: '/3d/data', accent: '#f5304f', background: '#ffffff', front: (id) => !(own ?? clips[id].own) })

Object.assign(window, {
  // For looking closer by hand: turn the camera, or set SEX to see the woman.
  player,
  async shoot(id: string, angle: boolean | undefined, moment: number) {
    own = angle
    player.pause()
    await player.load(id, (window as { SEX?: 'female' }).SEX ?? 'male', clips[id].m)
    player.seek(Math.round(moment * player.frames))
    await new Promise<void>((done) => requestAnimationFrame(() => done()))
    const inner = player as unknown as { renderer: { render(a: unknown, b: unknown): void }; scene: unknown; camera: unknown }
    inner.renderer.render(inner.scene, inner.camera)
    return canvas.toDataURL('image/png')
  },
})
document.title = 'ready'
