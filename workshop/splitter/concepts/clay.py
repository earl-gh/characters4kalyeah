"""clay: solid shapes for a gray blockout. Everything is a distance field on one grid, so wood grows together without joints.
cm, z up. Not for the game: the clean net comes after the user picks a concept."""
import sys, os, json, base64, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../skill/kalyeah-prop-craft/scripts'))
from propkit import line, nz, V
from scipy.spatial import cKDTree, ConvexHull
from scipy import ndimage as nd
from skimage.measure import marching_cubes
FAR = 4.
class Clay:
    def __init__(s, lo, hi, h=float(os.environ.get('GRID', .2))):
        s.lo, s.h = np.array(lo, float), h; s.n = np.ceil((np.array(hi)-lo)/h).astype(int)+1; s.X = np.stack(np.meshgrid(*[s.lo[k]+h*np.arange(s.n[k]) for k in range(3)], indexing='ij'), -1).astype(np.float32)
    def tube(s, P, R, prof=None, flat=None, up=(0, 1, 0), cut0=None, cut1=None):
        """P points, R radius at each. prof(along cm, angle, r): changes the radius. flat: half width and half thickness in place of a radius. cut0, cut1: slant of a sawn end, None for a point or a hidden end"""
        P = np.array(P, float); L = line(P, .12); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; k = np.maximum.accumulate([np.argmin(((L-q)**2).sum(1)) for q in P]); r = np.interp(np.arange(len(L)), k, R); r = nd.gaussian_filter1d(r, 5, mode='nearest'); T = nz(np.gradient(L, axis=0))
        N = np.zeros_like(L); v = V(*up); v = nz(v-T[0]*(v@T[0]))
        for i in range(len(L)): v = nz(v-T[i]*(v@T[i])); N[i] = v
        B = np.cross(T, N); D = np.full(s.n, FAR, np.float32); m = r.max() if flat is None else max(flat); lo = np.maximum(((L.min(0)-m-FAR-s.lo)/s.h).astype(int), 0); hi = np.minimum(((L.max(0)+m+FAR-s.lo)/s.h).astype(int)+1, s.n); sl = tuple(slice(a_, b_) for a_, b_ in zip(lo, hi)); X = s.X[sl].reshape(-1, 3)
        d, i = cKDTree(L).query(X, distance_upper_bound=m+FAR, workers=-1); ok = np.isfinite(d); X = X[ok].astype(float); i = i[ok]; q = X-L[i]; t = (q*T[i]).sum(1); al = np.clip(a[i]+t, 0, a[-1]); u, w = (q*B[i]).sum(1), (q*N[i]).sum(1); rr = np.interp(al, a, r)
        if flat is None:
            c = np.hypot(u, w); th = np.arctan2(w, u); e = rr if prof is None else rr*prof(al, th, rr); z = c-e
        else: z = np.maximum(np.abs(u)-flat[0], np.abs(w)-flat[1])
        for end, j, sg in ((cut0, 0, -1), (cut1, -1, 1)):
            f = ((X-L[j])*nz(T[j]*sg+(0 if end is None else V(*end)))).sum(1); near = i < 25 if j == 0 else i > len(L)-26
            z = np.where(near, np.maximum(z, f), z) if end is not None else np.where(near & (t*sg > 0), np.sqrt(np.maximum(z, 0)**2+np.maximum(t*sg, 0)**2)+np.minimum(z, 0), z)
        out = np.full(len(ok), FAR, np.float32); out[ok] = np.minimum(z, FAR); D[sl] = out.reshape(D[sl].shape); return D, (L, T, B, N, r, a)
    def hew(s, D, fr, n, deep=.10, long=3.2, seed=1, span=(0, 1), sides=6, turn=0.):
        """flat knife strokes along a tube: every stroke is a plane that takes a shallow slice"""
        L, T, B, N, r, a = fr; g = np.random.default_rng(seed); D = D.copy(); D0 = D.copy()
        for k in range(n):
            f = span[0]+(span[1]-span[0])*(k+g.uniform(0, 1))/n; i = int(f*(len(L)-1)); th = (k*2.39996 if sides == 0 else 2*np.pi*((k*3+k//sides) % sides)/sides)+g.uniform(-.22, .22)+turn*f; d = nz(B[i]*np.cos(th)+N[i]*np.sin(th)+T[i]*g.uniform(-.07, .07)); c = L[i]; w = long*g.uniform(.75, 1.3); m = r[i]+w
            lo = np.clip(((c-m-s.lo)/s.h).astype(int), 0, s.n-1); hi = np.clip(((c+m-s.lo)/s.h).astype(int)+2, 1, s.n); sl = tuple(slice(p, q) for p, q in zip(lo, hi)); q = s.X[sl]-c; pl = q@d-r[i]*(1-deep*g.uniform(.6, 1.35)); al = np.abs(q@T[i])/w; pl = pl-np.maximum(al-.72, 0)*2.2; D[sl] = np.where((np.linalg.norm(q, axis=-1) < m), np.maximum(D[sl], np.minimum(pl, D0[sl]+deep*r[i]*1.5)), D[sl])
        return D
    def plane(s, D, p, n): return np.maximum(D, ((s.X-V(*p))@nz(V(*n))).astype(np.float32))
    def ball(s, p, r):
        r = np.broadcast_to(np.array(r, float), 3); q = (s.X-V(*p))/r; k = np.linalg.norm(q, axis=-1); return np.minimum((k-1)*r.min(), FAR).astype(np.float32)
    def band(s, W, p, n, w=.42, t=.28, reach=8.):
        """rubber drawn tight: the hull of the wood it goes round, in the plane through p. It spans hollows like real rubber"""
        n = nz(V(*n)); u = nz(np.cross(n, V(0, 1, 0) if abs(n[1]) < .8 else V(1, 0, 0))); v = np.cross(n, u); q = s.X-V(*p); h = np.abs(q@n); near = np.linalg.norm(q, axis=-1) < reach; m = near & (h < w) & (W < 0); Q = np.stack([q[m]@u, q[m]@v], 1); H = ConvexHull(Q); k = near & (h < w+1.5); x = np.stack([q[k]@u, q[k]@v], 1); d = (x@H.equations[:, :2].T+H.equations[:, 2]).max(1); f = np.full(s.n, FAR, np.float32); r = .12; a, b = np.maximum(d-t, -d-.35)+r, h[k]-w+r; f[k] = np.minimum(np.maximum(a, b), 0)+np.hypot(np.maximum(a, 0), np.maximum(b, 0))-r; return f
    def noise(s, sc, seed):
        z = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(s.n).astype(np.float32), np.broadcast_to(np.array(sc, float), 3)/s.h, mode='wrap'); return z/z.std()
    def out(s, parts, path, grip=None):
        """parts: (name, field, gray). gray: one number or a field"""
        parts = [(a, nd.gaussian_filter(np.asarray(b, np.float32), .10/s.h), c) for a, b, c in parts]; A = np.minimum.reduce([p[1] for p in parts]); J = []; f = lambda F, P, o=1: nd.map_coordinates(F, ((P-s.lo)/s.h).T, order=o, mode='nearest')
        for name, D, col in parts:
            lb, m = nd.label(D < 0); z = np.bincount(lb.ravel()); D = np.where((lb > 0) & (z[lb] < getattr(s, 'crumb', 400)), .05, D)      # crumbs go
            v, i, _, _ = marching_cubes(np.asarray(D, np.float32), 0, spacing=(s.h,)*3); p = v+s.lo; e = s.h*.8; n = nz(np.stack([f(D, p+e*np.eye(3)[k])-f(D, p-e*np.eye(3)[k]) for k in range(3)], -1)); ao = np.ones(len(p))
            for h, w in ((.5, .30), (1.1, .28), (2.2, .24), (3.6, .18)): ao -= w*np.clip((h-f(A, p+n*h))/h, 0, 1)
            c = (f(col, p, 1) if np.ndim(col) else np.full(len(p), float(col)))*np.clip(ao, .25, 1)
            tri = i[:, ::-1] if ((np.cross(p[i[:, 1]]-p[i[:, 0]], p[i[:, 2]]-p[i[:, 0]])*n[i[:, 0]]).sum() < 0) else i; b = lambda x, t: base64.b64encode(np.ascontiguousarray(x).astype(t).tobytes()).decode(); J.append(dict(name=name, p=b(p, 'f4'), n=b(n, 'f4'), c=b(c, 'f4'), i=b(tri, 'u4')))
        lab, k = nd.label(A < 0); print(path, 'pieces', k, [(int((lab == i).sum()), s.X[lab == i].mean(0).round(1).tolist()) for i in range(1, k+1)] if k > 1 else '', 'low', s.X[A < 0].min(0).round(1), 'high', s.X[A < 0].max(0).round(1)); json.dump(J, open(path, 'w'))
        if grip is not None:
            hd = np.array(json.load(open(os.path.join(os.path.dirname(path), 'hand.json')))['p']).reshape(-1, 3); Z = nz(V(*grip[1])); X = V(*grip[2]); X = nz(X-Z*(X@Z)); P = V(*grip[0])+hd@np.stack([X, np.cross(Z, X), Z]); P = P[P[:, 2] < s.lo[2]+(s.n[2]-1)*s.h]; d = f(A, P); print('  hand: deepest', d.min().round(2), 'cm, points deeper than .1:', (d < -.1).sum(), 'of', len(d))
def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def bark(seed, amp=.035, ridges=3):
    g = np.random.default_rng(seed); K = [(g.integers(1, ridges+1), g.uniform(.15, .6), g.uniform(0, 6.3), g.uniform(.4, 1)) for _ in range(5)]
    return lambda a, th, r: 1+amp*sum(w*np.sin(m*th+f*a+q) for m, f, q, w in K)

def poly(n, twist=.03, ph=0., soft=.8, amp=.03, seed=1):
    """a hewn section: n flat faces that turn slowly, plus a little life"""
    b = bark(seed, amp)
    def f(a, th, r): q = np.mod(th-ph-twist*a, 2*np.pi/n)-np.pi/n; return (1-soft+soft*np.cos(np.pi/n)/np.cos(q)*1.06)*b(a, th, r)
    return f
def flakes(c, W, seed, t=.10, sc=(.55, .55, 1.3), cut=.35):
    """old guava bark comes off in flakes. Returns the wood with the flakes gone and where they are gone"""
    z = np.clip((c.noise(sc, seed)-cut)*5, 0, 1); return W+t*z, z
def splinters(c, base, way, S, seed, twist=0.):
    """S: (angle, distance out, length, radius). A break: long hewn slivers, each with a one-sided point"""
    way = nz(V(*way)); u = nz(np.cross(way, V(0, 1, 0))); v = np.cross(way, u); O = np.full(c.n, FAR, np.float32)
    for k, (az, o, L, r) in enumerate(S):
        a = np.radians(az); d = u*np.cos(a)+v*np.sin(a); b = V(*base); P = [b+d*o*.8-way*2.5, b+d*o, b+d*o*1.04+way*L*.55, b+d*o*(.72 if o > .5 else 0)+way*L]; D, f = c.tube(P, [r, r, r*.72, .04], poly(4, .02, k*1.1, .95, .03, seed+k)); O = np.minimum(O, c.hew(D, f, 7, .22, 5, seed+k, (.25, 1), 4))
    return O
