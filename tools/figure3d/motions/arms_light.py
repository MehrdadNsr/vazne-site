"""python3 motions/arms_light.py lightens the inner arm and the armpit in data/skins/*.jpg.
The pictures were taken with the arms hanging, so the shade between arm and chest is painted on the skin and stays there as a dark patch when the arm goes up."""
import shutil, sys
import numpy as np
from rig import Rig, ROOT
from skin import read, write

def light(sex, show=False):
    p = ROOT / f'data/skins/{sex}.jpg'; first = p.with_suffix('.shade.jpg')
    if not first.exists(): shutil.copy(p, first)
    T = read(first); r = Rig(f'body-grip-{sex}'); raw = r.header['layout']['indices']; tri = np.frombuffer(r.raw[raw[0]:sum(raw)], np.uint16).astype(int).reshape(-1, 3); wt = r.weld[tri]; n = len(r.rest)
    e = np.unique(np.sort(np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]]), 1), axis=0); deg = np.bincount(e.ravel(), minlength=n)
    def even(v, k):
        for _ in range(k): s = np.bincount(e[:, 0], v[e[:, 1]], n) + np.bincount(e[:, 1], v[e[:, 0]], n); v = .5 * v + .5 * s / np.maximum(deg, 1)
        return v
    # Mean brightness of each triangle, then of the skin around each vertex.
    a = r.uv[tri] * 2048 - .5; acc = 0
    for w in ((1/3, 1/3, 1/3), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
        q = np.clip(np.round(np.einsum('i,nij->nj', np.array(w), a)), 0, 2047).astype(int); acc = acc + T[q[:, 1], q[:, 0]] / 4
    B = np.bincount(wt.ravel(), np.repeat(acc, 3), n) / np.maximum(np.bincount(wt.ravel(), minlength=n), 1); L = even(B, 4)
    J = r.joints.index; trunk = r.weight[:, J('chest')] > .3; arm = sum(r.weight[:, i] for i, k in enumerate(r.joints) if k.startswith(('upper', 'fore'))) > .3
    goal = np.percentile(L[arm | trunk], 70); y = r.rest[:, 1] / r.h
    where = even(((arm | trunk) & (y > .56) & (y < .84)).astype(float), 15); gain = 1 + (np.clip(goal / L, 1, 2.4) - 1) * where; gain = even(gain, 2)
    print(sex, 'goal', goal, 'darkest', L[arm | trunk].min(), 'gain', np.percentile(gain, [50, 90, 99, 100]))
    G, near = np.ones_like(T), np.full(T.shape, 9.)
    for t, u in zip(tri[(gain[wt] > 1.005).any(1)], a[(gain[wt] > 1.005).any(1)]):
        lo, hi = np.floor(u.min(0) - 3).astype(int), np.ceil(u.max(0) + 3).astype(int); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)), -1).reshape(-1, 2); D = np.stack([u[1] - u[0], u[2] - u[0]], 1)
        if abs(np.linalg.det(D)) < 1e-9: continue
        w = (g - u[0]) @ np.linalg.inv(D).T; w = np.concatenate([1 - w.sum(1, keepdims=True), w], 1); c = np.clip(w, 0, None); c /= c.sum(1, keepdims=True); far = np.linalg.norm(c @ u - g, axis=1)
        m = (far < 2.6) & (g >= 0).all(1) & (g < 2048).all(1); x, yy = g[m, 0], g[m, 1]; better = far[m] < near[yy, x]; near[yy[better], x[better]] = far[m][better]; G[yy[better], x[better]] = (c[m] @ gain[r.weld[t]])[better]
    write(p, T * G)

if __name__ == '__main__': [light(s) for s in ('male', 'female')]
