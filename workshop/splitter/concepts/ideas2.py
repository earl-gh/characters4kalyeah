"""Three more concepts, made after the root was approved, to see if one can beat it. python3 ideas2.py OUT [5 6 7]
5 the split bamboo, 6 the tooth of the lightning, 7 the nail of the ancestors. Rough color, 0 is the ground when planted."""
from ideas import *
import ideas
CY = (46, 222, 255)
def smax(a, b, k): return -smin(-a, -b, k)
def save(c, parts, k, rgb, glow, lamp):
    f = f'{OUT}/c{k}.json'; c.out(parts, f); J = json.load(open(f))
    for q in J: q['rgb'] = rgb[q['name']]; q['glow'] = int(q['name'] in glow)
    json.dump(dict(parts=J, lamp=lamp), open(f, 'w'))
def cut(D, *a):
    for x in a: D = np.maximum(D, x)
    return D
def turned(X, az): a = np.radians(az); return X[..., 0]*np.cos(a)+X[..., 1]*np.sin(a), -X[..., 0]*np.sin(a)+X[..., 1]*np.cos(a)
def bamboo():
    """the first people of the old story came out of a bamboo that split in two. This one split on a rift: two halves, two worlds, and the tear stands open between them"""
    c = Clay((-11, -7, -23.5), (11.5, 7, 37)); X = c.X; Z = X[..., 2]
    node = lambda z0, r: lambda a, th, rr: 1+0*a
    P = [(0, 0, 25.0), (0, 0, 21), (0, 0, 12), (.1, 0, 6), (0, 0, -3), (0, 0, -24)]; T, _ = c.tube(P, [1.95, 1.80, 1.86, 2.45, 2.65, 2.6])
    # joints of the culm: a sharp ring and a soft swell above it
    for z0 in (12.3, 1.8, -9.0): d = Z-z0; T = T-.34*np.exp(-(d/.22)**2)-.16*np.exp(-((d-.55)/.5)**2)+.10*np.exp(-((d+.45)/.25)**2)
    solid = T.copy(); hollow, _ = c.tube([(0, 0, -8), (0, 0, -24)], [1.75, 1.85]); hollow = np.maximum(hollow, Z+9.6)
    slant = ((X-V(0, 0, -11.0))@nz(V(1, -.25, -.30))); T = np.maximum(T, -hollow); side = (X-V(-1.4, 0, -21.4))@nz(V(1, -.35, -.215)); W = np.maximum(T, side)       # the long slanted cut of a bamboo spear
    s2 = (X-V(-1.7, 0, -21.4))@nz(V(-.55, .9, -.25)); s3 = (X-V(-1.7, 0, -21.4))@nz(V(-.45, -.95, -.25)); W = cut(W, s2-.25, s3-.25)
    # the two halves: green outside, pale inside, they lean apart and curl
    H = []; mouth = np.full(c.n, 9., np.float32)
    for sg, top, R in ((-1, 35.4, [1.9, 2.05, 2.5, 2.7, 2.45, 1.7]), (1, 32.4, [1.9, 2.05, 2.4, 2.5, 2.25, 1.6])):
        ax = [0, .25, 1.7, 3.3, 4.6, 5.5]; zs = np.linspace(21.5, top, 6); A = [(sg*a, 0, z) for a, z in zip(ax, zs)]; O, _ = c.tube(A, R); I, _ = c.tube(A, [r-.62 for r in R]); a = lerp_(Z, zs, ax); D = smax(O, -I, .16); D = smax(D, (a-.15-sg*X[..., 0])*.85, .16); D = np.maximum(D, (X-V(sg*4.6, 0, top-1.2))@nz(V(sg*.55, .5*sg, 1))); H.append(D); mouth = np.where(sg*X[..., 0] > 0, np.minimum(I, 9), mouth)
    up = np.clip((Z-23.2)/.3, 0, 1); W = np.where(Z > 24.2, 9, W); W = np.minimum(W, np.minimum(np.where(Z > 22, H[0], 9), np.where(Z > 22, H[1], 9)))
    inner = np.minimum.reduce([np.linalg.norm(X[..., :2], axis=-1)*0+9]); g = np.full(c.n, .74, np.float32); g = np.where(Z < -9.6, np.where(np.minimum(np.abs(hollow), np.abs(side)) < .22, .98, .74), g)
    pale = np.zeros(c.n, bool)
    for sg in (-1, 1): pass
    # inside of the halves is pale: nearer to the inner wall than to the outer one
    g = np.where((Z > 23.6) & (mouth < .30), 1.0, g)
    # green stem marks: two darker bands under the joints
    for z0 in (12.3, 1.8, -9.0): g = np.where(np.abs(Z-z0+.55) < .38, .90, g)
    # the tear: a flame shaped rift, flat and jagged
    F = [(0, 21.6), (1.5, 24.4), (1.15, 26.2), (2.7, 28.3), (1.5, 29.7), (2.0, 31.9), (.75, 33.2), (.5, 37.0), (-.6, 33.4), (-1.7, 32.4), (-1.1, 30.3), (-2.6, 28.0), (-1.2, 26.3), (-1.6, 24.2)]; dd = polyd(F, X[..., 0], Z); tear = np.maximum((np.abs(X[..., 1])-np.minimum(-dd*.75, 1.1))*.8, dd*.8)
    crack = np.maximum((np.abs(X[..., 0]-lerp_(Z, [3, 4.6, 6, 7.6, 9.2, 10.6, 12], [.1, .5, -.5, .45, -.45, .4, -.1]))-.52*np.clip((Z-3)/5, 0, 1)*np.clip((12.4-Z)/2.5, 0, 1))*.7, np.maximum(3.2-Z, Z-13)); W = np.maximum(W, -np.maximum(crack, X[..., 1]+1.2)); inside, _ = c.tube([(0, 0, 12.2), (0, 0, 7), (0, 0, 3)], [1.1, 1.6, 1.4])
    br, f = c.tube([(1.2, -.5, 2.2), (3.6, -1.2, 3.6), (5.3, -1.6, 6.2)], [1.05, .82, .70], cut1=(.4, 0, .8)); W = smin(W, br, .5)
    lv = np.minimum.reduce([leaf(c, (5.2, -1.6, 5.6), (.8, -.2, -.35), (.3, -.5, 1), 5.6, .85), leaf(c, (4.9, -1.6, 5.2), (.45, -.75, -.65), (.4, -.6, .8), 4.6, .75)])
    U = [c.band(solid, (0, 0, q), (e, .04, 1), .48, .24, 4) for q, e in ((22.0, .06), (21.05, -.05), (20.1, .05))]+[c.band(solid, (0, 0, q), (e, .04, 1), .48, .20, 4) for q, e in ((14.6, .05), (13.7, -.04))]+[tie(c, (-.2, -2.15, 21.2), (1, 0, 0), (0, -1, 0), 2.6)]
    save(c, [('bamboo', W, g), ('rubber', np.minimum.reduce(U), .5), ('tear', np.minimum(tear, inside), 1.), ('leaf', lv, .75)], 5, dict(bamboo=(168, 172, 96), rubber=(62, 62, 66), tear=CY, leaf=(112, 150, 74)), ('tear',), [0, -1.2, 28.5])
def lerp_(x, a, b): return np.interp(x, a, b)
def polyd(P, x, z):
    """distance to the outline of a flat polygon, below zero inside"""
    P = np.array(P, float); d = np.full(x.shape, 1e9); s = np.ones(x.shape)
    for a, b in zip(P, np.roll(P, -1, 0)):
        e = b-a; wx, wz = x-a[0], z-a[1]; t = np.clip((wx*e[0]+wz*e[1])/(e@e), 0, 1); d = np.minimum(d, (wx-e[0]*t)**2+(wz-e[1]*t)**2); c1, c2, c3 = z >= a[1], z < b[1], e[0]*wz > e[1]*wx; s = np.where((c1 & c2 & c3)|(~c1 & ~c2 & ~c3), -s, s)
    return s*np.sqrt(d)
def tooth():
    """old people call a strange stone in the ground a tooth of the lightning. Here a bolt really stayed in the soil of the rift and turned to stone. The light still runs in it. The children set it in a branch"""
    c = Clay((-10.5, -8, -23.5), (10.5, 8, 34)); X = c.X; Z = X[..., 2]
    def bar(a, b, ra, rb, roll=0, n=5):                          # a faceted, tapered piece of the bolt, with points at both ends
        a, b = V(*a), V(*b); e = b-a; L = np.linalg.norm(e); e = e/L; u = nz(np.cross(e, V(0, 1, .05))); w = np.cross(e, u); q = X-a; t = q@e; m = np.clip(t, 0, L); r = ra+(rb-ra)*m/L; d = np.full(c.n, -9., np.float32)
        for k in range(n): th = roll+2*np.pi*k/n; d = np.maximum(d, q@(u*np.cos(th)+w*np.sin(th))+.75*np.abs(t-m)-r)
        return d*.8
    M = [(.1, 0, 18), (1.4, 0, 10.2), (-2.6, .3, 5.4), (2.0, -.2, -2.4), (-1.0, .2, -8.0), (.9, 0, -13.0), (0, 0, -21.8)]; R = [1.7, 2.45, 2.7, 2.35, 1.95, 1.4, .06]
    B = [((1.4, 0, 10.2), (6.0, -1.0, 7.6), 1.7, 1.15), ((6.0, -1.0, 7.6), (7.0, -1.3, 4.0), 1.15, .75), ((-2.6, .3, 5.4), (-6.9, .9, 3.4), 1.8, 1.0), ((-2.6, .3, 5.4), (-3.2, -4.6, 7.2), 1.5, .85), ((2.0, -.2, -2.4), (4.8, 1.6, -5.6), 1.4, .55), ((.4, 0, 2.0), (2.6, 4.6, .4), 1.4, .8), ((-.6, .2, -7.4), (-3.6, -.8, -10.6), 1.1, .2)]
    D = np.minimum.reduce([bar(M[k], M[k+1], R[k], R[k+1], .4*k) for k in range(6)]+[bar(*b, .3*k) for k, b in enumerate(B)]); core = np.minimum.reduce([bar(M[k], M[k+1], R[k]*.60, R[k+1]*.60, .4*k) for k in range(5)]+[bar(b[0], b[1], b[2]*.55, b[3]*.60, .3*k) for k, b in enumerate(B)])
    for tip, bk in (((7.0, -1.3, 4.0), 1), ((-6.9, .9, 3.4), 2), ((-3.2, -4.6, 7.2), 3), ((2.6, 4.6, .4), 5)): e = nz(V(*tip)-V(*B[bk][0])); pl = (X-V(*tip))@nz(e+V(.25, .1, .2)); near = np.linalg.norm(X-V(*tip), axis=-1)-3.2; D = np.maximum(D, np.minimum(pl, -near)); core = np.maximum(core, np.minimum(pl+.22, -near))       # broken ends: the bolt is a pipe, light inside
    g = np.random.default_rng(6); Q = np.array(M)                                                      # the light breaks out along the ridge
    way = np.full(c.n, 9., np.float32)
    for sy in (-1, 1):
        for k in range(1, 5): a, b = Q[k], Q[k+1]; e = b-a; t = np.clip(((X[..., 0]-a[0])*e[0]+(Z-a[2])*e[2])/(e[0]**2+e[2]**2), 0, 1); z = .30*np.sin(t*9+k); way = np.minimum(way, np.hypot(X[..., 0]-a[0]-e[0]*t-z, Z-a[2]-e[2]*t)-lerp_(k+t, [1, 2, 4, 5], [.62, .78, .5, .1]))
    way = np.maximum(way, -(np.abs(X[..., 1])-.6)); D = np.maximum(D, -way); glow = np.maximum(core, -9); glow = np.maximum(glow, np.minimum(D+9, 9)*0+core)
    T, ft = c.tube([(.1, 0, 32.0), (.1, 0, 28.6), (0, 0, 25), (0, 0, 20), (.1, 0, 15.6), (.5, 0, 12.4)], [1.95, 1.9, 1.78, 1.78, 2.5, 2.9], poly(8, .02, .2, .5, .04, 4), cut0=(-.3, .3, .9)); st, _ = c.tube([(.2, 0, 26.8), (2.9, -.5, 28.8), (4.3, -.8, 31.2)], [1.6, 1.25, 1.1], poly(7, 0, 0, .7), cut1=(.4, 0, .7)); T = smin(T, st, .8); th = np.arctan2(X[..., 1], X[..., 0]); nn = c.noise(2.2, 4)
    claw = np.sin(3*th+.6+.18*Z)*2.1+13.4; J = np.maximum(T, (claw-Z)*.6); J = np.maximum(J, -np.maximum(D-.05, Z-15.4)); fur = np.sin(9*th+1.6*nn+.12*Z); J = J+.09*np.clip(-fur, 0, 1)*(Z < 31.2)
    U = [c.band(T, (0, 0, q), (e, .04, 1), .50, .30, 4.2) for q, e in zip(np.arange(17.6, 25.4, .93), [.05, -.03, .04, -.05, .03, -.04, .05, -.03, .04])]+[tie(c, (-.2, -2.2, 24.3), (1, 0, 0), (0, -1, 0), 2.6)]
    save(c, [('stone', D, .74+.08*c.noise(1.5, 3).clip(-1, 1)), ('wood', J, np.where(ft_cut(X, Z), .98, .74-.14*np.clip(-fur, 0, 1))), ('rubber', np.minimum.reduce(U), .5), ('light', glow, 1.)], 6, dict(stone=(104, 116, 142), wood=(158, 112, 82), rubber=(62, 62, 66), light=CY), ('light',), [0, -3.4, 5.5])
def ft_cut(X, Z): return ((X-V(.1, 0, 31.8))@nz(V(-.3, .3, .9)) > -.25) & (X[..., 0] < 2.4)
def nail():
    """the ancestors sealed the rift. This is one of their nails. The children pulled it out, and a piece of the Bridge came with it, still cracked and glowing. What closed the rift now opens it"""
    c = Clay((-11.5, -10.5, -23.5), (11.5, 10.5, 34)); X = c.X; Z = X[..., 2]; tw = np.radians(np.interp(Z, [-14, 0, 14, 26], [0, 45, 225, 225])); lean = .25*np.sin(Z*.16); x = X[..., 0]-lean; y = X[..., 1]; u, v = x*np.cos(tw)+y*np.sin(tw), -x*np.sin(tw)+y*np.cos(tw); r = np.interp(Z, [-21.6, -19, -12, -2, 6, 13, 15, 26], [.30, 1.15, 2.15, 2.6, 2.5, 2.0, 1.62, 1.75]); S = np.maximum(np.abs(u), np.abs(v))-r; ch = (np.abs(u)+np.abs(v))/1.414-r*1.30; S = np.maximum(S*.85, ch*.85); S = np.maximum(S, np.maximum(-21.6-Z, Z-29.0))
    g = np.random.default_rng(2)
    for k in range(34): z0 = g.uniform(-17, 13); a = g.integers(4)*np.pi/2+np.radians(np.interp(z0, [-14, 0, 14, 26], [0, 45, 225, 225])); d = V(np.cos(a), np.sin(a), g.uniform(-.10, .10)); rr = np.interp(z0, [-21.6, -12, -2, 6, 13], [.05, 1.55, 2.25, 2.35, 2.05]); pl = (X-V(0, 0, z0))@nz(d)-rr*.965-np.maximum(np.abs(Z-z0)-1.1, 0)*1.6; S = np.maximum(S, np.minimum(pl, S+.22))
    # head: four hammer blows on a thick square cap, a little askew
    q = X-V(.2, 0, 27.4); n0 = nz(V(.12, .05, 1)); h = q@n0; rad = np.maximum(np.abs(q[..., 0]*np.cos(.3)+q[..., 1]*np.sin(.3))-5.0, np.abs(-q[..., 0]*np.sin(.3)+q[..., 1]*np.cos(.3))-4.6); ph = np.arctan2(q[..., 1], q[..., 0]); rad = np.maximum(rad, np.hypot(q[..., 0], q[..., 1])-5.9-.22*np.sin(5*ph+1)); Hd = np.maximum(rad, -h-.2+.10*np.maximum(rad+3, 0)); 
    for k in range(4): a = .3+np.pi/4+k*np.pi/2; Hd = np.maximum(Hd, (q-V(0, 0, 4.1-.18*k))@nz(V(np.cos(a)*.42, np.sin(a)*.42, 1)))
    S = smin(S, Hd*.9, .35)
    # the piece of the Bridge it tore out: thick, broken outline, two layers, silver over stone
    P = [(-10.0, -1.6), (-6.6, -4.2), (-5.4, -8.2), (-.8, -6.4), (3.2, -8.8), (5.4, -5.0), (7.0, -4.2), (6.6, .2), (9.2, 3.4), (4.6, 5.0), (2.2, 8.6), (-2.6, 6.2), (-6.2, 7.0), (-6.4, 2.6)]; d2 = polyd(P, X[..., 0], y); hz = Z-.26*X[..., 0]-.10*y-3.4; low = [(a*.80-.4, b*.80) for a, b in P]; d3 = polyd(low, X[..., 0], y); plate = np.maximum(d2+.25*np.maximum(hz-.5, 0), np.abs(hz-.25)-.95); nl = c.noise(1.9, 8); base = np.maximum(d3+.50*np.maximum(-hz-2.0, 0)+.9*nl.clip(-1, 1), np.abs(hz+4.5)-3.85+.8*nl.clip(-1, 1)*(hz < -2))*.8
    cr = [[(0, 0), (-2.6, -1.9), (-3.4, -4.0), (-8.4, -7.5)], [(0, 0), (2.6, -2.2), (2.4, -4.2), (5.7, -9.6)], [(0, 0), (3.3, 1.1), (4.6, 2.6), (10.7, 4.3)], [(0, 0), (-.9, 3.0), (.5, 4.4), (-0.6, 9.6)], [(0, 0), (-3.2, .9), (-4.6, .2), (-10.7, 0.9)]]; o = np.full(c.n, 9., np.float32); xx = X[..., 0]
    for L_ in cr:
        L_ = np.array(L_, float); n = len(L_)-1
        for i in range(n): a, b = L_[i], L_[i+1]; e = b-a; t = np.clip(((xx-a[0])*e[0]+(y-a[1])*e[1])/(e@e), 0, 1); o = np.minimum(o, np.hypot(xx-a[0]-e[0]*t, y-a[1]-e[1]*t)-(.62-.36*(i+t)/n))
    ring = np.hypot(xx, y)-3.15; gap = np.minimum(o, ring); plate = np.maximum(plate, -gap); base = np.maximum(base, -np.maximum(gap+.12, -hz-1.9)); glow = np.maximum(np.maximum(d3+.35, np.abs(hz+.75)-.75), gap-.25); glow = np.minimum(glow, np.maximum(np.maximum(d3+.12, np.abs(hz+.27)-.16), -9))
    U = [c.band(S, (.1, 0, z0), (e, .03, 1), .50, .36, 3.4) for z0, e in zip(np.arange(16.4, 25.4, .95), [.05, -.03, .04, -.05, .03, -.04, .05, -.03, .04, -.05])]+[tie(c, (-.2, -2.3, 24.2), (1, 0, 0), (0, -1, 0), 2.6)]
    save(c, [('iron', S, .74+.09*c.noise(1.3, 4).clip(-1, 1)), ('silver', plate, .85), ('stone', base, .72+.10*nl.clip(-1, 1)), ('rubber', np.minimum.reduce(U), .5), ('light', glow, 1.)], 7, dict(iron=(112, 100, 98), silver=(176, 184, 192), stone=(128, 122, 112), rubber=(62, 62, 66), light=CY), ('light',), [0, -2.5, 6.6])
if __name__ == '__main__':
    OUT = ideas.OUT = sys.argv[1]
    for k in sys.argv[2:] or '567': {'5': bamboo, '6': tooth, '7': nail}[k]()
