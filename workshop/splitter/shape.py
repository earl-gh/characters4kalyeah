"""The Splitter, third shape: one thick guava crook used like a hand pick. The trunk is the spike, the side branch is the handle.
python3 shape.py OUT writes gray.json. cm, 0 is the middle of the grip, the handle runs along z, the spike points to -x (away from the arm)."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../skill/kalyeah-prop-craft/scripts'))
from propkit import *

class Side:
    """an outline of flat cuts. two points a cut: one on the edge, one in the middle"""
    def __init__(s, cuts, seed, turn, wob=.12, dep=.035):
        g = np.random.default_rng(seed); s.p = np.arange(cuts)*2*np.pi/cuts+g.uniform(-wob, wob, cuts)+turn; s.w = 1+g.uniform(-dep, dep, cuts); E = []
        for i in range(cuts):
            j = (i+1) % cuts; b = s.p[j]+(2*np.pi if j == 0 else 0); t = np.linspace(s.p[i], b, 400); E.append(t[np.argmin(np.abs(s.w[i]/np.cos(t-s.p[i])-s.w[j]/np.cos(t-b)))])
        E = np.array(E+[E[0]+2*np.pi]); s.a = np.concatenate([[E[i], (E[i]+E[i+1])/2] for i in range(cuts)]+[[E[0]+2*np.pi]]); s.n = len(s.a); s.cuts = cuts
    def r(s, flat):
        c = np.cos(s.a[:, None]-s.p); q = np.where(c > .3, s.w/np.maximum(c, .3), 9).min(1); return (1-flat)*(1+.02*np.sin(3*s.a+1))+flat*q*.965
    def ring(s, c, T, rx, ry, flat):
        X = nz(np.cross(V(0, 1, 0), T)); Y = np.cross(T, X); r = s.r(flat); return c+np.outer(r*np.cos(s.a)*rx, X)+np.outer(r*np.sin(s.a)*ry, Y)

def soft(R, step):
    """rows (x, y, z, rx, ry, flat) along a soft line, evenly spaced"""
    R = np.array(R, float); L = line(R[:, :3], .1); k = [np.argmin(((L-q)**2).sum(1)) for q in R[:, :3]]; m = max(int(round(len(L)*.1/step)), 3); u = np.linspace(0, len(L)-1, m+1).round().astype(int)
    T = nz(np.gradient(L, axis=0)); return L[u], T[u], np.stack([np.interp(u, k, R[:, j]) for j in (3, 4, 5)], 1)
def end(G, c, T, cut, b=.25):
    """a slanted cut with a small bevel for the last ring. gives the last ring and the closing rings"""
    w = nz(T+V(*cut)); f = lambda q, h: q+T*(((c+T*h-q)@w)/(T@w))[:, None]; e = f(G, b); m = e.mean(0); return [f(G, 0), m+(e-m)*.90, m+(e-m)*.45, np.repeat(m[None], len(G), 0)]

HANDLE = [(1.15, 0, -7.9, 2.55, 1.72, 1), ( .35, 0, -6.1, 2.12, 1.64, 1), (-.02, 0, -4.2, 1.86, 1.68, 1), (0, 0, -1.6, 1.95, 1.78, 1), (0, 0, 1.4, 1.93, 1.76, 1), (.05, 0, 4.0, 1.82, 1.70, 1), (.45, 0, 6.8, 1.95, 1.80, .9), (1.05, 0, 9.4, 2.35, 2.05, .8), (1.5, 0, 11.6, 2.75, 2.25, .7), (1.95, 0, 13.6, 2.75, 2.2, .7), (2.3, 0, 15.6, 2.2, 1.9, .7)]
TRUNK = [( 7.7, 0, 18.7, 2.62, 2.50, .85), (5.2, 0, 17.0, 2.82, 2.66, .7), (2.2, 0, 15.6, 3.05, 2.82, .65), (-1.2, 0, 14.6, 2.92, 2.72, .65), (-4.4, 0, 13.7, 2.70, 2.52, .75)]
TIP = V(-18.0, 0, 6.6)
HS, TS = Side(8, 3, .39, .07, .03), Side(8, 23, .30)

def handle():
    C, T, P = soft(HANDLE, 1.25); G = [HS.ring(c, t, *q) for c, t, q in zip(C, T, P)]; e = end(G[0], C[0], -T[0], (-.45, .12, 0)); return np.array(e[::-1]+G[1:]+[np.repeat(C[-1:], HS.n, 0)])
def trunk():
    s = TS; C, T, P = soft(TRUNK, 1.5); G = [s.ring(c, t, *q) for c, t, q in zip(C, T, P)]; e = end(G[0], C[0], -T[0], (-.10, .22, .62)); G = e[::-1]+G[1:]
    base = G[-1]; c0, t0 = C[-1], T[-1]; g = np.random.default_rng(5); k = np.repeat(g.uniform(.03, .24, s.cuts), 2); k = np.r_[k, k[0]]; k[:-1:2] = (np.roll(k[1::2], 1)+k[1::2])/2; k[-1] = k[0]
    L = line([c0-t0, c0, V(-8.6, 0, 12.35), V(-12.6, 0, 10.6), V(-15.6, 0, 8.7), TIP], .05); L = L[np.argmin(((L-c0)**2).sum(1)):]; TT = nz(np.gradient(L, axis=0)); at = np.linspace(0, 1, len(L))
    def P_(u, f):                                              # the claw: follows its curve, big flats that run out in the point
        c = np.stack([np.interp(u, at, L[:, j]) for j in range(3)], 1); t = nz(np.stack([np.interp(u, at, TT[:, j]) for j in range(3)], 1)); q = base-c0; x = q[:, 1:2]*V(0, 1, 0); X0 = nz(np.cross(V(0, 1, 0), t0)); X = nz(np.cross(np.broadcast_to(V(0, 1, 0), t.shape), t)); return c+(X*(q@X0)[:, None]*1.0+x)*f[:, None]
    th = lambda u: (1-u)**.74
    G += [P_(k, 1-.10*k/.24), P_(k+.015, (1-.10*k/.24)-.055)]
    for z in (.22, .42, .62, .80, .93): u = k+.015+(1-k-.015)*z; G.append(P_(u, np.minimum(th(u)*1.02, 1-.10*k/.24-.05)))
    G.append(P_(np.full(s.n, .992), np.full(s.n, .02))); return np.array(G+[np.repeat(TIP[None], s.n, 0)])
def strap(S, c, T, rx, ry, flat, w=.5, t=.17):
    q = S.ring(c, T, rx, ry, flat); O = nz(q-c); q = q+O*(t+.03); T = nz(T); pr = [(-.88*w, t), (.88*w, t), (w, 0), (.88*w, -t), (-.88*w, -t), (-w, 0), (-.88*w, t)]; G = np.array([[q[i]+T*x+O[i]*y for x, y in pr] for i in range(S.n)]); G[-1] = G[0]; return G, q, O
def on(S, R, x):
    """place on a soft line, x cm from its start"""
    C, T, P = soft(R, .1); i = min(int(x/.1), len(C)-1); return S, C[i], T[i], *P[i]
def build():
    p = Prop(seed=8); p.add('trunk', trunk(), 'wood').add('handle', handle(), 'wood')
    for i, x in enumerate((10.9, 12.0)): p.add(f'band{i}', strap(*on(TS, TRUNK, x))[0], 'rubber')
    return p
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); p = build(); p.pack().mesh(); p.check()
    json.dump(dict(p=p.p.round(4).ravel().tolist(), n=p.n.round(4).ravel().tolist(), i=p.i.ravel().tolist()), open(out+'/gray.json', 'w'))
