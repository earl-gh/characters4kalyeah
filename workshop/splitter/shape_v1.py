"""The Splitter: a thick guava branch, cut to a point with a knife. python3 shape.py OUT writes gray.json
cm, z up, the point looks down, 0 is the middle of the grip. The branch is half again as thick as the handle of the slingshot (2.4 to 2.6)."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../skill/kalyeah-prop-craft/scripts'))
from propkit import *

TIP, TOP = -25.5, 8.6
# height, middle x, middle y, radius. Crooked, but straight through the grip (4 to -4)
AXIS = np.array([(-26, -.5, .1, 2.2), (-21, -.1, .1, 2.3), (-16, .35, .1, 2.38), (-12, .5, .05, 2.42), (-8.6, .35, 0, 2.55), (-5.6, .06, 0, 2.12), (-3.6, 0, 0, 1.92), (0, 0, 0, 1.88), (3.6, .02, 0, 1.9), (6, .3, .05, 2.02), (9, .95, .15, 2.1)])
NODES = [(-5.2, .10, .5), (5.6, .13, .55)]                     # swellings where leaves grew
rng = np.random.default_rng(11)
_L = line(AXIS[:, [1, 2, 0]], .1); _R = line(np.c_[AXIS[:, 3], AXIS[:, 3]*0, AXIS[:, 0]], .1)
mid = lambda z: np.stack([np.interp(z, _L[:, 2], _L[:, 0]), np.interp(z, _L[:, 2], _L[:, 1]), z], -1)
_K = rng.normal(size=(7, 2)); _F = rng.uniform(0, 6.28, 7)
TW = dict(z=-9.3, a=np.radians(196))                           # the side twig: height and direction
def bark(z, a):
    r = np.interp(z, _R[:, 2], _R[:, 0]); r = r + sum(h*np.exp(-((z-n)/w)**2) for n, h, w in NODES)
    k = np.stack([np.cos(a)*1.2, z*.35], -1)@_K.T; r = r*(1+.022*np.cos(k*1.3+_F+np.sin(a)[..., None]).mean(-1)*2)
    d = (a-TW['a']+np.pi) % (2*np.pi)-np.pi; return r+.50*np.exp(-((z-TW['z']-.3)/1.5)**2-(d/.62)**2)
# knife cuts: nine flats that run to the tip, none like the other
NF = 9; PH = np.linspace(0, 2*np.pi, NF, endpoint=False)+rng.uniform(-.13, .13, NF)+.2; SL = 1+rng.uniform(-.09, .09, NF)
def flat(z):
    h = z-TIP; return np.minimum(.30*h+.10, .172*(h-5.2)+.30*5.2+.10)
def carve(z, a):
    c = np.cos(a[..., None]-PH); return (np.where(c > .2, SL/np.maximum(c, .2), 9)).min(-1)*flat(z)
def columns():
    E = []
    for i in range(NF):
        j = (i+1) % NF; b = PH[j]+(2*np.pi if j == 0 else 0); t = np.linspace(PH[i], b, 400); E.append(t[np.argmin(np.abs(SL[i]/np.cos(t-PH[i])-SL[j]/np.cos(t-b)))])
    E = np.array(E+[E[0]+2*np.pi]); return np.concatenate([[E[i], (E[i]+E[i+1])/2] for i in range(NF)]+[[E[0]+2*np.pi]])
def at(z, r, a):
    return mid(z)+np.stack([r*np.cos(a), r*np.sin(a), 0*a], -1)
def branch():
    A = columns(); n = len(A); run = np.zeros(n)
    for k, a in enumerate(A):                                  # where each flat runs out into the bark
        z = np.linspace(TIP, -8, 1500); run[k] = z[np.argmax(carve(z, a+0*z) > bark(z, a+0*z)-.11)]
    G = [np.repeat(mid(np.array([TIP]))+V(0, 0, -.06), n, 0)]
    for t in (0, .10, .30, .52, .76): z = TIP+t*(run-TIP) if t else np.full(n, TIP); G.append(at(z, carve(z, A), A))
    G.append(at(run, carve(run, A), A)); G.append(at(run+.10, bark(run+.10, A), A))
    zs = np.array([-13.4, -11.9, -10.9, -9.9, -8.9, -7.9, -6.7, -5.7, -5.2, -4.6, -3.2, -1.4, .5, 2.4, 4.1, 5.0, 5.6, 6.3, 7.4])
    low = run+.10
    for z in zs: G.append(at(np.maximum(z+0*A, low+.25), bark(z+0*A, A), A))
    slant = lambda q: V(0, 0, 1)[None]*((q[:, 0]-.9)*-.16+(q[:, 1])*.10)[:, None]     # one strong cut that is not level
    for dz, k in ((-.16, 1.), (0, .92), (0, .5)): z = np.full(n, TOP+dz); q = at(z, bark(z, A)*k, A); G.append(q+slant(q))
    c = mid(np.array([TOP])); G.append(np.repeat(c+slant(c), n, 0)); return np.array(G), run
def twig():
    a, z = TW['a'], TW['z']; o = V(np.cos(a), np.sin(a), 0); C0 = mid(np.array([z]))[0]
    C = line([C0+o*1.5+V(0, 0, -.25), C0+o*2.9+V(0, 0, .35), C0+o*4.4+V(0, 0, 1.35), C0+o*5.5+V(0, 0, 2.5)], .68); s = np.linspace(0, 1, len(C))
    T, B, N = frames(C, V(0, 0, 1)); pr = ring(12); sc = np.interp(s, [0, .25, .5, .72, .8, 1], [1.75, 1.42, 1.14, 1.10, 1.17, 1.05]); G = sweep(C, pr, V(0, 0, 1), sc, cap=False)
    e = C[-1]+T[-1]*.12; f = np.array([e+(B[-1]*x+N[-1]*y)*1.05*k+T[-1]*.12*x for k in (.9, .45) for x, y in pr]).reshape(2, -1, 3); return np.concatenate([np.repeat(C[:1, None], 13, 1), G, f, np.repeat(e[None, None], 13, 1)])
def loop(z, w, t, lean):
    a = np.linspace(0, 2*np.pi, 25); h = z+lean*np.cos(a-1.); r = bark(h, a)+t+.02; C = at(h, r, a); out = nz(np.stack([np.cos(a), np.sin(a), 0*a], -1)); T = np.stack([-np.sin(a), np.cos(a), 0*a], -1); T = nz(T); up = np.cross(out, T)
    pr = [(-.9*w, t), (0, 1.15*t), (.9*w, t), (w, 0), (.9*w, -t), (-.9*w, -t), (-w, 0), (-.9*w, t)]
    G = np.array([[C[i]+up[i]*x+out[i]*y for x, y in pr] for i in range(25)]); G[-1] = G[0]; return G
def build():
    p = Prop(seed=8); b, run = branch(); print('cuts run out at', run.min().round(1), 'to', run.max().round(1)); p.add('branch', b, 'wood').add('twig', twig(), 'wood')
    for i, z in enumerate((-11.55, -12.42, -13.29)): p.add(f'band{i}', loop(z, .42, .15, .12), 'rubber')
    a = np.radians(-62); o = V(np.cos(a), np.sin(a), 0); u = V(-np.sin(a), np.cos(a), 0); k = at(np.array([-12.42]), bark(np.array([-12.42]), np.array([a]))+.46, np.array([a]))[0]
    p.add('knot', knot(k, u, V(0, 0, 1), o, (.52, .62, .34)), 'rubber').add('tail1', tail(k, u*.75+V(0, 0, -.8), o, 1.9, .30, .10, .05), 'rubber').add('tail2', tail(k, -u*.85+V(0, 0, -.6), o, 1.6, .30, .10, .05), 'rubber'); return p
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); p = build(); p.pack().mesh(); p.check()
    json.dump(dict(p=p.p.round(4).ravel().tolist(), n=p.n.round(4).ravel().tolist(), i=p.i.ravel().tolist()), open(out+'/gray.json', 'w'))
