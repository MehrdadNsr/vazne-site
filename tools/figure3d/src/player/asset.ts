/** Reads the files described in docs/FORMAT.md. */

export type Sex = 'male' | 'female'
export type Vec3 = [number, number, number]

export interface Framing {
  center: Vec3
  from: Vec3
  height: number
  width: number
  radius?: number
}

export interface Header {
  layout: Record<string, [offset: number, bytes: number]>
  counts: number[]
  colors: number[]
}

export interface ClipHeader extends Header {
  rig: string
  rigHash: string
  fps: number
  steps: number[][]
  paths: Record<string, string>
  offsets?: string[]
  timings?: Record<string, string>
  overheadSwitch?: string
  prop?: string
  propJoints?: string[]
  stationary?: string
  /** Machines that stand still: name, position, and turn as a quaternion. */
  pieces?: [string, number, number, number, number, number, number, number][]
  /** Machine parts that move as they are. Their places are in the section `<path>Rigid`. */
  rigid?: string[]
  parts?: number[][]
  /** Height of a water surface. */
  water?: number
  shadows?: [number, number, number, number][]
  bounds?: [Vec3, Vec3]
  camera: Framing
  guides?: Record<string, Framing>
}

export interface RigHeader extends Header {
  joints: string[]
}

type Numbers = Float32Array | Uint16Array | Uint8Array
type Maker<T extends Numbers> = {
  new (buffer: ArrayBuffer, offset: number, length: number): T
  BYTES_PER_ELEMENT: number
}

export class Asset<H extends Header = Header> {
  constructor(
    readonly header: H,
    private readonly bytes: ArrayBuffer,
    private readonly start = 0,
  ) {}

  has(key: string) {
    return key in this.header.layout
  }

  array<T extends Numbers>(key: string, Type: Maker<T>): T {
    const span = this.header.layout[key]
    if (!span) throw new Error(`Missing section "${key}"`)
    const [offset, size] = span
    const from = this.start + offset
    if (offset < 0 || from + size > this.bytes.byteLength || size % Type.BYTES_PER_ELEMENT) {
      throw new Error(`Damaged section "${key}"`)
    }
    return new Type(this.bytes, from, size / Type.BYTES_PER_ELEMENT)
  }

  floats(key: string) {
    return this.array(key, Float32Array)
  }
}

/** A clip is one file: "TTF1", the payload offset, a JSON header, the payload. */
export function readClip(bytes: ArrayBuffer): Asset<ClipHeader> {
  const view = new DataView(bytes)
  if (bytes.byteLength < 16 || view.getUint32(0) !== 0x54544631) throw new Error('Not a TTF1 clip')
  const start = view.getUint32(4, true)
  if (start < 16 || start % 16 || start >= bytes.byteLength) throw new Error('Damaged TTF1 clip')
  const header = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 8, start - 8))) as ClipHeader
  return new Asset(header, bytes, start)
}

/** Files here never change under an address. A changed file gets a new number below, all of them a new store. */
const STORE = 'figure3d-1'
/** 2 (2026-12-31): whole wrists and thumbs. */
const RIGS = 3
/** Clips written again since they first went out. */
const CLIPS: Record<string, number> = {
  'plank-shoulder-tap': 2,
  'plate-neck-extension': 2,
  'standing-wall-shoulder-opening-stretch': 2,
  'suspension-pull-up': 2,
}
const version = (n?: number) => (n ? `?${n}` : '')

/** A gzipped file, kept on the phone after the first time. */
async function get(url: string, signal?: AbortSignal): Promise<Response> {
  const store = await globalThis.caches?.open(STORE).catch(() => undefined)
  let response = await store?.match(url).catch(() => undefined)
  if (!response) {
    try {
      response = await fetch(url, { signal })
      if (!response.ok || !response.body) throw new Error(`${response.status} for ${url}`)
    } catch (error) {
      // Without a network an older copy is better than nothing.
      const older = signal?.aborted ? undefined : await store?.match(url, { ignoreSearch: true }).catch(() => undefined)
      if (!older) throw error
      return new Response(older.body!.pipeThrough(new DecompressionStream('gzip')))
    }
    // The copies this one replaces only take room. A full store is no reason to show nothing.
    const copy = response.clone()
    void store?.delete(url, { ignoreSearch: true }).then(() => store.put(url, copy)).catch(() => {})
  }
  return new Response(response.body!.pipeThrough(new DecompressionStream('gzip')))
}

/** Fetches clips, and keeps the rigs and equipment that many clips share. */
export class Library {
  private readonly shared = new Map<string, Promise<Asset>>()

  constructor(readonly base: string) {}

  async clip(id: string, sex: Sex, signal?: AbortSignal) {
    return readClip(await (await get(`${this.base}/clips/${id}-${sex}.bin.gz${version(CLIPS[id])}`, signal)).arrayBuffer())
  }

  rig(name: string) {
    return this.pair('rigs', name) as Promise<Asset<RigHeader>>
  }

  equipment(name: string) {
    return this.pair('equipment', name)
  }

  skin(sex: Sex) {
    return `${this.base}/skins/${sex}.jpg`
  }

  private pair(folder: string, name: string) {
    const path = `${this.base}/${folder}/${name}`
    const v = version(folder === 'rigs' ? RIGS : 0)
    let asset = this.shared.get(path)
    if (!asset) {
      asset = Promise.all([
        get(`${path}.json.gz${v}`).then((r) => r.json() as Promise<Header>),
        get(`${path}.bin.gz${v}`).then((r) => r.arrayBuffer()),
      ]).then(([header, bytes]) => new Asset(header, bytes))
      // A failed download may be tried again.
      asset.catch(() => this.shared.delete(path))
      this.shared.set(path, asset)
    }
    return asset
  }
}
