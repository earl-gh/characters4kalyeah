"""The bamboo pole with a mechanism that children could really build. python3 machine.py OUT [0 1 2 3]
One handle, two moves. Push it down: the pole goes in and the wheel hub on the pipe goes down, so the iron bars press the bamboo strips open (an umbrella upside down).
Rubber from an inner tube pulls the hub down more and more. Pull the handle up: the bars pull the strips shut. A nail in a hole of the pipe holds it shut, and holds it half way.
All parts are stiff and only turn or slide. The bars have the same length in every state, the place of the hub is worked out from that."""
from states import *
HINGE, RH, D, BAR, LS = 11.6, 3.15, 9.5, 11.0, 22.5; ANG = [.035, 1.0, 1.42, .62]; NS = 5
STEEL, IRON, TIN = (150, 156, 160), (112, 98, 92), (176, 178, 174)
def prism(m, pts, h, o, Z, X, col, top=None):
    """a flat part with hard edges: outline pts (n, 2), thick h, standing on o in the direction Z"""
    Z = nz(V(*Z)); X = V(*X); X = nz(X-Z*(X@Z)); Y = np.cross(Z, X); pts = np.asarray(pts, float); a = np.sum(pts[:, 0]*np.roll(pts[:, 1], -1)-np.roll(pts[:, 0], -1)*pts[:, 1]); pts = pts if a > 0 else pts[::-1]; n = len(pts); B = V(*o)+pts[:, :1]*X+pts[:, 1:]*Y; b = min(.07, h*.3); c = B.mean(0); In = c+(B-c)*(1-b/np.maximum(np.linalg.norm(B-c, axis=1, keepdims=True), .1)); rings = [In, B+Z*b, B+Z*(h-b), In+Z*h]
    for r0, r1, k in ((0, 1, .92), (1, 2, .86), (2, 3, 1.16)):
        p, q = rings[r0], rings[r1]; p2, q2 = np.roll(p, -1, 0), np.roll(q, -1, 0); P = np.stack([p, p2, q2, q], 1); N = nz(np.cross(p2-p, q-p)); m.raw(P.reshape(-1, 3), np.repeat(N, 4, 0), np.broadcast_to(V(*col)*k, (4*n, 3)), (np.arange(n)[:, None]*4+np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3))
    for R, s, k in ((In, -1, .85), (In+Z*h, 1, 1.)): P = np.r_[R, [R.mean(0)]]; i = np.arange(n); t = np.stack([i, (i+1) % n, np.full(n, n)], 1); m.raw(P, np.broadcast_to(Z*s, P.shape), np.broadcast_to(V(*(top if top and s > 0 else col))*k, P.shape), t if s > 0 else t[:, ::-1])
def ngon(n, r, ph=0.): a = np.arange(n)/n*2*PI+ph; return np.stack([r*np.cos(a), r*np.sin(a)], 1)
def bolt(m, p, way, r=.42, col=(168, 170, 168), nut=0., head=True):
    """a hex head on a washer. nut: how far back the other end comes out"""
    w = nz(V(*way)); x = V(0, 0, 1) if abs(w[2]) < .9 else V(1, 0, 0); prism(m, ngon(18, r*1.42), .10, p, w, x, V(*col)*.86); prism(m, ngon(6, r, .2), r*.72, p+w*.10, w, x, col)
    if nut: q = p-w*nut; prism(m, ngon(18, r*1.35), .10, q, -w, x, V(*col)*.86); prism(m, ngon(6, r*.95, .5), r*.7, q-w*.10, -w, x, V(*col)*.92); prism(m, ngon(12, r*.46), r*.65, q-w*(.10+r*.7), -w, x, V(*col)*.7)
def flat(m, a, b, up, w, t, col, seed=0, n=60, mid=None):
    """a flat iron bar with a round eye at both ends"""
    K = np.linspace(a, b, n) if mid is None else curve([a, mid, b], n); q = np.arange(20)/20*2*PI; f = lambda x: np.sign(x)*np.abs(x)**.35; S = np.broadcast_to(np.stack([t*f(np.sin(q)), w*f(np.cos(q))], -1), (n, 20, 2)); s1 = noise((n, 20), (5, 2), 40+seed); C = mix(col, (146, 92, 62), .75*sm(s1, .1, 1.5)); C = mix(C, V(*col)*1.35, .6*np.abs(np.cos(q))[None]**8*np.ones((n, 1))); m.sweep(K, S, C, up=up, caps=(lambda f_, a_: V(*col)*np.ones(f_.shape+(3,)),)*2)
    for e in (a, b): prism(m, ngon(20, w*1.45), 2.6*t, V(*e)-nz(V(*up))*1.3*t, up, b-a, V(*col)*1.02)
def tubez(m, z0, z1, r, col, x=(0, 0), n=60, k=44, caps=(None, None)): z = np.linspace(z0, z1, n); L = np.stack([x[0]+0*z, x[1]+0*z, z], -1); r = np.broadcast_to(r if np.ndim(r) else np.full(n, float(r)), n); m.sweep(L, rnd(k, 1.)[None]*r[:, None, None], col, up=(1, 0, 0), caps=caps)
def clamp(m, z, R, az, w=.55, col=TIN):
    """a hose clamp: a steel band with slots and a screw in its housing"""
    n, k = 200, 14; th = np.arange(n+1)/n*2*PI; L = np.stack([R*np.cos(th), R*np.sin(th), z+0*th], -1); q = np.arange(k)/k*2*PI; f = lambda x: np.sign(x)*np.abs(x)**.35; S = np.stack([w*f(np.cos(q)), .11*f(np.sin(q))], -1); o = nz(L*V(1, 1, 0)); P = L[:, None]+V(0, 0, 1)*S[None, :, :1]+o[:, None]*S[None, :, 1:]; near = np.abs(np.angle(np.exp(1j*(th-az)))) < 1.5; slot = (np.sin(th*46)[:, None] > .1) & (np.abs(np.cos(q))[None] < .82) & near[:, None]; C = mix(V(*col)*np.ones(P.shape), (70, 70, 72), .85*slot); m.grid(P, C)
    a = V(np.cos(az), np.sin(az), 0); t = V(-a[1], a[0], 0); prism(m, [(-.75, -.72), (.75, -.72), (.75, .72), (-.75, .72)], .62, a*(R+.08)+V(0, 0, z), a, t, V(*col)*.95); K = a*(R+.52)+V(0, 0, z)+t*np.linspace(-1.0, 1.45, 30)[:, None]; m.sweep(K, rnd(16, 1.)[None]*(.36+.05*np.sin(np.arange(30)*2.6))[:, None, None], V(*col)*.8, caps=(lambda f_, a_: V(120, 120, 122)*np.ones(f_.shape+(3,)),)*2); bolt(m, K[-1], t, .40, col)
def solve(al):
    f = lambda d: (RH+d*np.sin(al), HINGE+d*np.cos(al)); r, z = f(D); jr, jz = r-1.05*np.cos(al), z+1.05*np.sin(al); return jr, jz, jz+np.sqrt(BAR**2-(jr-1.95)**2)
def build(k):
    m = Model(); al = ANG[k]; jr, jz, zh = solve(al); g = np.random.default_rng(3); A = {}
    # the pole
    nodes = [-8.0, 4.6]; z = np.linspace(-14, 10.9, 280); K = 72; th = np.arange(K)/K*2*PI; r = np.interp(z, [-14, 11], [2.85, 2.72])
    for a in nodes: d = z-a; r = r+.26*np.exp(-(d/.22)**2)+.16*np.exp(-((d-.55)/.45)**2)-.10*np.exp(-((d+.5)/.28)**2)
    r = r*np.where(z < -13.4, .93+.07*np.sqrt(np.clip((z+14)/.6, 0, 1)), 1)
    def skin(Z, seed, nd_):
        n, q = Z.shape; b = noise((n, q), (9, 3.2), seed+7); gg = noise((n, q), (26, .7), seed); C = mix((158, 166, 92), (194, 180, 106), sm(b, -.6, 1.3)); C = mix(C, (118, 136, 72), .5*sm(gg, .4, 1.6)); C = mix(C, (212, 198, 128), .5*sm(-gg, .7, 1.9))
        for a in nd_: d = Z-a; C = mix(C, (214, 206, 156), .85*np.exp(-((d+.75)/.38)**2)); C = mix(C, (96, 84, 50), .9*np.exp(-(d/.13)**2)); C = mix(C, (124, 110, 62), .5*np.exp(-((d-1.1)/.3)**2))
        return mix(C, (110, 90, 54), .5*sm(noise((n, q), (1.6, .8), seed+20), 2., 2.5))
    P = np.stack([r[:, None]*np.cos(th), r[:, None]*np.sin(th), z[:, None]*np.ones((1, K))], -1); C = skin(P[..., 2], 1, nodes); C = mix(C, (118, 92, 66), .62*sm(-P[..., 2], -.5, 9)); m.grid(P, C); m.cap(P[0], (0, 0, -1), lambda f, a: mix((112, 84, 58), (200, 172, 116), sm(f, .60, .72))); m.cap(P[-1], (0, 0, 1), lambda f, a: mix((172, 124, 80), (206, 178, 122), sm(f, .78, .82))*(1+.05*np.sin(f*30))[..., None])
    # what stops it on the ground: a round piece of tire with its tread, a tin lid on it
    n = 240; t2 = np.arange(n)/n*2*PI; prof = np.array([(2.8, -.05), (5.3, -.05), (5.75, .3), (5.8, .8), (5.5, 1.15), (4.2, 1.28), (2.8, 1.28)]); tr = 1-.055*(np.sin(t2*22) > .25); rows = []
    for i in range(len(prof)-1): f = np.linspace(0, 1, 5 if i < 5 else 3)[:, None]; rows.append(prof[i]+(prof[i+1]-prof[i])*f)
    pr = np.concatenate(rows); edge = sm(pr[:, 0], 4.9, 5.4)[:, None]; R_ = pr[:, :1]*(1-(1-tr)[None]*edge); P = np.stack([R_*np.cos(t2), R_*np.sin(t2), pr[:, 1:]*np.ones((1, n))], -1); C = V(64, 63, 66)*(1+.10*noise(P.shape[:2], (2, 3), 4))[..., None]; C = mix(C, (104, 92, 80), .5*edge*(tr[None] < .99)); m.grid(P, C, True, False); c = m.P[-1]; nn = m.N[-1]
    if (nn*(c-V(0, 0, .6))*V(1, 1, 1)).sum() < 0: m.N[-1] = -nn; m.I[-1] = m.I[-1][:, ::-1]
    lid = lambda rr, h: hoop(m, 1.28+h, rr, .10, .16, TIN, sq=.9); u = np.linspace(2.75, 4.5, 14); h = 1.34+.05*np.sin(u*6); P = np.stack([u[:, None]*np.cos(t2), u[:, None]*np.sin(t2), h[:, None]*np.ones((1, n))], -1); rs = noise((14, n), (2, 7), 8); m.grid(P, mix(TIN, (150, 92, 62), .8*sm(rs, .3, 1.6)), True, False); m.N[-1] = np.abs(m.N[-1])*np.sign(m.N[-1]) if m.N[-1][:, 2].mean() > 0 else -m.N[-1]; m.I[-1] = m.I[-1] if (np.cross(m.P[-1][m.I[-1][:, 1]-m.I[-1].min()]-m.P[-1][m.I[-1][:, 0]-m.I[-1].min()], m.P[-1][m.I[-1][:, 2]-m.I[-1].min()]-m.P[-1][m.I[-1][:, 0]-m.I[-1].min()])[:, 2].mean() > 0) else m.I[-1][:, ::-1]; lid(4.5, .07); clamp(m, 2.15, 2.95, -.9)
    for a in (.4, 2.5, 4.4): bolt(m, V(3.75*np.cos(a), 3.75*np.sin(a), 1.36), (0, 0, 1), .34)
    # rubber wrapped round the pole below the hinges, the clamp that holds the hinges
    for i, zc in enumerate(np.arange(5.9, 8.0, .8)): hoop(m, zc, 2.95+.05*(i % 2), .48, .24, RUB, (g.uniform(-.1, .1), g.uniform(-.1, .1)), wob=.05)
    clamp(m, 9.3, 3.02, -1.0, .62); A['Hose clamp'] = [1.2, -2.75, 2.15]
    # five strips on real hinges
    nd2 = [HINGE+7.2, HINGE+17.4]
    for i in range(NS):
        az = 2*PI*i/NS+.32; o = V(np.cos(az), np.sin(az), 0); s = V(-o[1], o[0], 0); L_ = LS+[0, -.7, .5, -.3, .3][i]; n, nq = 190, 34; zz = np.linspace(HINGE+.35, HINGE+L_, n); tt = (zz-HINGE)/L_; rr = np.full(n, RH+0.)
        for a in nd2: d = zz-a; rr = rr+.20*np.exp(-(d/.22)**2)+.12*np.exp(-((d-.55)/.45)**2)
        rr[0] = RH; half = .555*np.sqrt(np.clip(1-(1-np.clip((zz[-1]-zz)/1.5, 0, 1))**2, .03, 1)); half = half*np.sqrt(np.clip(1-(1-np.clip((zz-zz[0])/.7, 0, 1))**2*.7, .1, 1)); q = np.linspace(-1, 1, nq); Z = zz[:, None]*np.ones((1, nq)); wall = (.62+.30*sum(np.exp(-((zz-a)/.24)**2) for a in nd2))[:, None]*np.ones((1, nq)); e = np.abs(q)[None]*np.ones((n, 1)); w1 = noise((n, nq), (7, 1.4), 60+i); gr = noise((n, nq), (30, .6), 80+i)
        cf = skin(Z, 30+i, nd2); cf = mix(cf, (224, 206, 150), .8*sm(e+.04*w1, .88, .97)); pu = mix((132, 84, 168), (164, 112, 196), sm(gr, -.8, 1.4)); pu = mix(pu, (104, 62, 140), .5*sm(noise((n, nq), (14, 2.2), 90+i), .5, 1.6)); pale = mix((224, 206, 152), (196, 166, 108), sm(gr, -.3, 1.6)); wo = sm(1.5+.45*w1+.28*gr-1.6*sm(e, .76, 1.)-1.2*np.exp(-((Z-zz[-1])/1.)**2)-1.6*np.exp(-((Z-HINGE-D)/.9)**2-(e/.4)**2), .15, .45)*sm(Z+.4*gr, HINGE+4.4, HINGE+5); cb = mix(pale, pu, wo)
        for a in nd2: cb = mix(cb, (172, 138, 88), .8*np.exp(-((Z-a)/.3)**2))
        op = np.full(n, al); r0 = rr.copy(); d_ = .35; r0b = rr+0; base = d_*np.sin(al); zz2 = zz-.35*(1-np.cos(al)); petal(m, az, rr, zz2, half, op, wall, cf, cb, nq, base=base)
        T = o*np.sin(al)+V(0, 0, np.cos(al)); N = o*np.cos(al)-V(0, 0, np.sin(al)); H = o*RH+V(0, 0, HINGE); at = lambda d, h=0., x=0.: H+T*d+N*h+s*x                # d along the strip, h outward, x sideways
        # hinge: a U of sheet iron on the clamp, a bolt through it, a tongue on the strip
        for x in (-1.0, 1.0): prism(m, [(-.55, -2.6), (.55, -2.6), (.55, 0), (.4, .42), (0, .58), (-.4, .42), (-.55, 0)], .16, H+s*(x-.08)+N*0, s, o, V(*IRON)*1.1)
        prism(m, [(-1.08, -1.0), (1.08, -1.0), (1.08, 1.0), (-1.08, 1.0)], .16, o*(RH-.02)+V(0, 0, HINGE-2.0), o, s, IRON); bolt(m, o*(RH+.14)+V(0, 0, HINGE-2.3), o, .30)
        bolt(m, H+s*1.12, s, .36, nut=2.24); m.sweep(np.linspace(H-s*1.1, H+s*1.1, 12), rnd(14, .26)[None]*np.ones((12, 1, 1)), STEEL)
        prism(m, [(-.78, -.2), (.78, -.2), (.78, 2.9), (.5, 3.3), (-.5, 3.3), (-.78, 2.9)], .15, at(0, .10), N, s, V(*TIN)*.9) if np.dot(np.cross(N, s), T) > 0 else prism(m, [(-.78, .2), (.78, .2), (.78, -2.9), (.5, -3.3), (-.5, -3.3), (-.78, -2.9)], .15, at(0, .10), N, s, V(*TIN)*.9)
        for d in (1.35, 2.55): bolt(m, at(d, .25), N, .27, nut=1.05)
        # the iron bar from the strip to the hub
        J = at(D, -1.05); Hb = o*1.95+V(0, 0, zh)
        for x in (-.48, .48): prism(m, [(-.42, 0), (.42, 0), (.42, .55), (.25, .85), (-.25, .85), (-.42, .55)] if np.dot(np.cross(s, T), -N) > 0 else [(-.42, 0), (.42, 0), (.42, -.55), (.25, -.85), (-.25, -.85), (-.42, -.55)], .12, at(D, -.60, x-.06), s, T, IRON)
        bolt(m, J+s*.56, s, .26, nut=1.12); bolt(m, at(D, .02), N, .34); flat(m, J, Hb, tuple(s), .36, .11, V(*IRON)*1.12, i); bolt(m, Hb+s*.14, s, .24, nut=.28)
        # bottle caps that rattle
        w0 = at(L_-3.6, .02); m.sweep(np.linspace(w0-N*1.0, w0+N*1.75, 12), rnd(10, .09)[None]*np.ones((12, 1, 1)), STEEL)
        for j, (h, c) in enumerate(((.55, (206, 84, 62)), (1.05, (236, 208, 120)))): a_ = np.arange(42)/42*2*PI; prism(m, np.stack([(1.24+.10*np.sin(a_*21))*np.cos(a_), (1.24+.10*np.sin(a_*21))*np.sin(a_)], 1), .16, w0+N*h+T*(-.12+.2*j), N+T*(.16-.3*j)+s*.12, s, V(*c), tuple(V(*c)))
        bolt(m, w0+N*1.68, N, .18)
        # rubber between the strips: from the hub down to the clamp
        a2 = az+PI/NS; o2 = V(np.cos(a2), np.sin(a2), 0); st = (zh-9.6)/BAR; top = o2*1.75+V(0, 0, zh-.9); low = o2*3.32+V(0, 0, 9.5); Kr = curve([top, o2*(1.8)+V(0, 0, max(12.6, zh-4)), o2*2.75+V(0, 0, 11.9 if k != 2 else 12.6), low], 70); wid = np.interp(st, [.6, 2.1], [.50, .34]); strip(m, Kr, wid*(1+.25*np.r_[np.linspace(1, 0, 10), np.zeros(50), np.linspace(0, 1, 10)]), np.interp(st, [.6, 2.1], [.30, .18]), RUB, up=tuple(o2)); bolt(m, o2*3.42+V(0, 0, 9.35), o2, .30); hoop(m, zh-.95, 1.72, .22, .12, (90, 90, 94), sq=.9) if i == 0 else None
        if i == 4: A['Iron bar: pushes the strip open'] = ((J+Hb)/2).tolist()
        if i == 2: A['Bamboo strip'] = at(17, 0).tolist()
        if i == 3: A['Bottle caps: they rattle'] = (w0+N*.9).tolist()
        if i == 3: A['Inner tube rubber: pulls it open'] = Kr[30].tolist()
        if i == 4: A['Hinge: sheet iron and a bolt'] = (H+o*.5).tolist()
    # the pipe, the wheel hub on it, the handle
    zp = np.linspace(max(zh-29, -12.6), zh+15.5, 260); sc = noise((260, 44), (3, 3), 12); C = mix(STEEL, (124, 128, 132), .6*sm(sc, 0, 1.4)); C = mix(C, (150, 100, 70), .5*sm(noise((260, 44), (5, 4), 13), 1., 2.)); half_mark = solve(ANG[3])[2]; zl = 12.35; hole = [zl+(zh-solve(ANG[j])[2]) for j in (0, 3)]
    for h, c in ((hole[0], (226, 168, 60)), (hole[1], (206, 84, 62))): C = mix(C, c, .92*sm(-np.abs(zp-h-.0), -1.0, -.92)[:, None]*np.ones((1, 44)))
    a_ = np.arange(44)/44*2*PI; C = mix(C, (30, 28, 30), sum(sm(-np.hypot((zp[:, None]-h), 1.05*np.angle(np.exp(1j*(a_-f)))[None]), -.34, -.26) for h in hole for f in (-1.25, -1.25+PI))); L = np.stack([0*zp, 0*zp, zp], -1); m.sweep(L, rnd(44, 1.05)[None]*np.ones((260, 1, 1)), C, up=(1, 0, 0))
    for zc, w in ((zh-.9, .20), (zh+.9, .20)):
        th = np.arange(80)/80*2*PI; prism(m, ngon(60, 2.05), .24, V(0, 0, zc-.12), (0, 0, 1), (1, 0, 0), STEEL); [prism(m, ngon(8, .15), .02, V(1.78*np.cos(a), 1.78*np.sin(a), zc+.125), (0, 0, 1), (1, 0, 0), (52, 50, 52)) for a in np.arange(15)/15*2*PI]
    tubez(m, zh-1.7, zh+1.7, 1.32+.10*np.cos(np.linspace(0, 2*PI, 60)), V(*STEEL)*.92); [prism(m, ngon(6, 1.72), .55, V(0, 0, z_), (0, 0, 1), (1, 0, 0), V(*IRON)*1.2) for z_ in (zh+1.75, zh-2.3)]; A['Bicycle wheel hub'] = [0, -1.6, zh+.4]; A['Steel pipe: slides in the pole'] = [0, -1, zh+3.2]
    z0, z1 = zh+4.4, zh+16.4; n = 240; zz = np.linspace(z0, z1, n); x = (zz-z0)/(z1-z0); rg = 1.55+.10*np.sin(PI*x)+.11*(np.sin(zz*7.2) > -.2)*sm(x, .10, .12)*(1-sm(x, .86, .88)); rg = np.where(x < .07, 2.25-.4*np.abs(x-.035)/.035, rg); rg = np.where(x > .955, 1.95*np.sqrt(np.clip(1-((x-.955)/.047)**2, .02, 1)), rg); wv = 1+.03*np.cos(4*(a_+.4)); P = np.stack([rg[:, None]*wv*np.cos(a_), rg[:, None]*wv*np.sin(a_), zz[:, None]*np.ones((1, 44))], -1); C = mix((62, 138, 140), (86, 160, 156), sm(noise((n, 44), (14, 5), 6), -.6, 1.4))*(1+.16*(rg[:, None]-1.6)/.12*sm(x, .1, .12)[:, None]*(1-sm(x, .86, .88))[:, None]*np.ones((1, 44))+.05*noise((n, 44), (6, 5), 5))[..., None]; C = mix(C, (206, 200, 178), .5*sm(noise((n, 44), (3, 3), 7), 1.5, 2.1)); m.grid(P, C); m.cap(P[-1], (0, 0, 1), lambda f, a: V(70, 146, 146)*np.ones(f.shape+(3,))); A['Bicycle grip: push down, pull up'] = [0, -1.6, z1-3]
    hoop(m, z0-.55, 1.35, .55, .22, (226, 168, 60), wob=.03); p = V(1.45, -.55, z0-.55); knot(m, p, (226, 168, 60), 1.5, .5); strip(m, curve([p, p+V(.9, -.5, -.6), p+V(1.3, -.7, -2.6), p+V(1.7, -.5, -5.2)], 40), np.linspace(.5, .85, 40), .10, (226, 168, 60), up=(.3, -1, 0))
    # the lock: a nail on a string
    a = -1.25; o = V(np.cos(a), np.sin(a), 0); inn = k in (0, 3); tie_ = o*2.9+V(0, 0, 10.35); hoop(m, 10.35, 2.86, .14, .14, (214, 190, 146), sq=1.)
    if inn: a0, d0 = o*2.6+V(0, 0, zl), -o
    else: a0, d0 = o*4.4+V(0, 0, 7.6), nz(V(.1, .1, -1))
    m.sweep(a0+d0*np.linspace(0, 5.0, 30)[:, None], rnd(12, 1.)[None]*np.r_[np.full(26, .24), .2, .15, .1, .04][:, None, None], V(*STEEL)*.95); prism(m, ngon(16, .55), .18, a0, -d0, (1, .2, .1), STEEL); rope(m, curve([tie_, (tie_+a0)/2+o*.9-V(0, 0, 1.3 if inn else -.2), a0+d0*.3+o*.1], 60), .16, (214, 190, 146)); A['Nail on a string: the lock'] = (a0+d0*.5).tolist()
    A['Old tire: stops it at the ground'] = [2.2, -5.0, .8]; A['Bamboo pole'] = [0, -2.8, 4.]
    return m, dict(close=[[0, 0, zh-1], 25, 24], close2=[[0, 0, 10.6], 19, 12], anchors=A, hub=zh)
if __name__ == '__main__':
    OUT = sys.argv[1]
    for k in map(int, sys.argv[2] if len(sys.argv) > 2 else '0123'): m, meta = build(k); m.save(f'{OUT}/sd{k}.json', meta); jr, jz, zh = solve(ANG[k]); print('  bar', round(float(np.hypot(jr-1.95, zh-jz)), 4), 'cm, hub at', round(float(zh), 2))
