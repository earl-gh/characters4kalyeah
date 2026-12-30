"""The Splitter, sixth shape: one thick crooked guava branch with a single grip. The branch bends back over the top,
so one fist sits right above the point and punches the twisted spike deep into the ground.
python3 shape.py OUT writes gray.json. cm, z up, 0 is the ground when it is planted."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../skill/kalyeah-prop-craft/scripts'))
from propkit import *
from shape_v3 import Side, end

# x, y, z, radius, flat (0 round branch, 1 cut with ridges), turn of the ridges in degrees
ARM = [(-8.3, 0, 25.9, 2.30, 1, 0), (-6.3, 0, 25.4, 2.02, .8, 0), (-3.6, .05, 24.9, 1.86, .5, 0), (-.8, .05, 24.6, 1.90, .45, 0), (2.0, 0, 24.3, 1.90, .5, 0), (4.6, 0, 24.1, 2.25, .8, 0), (6.9, 0, 21.7, 2.60, .9, 0), (6.2, 0, 18.9, 2.55, .8, 0), (4.7, 0, 16.0, 2.85, .7, 0)]
TRUNK = [(2.9, 0, 13.4, 3.25, .6, 3), (1.45, 0, 11.4, 3.50, .3, 8), (.60, 0, 9.4, 3.58, .3, 16), (.20, 0, 7.2, 3.74, .85, 28), (.05, 0, 4.6, 3.78, 1, 42), (.03, 0, 1.8, 3.66, 1, 57), (.08, 0, -1.2, 3.46, 1, 73), (.12, 0, -4.2, 3.18, 1, 90), (.12, 0, -7.0, 2.86, 1, 106), (.05, 0, -10.0, 2.44, 1, 123), (-.05, 0, -13.0, 1.95, 1, 140), (-.18, 0, -16.0, 1.40, 1, 157), (-.30, 0, -18.8, .80, 1, 172), (-.36, 0, -20.6, .34, 1, 180)]
TIP = V(-.4, 0, -21.6)
TEETH = {2: 3.0, 0: -2.6, 3: -7.2, 1: -10.9}                   # ridge: height of a notch. They hold the spike in the ground
S = Side(5, 6, .3, .10, .04)
def ring5(c, t, r, flat, turn, wide=1.):
    a = S.a; c5 = np.cos(a[:, None]-S.p); q = np.where(c5 > .3, S.w/np.maximum(c5, .3), 9).min(1)*.90; q[1::2] *= .93; k = ((1-flat)*(1+.03*np.sin(3*a+1))+flat*q)*r; T = nz(t); X = nz(np.cross(V(0, 1, 0), T)); Y = np.cross(T, X); b = a+np.radians(turn); return c+np.outer(k*np.cos(b)*wide, X)+np.outer(k*np.sin(b), Y)
def main():
    R = np.array(ARM+TRUNK); zs = R[:, 2]; D = nz(np.diff(R[:, :3], axis=0)); D = np.r_[D[:1], D, D[-1:]]; T = nz(D[1:]+D[:-1]); W = 1/np.sqrt((1+(D[1:]*D[:-1]).sum(1))/2); T[len(ARM)+3:] = V(0, 0, -1); W[len(ARM)+3:] = 1      # a corner is a clean mitre, so the wood keeps its thickness
    G = [(None, ring5(r[:3], -t, *r[3:], w)) for r, t, w in zip(R, T, W)]; q = [g for _, g in G]
    A = end(q[0], R[0, :3], -T[0], (.25, .25, .55)); rows = [(zs[i], q[i]) for i in range(len(R))]
    at = lambda z: ring5(V(*[np.interp(-z, -zs[len(ARM):], R[len(ARM):, j]) for j in range(3)]), V(0, 0, 1), *[np.interp(-z, -zs[len(ARM):], R[len(ARM):, j]) for j in (3, 4, 5)])
    top, low = rows[:len(ARM)+3], rows[len(ARM)+3:]
    for k, z in TEETH.items():                                 # a notch: the ridge is cut in from below, slanted out again
        a, b = at(z), at(z-.35); m = V(np.interp(-z, -zs[len(ARM):], R[len(ARM):, 0]), 0, 0); e = [2*k]+([S.n-1] if k == 0 else [])
        low = [r for r in low if abs(r[0]-z) > .9 and abs(r[0]-z+1.7) > .7]; c = at(z-1.8)
        for i in e: a[i, :2] = m[:2]+(a[i, :2]-m[:2])*1.10; b[i, :2] = m[:2]+(b[i, :2]-m[:2])*.74; c[i, :2] = m[:2]+(c[i, :2]-m[:2])*.90
        low += [(z, a), (z-.35, b), (z-1.8, c)]
    low.sort(key=lambda r: -r[0]); return np.array(A[::-1]+[g for _, g in top[1:]]+[g for _, g in low]+[np.repeat(TIP[None], S.n, 0)])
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
    p = Prop(seed=8); p.add('body', main(), 'wood')
    W = [p.G[0]['g']]
    for i, z in enumerate((10.9, 9.8, 8.7)): p.add(f'band{i}', strap(z, (-.16, .07), W), 'rubber')
    return p
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); p = build(); p.pack().mesh(); p.check()
    json.dump(dict(p=p.p.round(4).ravel().tolist(), n=p.n.round(4).ravel().tolist(), i=p.i.ravel().tolist()), open(out+'/gray.json', 'w'))
