"""Concepts that change shape, so that the object itself shows what is going on. python3 states.py OUT [a b c]
a the bamboo pole that opens, b banana heart, c street umbrella. Four states each: 0 carried, 1 planted, 2 time runs out, 3 being pulled.
What the study gave: closed and small when carried, open when it works, the open part closes step by step when somebody takes it out, and there is a stop half way.
Fine meshes with a color on every point, only for pictures. cm, z up, 0 is the ground."""
import sys, json, base64, numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as nd
V = lambda *a: np.array(a, float); PI = np.pi
nz = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
sm = lambda x, a=0., b=1.: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(x, float)-a)/(b-a), 0, 1))
mix = lambda a, b, t: np.asarray(a, float)+(np.asarray(b, float)-np.asarray(a, float))*np.asarray(t)[..., None]
def noise(shape, sc, seed): z = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), sc, mode='wrap'); return z/z.std()
class Model:
    def __init__(s): s.P, s.N, s.C, s.I, s.k = [], [], [], [], 0
    def raw(s, P, N, C, I): s.P.append(P); s.N.append(N); s.C.append(np.clip(C, 0, 255)); s.I.append(I+s.k); s.k += len(P)
    def grid(s, P, C, wrap=True, flip=None):
        """n rows of k points. wrap: every row is a closed ring"""
        n, k = P.shape[:2]; du = np.gradient(P, axis=0); dv = (np.roll(P, -1, 1)-np.roll(P, 1, 1)) if wrap else np.gradient(P, axis=1); N = nz(np.cross(dv, du)); a = np.arange(n*k).reshape(n, k); b = np.roll(a, -1, 1) if wrap else a[:, 1:]; a = a if wrap else a[:, :-1]; q = [a[:-1], b[:-1], b[1:], a[1:]]; I = np.concatenate([np.stack([q[0], q[1], q[2]], -1).reshape(-1, 3), np.stack([q[0], q[2], q[3]], -1).reshape(-1, 3)])
        if flip is None: c = P.mean(1, keepdims=True); flip = ((P-c)*N).sum() < 0
        if flip: N = -N; I = I[:, ::-1]
        s.raw(P.reshape(-1, 3), N.reshape(-1, 3), np.broadcast_to(C, P.shape).reshape(-1, 3).astype(float), I)
    def cap(s, R, way, col):
        """a flat end. col(f, angle) with f from 0 in the middle to 1 at the edge"""
        f = np.linspace(1, 0.02, 12)[:, None, None]; c = R.mean(0); P = c+(R-c)*f; k = len(R); th = np.arange(k)/k*2*PI; C = col(np.broadcast_to(f[..., 0], (12, k)), np.broadcast_to(th, (12, k))); m = s.k; s.grid(P, C, True, False); N = np.broadcast_to(nz(V(*way)), (12*k, 3)); s.N[-1] = N; I = s.I[-1]; p = P.reshape(-1, 3); t = I-m
        if (np.cross(p[t[:, 1]]-p[t[:, 0]], p[t[:, 2]]-p[t[:, 0]])@nz(V(*way))).sum() < 0: s.I[-1] = I[:, ::-1]
    def sweep(s, L, sec, col, up=(0, 0, 1), caps=(None, None)):
        """sec (n, k, 2): the outline at every point of the way L"""
        L = np.asarray(L, float); T = nz(np.gradient(L, axis=0)); A = np.zeros_like(L); v = V(*up); v = v if abs(nz(v)@T[0]) < .95 else V(0, 1, .1)
        for i in range(len(L)): v = nz(v-T[i]*(v@T[i])); A[i] = v
        B = np.cross(T, A); P = L[:, None]+A[:, None]*sec[..., :1]+B[:, None]*sec[..., 1:]; s.grid(P, col)
        for e, i, sg in ((caps[0], 0, -1), (caps[1], -1, 1)):
            if e is not None: s.cap(P[i], T[i]*sg, e)
        return P
    def shell(s, P, t, cf, cb):
        """a sheet with thickness t: front color cf, back color cb, closed at every edge"""
        N = nz(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))); t = np.broadcast_to(np.asarray(t, float), P.shape[:2])[..., None]; F, B = P+N*t/2, P-N*t/2; cf, cb = np.broadcast_to(cf, P.shape), np.broadcast_to(cb, P.shape)
        s.grid(F, cf, False, True); f = nz(np.cross(np.gradient(F, axis=1), np.gradient(F, axis=0)))
        if (s.N[-1].reshape(P.shape)*N).sum() < 0: s.N[-1] = -s.N[-1]; s.I[-1] = s.I[-1][:, ::-1]
        s.grid(B, cb, False, False)
        if (s.N[-1].reshape(P.shape)*N).sum() > 0: s.N[-1] = -s.N[-1]; s.I[-1] = s.I[-1][:, ::-1]
        ring = lambda X: np.concatenate([X[0], X[1:, -1], X[-1, ::-1][1:], X[1:-1, 0][::-1]]); a, b, c = ring(F), ring(B), ring((cf+cb)/2.); s.grid(np.stack([a, (a+b)/2+nz((a+b)/2-P.mean((0, 1)))*.02, b]), np.stack([c]*3), True)
    def save(s, path, meta):
        P, N, C, I = np.concatenate(s.P), np.concatenate(s.N), np.concatenate(s.C), np.concatenate(s.I); K = cKDTree(P); ao = np.ones(len(P))
        for h, w in ((.7, .34), (1.6, .30), (3.4, .26), (6., .16)): d, _ = K.query(P+N*h, workers=-1); ao -= w*np.clip((h-d)/h, 0, 1)
        C = C*(.22+.78*np.clip(ao, 0, 1))[:, None]; b = lambda x, t: base64.b64encode(np.ascontiguousarray(x).astype(t).tobytes()).decode(); json.dump(dict(p=b(P, 'f4'), n=b(N, 'f4'), c=b(C/255, 'f4'), i=b(I, 'u4'), **meta), open(path, 'w')); print(path, len(P), 'points', P.min(0).round(1), P.max(0).round(1))
def rnd(n, r, r2=None): th = np.arange(n)/n*2*PI; return np.stack([r*np.cos(th), (r if r2 is None else r2)*np.sin(th)], -1)
RUB = (66, 66, 71)
def curve(K, n=40):
    from scipy.interpolate import CubicSpline
    K = np.array(K, float); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; return CubicSpline(a, K)(np.linspace(0, a[-1], n))
def hoop(m, z, R, a, b, col, tilt=(0, 0), n=110, k=14, wob=0., sq=.55, c=(0, 0)):
    """a band round the pole: a wide, b thick"""
    th = np.arange(n+1)/n*2*PI; L = np.stack([c[0]+R*np.cos(th), c[1]+R*np.sin(th), z+tilt[0]*np.cos(th)+tilt[1]*np.sin(th)], -1); q = np.arange(k)/k*2*PI; f = lambda x: np.sign(x)*np.abs(x)**sq; w = 1+wob*np.sin(th*7+z*3)+wob*np.sin(th*4+z); S = np.stack([np.outer(w, a*f(np.cos(q))), np.outer(w, b*f(np.sin(q)))], -1); T = nz(np.gradient(L, axis=0)); up = V(0, 0, 1); o = nz(np.stack([np.cos(th), np.sin(th), 0*th], -1)); P = L[:, None]+up*S[..., :1]+o[:, None]*S[..., 1:]; e = np.abs(np.sin(q))[None]; C = np.broadcast_to(V(*col), (n+1, k, 3))*(.86+.22*np.abs(np.cos(q))[None, :, None])*(1+.05*noise((n+1, k), (5, .8), int(z*10) % 97+3))[..., None]; m.grid(P, C)
def grip(m, R, z0, z1, step=.86, seed=0):
    g = np.random.default_rng(seed)
    for i, z in enumerate(np.arange(z0, z1, step)): hoop(m, z, R(z)+.16+.05*(i % 2), .50, .24, RUB, (g.uniform(-.12, .12), g.uniform(-.12, .12)), wob=.05)
    knot(m, V(0, -R(z1)-.42, z1-1.2), RUB)
def knot(m, p, col, L=2.6, w=.42):
    th = np.linspace(0, PI, 14)[:, None]; ph = np.arange(18)/18*2*PI; q = np.stack([np.sin(th)*np.cos(ph)*.72, np.sin(th)*np.sin(ph)*.55, np.broadcast_to(np.cos(th)*.60, (14, 18))], -1); m.grid(p+q, V(*col)*(1+.16*np.sin(ph*2+th*4))[..., None])
    for sg, dz in ((1, -.55), (-1, -1.0)): K = curve([p, p+V(sg*L*.45, -.35, dz*.5), p+V(sg*L*.85, -.15, dz*1.6), p+V(sg*L, -.3, dz*2.5)], 24); strip(m, K, w, .14, col, up=(0, -1, .3))
def strip(m, K, w, t, col, up=(0, 0, 1), fade=None):
    T = nz(np.gradient(K, axis=0)); u = nz(V(*up)-T*(T@V(*up))[:, None]); s = np.cross(T, u); q = np.linspace(-1, 1, 7); w = np.broadcast_to(w, len(K)); P = K[:, None]+s[:, None]*(q[None, :, None]*w[:, None, None]); C = np.broadcast_to(V(*col), P.shape)*(1-.16*np.abs(q)**4)[None, :, None]*(1+.05*noise(P.shape[:2], (4, 1), 5))[..., None]; m.shell(P, t, C, C*.86)
def rope(m, K, r, col, turns=3.2, k=15):
    K = np.asarray(K, float); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]; q = np.arange(k)/k*2*PI; w = np.cos(3*(q[None]-a[:, None]*turns/r*.28)); S = rnd(k, 1.)[None]*(r*(1+.17*w))[..., None]; m.sweep(K, S, V(*col)*(.86+.18*w)[..., None])
def petal(m, az, r, z, half, op, wall, cf, cb, nq=22, curl=0., base=0., rim=0.):
    """one piece of a closed round body, cut along the grain, that can bend outward. r, z: the outline of the closed body from the root to the tip. half: half width as an angle. op: how much every place is bent out (rad)"""
    d = np.hypot(np.gradient(r), np.gradient(z)); f0 = np.arctan2(np.gradient(r), np.gradient(z)); f = f0+op; rr = r[0]+np.r_[0, np.cumsum((np.sin(f)*d)[:-1])]+base; zz = z[0]+np.r_[0, np.cumsum((np.cos(f)*d)[:-1])]; o = V(np.cos(az), np.sin(az), 0); s = V(-np.sin(az), np.cos(az), 0); up = V(0, 0, 1); N = o*np.cos(f)[:, None]-up*np.sin(f)[:, None]; L = o*rr[:, None]+up*zz[:, None]; q = np.linspace(-1, 1, nq); be = half[:, None]*q[None]; R = np.maximum(r, .25)[:, None]*(1+rim*q[None]**2*sm(op, .2, 1.4)[:, None]); P = L[:, None]+s*(R*np.sin(be))[..., None]+N[:, None]*(R*(np.cos(be)-1))[..., None]; wl = np.broadcast_to(np.asarray(wall, float), P.shape[:2]); m.shell(P-N[:, None]*wl[..., None]/2, wl, cf, cb); return L, N, f
def leaf(m, p, way, L, w, col, droop=.5, up=(0, 0, 1)):
    d = nz(V(*way)); t = np.linspace(0, 1, 40); K = V(*p)+d*(t*L)[:, None]+V(0, 0, -1)*(droop*L*t**2*.6)[:, None]; T = nz(np.gradient(K, axis=0)); s = nz(np.cross(T, V(*up))); n = np.cross(s, T); q = np.linspace(-1, 1, 15); W = w*np.sin(PI*np.clip(t, .015, .995)**.62)**.9; P = K[:, None]+s[:, None]*(q[None, :, None]*W[:, None, None])+n[:, None]*(.28*np.abs(q)[None, :, None]*W[:, None, None]); v = np.exp(-(q/.10)**2)[None]; vn = .5+.5*np.cos(38*(t[:, None]-.18*np.abs(q)[None])); C = V(*col)*(.92+.16*(np.abs(q)[None] > .5)*0+.10*vn**6)[..., None]; C = mix(C, (196, 206, 128), .75*v*np.ones_like(vn)); C = mix(C, (176, 150, 84), .7*sm(t, .86, 1)[:, None]*np.ones((1, 15))); m.shell(P, .10, C, C*.84)
# ---------------------------------------------------------------- a
def bamboo(k):
    """a plain bamboo pole, split into six strips. A ring of rattan holds them shut. When you push the pole in, the ring drops and the bamboo springs open. To take it out you must slide the ring up again. There is a joint half way where the ring rests"""
    m = Model(); nodes = [-7.5, 2.2, 15.2, 30.6, 43.2]; top = 48.5; z0 = 15.8; R0 = lambda z: np.interp(z, [-14, 0, 16, 32, 50], [2.62, 2.55, 2.42, 2.3, 2.2])
    def R(z):
        z = np.asarray(z, float); r = R0(z)+0.
        for a in nodes: d = z-a; r = r+.26*np.exp(-(d/.22)**2)+.16*np.exp(-((d-.55)/.45)**2)-.10*np.exp(-((d+.5)/.28)**2)
        return r
    def skin(z, th, seed=1, dry=0.):
        n, q = z.shape; g = noise((n, q), (26, .7), seed); b = noise((n, q), (9, 3.2), seed+7); C = mix((150, 166, 84), (186, 178, 98), sm(b, -.6, 1.3)); C = mix(C, (112, 138, 66), .55*sm(g, .4, 1.6)); C = mix(C, (206, 196, 122), .5*sm(-g, .7, 1.9))
        for a in nodes: d = z-a; C = mix(C, (214, 208, 158), .85*np.exp(-((d+.75)/.38)**2)); C = mix(C, (96, 86, 48), .9*np.exp(-(d/.13)**2)); C = mix(C, (122, 112, 60), .5*np.exp(-((d-1.1)/.30)**2))
        sp = noise((n, q), (1.6, .8), seed+20); C = mix(C, (110, 92, 52), .55*sm(sp, 2.0, 2.5)); return mix(C, (118, 92, 66), .62*sm(-z+.6*b, -1.5, 9))
    z = np.unique(np.r_[np.linspace(-14, z0+.9, 330)]); K = 72; th = np.arange(K)/K*2*PI; rr = R(z); rr = rr*np.where(z < -13.4, .93+.07*np.sqrt(np.clip((z+14)/.6, 0, 1)), 1); P = np.stack([rr[:, None]*np.cos(th), rr[:, None]*np.sin(th), np.broadcast_to(z[:, None], (len(z), K))], -1); m.grid(P, skin(P[..., 2], th)); m.cap(P[0], (0, 0, -1), lambda f, a: mix((150, 122, 82), (196, 168, 112), sm(f, .55, .8))*(1+.08*np.sin(f*40))[..., None]); m.cap(P[-1], (0, 0, 1), lambda f, a: mix((92, 70, 48), (150, 122, 82), f))
    ring = [44.6, 18.6, 18.3, 31.9][k]; NS = 6; n = 230; g = np.random.default_rng(5)
    for i in range(NS):
        az = 2*PI*i/NS+.2; tz = top+g.uniform(-1.3, 1.0); zz = np.linspace(z0, tz, n); s = (zz-ring)
        if k == 0: op = .16*sm(s, 0, 4)
        elif k == 1: op = (.62+g.uniform(-.09, .09))*sm(s, 0, 9)+.30*sm(s, 8, 30)
        elif k == 2: op = (1.02+g.uniform(-.13, .13))*sm(s, 0, 8)+(1.05+g.uniform(-.15, .25))*sm(s, 7, 31)
        else: op = (.55+g.uniform(-.06, .06))*sm(s, 0, 7)+.42*sm(s, 5, 18)
        r = R(zz); tip = sm(tz-zz, 0, 1.6); half = (PI/NS-.05)*np.sqrt(np.clip(1-(1-np.clip((tz-zz)/1.5, 0, 1))**2, .02, 1)); nq = 30; q = np.linspace(-1, 1, nq); Z = np.broadcast_to(zz[:, None], (n, nq)); wall = .58+.35*sum(np.exp(-((zz-a)/.24)**2) for a in nodes); wall = np.broadcast_to(wall[:, None], (n, nq))
        cf = skin(Z, None, 30+i); e = np.abs(q)[None]; w1 = noise((n, nq), (7, 1.1), 60+i); cf = mix(cf, (220, 204, 148), .75*sm(e+.05*w1, .86, .97))
        gr = noise((n, nq), (30, .55), 80+i); pale = mix((224, 206, 152), (196, 166, 108), sm(gr, -.3, 1.6)); pu = mix((132, 84, 168), (164, 112, 196), sm(gr, -.8, 1.4)); pu = mix(pu, (104, 62, 140), .6*sm(noise((n, nq), (14, 2.2), 90+i), .5, 1.6)); worn = sm(1.5+.45*w1+.28*gr-1.6*sm(e, .72, 1.0)-1.2*np.exp(-((Z-tz)/1.3)**2), .15, .45)*sm(Z+.5*gr, z0+4.2, z0+4.9); cb = mix(pale, pu, worn)
        for a in nodes: cb = mix(cb, (172, 138, 88), .8*np.exp(-((Z-a)/.30)**2))
        petal(m, az, r, zz, half, op, wall, cf, cb, nq)
    # lashing at the root of the strips, the grip, the ring
    for i, zc in enumerate(np.arange(13.0, 17.4, .52)): hoop(m, zc, float(R0(zc))+.30+(.16 if 14.6 < zc < 15.9 else 0), .27, .22, (176, 128, 78) if i % 2 else (190, 144, 90), (.10*(-1)**i, .06), wob=.04, sq=.9)
    grip(m, lambda q: float(R0(q))+.05, 3.8, 12.2, seed=2); rr_ = float(R(ring))+.62; th = np.linspace(0, 2*PI, 260); c3 = np.stack([rr_*np.cos(th), rr_*np.sin(th), ring+0*th], -1); kk = 18; q = np.arange(kk)/kk*2*PI; wv = np.cos(2*(q[None]-th[:, None]*13)); S = rnd(kk, 1.)[None]*((.74+.10*wv)[..., None]*V(1.15, .86)); m.sweep(c3, S, mix((150, 92, 52), (206, 150, 90), sm(wv, -.9, .8)), up=(0, 0, 1))
    for dz in (-.86, .86): hoop(m, ring+dz, rr_-.12, .22, .26, (128, 80, 48), (0, 0), sq=.9)
    for a in (-1.25, -1.25+PI): o = V(np.cos(a), np.sin(a), 0); t = V(-o[1], o[0], 0); p = o*(rr_+.55)+V(0, 0, ring); h = 1 if k == 3 else -1; rope(m, curve([p+t*.8, p+t*1.5+o*1.0+V(0, 0, h*1.6), p+t*1.0+o*1.7+V(0, 0, h*4.0), p-t*1.0+o*1.7+V(0, 0, h*4.0), p-t*1.5+o*1.0+V(0, 0, h*1.6), p-t*.8], 90), .36, (214, 190, 146)); [hoop(m, 0, .1, .1, .1, (0, 0, 0)) for _ in ()]
    p = V(np.cos(-.35)*(rr_+.6), np.sin(-.35)*(rr_+.6), ring); knot(m, p, (226, 168, 60), 1.6, .5)
    for j, (dx, L) in enumerate(((.5, 7.0), (1.5, 5.6))): K_ = curve([p, p+V(dx+.8, -.7, -.8), p+V(dx+1.6, -1.0, -L*.55), p+V(dx+1.3+.7*j, -.6, -L)], 40); strip(m, K_, np.linspace(.55, .95, 40), .10, (226, 168, 60), up=(.3, -1, 0))
    tw = curve([(R0(2.6)-.3, .5, 2.6), (3.6, .8, 3.7), (4.7, 1.2, 5.4)], 30); m.sweep(tw, rnd(16, 1.)[None]*np.linspace(.62, .40, 30)[:, None, None], (146, 158, 82), caps=(None, lambda f, a: mix((224, 206, 152), (180, 150, 96), f))); [leaf(m, tw[-4], w, L, .95, (112, 150, 70), d) for w, L, d in (((.9, -.3, .45), 7.4, .7), ((.3, .9, .5), 6.0, .7), ((.5, -.8, .1), 5.6, .5))]
    return m, dict(close=[[0, 0, [44.5, 19, 19, 32][k]], 17, 8], close2=[[1.5, 0, 9], 19, 10])
# ---------------------------------------------------------------- b
def heart(k):
    """the heart of a banana plant on its thick stalk. Its leaves really open one after the other. In the story a magic stone falls from it at midnight, and who catches it must fight the spirits"""
    m = Model(); z0, H = 19.5, 27.5; Rm = 6.6; g = np.random.default_rng(3); zs = np.linspace(-14, z0+1.5, 330); scars = [-10.2, -5.8, -1.6, 14.6, 16.2, 17.6, 18.8]
    Rs = lambda z: np.interp(z, [-14, -6, 4, 14, 18, 21], [2.5, 2.4, 2.15, 2.15, 2.5, 2.9]); r = Rs(zs)
    for i, a in enumerate(scars): r = r+.24*np.exp(-((zs-a)/.20)**2)-.12*np.exp(-((zs-a-.42)/.22)**2)
    K = 72; th = np.arange(K)/K*2*PI; gr = noise((330, K), (24, .8), 2); b = noise((330, K), (8, 4), 3); r = r*np.where(zs < -13.4, .92+.08*np.sqrt(np.clip((zs+14)/.6, 0, 1)), 1); fl = 1+.022*np.cos(5*th+.4)+.012*np.cos(9*th); P = np.stack([r[:, None]*fl*np.cos(th), r[:, None]*fl*np.sin(th), np.broadcast_to(zs[:, None], (330, K))], -1); C = mix((128, 146, 74), (160, 166, 92), sm(b, -.8, 1.2)); C = mix(C, (98, 116, 58), .55*sm(gr, .3, 1.5)); C = mix(C, (128, 74, 92), .75*sm(zs[:, None]+.9*b, 13.5, 18.5)*np.ones((1, K)))
    for a in scars: C = mix(C, (92, 70, 54), .85*np.exp(-((zs[:, None]-a)/.15)**2)*np.ones((1, K))); C = mix(C, (196, 186, 132), .5*np.exp(-((zs[:, None]-a+.5)/.26)**2)*np.ones((1, K)))
    C = mix(C, (112, 88, 66), .6*sm(-zs[:, None]+.6*b, -1.5, 9)); m.grid(P, C); m.cap(P[0], (0, 0, -1), lambda f, a: mix((206, 196, 142), (150, 140, 86), sm(f, .5, .95))*(1-.12*(np.sin(f*22+np.sin(a*3)) > .55))[..., None])
    grip(m, lambda q: float(Rs(q))+.03, 3.2, 12.6, seed=4)
    t = np.linspace(0, 1, 150); prof = lambda f: (f*(np.interp(t, [0, .06, .16, .30, .45, .62, .78, .90, 1], [.36, .62, .87, 1.0, .985, .80, .53, .27, .03])*Rm), z0+(1-f)*3.2+t*H*(.55+.45*f)); prof_s = lambda f: tuple(nd.gaussian_filter1d(x, 5, mode='nearest') if i == 0 else x for i, x in enumerate(prof(f)))
    NB = 11; nopen = [0, 2, 8, 4][k]
    for j in range(NB):
        f = 1-.034*j; r, z = prof_s(f); az = -1.05+j*2.39996; n, nq = 150, 40; opened = j < nopen
        if opened: mx = {1: (1.75, 1.35)[min(j, 1)], 2: 2.05-.10*j, 3: 1.15-.20*j}[k]; op = mx*(.42*sm(t, 0, .10)+.58*sm(t, .05, .55))+(.9 if k != 3 else .3)*sm(t, .5, 1)*(mx/2)
        else: op = .035*sm(t, .2, 1)*(1.4 if j == nopen else .6)
        half = np.interp(t, [0, .1, .35, .6, .85, 1], [1.05, 1.28, 1.36, 1.36, 1.25, .9]); half = half*np.where(t > .9, np.sqrt(np.clip(1-((t-.9)/.1)**2, .01, 1)), 1)*(1-.18*(opened)); q = np.linspace(-1, 1, nq)[None]; T = t[:, None]*np.ones((1, nq)); s1 = noise((n, nq), (28, .75), 100+j); s2 = noise((n, nq), (10, 4), 140+j)
        cf = mix((112, 48, 88), (142, 66, 108), sm(s2, -1, 1.2)); cf = mix(cf, (86, 34, 68), .55*sm(s1, .3, 1.6)); cf = mix(cf, (176, 112, 146), .45*sm(-s1, .6, 1.9)*sm(T, .1, .4)); cf = mix(cf, (150, 134, 92), .7*(1-sm(T+.03*s2, .02, .15))); cf = mix(cf, (72, 28, 58), .7*sm(T, .78, 1)); cf = mix(cf, (196, 134, 150), .70*sm(np.abs(q)+.02*s2, .93, .985)*np.ones_like(T))
        cb = mix((190, 62, 84), (216, 96, 104), sm(s2, -1, 1.3)); cb = mix(cb, (156, 42, 70), .5*sm(s1, .2, 1.5)); cb = mix(cb, (236, 190, 150), .75*(1-sm(T, .02, .26))); cb = mix(cb, (128, 40, 74), .6*sm(T, .74, 1))
        petal(m, az, r, z, half, op, .26, cf, cb, nq, rim=-.12)
        if opened:                                             # the row of little flowers under it
            o = V(np.cos(az), np.sin(az), 0); s = V(-o[1], o[0], 0); lean = {1: .55, 2: .85, 3: .35}[k]
            for row in (0, 1):
                for c in range(9 if row == 0 else 8):
                    a = (c-(4 if row == 0 else 3.5))*.235; oo = o*np.cos(a)+s*np.sin(a); rb = float(np.interp(.07, t, r))-.5-.75*row; p = oo*rb+V(0, 0, z[0]+.9+.5*row); L = 5.2-.7*row+g.uniform(-.4, .4)-.9*abs(a); l = lean*(1-.25*row)+g.uniform(-.05, .05); d = oo*np.sin(l)+V(0, 0, np.cos(l)); W = curve([p, p+d*L*.5+V(0, 0, .12), p+d*L+oo*.35-V(0, 0, .2)], 26); u = np.linspace(0, 1, 26); rad = np.interp(u, [0, .15, .55, .8, .93, 1], [.42, .50, .44, .52, .46, .16]); C = mix((226, 214, 158), (240, 226, 172), u); C = mix(C, (232, 160, 62), sm(u, .70, .84)); C = mix(C, (150, 96, 52), sm(u, .95, 1)); m.sweep(W, rnd(12, 1.)[None]*rad[:, None, None], C[:, None]*np.ones((1, 12, 1)))
    r, z = prof_s(1-.034*NB); q = np.arange(48)/48*2*PI; P = np.stack([r[:, None]*np.cos(q), r[:, None]*np.sin(q), z[:, None]*np.ones((1, 48))], -1); s1 = noise((150, 48), (28, .8), 9); m.grid(P, mix((196, 140, 150), (150, 84, 116), sm(s1+3*t[:, None]-1.5, -1, 1.5)))
    return m, dict(close=[[0, 0, 28 if k else 32], 24, 14], close2=[[0, 0, 12], 19, 8])
# ---------------------------------------------------------------- c
def umbrella(k):
    """the old umbrella of a street seller, sewn together from what was there. Shut when carried, it pops open when it is pushed in. The wind of the rift turns it inside out, one side after the other"""
    m = Model(); top = 47.5; LR = 25.; NR = 8; g = np.random.default_rng(8); Rs = 1.72; zz = np.linspace(-14, 50.2, 420); K = 56; th = np.arange(K)/K*2*PI; gr = noise((420, K), (30, .8), 2); b = noise((420, K), (9, 3), 3)
    r = Rs*(1+.02*np.sin(zz*.31)); r = np.where(zz < -9, Rs+.75*sm(-zz, 9, 11), r); r = np.where(zz < -13.3, r*(.9+.1*np.sqrt(np.clip((zz+14)/.7, 0, 1))), r); r = np.where(zz > 48.2, Rs*np.sqrt(np.clip(1-((zz-48.2)/2.05)**2, .01, 1))*.9, r); fa = 1+.03*np.cos(8*th); P = np.stack([r[:, None]*fa*np.cos(th), r[:, None]*fa*np.sin(th), zz[:, None]*np.ones((1, K))], -1); C = mix((172, 122, 80), (198, 150, 102), sm(b, -1, 1.2)); C = mix(C, (128, 84, 56), .6*sm(gr, .4, 1.6)); C = mix(C, (112, 82, 62), .55*sm(-zz[:, None]+.6*b, -1.5, 9)); m.grid(P, C); m.cap(P[0], (0, 0, -1), lambda f, a: mix((206, 164, 112), (156, 110, 72), f)*(1+.10*np.sin(f*34))[..., None]); grip(m, lambda q: Rs+.06, 3.2, 14.2, seed=6)
    def rib(i, u):
        i = i % NR
        if k == 0: a0, a1 = .035, .045
        elif k == 1: a0, a1 = 1.72, .86
        elif k == 2: a0, a1 = (1.72, .86) if i in (4, 5, 6) else ((1.62, 1.75) if i in (3, 7) else (1.80, 2.75))
        else: a0, a1 = .98, .52
        a = a0+(a1-a0)*np.linspace(0, 1, 60)**(1 if k != 2 else .8); s = np.linspace(0, LR, 60); x = 1.95+np.r_[0, np.cumsum(np.sin((a[1:]+a[:-1])/2))]*LR/59; z = top-np.r_[0, np.cumsum(np.cos((a[1:]+a[:-1])/2))]*LR/59; az = 2*PI*(i+.5)/NR+.12+(0 if k else 0); rr = np.interp(u*LR, s, x); return np.stack([rr*np.cos(az), rr*np.sin(az), np.interp(u*LR, s, z)], -1)
    PU, CR = (132, 92, 166), (232, 214, 170); cols = [PU, CR, PU, CR, PU, CR, PU, CR]; patches = {0: [(.62, .50, .13, .26, (226, 168, 60)), ], 7: [(.50, .38, .12, .22, (78, 138, 146))], 6: [(.74, .62, .10, .24, (206, 110, 84))], 3: [(.6, .5, .12, .25, (78, 138, 146))], 1: [(.70, .40, .10, .20, (132, 92, 166))]}
    n, nq = 150, 64; q = np.linspace(0, 1, nq)
    for i in range(NR):
        u = np.linspace(0, 1, n)[:, None]*(1.02-.075*np.sin(PI*q)**.8)[None]; A = np.stack([rib(i-1, u[:, c]) for c in range(nq)], 1); B = np.stack([rib(i, u[:, c]) for c in range(nq)], 1); P = A+(B-A)*q[None, :, None]; full = 2*LR*u*np.sin(PI/NR)*1.0; ch = np.linalg.norm(B-A, axis=-1); ex = np.sqrt(np.clip(full**2-ch**2, 0, None)); az = 2*PI*i/NR+.12; o = V(np.cos(az), np.sin(az), 0); bow = np.sin(PI*q)[None]
        if k == 0: r_ = 2.35+1.25*sm(u, 0, .5)*(1-.55*sm(u, .42, .52)*(1-sm(u, .56, .68)))+.75*np.abs(np.sin(PI*q))[None]*sm(u, .02, .3)*(1-.6*np.exp(-((u-.56)/.07)**2)); aa = 2*PI*(i-.5+q[None])/NR+.12+.65*np.sin(PI*q)[None]*sm(u, .05, .4)+1.1*u; P = np.stack([r_*np.cos(aa), r_*np.sin(aa), P[..., 2]], -1)
        else: amp = np.minimum(ex*.42, 3.6)*bow if k == 3 else .055*full*bow; P = P-(o*(.75 if k == 3 else .30)+V(0, 0, .7 if k == 3 else .55*(1 if k == 1 or i in (5, 6) else -1)))*amp[..., None]
        base = V(*cols[i]); we = noise((n, nq), (1.1, 6), 200+i)*.5+noise((n, nq), (6, 1.0), 220+i)*.5; st = noise((n, nq), (12, 9), 240+i); C = base*(1+.055*we)[..., None]; C = mix(C, base*.80, .45*sm(st, .5, 1.7)); C = mix(C, mix(base, (246, 240, 224), .35*np.ones(1))[0], .5*sm(-st, .6, 1.7)); U = u; Q = q[None]*np.ones_like(u); C = mix(C, base*.62, .55*(np.exp(-((Q-.0)/.018)**2)+np.exp(-((1-Q)/.018)**2)))
        hem = U-(1.02-.075*np.sin(PI*Q)**.8)+.055; C = mix(C, (226, 168, 60) if i % 2 == 0 else (132, 92, 166), sm(hem, 0, .006)); C = mix(C, base*.6, .8*np.exp(-((hem+.012)/.004)**2)*(np.sin(Q*150) > -.2))
        for (pu, pq, hu, hq, pc) in patches.get(i, []):
            du, dq = (U-pu)/hu, (Q-pq)/hq; e = np.maximum(np.abs(du+.10*dq), np.abs(dq-.12*du)); C = mix(C, V(*pc)*1.0, sm(-e, -1, -.95)); C = mix(C, V(*pc)*.62, .85*sm(-e, -1, -.95)*sm(e, .90, .94)); C = mix(C, (246, 236, 208), .95*((np.abs(e-1.0) < .085) & (np.sin((du*np.where(np.abs(dq) > np.abs(du), 1, 0)+dq*np.where(np.abs(dq) > np.abs(du), 0, 1))*22) > .1)))
        m.shell(P, .13, C*.80 if 0 else C, C*.72)
    zr = [22.6, 34.6, 34.6, 27.4][k]
    for i in range(NR):
        u = np.linspace(.02, 1.045, 70); L = rib(i, u); az = 2*PI*(i+.5)/NR+.12; o = V(np.cos(az), np.sin(az), 0); T = nz(np.gradient(L, axis=0)); inn = nz(np.cross(T, V(-o[1], o[0], 0))); inn = inn*(1 if k == 0 else 1); sg = 1 if inn[0]@V(0, 0, -1)+.3*(inn[0]@-o) > 0 else -1; off = L+inn*sg*(.62 if k else .8); m.sweep(off, rnd(10, 1.)[None]*np.linspace(.30, .22, 70)[:, None, None], (150, 146, 140)); e = L[-1]+T[-1]*.3; ph = np.linspace(.12, PI-.12, 12)[:, None]; m.grid(e+.62*np.stack([np.sin(ph)*np.cos(th[::4]), np.sin(ph)*np.sin(th[::4]), np.cos(ph)*np.ones((1, 14))], -1), V(226, 168, 60)*np.ones((12, 14, 1)))
        if k: a = o*2.5+V(0, 0, zr); b_ = off[int(.46*69)]; m.sweep(np.linspace(a, b_, 24), rnd(10, .24)[None]*np.ones((24, 1, 1)), (132, 128, 124)); mid = b_; m.grid(mid+.36*np.stack([np.sin(ph)*np.cos(th[::4]), np.sin(ph)*np.sin(th[::4]), np.cos(ph)*np.ones((1, 14))], -1), V(110, 106, 104)*np.ones((12, 14, 1)))
    for z, a, bb, c in ((zr, .9, .62, (118, 114, 112)), (zr-1.1, .35, .95, (140, 136, 132)), (zr+1.0, .3, .8, (140, 136, 132)), (top, .7, .55, (118, 114, 112)), (top+.75, .3, .8, (226, 168, 60))): hoop(m, z, Rs+.35, a, bb, c, sq=.6)
    if k == 0: hoop(m, 33.5, 3.55, .62, .16, (226, 168, 60), (.15, .1)); hoop(m, 33.5, 3.0, .3, .3, (90, 70, 60)); knot(m, V(0, -3.9, 33.5), (226, 168, 60), 1.6, .45)
    if k: lp = rib(0, np.linspace(.90, 1., 2))[1]; strip(m, curve([lp, lp+V(.6, -.3, -2.2), lp+V(.2, -.5, -5.0)], 30), .5, .10, (226, 168, 60), up=(.4, -1, 0))
    return m, dict(close=[[4 if k else 0, -3, 41 if k else 34], 22 if k else 17, 12 if k != 1 else 24], close2=[[0, 0, 36 if k else 22], 24, -18 if k else 6])
if __name__ == '__main__':
    OUT = sys.argv[1]
    for a in sys.argv[2:] or 'abc':
        a, ks = a[0], a[1:] or '0123'
        for k in map(int, ks): m, meta = dict(a=bamboo, b=heart, c=umbrella)[a](k); m.save(f'{OUT}/s{a}{k}.json', meta)
