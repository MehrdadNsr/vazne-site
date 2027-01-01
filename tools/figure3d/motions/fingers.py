"""python3 motions/fingers.py gives the gripping hands fingers of the right length. In the fist the little finger was longer than the first one.
The open hand (body-palm-flat, the same skin) says how long and thick each finger is; it is bent round the bar joint by joint, with no stretching.
Run after thumb.py, once. Needs scipy."""
import sys
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from rig import Rig, ROOT
from thumb import mend

# From the tip to the last joint, and to the middle joint, as shares of the finger beyond the web (first, middle, ring, little).
JOINTS = ((.33, .66), (.29, .59), (.33, .66), (.44, .84))
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def local(r, k): return (r.rest - r.at['wrist' + k]) @ r.at['gripR' + k] * 1000
def turn(a):
    c, s = np.cos(a), np.sin(a); o, i = np.zeros_like(c), np.ones_like(c)
    return np.stack([np.stack([i, o, o], -1), np.stack([o, c, -s], -1), np.stack([o, s, c], -1)], -2)      # about x

def split(o, k):
    """The open hand in the axes of the fist (mm), and which finger each point belongs to (0 to 3, or -1)."""
    q = local(o, k) * [-1, 1, -1]; hand = o.weight[:, o.joints.index('grip' + k)] > .5; n = len(q); s = 1 if k == 'R' else -1
    T = o.tri[hand[o.tri].all(1)]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); lab = np.full(n, -1)
    for y in range(110, 190):
        m = hand & (q[:, 1] > y) & (s * q[:, 0] > -48); e = E[m[E].all(1)]
        c, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)
        parts = [i for i in (np.nonzero(m & (l == j))[0] for j in np.unique(l[m])) if len(i) > 25]
        if len(parts) == 4: break
    for f, i in enumerate(sorted(parts, key=lambda i: s * q[i, 0].mean())): lab[i] = f
    return q, lab, E

def frame(q, i):
    """The finger's own axes in the open hand: x to the side, y to the tip, z to the palm; and its base."""
    p = q[i]; y = np.linalg.svd(p - p.mean(0))[2][0]; y *= np.sign(y[1]); x = np.array([1., 0, 0]); x -= y * (x @ y); x /= np.linalg.norm(x)
    A = np.stack([x, y, np.cross(x, y)], 1); u = (p - p.mean(0)) @ A; base = p.mean(0) + A[:, 1] * u[:, 1].min()
    return A, base

def curl(u, long, joints, a, b, soft):
    """A straight finger (y from its base to its tip) bent by `a` and `b` at its two joints, each spread over `soft` mm."""
    s = np.linspace(-15, long + 5, 400); last, mid = (long * (1 - j) for j in joints)
    angle = lambda t: a * smooth((t - mid) / soft + .5) + b * smooth((t - last) / soft + .5)
    d = np.stack([0 * s, np.cos(angle(s)), np.sin(angle(s))], 1); c = np.concatenate([np.zeros((1, 3)), np.cumsum((d[1:] + d[:-1]) / 2 * np.diff(s)[:, None], 0)])
    c -= [np.interp(0, s, c[:, j]) for j in range(3)]; t = u[:, 1]
    at = np.stack([np.interp(t, s, c[:, j]) for j in range(3)], 1)
    return at + np.einsum('nij,nj->ni', turn(angle(t)), np.stack([u[:, 0], 0 * t, u[:, 2]], 1))

def fix(name, hands='LR', say=print):
    r = Rig(name); o = Rig(f'body-palm-flat-{r.sex}'); assert (r.tri == o.tri).all(); P = r.rest.copy(); g = r.h / 1.82
    for k in hands:
        q, lab, E = split(o, k); p = local(r, k); hand = np.nonzero(r.weight[:, r.joints.index('grip' + k)] > .5)[0]; parts = []
        for f in range(4):
            i = np.nonzero(lab == f)[0]; A, base = frame(q, i); u = (q[i] - base) @ A; long = u[:, 1].max(); m = u[:, 1] < long * (1 - JOINTS[f][1]) + 2
            a, b = u[m], p[i][m]; U, _, V = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0))); R = (U @ np.diag([1, 1, np.sign(np.linalg.det(U @ V))]) @ V).T
            parts.append([i, u, long, R, b.mean(0) - R @ a.mean(0)])
        # The first finger lay in the bar: it leaves the knuckles beside the middle one, a little lower.
        R = parts[1][3]; parts[0][3] = R; t = parts[0][4]; parts[0][4] = np.array([t[0], parts[1][4][1] - 4 * g, max(t[2], parts[1][4][2] - 2)])
        side = q[:, 0] * (1 if k == 'R' else -1); X = p.copy()
        palm = [cKDTree(p[[j for j in hand if lab[j] < 0 and (f or side[j] > -44 * g)]]) for f in range(4)]     # the thumb lies over the first finger
        for f, (i, u, long, R, t) in enumerate(parts):
            y, z, thick = BAR; free = u[:, 1] > .25 * long
            def place(v): return curl(u, long, JOINTS[f], v[1], v[2], 15 * g) @ (turn(np.array(v[0])) @ R).T + t
            def cost(v):
                w = place(v); gap = np.hypot(w[:, 1] - y, w[:, 2] - z) - thick; near = palm[f].query(w[free])[0]
                ring = np.sort(gap[u[:, 2] > 0])[:len(gap) // 2]
                return (np.minimum(gap, 0) ** 2).sum() + .4 * (ring ** 2).mean() + 4 * (np.maximum(3 - near, 0) ** 2).sum() + 30 * (v[2] - .6 * v[1]) ** 2 + 30 * v[0] ** 2 + 1e4 * (np.maximum(np.abs(v - np.array([.1, 1.1, .8])) - [.4, .8, .55], 0) ** 2).sum()
            v = min((minimize(cost, x, method='Nelder-Mead', options=dict(maxiter=300)) for x in ((.1, 1.2, .7), (.3, 1.6, .9), (0, .9, .5))), key=lambda z: z.fun).x
            X[i] = place(v); say(name, k, f, 'long', round(long), 'bends', np.round(np.degrees(v)), 'cost', round(cost(v), 1))
        # The thumb goes over the first two fingers, instead of up in the air.
        i = np.nonzero((np.arange(len(p)) >= 0) & (side < -50 * g) & (lab < 0) & np.isin(np.arange(len(p)), hand))[0]; y = np.linalg.svd(q[i] - q[i].mean(0))[2][0]; y *= -np.sign(y[0]) * (1 if k == 'R' else -1)
        x = np.cross(y, [0, 0, 1.]); x /= np.linalg.norm(x); A = np.stack([x, y, np.cross(x, y)], 1); u = (q[i] - q[i].mean(0)) @ A; u[:, 1] -= u[:, 1].min(); long = u[:, 1].max(); tip = u[:, 1] > .5 * long
        U, _, V = np.linalg.svd((u[tip] - u[tip].mean(0)).T @ (p[i][tip] - p[i][tip].mean(0))); old = (U @ np.diag([1, 1, np.sign(np.linalg.det(U @ V))]) @ V).T
        flip = np.array([1 if k == 'R' else -1, 1, 1]); a, b = THUMB[r.sex]; a, b = np.array(a) * flip, np.array(b) * flip; to = (b - a) / np.linalg.norm(b - a)
        d = old[:, 1]; c = np.cross(d, to); K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]]); R = (np.eye(3) + K + K @ K / (1 + d @ to)) @ old
        v = u * [.92, .74 if r.sex == 'female' else .84, .92]; X[i] = v @ R.T + a; along, i_thumb, long_thumb = u[:, 1], i, long     # shorter: its last joint is bent under the grip
        # The skin between the palm and the fingers follows both.
        at = np.full(len(p), -1); at[hand] = np.arange(len(hand)); T = at[r.tri]; T = T[(T >= 0).all(1)]; keep = np.full(len(p), 3.)
        far, near = cKDTree(p[np.nonzero(lab >= 0)[0]]).query(p[hand])[0], np.zeros(len(p)); band = hand[(lab[hand] < 0) & (far < 24 * g)]
        thumb = band[side[band] < -44 * g]; keep[band] = .02 + 3 * smooth((far[at[band]] - 12 * g) / (12 * g)); keep[thumb] = 3
        for i, u, *_ in parts: keep[i] = .02 + 3 * smooth(u[:, 1] / (14 * g))
        keep[thumb] = .02; keep[i_thumb] = .02 + 3 * smooth((along / long_thumb - .3) / .3)
        X[hand] = mend(X[hand], q[hand], T, keep[hand], 90)
        e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); e = np.concatenate([e, e[:, ::-1]]); deg = np.maximum(np.bincount(e[:, 0], minlength=len(hand)), 1)[:, None]
        soft = (1 - smooth(keep[hand] / 1.5)) * (cKDTree(q[thumb]).query(q[hand])[0] < 38 * g)
        for _ in range(30):
            for v in (.6, -.62): Y = X[hand]; X[hand] = Y + v * soft[:, None] * (np.stack([np.bincount(e[:, 0], Y[e[:, 1], c], len(hand)) for c in range(3)], 1) / deg - Y)
        P[hand] = X[hand] / 1000 @ r.at['gripR' + k].T + r.at['wrist' + k]
    return r, P

# Where the thumb of the right hand starts and points to, mm.
THUMB = dict(male=((-59, 58, 36), (-2, 82, 50)), female=((-46, 53, 30), (0, 78, 48)))

# The bar (y, z) in the hand's axes, and its radius, in mm: the hand holds it at (0, .09, .015), see rig.py.
BAR = (90, 15, 14)

def write(r, P):
    out = bytearray(r.raw); bind = r.bind.copy(); own = np.isin(r.owner, np.nonzero(np.abs(P - r.rest).max(1) > 1e-7)[0])
    for c in np.nonzero(own)[0]:
        q, n = P[r.owner[c]], r.joints[r.bones[c]]
        if n.startswith('grip'): q = (q - r.at[n]) @ r.at['gripR' + n[-1]]
        bind[c, :3] = q * bind[c, 3]
    at = r.header['layout']['bind'][0]; out[at:at + bind.size * 4] = bind.astype('<f4').tobytes(); (ROOT / f'data/rigs/{r.name}.bin').write_bytes(bytes(out))

if __name__ == '__main__':
    for sex in ('male', 'female'):
        for kind, hands in (('grip', 'LR'), ('overhead', 'LR'), ('grip-rest', 'L')): write(*fix(f'body-{kind}-{sex}', hands))
