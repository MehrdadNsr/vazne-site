"""python3 motions/seal.py <folder with the bodies of bodies.py and rest.py> gives those bodies a whole, smooth wrist.
The female hand was a separate piece with an open ring, and the male one sat on the arm like a glove. wrist.py has done this for body-palm-bend already."""
import json, sys
from pathlib import Path
import numpy as np
from rig import Rig, ROOT
from wrist import seam, edges, loops

LOW, HIGH = -.034, .034      # m from the wrist, along the hand (male body)
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def shut(P, l, m, e):
    """Closes two open edges, as wrist.py does: one goes to the points of the other, and the points it skips go onto the line between them."""
    near = lambda a, b: b[((P[a][:, None] - P[b]) ** 2).sum(-1).argmin(1)]
    to = near(l, m); P = P.copy(); P[l] = P[to]; line = e[np.isin(e, l).all(1)]; a, b = P[line[:, 0]], P[line[:, 1]]; d = b - a
    for v in np.setdiff1d(m, to): t = np.clip(((P[v] - a) * d).sum(1) / np.maximum((d ** 2).sum(1), 1e-12), 0, 1)[:, None]; on = a + t * d; P[v] = on[((on - P[v]) ** 2).sum(1).argmin()]
    return P

def seal(name, source):
    r = Rig(name, source); J = r.joints.index; e = edges(r); e = e[e[:, 0] != e[:, 1]]; P, W, n = r.rest.copy(), r.weight.copy(), len(r.rest); size = r.h / 1.82
    def even(v, e, deg): return np.stack([np.bincount(e[:, 0], v[e[:, 1], c], n) + np.bincount(e[:, 1], v[e[:, 0], c], n) for c in range(3)], 1) / deg
    for k in 'LR':
        if r.sex == 'female': P = seam(r, P, k, e)
        f, g = [J(f'fore{i}{k}') for i in range(3)], J('grip' + k); total = W[:, f].sum(1) + W[:, g]; q = (P - r.at['wrist' + k]) @ r.at['gripR' + k] / size
        near = (total > .98) & (np.hypot(q[:, 0], q[:, 2]) < .06); s = near * smooth((q[:, 1] - LOW) / .014) * smooth((HIGH - q[:, 1]) / .014)
        ring = [l for l in loops(r) if len(l) > 12 and (np.abs(q[l, 1]) < .05).all() and near[l].all()]; E = e
        if ring:
            l, m = ring; pair = lambda a, b: np.stack([a, b[((P[a][:, None] - P[b]) ** 2).sum(-1).argmin(1)]], 1); E = np.concatenate([e] + [pair(l, m), pair(m, l)] * 6)
        d = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]
        for _ in range(40): P = P + .6 * s[:, None] * (even(P, E, d) - P)
        if ring: P = shut(P, l, m, e); q = (P - r.at['wrist' + k]) @ r.at['gripR' + k] / size
        # The turn from arm to hand is spread over the wrist, instead of one ring of triangles.
        t = near * smooth((q[:, 1] + .024) / .040); m = near & (q[:, 1] > -.024) & (q[:, 1] < .016)
        W[np.ix_(m, f)] = 0; W[m, f[2]] = ((1 - t) * total)[m]; W[m, g] = (t * total)[m]
        print(name, k, 'moved at most', round(1000 * np.linalg.norm(P - r.rest, axis=1).max(), 1), 'mm,', m.sum(), 'points shared')
    spans, bones, bind = [], [], []
    for v in range(n):
        ids = np.nonzero(W[v] > 1e-4)[0]; spans.append(len(ids))
        for j in ids:
            q, o = P[v], r.joints[j]
            if o.startswith('grip'): q = (q - r.at[o]) @ r.at['gripR' + o[-1]]
            bones.append(j); bind.append(np.append(q * W[v, j], W[v, j]))
    raw = lambda key: r.raw[(o := r.header['layout'][key])[0]:o[0] + o[1]]
    parts = dict(weld=raw('weld'), uv=raw('uv'), indices=raw('indices'), spans=np.array(spans, np.uint8).tobytes(), bones=np.array(bones, np.uint8).tobytes(), bind=np.array(bind, '<f4').tobytes()); layout, out = {}, b''
    for k, v in parts.items(): layout[k] = [len(out), len(v)]; out += v + b'\0' * (-len(v) % 4)
    (ROOT / f'data/rigs/{name}.bin').write_bytes(out); (ROOT / f'data/rigs/{name}.json').write_text(json.dumps({**r.header, 'layout': layout}, separators=(',', ':')))

if __name__ == '__main__':
    for sex in ('male', 'female'):
        for kind in ('grip', 'overhead', 'grip-rest', 'palm', 'palm-flat'): seal(f'body-{kind}-{sex}', Path(sys.argv[1]))
