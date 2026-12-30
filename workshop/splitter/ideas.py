"""Three gray ideas for the Splitter, all on the grip line of the slingshot, so the same closed hand holds them.
python3 ideas.py OUT   (cm, z up, the point looks down, 0 is the middle of the grip)"""
import sys, json, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../skill/kalyeah-prop-craft/scripts'))
from propkit import *

def turned(rz, sides=24, cut=None, seed=1, rough=.0):
    """a body turned round z: rz is a list of (radius, z). cut: number of knife flats"""
    R = np.array(rz, float); C = np.stack([0*R[:, 0], 0*R[:, 0], R[:, 1]], 1)
    pr = carved(sides, cut, 1., rng=np.random.default_rng(seed), rough=rough) if cut else ring(sides)
    G = np.array([[(a*r, b*r, z) for a, b in pr] for r, z in R])
    return np.concatenate([np.repeat(C[:1, None], len(pr), 1), G, np.repeat(C[-1:, None], len(pr), 1)])

def smooth(rz, n):
    P = np.array(rz, float); L = line(np.c_[P, 0*P[:, 0]], .1); k = np.linspace(0, len(L)-1, n).round().astype(int); return L[k, :2]

def stake():
    p = Prop(seed=4); rng = np.random.default_rng(6)
    C = line([(1.0, 0, 8.4), (.25, 0, 4), (0, 0, 0), (0, 0, -4), (.5, 0, -8), (.7, .1, -13), (.1, 0, -18), (-.2, 0, -23)], .8)
    r = np.interp(-C[:, 2], [-8.4, -8, 0, 4, 6.5, 8.5, 11, 13, 18, 22, 23], [1.3, 1.42, 1.2, 1.3, 1.75, 2.0, 1.75, 1.6, 1.0, .35, .06])
    p.add('branch', sweep(C, ring(16), scale=r))
    T = line([(.4, 0, -9.2), (-1.6, -.2, -8.6), (-3.6, -.5, -7.2), (-5.2, -.7, -5.2)], .6)
    p.add('twig', sweep(T, ring(12), scale=np.interp(np.linspace(0, 1, len(T)), [0, .3, 1], [1.5, 1.05, .85])))
    p.add('wind', coil(C, 1.75, 1.75, 3.1, .7, ra=.38, rb=.2, at=.665, wob=.02), 'rubber')
    return p

def trumpo():
    p = Prop(seed=5)
    p.add('peg', turned([(1.0, 6.0), (1.55, 5.75), (1.75, 5.2), (1.55, 4.6), (1.2, 3.9), (1.18, 2), (1.2, -2), (1.35, -3.6), (1.5, -4.6)], 16, 8, 3, .02))
    p.add('body', turned([(1.6, -3.9), (3.2, -4.1), (4.35, -4.8), (4.95, -6.0), (5.0, -7.2), (4.75, -8.4), (4.2, -9.8), (3.4, -11.3), (2.5, -12.7), (1.75, -13.7), (1.35, -14.1)], 24, 14, 8, .012))
    p.add('nail', turned([(1.15, -13.4), (1.2, -14.3), (.95, -14.9), (.85, -17), (.62, -20), (.1, -23)], 12, 4, 2))
    h = np.linspace(0, 4*2*np.pi, 4*18+1); z = -8.7-h/2/np.pi*.95
    rad = np.interp(-z, [7.2, 8.4, 9.8, 11.3, 12.7, 13.7], [5.0, 4.75, 4.2, 3.4, 2.5, 1.75])+.12
    p.add('string', sweep(np.stack([rad*np.cos(h), rad*np.sin(h), z], 1), ring(6, .32), out=(0, 0, 1)), 'cord')
    return p

def thorn():
    p = Prop(seed=6); rng = np.random.default_rng(9)
    C = line([(.2, 0, 6.4), (0, 0, 3), (0, 0, -3), (0, 0, -6.6)], .8)
    p.add('handle', sweep(C, carved(16, 8, 1., rng=rng, rough=.03), scale=np.interp(-C[:, 2], [-6.4, -5.8, 0, 3, 6.6], [1.25, 1.45, 1.2, 1.3, 1.9])))
    for m in (1, -1):                      # the fork of a branch, upside down, holds the thorn like the slingshot holds its bands
        F = line([(.3*m, 0, -4.8), (1.9*m, 0, -6.6), (3.9*m, 0, -8.6), (4.5*m, 0, -11), (4.0*m, 0, -13.6)], .7)
        p.add('arm', sweep(F, carved(14, 7, 1., rng=rng, rough=.03), scale=np.interp(np.linspace(0, 1, len(F)), [0, .4, .9, 1], [1.3, 1.25, 1.05, .85])))
    H = line([(0, 0, -7.4), (0, 0, -10), (.1, 0, -13), (.4, 0, -17), (0, 0, -21), (-1.5, 0, -24.6)], .7)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; s /= s[-1]
    k = 1 + .05*np.maximum(np.sin(s*42), 0)*(s < .55)
    p.add('thorn', sweep(H, ring(18), scale=k*np.interp(s, [0, .04, .12, .25, .45, .7, .9, 1], [1.2, 2.2, 3.05, 3.1, 2.3, 1.25, .5, .05])))
    h = np.linspace(0, 2.6*2*np.pi, 60); f = lambda v, q: np.sign(v)*np.abs(v)**q
    W = np.stack([5.25*f(np.cos(h), .8), 3.3*f(np.sin(h), .8), -10.6-.85*h/2/np.pi], 1)
    p.add('lash', band(W, .42, .17, nz(W*V(1, 1, 0))), 'rubber')
    return p

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for f in (stake, trumpo, thorn):
        p = f(); p.pack().mesh()
        json.dump(dict(p=p.p.round(4).ravel().tolist(), n=p.n.round(4).ravel().tolist(), i=p.i.ravel().tolist()), open(f'{out}/{f.__name__}.json', 'w'))
        print(f.__name__, (p.p.max(0)-p.p.min(0)).round(1), len(p.i))
