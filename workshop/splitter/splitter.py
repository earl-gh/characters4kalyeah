"""The Splitter: root of the berry bush, straight handle. The finished net and paint. python3 splitter.py FOLDER
The form follows the gray clay (concepts/ideas.py, bush). Every root is one strip of quads that runs with the grain; what the rubber hides is not built.
cm, z up, front -y. z = 0 is the ground when planted, the point is at z -21.6, the middle of the grip at z 19."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../skill/kalyeah-prop-craft/scripts'))
import propkit as pk; from propkit import *
SIDES = 5; SH = V(0, 0, 6.6)
lerp = lambda x, a, b: np.interp(x, a, b)
def pipe(C, R, seed, flat=(.93, .84), at=None, twist=.10, sides=SIDES, cap0=True, cap1=True, n=None, up=(0, -1, 0)):
    """a hewn strand: corners and the middles of the flats. flat: how deep the middles lie at the start and at the end (.95 round, .84 knife cut)"""
    g = np.random.default_rng(seed); n = n or 2*sides; L = len(C); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; T = nz(np.gradient(C, axis=0)); N = np.zeros_like(C); v = V(*up)
    for i in range(L): v = nz(v-T[i]*(v@T[i])); N[i] = v
    B = np.cross(T, N); a = np.arange(n)*2*np.pi/n+g.uniform(-.10, .10, n); w = 1+g.uniform(-.06, .06, n); f = np.linspace(*flat, L) if at is None else at; G = []
    for i in range(L):
        k = np.where(np.arange(n) % 2 > 0, f[i], 1); r = R[i]*w*k*(1+(g.uniform(-.02, .02, n) if 0 < i < L-1 else 0)); th = a+twist*s[i]; G.append(C[i]+np.outer(r*np.cos(th), B[i])+np.outer(r*np.sin(th), N[i]))
    G = np.array(G); G = np.concatenate([G, G[:, :1]], 1)
    if cap0: G = np.concatenate([np.repeat(C[:1, None], n+1, 1), G])
    if cap1: G = np.concatenate([G, np.repeat(C[-1:, None], n+1, 1)])
    return G
def rows(P, R, step):
    P = np.array(P, float); C = line(P, .1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; k = np.maximum.accumulate([np.argmin(((C-q)**2).sum(1)) for q in P]); n = max(int(round(s[-1]/step)), 3)+1; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, C[:, j]) for j in range(3)], 1), np.interp(t, s[k], R)
# ---------------------------------------------------------------- paint
COP, DARK, SAGE, CREAM, CUT, HEART = (150, 106, 78), (102, 70, 54), (150, 140, 104), (203, 183, 143), (229, 208, 162), (206, 160, 118)
GLOW, RIFT, DEEP = (204, 250, 255), (46, 222, 255), (8, 71, 112)      # the rift of the Branch map: hot core, crack, depth (material BridgeRiftSeal V7, glow 1.24)
def bark(t, shave=None):
    """bark of the rift berry root: copper skin, dark long furrows, sage where a flake fell, pale worn corners. below shave the children cut it to fresh wood"""
    X = t.X; an = t.cc*2*np.pi; R = max(t.ac.max()/2/np.pi, .1); q = np.stack([np.cos(an)*R*1.9, np.sin(an)*R*1.9, t.al*.34], -1); a = field(q, .42, t.seed); b = field(q, .20, t.seed+1); f = field(q*[1, 1, .8], .62, t.seed+2)+.35*b; c = np.zeros(t.shape+(3,))+np.array(COP, float)
    c = lay(c, np.array(COP)*1.17, .85*sm((a-.45)/.07)); c = lay(c, np.array(COP)*.80, .85*sm((-a-.55)/.07)); fl = sm((f-1.55)/.05); c = lay(c, SAGE, .60*fl); rim = np.exp(-((f-1.52)/.05)**2); c = lay(c, CREAM, .35*rim)
    fu = np.exp(-(b/.10)**2)*sm((field(X, .9, t.seed+4)+.25)/.5); c = lay(c, DARK, .85*fu); up = np.exp(-((b-.24)/.09)**2)*sm((field(X, .9, t.seed+4)+.25)/.5); c = lay(c, np.array(COP)*1.28, .40*up); wob = sm((field(X, .5, t.seed+6)+.7)/1.3); e = np.exp(-(t.edge/.07)**2)*wob; c = lay(c, (206, 162, 122), .60*e)
    H = -.030*fu-.028*fl+.010*a+.008*up; r = 205-25*e+8*fu
    if shave is not None:
        z = X[..., 2]-shave-1.5*np.abs(((t.cc*SIDES+.5) % 1)-.5)*2-.45*field(X, .5, 77); k = sm(-z/.10); g = np.random.default_rng(t.seed+9); tone = 1+g.normal(0, .05, 4096)[(np.floor(t.cc*SIDES*2).astype(int)*37+np.floor(t.al/3.1+t.cc*3).astype(int)) % 4096]; fib = field(q*[1, 1, .3], .10, t.seed+8); h = sm((field(q, .7, t.seed+7)-.1)/.35); w = lay(np.zeros(t.shape+(3,))+np.array(CUT, float), HEART, .75*h)*(tone*(1+.022*np.clip(fib, -2, 2)))[..., None]; e2 = np.exp(-(t.edge/.06)**2)*wob; w = lay(w, (246, 230, 192), .7*e2); ln = np.exp(-((z+.05)/.10)**2); w = lay(w, (150, 138, 86), .6*np.exp(-((z+.22)/.16)**2)); c = c*(1-k[..., None])+w*k[..., None]; c = lay(c, np.array(DARK), .45*np.exp(-((z-.09)/.07)**2)); H = H*(1-k)+(.004*fib-.03)*k; r = r*(1-k)+168*k
    return c, H, r
def fresh(t):
    """sawn end: rings, a dark heart, two dry cracks, a green line under the bark"""
    r = t.al; m = r.max(); w = r+.05*field(t.X, .35, t.seed); c = np.zeros(t.shape+(3,))+np.array(CUT, float); c = lay(c, HEART, .65*sm((.42*m-w)/.12)); c = lay(c, HEART, .55*sm((np.cos(w/.21*2*np.pi)-.45)/.3)); c = lay(c, (150, 138, 86), .7*sm((w-m+.13)/.05)); a = np.zeros(t.shape)
    for q in (.13, .62): a = np.maximum(a, np.exp(-((np.abs((t.cc-q+.5) % 1-.5)*2*np.pi*r)/.035)**2)*sm((.75*m-r)/.2))
    c = lay(c, (120, 84, 58), .8*a); return c, -.02*a, 176+0*a
def wrap(t):
    """the black inner tube of the slingshot, wound: its streaks run round the handle"""
    st = streak(t.shape[::-1], t.sc, .055, 1.6, t.seed).T; s2 = streak(t.shape[::-1], t.sc, .02, .8, t.seed+1).T; c = np.zeros(t.shape+(3,))+[42, 42, 44.]; c = lay(c, (26, 26, 28), .75*sm((st-.55)/.16)); c = lay(c, (68, 69, 71), .65*sm((-st-.85)/.16)); c *= (1+.045*s2)[..., None]; e = np.exp(-(t.edge/.05)**2); return lay(c, (94, 95, 98), .60*e*(.6+.4*sm((s2+1)/2))), .008*st+.004*s2, 128+16*sm((st-.4)/.3)-18*e
def shard(t):
    """a shard of the rift: flat faces in the three colors of the rift, brightest in the middle, thin hot cracks"""
    g = np.random.default_rng(12); n = t.n; fc = np.floor(t.cc*n).astype(int) % n; rw = np.round(t.band).astype(int); tone = g.uniform(-1, 1, 512)[(fc*13+rw*41) % 512]; a = field(t.X, 1.1, t.seed); z = 1-np.abs(t.X[..., 2]-SH[2])/4.6; k = np.clip(.36+.34*z+.30*tone+.10*a, 0, 1); c = lay(np.zeros(t.shape+(3,))+np.array(DEEP, float), RIFT, np.clip(k/.66, 0, 1)**.8); c = lay(c, GLOW, .85*sm((k-.68)/.40)); cr = np.exp(-(field(t.X, .85, t.seed+3)/.035)**2)*sm((field(t.X, 1.2, t.seed+4)+.1)/.4); c = lay(c, (236, 254, 255), .85*cr); e = np.exp(-(t.edge/.07)**2); c = lay(c, GLOW, .75*e); return c, .02*cr*0, 70+0*a
def leafp(t):
    """leaf of the rift berry: green, darker at the stalk, a brown tip, pale veins, a paler under side"""
    top = t.cc < .5; x = np.where(top, t.cc*4-1, 1-(t.cc-.5)*4); y = t.rr; c = np.zeros(t.shape+(3,))+np.array((112, 146, 74), float); c = lay(c, (60, 96, 66), .8*sm((.40-y)/.4)); c = lay(c, (152, 112, 66), .75*sm((y-.82+.10*np.abs(x))/.14)); a = field(t.X, .7, t.seed); c = lay(c, (142, 164, 88), .5*sm((a-.3)/.15)); v = np.exp(-(x/.055)**2); sv = np.exp(-(((y*6.5-np.abs(x)*1.5) % 1-.5)/.07)**2)*sm((1-np.abs(x))/.3)*sm((np.abs(x)-.03)/.1); c = lay(c, (178, 190, 122), .85*v+.55*sv*(1-v)); c = np.where(top[..., None], c, lay(c, (128, 136, 104), .55+0*a)); return c, np.where(top, -.02*v-.012*sv, .02*v), 150+0*a
pk.MAT.update(bark=bark, fresh=fresh, wrap=wrap, shard=shard, leafp=leafp)
# ---------------------------------------------------------------- shape
class Splitter(Prop):
    def mesh(s):
        """a flat cut has no inside for the toolkit to find, so its outside is given: away from the grip"""
        super().mesh()
        for gi, q in enumerate(s.G):
            if q['mat'] != 'fresh': continue
            m = s.own == gi; t = np.where(m[s.i[:, 0]])[0]; a = s.p[s.i[t]]; f = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]).sum(0)
            if f@(s.p[m].mean(0)-V(0, 0, 22)) < 0: s.i[t] = s.i[t][:, ::-1]
            if s.n[m].sum(0)@(s.p[m].mean(0)-V(0, 0, 22)) < 0: s.n[m] *= -1
        return s
def build(size=2048):
    p = Splitter(seed=6, size=size, over=1 if size > 1024 else 2, angle=47); st = 1.28
    ROOT = {}
    for k in range(4):
        a0 = np.pi*k/2+.50+[.10, -.22, .16, -.12][k]; end = [-21.6, -14.6, -18.4, -11.0][k]; r = [1.85, 1.20, 1.68, 1.40][k]; zz = np.array([15.0, 12.0, 9.0, 5.4, 2.2, -.8, -3.6, -6.4]); zz = np.r_[zz, np.linspace(-9., end, 4 if end < -12 else 2)]; o = lerp(zz, [-21, -14, -9, -4, -.8, 2.2, 5.4, 9., 12., 15.0], [.05, .85, 1.55, 2.1, 2.7, 3.9, 4.9, 4.7, 2.9, .72]); o *= 1+[.02, -.10, .20, .06][k]*np.clip((zz+1)/4, 0, 1); zz[2:5] += [.6, -1.2, -.3, 1.1][k]; o[-1] += 0 if k == 0 else .55; aa = a0+np.radians(lerp(zz, [-21, -8, 0, 9, 13.4], [470, 215, 85, 14, 0])); P = np.stack([o*np.cos(aa), o*np.sin(aa), zz], 1); q = np.linspace(0, 1, len(P)); C, R = rows(P, r*lerp(q, [0, .25, .6, .85, 1], [.60, 1.0, .95, .66, .07]), st); m = len(C)
        g = np.random.default_rng(90+k); R = R*(1+np.r_[0, nd.gaussian_filter1d(g.normal(0, .11, m-2), .7), 0]); ROOT[k] = C, R; p.add(f'root{k}', pipe(C, R, 30+k, at=lerp(C[:, 2], [-12, -6, 4], [.84, .88, .93])), 'bark', shave=-8.5+[0, .8, -.6, 1.4][k])
    C, R = rows([(-.1, 0, 2.3), (0, 0, .4), (.1, 0, -4), (0, 0, -10), (0, 0, -16)], [.35, 1.25, 1.75, 1.35, .5], 2.3); p.add('heart', pipe(C, R, 8, twist=.16), 'bark', density=.55, shave=-8.0)
    C, R = rows([(0, 0, 15.2), (0, 0, 13.2), (.1, 0, 11.6), (.2, -.1, 10.3)], [1.4, 1.85, 1.0, .25], 1.3); p.add('neck', pipe(C, R, 9), 'bark', density=.6)
    for i, (k, z0, L, rr, turn) in enumerate(((2, 8.6, 3.0, .74, .5), (3, 4.6, 3.0, .70, -.4), (1, 1.8, 2.5, .58, .6), (0, -2.4, 3.0, .66, .5), (2, -5.4, 2.4, .52, .5))):      # thin roots start on the middle line of a thick one, so no blunt end shows
        C0, R0 = ROOT[k]; j = np.argmin(np.abs(C0[:, 2]-z0)); b, w = C0[j], R0[j]; o = nz(V(b[0], b[1], 0)); d = nz(C0[j+1]-C0[j-1]); d = d if d[2] < 0 else -d; s = np.cross(V(0, 0, 1), o)*turn; e = w+.10
        C, R = rows([b, b+o*e*.80+d*1.8, b+o*(e+L*.16)+s*.9+d*3.2, b+o*(e+L*.10)+s*1.9+V(0, 0, -5.4), b+o*(e-L*.10)+s*2.5+V(0, 0, -7.0)], [rr*.8, rr*1.0, rr*.80, rr*.46, .04], 1.05); p.add(f'hair{i}', pipe(C, R, 60+i, (.95, .95), n=6), 'bark')
    # crown: the stem goes on as the first cut branch, two more leave it
    def stub(name, P, R, seed, n, tilt, **k):
        C, r = rows(P, R, 1.25); G = pipe(C, r, seed, cap1=False, twist=.03, sides=6, **k); d = nz(C[-1]-C[-2]); m = nz(d+V(*tilt)); G[-1] -= np.outer((G[-1]-C[-1])@m/(d@m), d); G[-2] -= np.outer(.5*(G[-1]-C[-1])@m*0, d); c0 = G[-1][:-1].mean(0); lip = c0+(G[-1]-c0)*.90+m*.10; p.add(name, np.concatenate([G, lip[None]]), 'bark', density=1.1); c1 = lip[:-1].mean(0); p.add(name+'cut', np.array([np.repeat(c1[None], len(lip), 0), c1+(lip-c1)*.55, lip]), 'fresh', density=1.2)
    d = lambda az, tl: V(np.cos(np.radians(az))*np.sin(np.radians(tl)), np.sin(np.radians(az))*np.sin(np.radians(tl)), np.cos(np.radians(tl))); c = V(.1, 0, 25.0)
    stub('stem', [(0, 0, 22.9), (.05, 0, 24.0), c+V(-.1, 0, .3), c+d(200, 34)*3.0+V(.15, 0, .3), c+d(200, 38)*5.6], [1.66, 1.86, 2.05, 1.52, 1.40], 11, 12, (-.35, -.1, .0)); stub('stubB', [c+V(0, 0, .1), c+d(322, 40)*1.3, c+d(322, 44)*2.6+V(0, 0, .1), c+d(322, 47)*4.7], [1.05, 1.52, 1.30, 1.15], 13, 12, (.35, -.2, -.1)); stub('stubC', [c+V(0, 0, .2), c+d(85, 27)*1.6, c+d(85, 27)*3.2+V(0, 0, .15), c+d(85, 30)*6.2], [1.10, 1.58, 1.40, 1.22], 14, 12, (.05, .45, -.1))
    # rubber: one sleeve with a step for every turn, each turn lies a little askew over the last
    n = 12; a = np.linspace(0, 2*np.pi, n+1); g = np.random.default_rng(3); G = []; W = 9; z = np.linspace(14.2, 23.7, W+1); tl = [(g.uniform(.05, .13), g.uniform(-.5, .5)+np.pi*(i % 2)) for i in range(W+1)]
    for i in range(W):
        for f, dr in ((.02, .14), (.10, .30), (.99, .19)):
            zz = z[i]+(z[i+1]-z[i])*f; A, ph = tl[i] if f < .5 else tl[i+1]; r = lerp(zz, [14, 16, 19, 23.5], [2.10, 1.80, 1.66, 1.70])+dr; R = r*(1+.022*np.cos(3*a+.4)+.012*np.cos(5*a+i)); G.append(np.stack([R*np.cos(a), R*np.sin(a), zz+A*1.7*np.cos(a-ph)], 1))
    G = [np.repeat([[0, 0, 14.6]], n+1, 0)]+G+[np.stack([1.55*np.cos(a), 1.55*np.sin(a), 0*a+23.85], 1), np.repeat([[0, 0, 23.7]], n+1, 0)]; p.add('sleeve', np.array(G), 'wrap', density=1.15)
    K = V(-.45, -2.12, 23.05); u, o = V(1, 0, .0), V(0, -1, 0); p.add('knot', knot(K, u, V(0, 0, 1), o, (.62, .50, .42)), 'rubber', density=1.2); p.add('tail1', tail(K, (1, -.1, -.45), (.05, -1, 0), 2.1, .36, .12, .10), 'rubber', density=1.2); p.add('tail2', tail(K, (-.75, -.05, -.9), (-.1, -1, 0), 1.6, .36, .12, .12), 'rubber', density=1.2)
    # the shard: rings that share their corners, a slanted point at both ends
    m = 6; g = np.random.default_rng(4); a = np.arange(m)*2*np.pi/m+g.uniform(-.16, .16, m); w = g.uniform(.90, 1.08, m); G = [np.repeat([[.3, -.2, 11.3]], m, 0)]
    for zz, r, s in ((9.4, 2.0, .5), (6.9, 3.10, .7), (5.6, 3.02, -.6), (3.2, 1.75, .5)): G.append(np.stack([r*w*np.cos(a), r*w*np.sin(a), zz+s*np.cos(a*2+zz)*.6], 1))
    G.append(np.repeat([[-.2, .1, 1.5]], m, 0)); G = np.array(G); G = np.concatenate([G, G[:, :1]], 1); B = np.repeat(np.arange(6.)[:, None], m+1, 1); p.add('shard', G, 'shard', density=1.15, ao=0., maps=dict(band=B)); p.G[-1]['facet'] = m
    # one twig with three leaves
    C, R = rows([(1.7, -1.5, 27.0), (2.4, -2.3, 27.6), (3.05, -2.9, 28.5)], [.42, .36, .26], .8); p.add('twig', pipe(C, R, 70, (.95, .95), n=5), 'bark')
    for i, (q, dr, up, L, w) in enumerate((((2.75, -2.7, 28.0), (.95, -.1, .30), (-.25, -.75, .65), 5.6, 1.95), ((2.95, -2.85, 28.1), (.25, .05, 1), (-.35, -1, .1), 4.8, 1.65), ((2.5, -2.4, 27.6), (.35, -.8, -.45), (.1, -.5, .8), 4.0, 1.4))):
        dr = nz(V(*dr)); up = V(*up); up = nz(up-dr*(up@dr)); s = np.cross(dr, up); f = np.array([0, .10, .28, .50, .72, .89, 1.]); hw = w*np.sin(np.pi*f**.72)**.85; hw[0] = .10; hw[-1] = 0; h = .9*np.sin(f*2.2)*.5-.9*f**2; G = []
        for j in range(len(f)):
            y = np.array([-1, -.5, 0, .5, 1, .5, 0, -.5, -1.]); hh = h[j]+.34*np.abs(y)*hw[j]+np.array([0, .05, .035, .05, 0, -.04, -.05, -.04, 0])*(hw[j] > 0); G.append(V(*q)+dr*L*f[j]+np.outer(y*hw[j], s)+np.outer(hh, up))
        G = np.array(G); p.add(f'leaf{i}', np.concatenate([np.repeat(G[:1].mean(1, keepdims=True), 9, 1), G]), 'leafp', density=1.1, ao=.12)
    return p
# the shard needs a round value that jumps from face to face: bands by row, not blended
def shard_(t): t.n = 6; t.band = np.floor(t.band+1e-6); return shard(t)
pk.MAT['shard'] = shard_
def spill(t, c, H, r):
    """light of the shard on the wood round it"""
    g = nz(np.cross(np.gradient(t.X, axis=0), np.gradient(t.X, axis=1))); mid = t.X.mean(1, keepdims=True); g *= np.sign((g*(t.X-mid)).sum(-1).mean()) or 1; d = SH-t.X; d[..., 2] -= np.clip(d[..., 2], -3.4, 3.4); l = np.linalg.norm(d, axis=-1); k = np.clip((g*d).sum(-1)/np.maximum(l, .1)+.25, 0, 1)*np.exp(-np.maximum(l-2.6, 0)/1.3)*(np.abs(t.X[..., 2]-SH[2]) < 7.5); return k
def make(out, size=2048):
    p = build(size)
    for q in p.G:
        if q['mat'] == 'bark': q['paint'] = lambda t, c, H, r: (lay(c, (70, 150, 160), .35*spill(t, c, H, r)), H, r)
        if q['mat'] == 'shard': q['paint'] = lambda t, c, H, r: (c*.22, H, r)            # the light map carries the color, so daylight does not wash it out
    p.save(out, reach=1.5)
    keep = p.im                                                                   # second round: only the light
    for q in p.G:
        q['paint'] = (lambda t, c, H, r: (np.array((16, 128, 150.))*spill(t, c, H, r)[..., None], H, r)) if q['mat'] == 'bark' else (lambda t, c, H, r: (c, H, r)) if q['mat'] == 'shard' else (lambda t, c, H, r: (c*0, H, r))
    p.paint(reach=1.5); e = p.im['c']; e[p_bg(p)] = 0; Image.fromarray(e.clip(0, 255).round().astype(np.uint8)).resize((size, size), Image.LANCZOS).save(out+'/prop_e.png', optimize=True); p.im = keep; return p
def p_bg(p): return (np.abs(p.im['c']-[60, 48, 36]).sum(-1) < 1e-6)
def far(p):
    """the version for other players: the same strips and the same sheet, every second row and column left out"""
    for q in p.G:
        g, (R, C), n = q['g'], q['g'].shape[:2], q['name']
        if q['mat'] in ('shard',): continue
        if n == 'sleeve': r = [0, 2]+[i for i in range(4, R-2) if (i-1) % 6 == 5]+[R-3, R-2, R-1]
        else: r = list(range(0, R, 2))+[1, R-2, R-1]
        if q['mat'] == 'fresh': r = [0, R-1]
        r = np.unique(np.r_[r, q['cuts']]).astype(int); c = np.arange(0, C, 2) if (C-1) % 2 == 0 and C > 7 and q['mat'] != 'fresh' and not n.startswith(('stem', 'stub')) else np.arange(C)
        q['cuts'] = np.searchsorted(r, q['cuts']); q['v'] = q['v'][r]; q['g'] = g[r][:, c]
    p.mesh(); return p
def dump(p, f): json.dump(dict(p=enc(p.p.astype(np.float32)), n=enc(p.n.astype(np.float32)), u=enc(p.u.astype(np.float32)), i=enc(p.i.astype(np.uint32)), parts=[q['name'] for q in p.G], mats=[q['mat'] for q in p.G], own=p.own.tolist()), open(f, 'w'))
if __name__ == '__main__':
    p = make(sys.argv[1]); n = np.bincount(p.own[p.i[:, 0]], minlength=len(p.G)); print(' '.join(f"{q['name']}:{k}" for q, k in zip(p.G, n))); far(p); dump(p, sys.argv[1]+'/far.json'); print('far'); p.check()
