"""python3 motions/thumb.py gives the gripping hands a whole thumb. Where the fist was closed the thumb had shrunk to a needle:
the same skin in the open hand (body-palm-flat) says how thick it is, and it is bent back into the fist without shrinking (as rigid as possible)."""
import json, sys
import numpy as np
from rig import Rig, ROOT

def mend(P, R, T, keep, rounds=60):
    """The skin P with the edge lengths of R. `keep` (0 to 1) is how firmly a point stays where it is."""
    n = len(P); A = np.zeros((n, n))
    for i, j in ((0, 1), (1, 2), (2, 0)): A[T[:, i], T[:, j]] = A[T[:, j], T[:, i]] = 1
    L = np.diag(A.sum(1)) - A + np.diag(keep); inverse = np.linalg.inv(L); X = P.copy(); i, j = np.nonzero(A); E = R[i] - R[j]; Q = np.zeros((n, 3, 3))
    for step in range(rounds):
        S = np.zeros((n, 3, 3)); np.add.at(S, i, (X[i] - X[j])[:, :, None] * E[:, None])
        if step < 15:                                   # A needle has no roll of its own: it takes that of the skin around it.
            for _ in range(6): M = S.copy(); np.add.at(M, i, S[j]); S = M / np.maximum(np.linalg.norm(M, axis=(1, 2)), 1e-12)[:, None, None]
        U, _, V = np.linalg.svd(S); U[:, :, 2] *= np.sign(np.linalg.det(U @ V))[:, None]; Q = U @ V
        b = np.zeros((n, 3)); np.add.at(b, i, .5 * np.einsum('nab,nb->na', Q[i] + Q[j], E)); X = inverse @ (b + keep[:, None] * P)
    return X

def mirrored(name, open_hand):
    """The rest pose of `name` with its left hand taken from the right one, through the open hands, which mirror each other."""
    r, p = Rig(name), Rig(open_hand); X = r.rest.copy(); g = [r.joints.index('grip' + k) for k in 'LR']; hand = lambda b, i: b.weight[:, i] > .3
    left = np.nonzero(hand(r, g[0]))[0]; T = r.tri[hand(r, g[1])[r.tri].all(1)]; flip = np.array([-1, 1, 1]); A, B, C = (p.rest[T[:, i]] for i in range(3)); u, v = B - A, C - A
    uu, uv, vv = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1); den = np.maximum(uu * vv - uv ** 2, 1e-18)
    for i in left:
        q = p.rest[i] * flip; w = q - A; a, b = (w * u).sum(1), (w * v).sum(1); s, t = np.clip((vv * a - uv * b) / den, 0, 1), np.clip((uu * b - uv * a) / den, 0, 1); f = np.maximum(s + t, 1); s, t = s / f, t / f
        n = ((A + s[:, None] * u + t[:, None] * v - q) ** 2).sum(1).argmin(); a, b, c = r.rest[T[n]]; X[i] = (a + s[n] * (b - a) + t[n] * (c - a)) * flip
    return X

def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def thumb(name, rest, shape=None):
    r, o = Rig(name), Rig(rest)  # run after seal.py, once
    shape = o.rest if shape is None else shape; assert (r.tri == o.tri).all(); P = r.rest.copy(); bind = r.bind.copy()
    for k in 'LR':
        g = r.joints.index('grip' + k); hand = np.nonzero(r.weight[:, g] > .5)[0]; place = np.full(len(P), -1); place[hand] = np.arange(len(hand))
        T = place[r.tri]; T = T[(T >= 0).all(1)]; a, b = P[hand], shape[hand]
        E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); deg = np.maximum(np.bincount(E[:, 0], minlength=len(a)), 1)
        size = lambda X: np.bincount(E[:, 0], np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1), len(a)) / deg
        t = size(a) / np.maximum(size(b), 1e-9)
        for _ in range(4): t = (t + np.bincount(E[:, 0], t[E[:, 1]], len(a)) / deg) / 2
        keep = .02 + 3 * smooth((t - .75) / .2); X = mend(a, b, T, keep)
        print(name, k, 'shrunk points', (t < .75).sum(), 'moved at most', round(1000 * np.linalg.norm(X - a, axis=1).max(), 1), 'mm'); P[hand] = X
    out = bytearray(r.raw); at = r.header['layout']['bind'][0]; moved = np.nonzero(np.abs(P - r.rest).max(1) > 1e-6)[0]; own = np.isin(r.owner, moved)
    for c in np.nonzero(own)[0]:
        q, n = P[r.owner[c]], r.joints[r.bones[c]]
        if n.startswith('grip'): q = (q - r.at[n]) @ r.at['gripR' + n[-1]]
        bind[c, :3] = q * bind[c, 3]
    out[at:at + bind.size * 4] = bind.astype('<f4').tobytes(); (ROOT / f'data/rigs/{name}.bin').write_bytes(bytes(out))

if __name__ == '__main__':
    # The woman's open thumb is spread too wide to bend back in; her relaxed right hand has it closer.
    shapes = dict(male=None, female=mirrored('body-grip-rest-female', 'body-palm-flat-female'))
    for sex, shape in shapes.items():
        for kind in ('grip', 'overhead', 'grip-rest'): thumb(f'body-{kind}-{sex}', f'body-palm-flat-{sex}', shape)
