import type { Part } from './phases'

export interface Say {
  word: string
  /** One short tip. The same advice as the app's own text for the exercise. */
  more: string
  /** The hard part: green, and the breath goes out. */
  hard?: 1
  /** How long this part takes, in seconds. */
  time: number
}
export interface Lift extends Partial<Record<Part, Say>> {
  /** Written on the floor by the feet. `line` measures the gap between them. */
  feet?: { text: string; line?: 1 }
}

const slow = (more: string): Say => ({ word: 'SLOW', more, time: 2 })
const go = (word: string, more: string, time = 1): Say => ({ word, more, hard: 1, time })
const FLAT = { text: 'FEET FLAT' }
const gap = (text: string) => ({ text, line: 1 as const })

const bench = (to: string): Lift => ({ down: slow(`down to your ${to}`), up: go('FAST', 'press up'), feet: FLAT })
const squat = (feet = gap('A BIT WIDER THAN SHOULDERS'), up = 'drive up, chest high'): Lift => ({ down: slow('knees over toes'), up: go('FAST', up), feet })
const pull = (feet = gap('HIP-WIDTH'), down = 'bar close to your legs'): Lift => ({ up: go('PUSH', 'the floor away, back flat', 1.3), down: slow(down), feet })
const hinge = (up: string): Lift => ({ down: slow('hips back, back flat'), up: go('DRIVE', up), feet: gap('HIP-WIDTH') })
const press = (down: string, feet: Lift['feet'] = gap('SHOULDER-WIDTH')): Lift => ({ up: go('FAST', 'press straight up'), down: slow(down), feet })
const pulldown: Lift = { down: go('PULL', 'elbows to your sides'), bottom: { word: 'HOLD', more: 'one second', time: 0.9 }, up: slow('let your arms go long') }

/**
 * The lifts with cues, by clip: the heavy ones, where a wrong rep can hurt (owner, 2026-12-31). About 2 s down under control,
 * no bouncing (coach rule E2 R6); the breath goes out on the hard part (I4 R9). A move that isn't «slow down, fast up»
 * (holds, stretches, pelvic floor) needs words of its own before it goes in here.
 */
export const LIFTS: Record<string, Lift> = {
  'barbell-bench-press': bench('chest'),
  'smith-machine-bench-press': bench('chest'),
  'dumbbell-bench-press': bench('chest'),
  'barbell-close-grip-bench-press': bench('chest'),
  'barbell-incline-bench-press': bench('upper chest'),
  'dumbbell-incline-bench-press': bench('upper chest'),
  'decline-barbell-bench-press': { ...bench('lower chest'), feet: undefined },
  'barbell-squat': squat(),
  'low-bar-squat': squat(),
  'pause-squat': { ...squat(), bottom: { word: 'HOLD', more: 'stay tight', time: 2 } },
  'safety-bar-squat': squat(),
  'smith-machine-squat': squat(),
  'zercher-squat': squat(),
  'barbell-box-squats': squat(),
  'front-squat': squat(undefined, 'drive up, elbows high'),
  'dumbbell-goblet-squat': squat(),
  'dumbbell-squat': squat(gap('SHOULDER-WIDTH')),
  'machine-hack-squat': { down: slow('back flat on the pad'), up: go('FAST', 'push through your heels') },
  'barbell-deadlift': pull(),
  'dumbbell-deadlift': pull(undefined, 'dumbbells close to your legs'),
  'trap-bar-deadlift': pull(undefined, 'back flat'),
  'sumo-deadlift': pull(gap('WIDE, TOES OUT')),
  'kettlebell-sumo-deadlift': pull(gap('WIDE, TOES OUT'), 'back flat'),
  'barbell-romanian-deadlift': hinge('hips forward'),
  'dumbbell-romanian-deadlift': hinge('hips forward'),
  'barbell-stiff-leg-deadlifts': hinge('hips forward'),
  'good-mornings': hinge('hips forward'),
  'barbell-overhead-press': press('down to your shoulders'),
  'standing-dumbbell-overhead-press': press('down to your shoulders'),
  'seated-barbell-military-press': press('down to your shoulders', FLAT),
  'dumbbell-seated-overhead-press': press('down to your shoulders', FLAT),
  'neutral-grip-lat-pulldown': pulldown,
  'wide-grip-lat-pulldown': pulldown,
  'narrow-pulldown': pulldown,
}
