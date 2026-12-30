"""The Splitter, fourth shape: a guava fork that is pushed into the ground like a shovel. python3 shape.py OUT writes gray.json
cm, z up, 0 is the ledge for the foot. Under it the blade, above it the shaft, on top a fork like the slingshot with a push bar tied across."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../skill/kalyeah-prop-craft/scripts'))
from propkit import *
from scipy.spatial import ConvexHull
from shape_v3 import Side, end

# x, y, z, half width, half thickness, flat (1 = knife cuts, 0 = round branch)
ARM = [(7.0, .1, 36.6, 1.50, 1.45, .9), (6.75, .05, 33.6, 1.56, 1.50, .6), (6.0, 0, 30.4, 1.68, 1.6, .5), (4.4, 0, 27.4, 1.85, 1.75, .5), (2.35, 0, 24.8, 2.25, 1.95, .5)]
SHAFT = [(.75, 0, 21.9, 2.75, 2.10, .5), (.20, 0, 19.0, 2.12, 2.02, .7), (-.08, 0, 16.0, 1.92, 1.88, 1), (-.10, 0, 12.6, 1.95, 1.90, 1), (.05, 0, 9.2, 1.94, 1.90, 1), (.25, 0, 6.0, 2.10, 2.02, .9), (.30, 0, 3.4, 2.40, 2.25, .8), (.30, 0, 1.2, 2.85, 2.45, .8)]
BLADE = [(.35, 0, .15, 5.95, 2.15, 1), (.30, 0, -.40, 6.25, 2.30, 1), (.20, 0, -4.4, 6.10, 2.05, 1), (.10, 0, -9.0, 5.75, 1.75, 1), (.02, 0, -12.3, 5.30, 1.50, 1), (-.45, 0, -13.2, 4.75, 1.42, 1), (-.75, 0, -16.6, 2.85, 1.10, 1), (-.95, 0, -19.8, .95, .55, 1)]
TIP = V(-1.0, 0, -21.2)
SS = Side(8, 14, np.pi/8, .08, .03); BAR_Z, BAR_Y, BAR_R = 33.9, -2.65, 1.52

def main():
    """one body: right arm, shaft, ledge, blade"""
    A = np.array(ARM); C = np.r_[A[:, :3], [SHAFT[0][:3]]]; T = -nz(np.gradient(C, axis=0)); G = []
    for r, t in zip(A, T): G.append(SS.ring(r[:3], -t, *r[3:]))
    e = end(G[0], A[0, :3], T[0], (.40, .22, 0)); G = e[::-1]+G[1:]
    for i, r in enumerate(SHAFT+BLADE): t = V(.62, 0, 1.) if i == 0 else V(.1, 0, 1) if i == 1 else V(0, 0, 1); q = SS.ring(V(*r[:3]), -nz(t), *r[3:]); j = i-len(SHAFT); G.append(q+V(0, 0, 1)*(([.13, .13, .05, 0, .16, .10, .05, 0][j]*(q[:, :1]-r[0])) if j >= 0 else 0))
    return np.array(G+[np.repeat(TIP[None], SS.n, 0)])
ARM_B = [(1.6, 0, 21.9), (-1.3, 0, 24.9), (-3.9, -.05, 27.6), (-5.5, -.05, 30.4), (-6.15, 0, 33.6), (-6.7, .1, 35.8)]
def arm_b():
    S = Side(8, 31, .2, .1, .03); C = np.array(ARM_B); T = nz(np.gradient(C, axis=0)); R = [2.0, 2.05, 1.72, 1.6, 1.5, 1.42]; F = [.5, .5, .5, .5, .6, .9]; G = [S.ring(c, t, r, r*.95, f) for c, t, r, f in zip(C, T, R, F)]
    e = end(G[-1], C[-1], T[-1], (-.55, .1, 0)); return np.array([np.repeat(C[:1], S.n, 0)]+G[:-1]+e)
def bar():
    S = Side(7, 12, .3, .1, .03); x = np.array([-9.6, -6.4, -3.6, 0, 3.6, 6.9, 10.0]); r = [1.50, 1.56, 1.42, 1.50, 1.42, 1.56, 1.46]; C = np.stack([x, BAR_Y+.05*np.sin(x), BAR_Z+.018*x+.10*np.cos(x*.4)], 1); T = nz(np.gradient(C, axis=0)); G = [S.ring(c, V(*t), q, q, 1) for c, t, q in zip(C, T, r)]
    a = end(G[0], C[0], -T[0], (0, .1, .35)); b = end(G[-1], C[-1], T[-1], (0, -.15, .40)); return np.array(a[::-1]+G[1:-1]+b)
def lash(jx, way, lift, w=.50, t=.15):
    """a band drawn tight round bar and arm where they cross: the outline of both in a slanted plane"""
    d = nz(V(way*1., 0, 1.)); z = BAR_Z+.018*jx; a = np.linspace(0, 2*np.pi, 90); ar = 1.58; E = lambda y, r: np.stack([r*1.44*np.cos(a), y+r*np.sin(a)], 1); P = np.r_[E(BAR_Y, BAR_R+.05), E(0, ar)]; H = P[ConvexHull(P).vertices]; H = np.r_[H, H[:1]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; u = np.linspace(0, s[-1], 23); H = np.stack([np.interp(u, s, H[:, k]) for k in (0, 1)], 1); g = np.gradient(np.r_[H[-3:-1], H, H[1:3]], axis=0)[2:-2]; N = nz(np.stack([g[:, 1], -g[:, 0]], 1)); H = H+N*(t+.03+lift)
    C = V(jx, 0, z)+H[:, :1]*d+H[:, 1:]*V(0, 1, 0); O = N[:, :1]*d+N[:, 1:]*V(0, 1, 0); W = nz(np.cross(d, V(0, 1, 0))); pr = [(-.88*w, t), (.88*w, t), (w, 0), (.88*w, -t), (-.88*w, -t), (-w, 0), (-.88*w, t)]; G = np.array([[C[i]+W*x+O[i]*y for x, y in pr] for i in range(23)]); G[-1] = G[0]; return G
def ringband(z, w=.5, t=.16):
    R = np.array(SHAFT); q = [np.interp(-z, -R[:, 2], R[:, k]) for k in (0, 1, 3, 4, 5)]; T = nz(V(.10, .04, 1)); r = SS.ring(V(q[0], q[1], z), T, *q[2:]); O = nz(r-r[:-1].mean(0)); r = r+O*(t+.04); pr = [(-.88*w, t), (.88*w, t), (w, 0), (.88*w, -t), (-.88*w, -t), (-w, 0), (-.88*w, t)]; G = np.array([[r[i]+T*x+O[i]*y for x, y in pr] for i in range(SS.n)]); G[-1] = G[0]; return G
def build():
    p = Prop(seed=8); p.add('body', main(), 'wood').add('arm', arm_b(), 'wood').add('bar', bar(), 'wood')
    for k, x in (('r', 6.75), ('l', -6.2)): p.add(k+'1', lash(x, 1, 0), 'rubber').add(k+'2', lash(x, -1, .32), 'rubber')
    for i, z in enumerate((19.0, 17.9)): p.add(f'band{i}', ringband(z), 'rubber')
    return p
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); p = build(); p.pack().mesh(); p.check()
    json.dump(dict(p=p.p.round(4).ravel().tolist(), n=p.n.round(4).ravel().tolist(), i=p.i.ravel().tolist()), open(out+'/gray.json', 'w'))
