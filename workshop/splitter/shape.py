"""The Splitter, fifth shape: a thick guava fork. Two fists on the two arms punch the twisted spike deep into the ground.
python3 shape.py OUT writes gray.json. cm, z up, 0 is the ground when it is planted."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../skill/kalyeah-prop-craft/scripts'))
from propkit import *
from shape_v3 import Side, end

# x, y, z, radius, flat (0 round branch, 1 cut with ridges), turn of the ridges in degrees
ARM = [(15.8, -.3, 29.0, 1.66, .9, 0), (13.5, -.2, 26.9, 1.80, .55, 0), (10.6, 0, 25.2, 1.84, .4, 0), (7.6, .05, 24.0, 1.86, .4, 0), (4.9, 0, 22.4, 2.15, .45, 0), (2.8, 0, 20.2, 2.80, .4, 0)]
TRUNK = [(1.25, 0, 17.4, 3.45, .35, 0), (.55, 0, 14.6, 3.45, .35, 6), (.25, 0, 12.2, 3.45, .5, 12), (.10, 0, 9.8, 3.60, .9, 22), (0, 0, 7.2, 3.66, 1, 34), (0, 0, 4.2, 3.64, 1, 48), (.03, 0, 1.4, 3.56, 1, 61), (.08, 0, -1.4, 3.42, 1, 75), (.12, 0, -4.2, 3.18, 1, 90), (.12, 0, -7.0, 2.86, 1, 106), (.05, 0, -10.0, 2.44, 1, 123), (-.05, 0, -13.0, 1.95, 1, 140), (-.18, 0, -16.0, 1.40, 1, 157), (-.30, 0, -18.8, .80, 1, 172), (-.36, 0, -20.6, .34, 1, 180)]
TIP = V(-.4, 0, -21.6)
ARM_B = [(1.2, 0, 15.6, 2.3), (-1.6, 0, 18.6, 2.45), (-4.2, -.05, 21.0, 2.08), (-7.0, .05, 22.3, 1.86), (-9.9, 0, 22.9, 1.84), (-12.5, -.2, 24.3, 1.76), (-14.2, -.3, 26.1, 1.62)]
TEETH = {2: 2.6, 0: -2.8, 3: -7.2, 1: -10.9}                   # ridge: height of a notch. They hold the spike in the ground
S = Side(5, 6, .3, .10, .04)
def ring5(c, t, r, flat, turn):
    a = S.a; c5 = np.cos(a[:, None]-S.p); q = np.where(c5 > .3, S.w/np.maximum(c5, .3), 9).min(1)*.90; q[1::2] *= .93; k = ((1-flat)*(1+.03*np.sin(3*a+1))+flat*q)*r; T = nz(t); X = nz(np.cross(V(0, 1, 0), T)); Y = np.cross(T, X); b = a+np.radians(turn); return c+np.outer(k*np.cos(b), X)+np.outer(k*np.sin(b), Y)
def main():
    R = np.array(ARM+TRUNK); zs = R[:, 2]; T = nz(np.gradient(R[:, :3], axis=0)); T[len(ARM)+2:] = V(0, 0, -1); G = [(None, ring5(r[:3], -t, *r[3:])) for r, t in zip(R, T)]; q = [g for _, g in G]
    A = end(q[0], R[0, :3], -T[0], (.35, .25, .35)); rows = [(zs[i], q[i]) for i in range(len(R))]
    at = lambda z: ring5(V(*[np.interp(-z, -zs[len(ARM):], R[len(ARM):, j]) for j in range(3)]), V(0, 0, 1), *[np.interp(-z, -zs[len(ARM):], R[len(ARM):, j]) for j in (3, 4, 5)])
    top, low = rows[:len(ARM)+2], rows[len(ARM)+2:]
    for k, z in TEETH.items():                                 # a notch: the ridge is cut in from below, slanted out again
        a, b = at(z), at(z-.35); m = V(np.interp(-z, -zs[len(ARM):], R[len(ARM):, 0]), 0, 0); e = [2*k]+([S.n-1] if k == 0 else [])
        low = [r for r in low if abs(r[0]-z) > .9 and abs(r[0]-z+1.7) > .7]; c = at(z-1.8)
        for i in e: a[i, :2] = m[:2]+(a[i, :2]-m[:2])*1.10; b[i, :2] = m[:2]+(b[i, :2]-m[:2])*.74; c[i, :2] = m[:2]+(c[i, :2]-m[:2])*.90
        low += [(z, a), (z-.35, b), (z-1.8, c)]
    low.sort(key=lambda r: -r[0]); return np.array(A[::-1]+[g for _, g in top[1:]]+[g for _, g in low]+[np.repeat(TIP[None], S.n, 0)])
def arm_b():
    R = np.array(ARM_B); C = R[:, :3]; T = nz(np.gradient(C, axis=0)); G = [ring5(c, t, r, .4, 20) for c, t, r in zip(C, T, R[:, 3])]; e = end(G[-1], C[-1], T[-1], (-.30, .2, .40)); return np.array([np.repeat(C[:1], S.n, 0)]+G[:-1]+e)
def strap(z, lean, solid, lift=0, w=.52, t=.17):
    """a band drawn tight round the wood in a slanted plane. solid: the grids it goes round. It is cut out of their real faces, so it lies on them"""
    from scipy.spatial import ConvexHull
    T = nz(V(*lean, 1)); u = nz(np.cross(V(0, 1, 0), T)); v = np.cross(T, u); R = np.array(TRUNK); c = V(np.interp(-z, -R[:, 2], R[:, 0]), 0, z); P = []
    for g in solid:
        for h in (-w, 0, w):
            for A, B in ((g[:-1], g[1:]), (g[:, :-1], g[:, 1:]), (g[:-1, :-1], g[1:, 1:])):
                da, db = (A-c)@T-h, (B-c)@T-h; k = da*db < 0; q = A[k]+(B[k]-A[k])*(da[k]/(da[k]-db[k]))[:, None]-c; q = q[np.hypot(q@u, q@v) < 5.5]; P += np.stack([q@u, q@v], 1).tolist()
    H = np.array(P); H = H[ConvexHull(H).vertices]; H = np.r_[H, H[:1]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; x = np.linspace(0, s[-1], 25); H = np.stack([np.interp(x, s, H[:, k]) for k in (0, 1)], 1); g = np.roll(H[:-1], -1, 0)-np.roll(H[:-1], 1, 0); N = nz(np.stack([g[:, 1], -g[:, 0]], 1)); N = np.r_[N, N[:1]]; H = H+N*(t+.03+lift)
    C = c+H[:, :1]*u+H[:, 1:]*v; O = N[:, :1]*u+N[:, 1:]*v; pr = [(-.88*w, t), (.88*w, t), (w, 0), (.88*w, -t), (-.88*w, -t), (-w, 0), (-.88*w, t)]; G = np.array([[C[i]+T*x+O[i]*y for x, y in pr] for i in range(25)]); G[-1] = G[0]; return G
def build():
    p = Prop(seed=8); p.add('body', main(), 'wood').add('arm', arm_b(), 'wood')
    W = [p.G[0]['g']]
    for i, z in enumerate((13.5, 12.35, 11.2)): p.add(f'band{i}', strap(z, (.13, .07), W), 'rubber')
    return p
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); p = build(); p.pack().mesh(); p.check()
    json.dump(dict(p=p.p.round(4).ravel().tolist(), n=p.n.round(4).ravel().tolist(), i=p.i.ravel().tolist()), open(out+'/gray.json', 'w'))
