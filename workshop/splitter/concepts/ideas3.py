"""Four blunt concepts. The user: stab only means that it is forced into the Bridge, it need not be sharp. "make more concepts like the bamboo pole". Then: "its not necessary to have something inside it can be normal", so nothing glows here
python3 ideas3.py OUT [8 9 10 11]   8 stamping tubes, 9 stilt, 10 stick broom, 11 fence post. 0 is the ground when planted, every one goes 14 cm deep."""
from ideas2 import *
import ideas2
LO = -14.
def bam(c, P, R, nodes, wall=.5, top=True):
    """a bamboo with joints, sawn flat at both ends. Gives the wood, the hollow and the gray"""
    T, _ = c.tube(P, R, cut0=(0, 0, -.3), cut1=(.12, 0, .6)); I, _ = c.tube(P, [r-wall for r in R]); Z = c.X[..., 2]; g = np.full(c.n, .74, np.float32)
    for z in nodes: d = Z-z; T = T-.30*np.exp(-(d/.20)**2)-.15*np.exp(-((d-.6)/.5)**2)+.09*np.exp(-((d+.45)/.25)**2); g = np.where(np.abs(d+.7) < .55, .86, g); g = np.where(np.abs(d) < .16, .58, g)
    return T, I, g
def slit(c, x, y, z0, z1, w, az=0., zig=.28):
    """a crack along the grain, open to the inside: below zero where the wood goes"""
    u, v = turned(c.X-V(x, y, 0), az); Z = c.X[..., 2]; q = np.linspace(z0, z1, 7); m = lerp_(Z, q, [0, zig, -zig, zig*.9, -zig*.8, zig*.6, 0]); f = np.clip((Z-z0)/(z1-z0), 0, 1); return np.maximum(np.maximum((np.abs(v-m)-w*np.clip(np.sin(np.pi*f), 0, 1)**.6)*.8, -u), np.maximum(z0-Z, Z-z1))
def tubes():
    """tongatong: the people of Kalinga stamp bamboo tubes on the ground, and each length has its own voice. Three of them tied together. The bottom is closed, the top is open"""
    c = Clay((-8, -7, -15.5), (8, 7, 48)); Z = c.X[..., 2]; W = np.full(c.n, 9., np.float32); G = np.full(c.n, .74, np.float32); al = []
    for x, y, r, top, nd_, az, lean in ((-.2, .9, 2.1, 45, (-6, 7.5, 19.5, 33.5), -100, .5), (2.95, -1.7, 2.35, 23, (-7.5, 5, 17.5), -60, .5), (-2.75, -2.1, 2.15, 14.5, (-5, 9), -115, -.5)):
        P = [(x, y, LO), (x, y, (LO+top)/2), (x+lean, y, top)]; T, I, g = bam(c, P, [r+.10, r, r-.02 if top < 40 else 1.95], nd_, .48); al.append(T); hole = np.maximum(I, nd_[-1]+1.2-Z); D = np.maximum(T, -hole)
        G = np.where(D < W, np.where((I < .16) & (Z > nd_[-1]+1), 1.02, g), G); W = np.minimum(W, D)
    U = [c.band(np.minimum.reduce(al), (0, -.8, q), (e, .03, 1), .46, .26, 9) for q, e in ((1.8, .04), (2.7, -.04), (3.6, .03), (11.0, -.03), (11.9, .04), (12.8, -.03))]+[c.band(al[0], (.1, .9, q), (e, .03, 1), .46, .26, 4) for q, e in ((25.2, .05), (26.1, -.04), (27.0, .04), (30.6, -.05), (31.5, .04))]+[tie(c, (.2, -4.6, 12.0), (1, 0, 0), (0, -1, 0), 2.6)]
    save(c, [('bamboo', W, G), ('rubber', np.minimum.reduce(U), .5)], 8, dict(bamboo=(196, 170, 96), rubber=(62, 62, 66)), (), [.3, .8, 47], (LO, 46))
def stilt():
    """kadang-kadang: children walk and race on bamboo stilts. One stilt, with the step for the foot. The step is how you force it in: you jump on it"""
    c = Clay((-7, -7, -15.5), (13, 7, 50)); X = c.X; Z = X[..., 2]; P = [(.2, 0, LO), (0, 0, 0), (-.3, 0, 16), (0, 0, 32), (.9, 0, 46.5)]; nd_ = (-7.5, 4.2, 17.8, 31.0, 40.6); T, I, g = bam(c, P, [2.75, 2.65, 2.35, 2.05, 1.95], nd_, .55); W = np.maximum(T, -np.maximum(I, 41.6-Z)); g = np.where((I < .16) & (Z > 41.5), 1.02, g)
    # the step: a thick wedge of wood that goes through the pole, worn hollow by feet
    st = polyd([(-3.6, 9.2), (-3.6, 11.4), (3.2, 12.0), (6.4, 11.55), (9.6, 12.1), (10.4, 11.5), (10.2, 9.9), (6.2, 8.0), (2.4, 4.6), (1.2, 4.6), (1.2, 9.2)][::-1], X[..., 0], Z); half = 1.45+.55*np.clip((X[..., 0]-1.5)/7, 0, 1); S = smax(st*.9, (np.abs(X[..., 1])-half)*.95, .35); th = c.noise((2.6, .35, .5), 5); S = S+.05*np.clip(th, -1, 1)
    br, _ = c.tube([(.1, .3, 40.4), (-1.6, .8, 42.4), (-2.5, 1.0, 44.6)], [.95, .72, .62], cut1=(-.3, 0, .8)); W = smin(W, br, .45); al = np.minimum(T, S)
    U = [c.band(np.minimum(T, np.maximum(S, X[..., 0]-4.2)), (.8, 0, q), n, .48, .28, 6.5) for q, n in ((10.2, (.42, 0, 1)), (9.6, (.55, .04, 1)), (10.8, (-.40, 0, 1)), (11.2, (-.52, .04, 1)))]+[c.band(T, (0, 0, q), (e, .03, 1), .46, .26, 4.5) for q, e in ((14.2, .04), (15.1, -.04), (33.0, .05), (33.9, -.04), (34.8, .04), (35.7, -.05), (36.6, .04))]+[tie(c, (.2, -2.6, 34.0), (1, 0, 0), (0, -1, 0), 2.6)]
    save(c, [('bamboo', W, g), ('step', S, .76+.07*np.clip(th, -1, 1)), ('rubber', np.minimum.reduce(U), .5)], 9, dict(bamboo=(158, 168, 88), step=(176, 122, 84), rubber=(62, 62, 66)), (), [0, -3.6, 24.5], (LO, 47))
def broom():
    """walis tingting: the stick broom of every yard, made of the ribs of coconut leaves. It stands on its fat bound end. One stick is weak, a bundle is not."""
    c = Clay((-15.5, -13, -15.5), (15.5, 13, 49)); X = c.X; Z = X[..., 2]; g = np.random.default_rng(11); N = 46; W = np.full(c.n, 9., np.float32); G = np.full(c.n, .74, np.float32)
    for k in range(N):
        f = np.sqrt((k+.5)/N); a = k*2.39996; o = V(np.cos(a), np.sin(a), 0); w = 2.0*f; sp = f*g.uniform(8.6, 11.6)+.6; top = 45.5-9.5*f**2+g.uniform(-2.6, 1.6); sw = V(-o[1], o[0], 0)*g.uniform(-1.4, 1.4)
        P = [o*w*1.12+V(0, 0, LO), o*w+V(0, 0, 2), o*w*.86+V(0, 0, 15), o*(w*.95+sp*.10)+V(0, 0, 22), o*(w*.5+sp*.48)+sw*.3+V(0, 0, 22+(top-22)*.5), o*sp+sw+V(0, 0, top)]; r = g.uniform(.36, .46); D, _ = c.tube(P, [r*1.05, r, r, r*.98, r*.92, r*.72], cut0=(0, 0, -.4), cut1=(g.uniform(-.3, .3), .2, .6)); near = D < W; G = np.where(near, g.uniform(.60, .86)*np.clip(1.06-.28*np.clip((Z-24)/22, 0, 1), 0, 1.1), G); W = np.minimum(W, D)
    c.crumb = 12; F, _ = c.tube([(0, 0, LO+1.4), (0, 0, 3), (0, 0, 15), (0, 0, 20)], [1.9, 1.7, 1.5, 1.2]); W = np.minimum(W, F)
    wrap = np.minimum(np.maximum(W, Z-21.5), F); U = [c.band(wrap, (0, 0, q), (e, .03, 1), .50, .30, 4.5) for q, e in list(zip(np.arange(4.4, 17.6, .94), [.05, -.03, .04, -.05, .03, -.04, .05, -.03, .04, -.05, .03, -.04, .05, -.03]))+[(-2.0, .04), (-1.1, -.03)]]+[tie(c, (.2, -2.75, 16.3), (1, 0, 0), (0, -1, 0), 2.6)]
    save(c, [('stick', W, G), ('rubber', np.minimum.reduce(U), .5)], 10, dict(stick=(188, 142, 88), rubber=(62, 62, 66)), (), [0, 0, 36], (LO, 46))
def post():
    """an old fence post from the street, with the last of its paint and a piece of the rail still nailed on. Sun and rain split it from the top. A square block of wood, nothing to cut with"""
    c = Clay((-9, -6, -15.5), (12, 6, 48)); X = c.X; x, y, Z = X[..., 0], X[..., 1], X[..., 2]; gr = c.noise((.42, .42, 5.5), 3); half = lerp_(Z, [LO, 3, 14, 18, 21, 31, 34, 36.5], [2.85, 2.9, 2.85, 2.5, 1.72, 1.72, 2.3, 2.75]); gap = .42*np.clip((Z-31.5)/12, 0, 1)**1.25; ax = np.where(x > 0, 1, -1)*gap; xx = x-ax; tw = .02*Z; S = smax(np.abs(xx)-half, np.abs(y)-half*.92, .35); S = smax(S, (np.abs(xx)+np.abs(y))/1.414-half*1.18, .3); S = S+.07*np.clip(gr, -1.3, 1.3)*np.clip((half-1.75)*2, .35, 1)
    topz = np.where(x > 0, 42.6+.55*(x-1.5)+.8*np.clip(gr, -1, 1), 45.0+.9*(x+1.5)+.8*np.clip(gr, -1, 1)); S = np.maximum(S, (Z-topz)*.7); S = np.maximum(S, LO-Z+.12*np.clip(gr, -1, 1)); zig = lerp_(Z, [16, 20, 23, 26, 29, 32, 35, 38, 41, 45], [0, .22, -.22, .24, -.2, .15, -.2, .2, -.1, 0]); w = lerp_(Z, [17.5, 20, 31.5, 36, 45], [0, .10, .12, .22, .62]); sp = np.maximum((np.abs(x-zig)-w)*.9, 17.5-Z); body = S.copy(); S = np.maximum(S, -np.maximum(sp, -9)); S = np.where(Z < 31.5, np.maximum(body, -np.maximum(sp, np.abs(np.abs(y)-1.7)-.75)), S)
    # the rail: broken off short, a bent nail still in it
    e = nz(V(1, 0, .10)); q = X-V(0, -3.35, 10.6); a = q@e; b = q@nz(V(-.10, 0, 1)); rail = smax(np.maximum(np.abs(b)-2.0, np.abs(q[..., 1])-.95), np.maximum(-4.6-a+.5*np.clip(gr, -1, 1), (a-7.6-1.0*np.sin(b*2.4)-.8*np.clip(gr, -1, 1))*.6), .2); hr = c.noise((5.5, .42, .42), 8); rail = rail+.06*np.clip(hr, -1.3, 1.3); nails = np.minimum.reduce([np.maximum(np.hypot(x-p, Z-h)-.62, np.abs(y+4.45)-.24) for p, h in ((-1.3, 11.2), (1.4, 9.9))])
    pn = c.noise((1.1, 1.1, 2.6), 21)+.25*gr; paint = (pn > -.15) & (Z < 16.5) & (Z > -1+gr) & (body > -.35); pr = (pn > .1) & (np.abs(q[..., 1]) > .5) & (a < 6.4) & (a > -4.2)
    c.crumb = 60; U = [c.band(body, (0, 0, h), (t, .03, 1), .50, .28, 4) for h, t in zip(np.arange(22.0, 31, .95), [.05, -.03, .04, -.05, .03, -.04, .05, -.03, .04, -.05])]+[tie(c, (.2, -2.2, 29.6), (1, 0, 0), (0, -1, 0), 2.6)]
    al = np.minimum(S, rail); pf = np.where(rail < S, np.where(pr, 1, 0), np.where(paint, 1, 0)).astype(np.float32); pf = nd.gaussian_filter(pf, 1.0)-.5; g = .72+.09*np.clip(np.where(rail < S, hr, gr), -1.4, 1.4)
    save(c, [('wood', np.maximum(al, pf*.5), g), ('paint', np.maximum(al-.05, -pf*.5), g*.5+.42), ('rubber', np.minimum.reduce(U), .5), ('nail', nails, .7)], 11, dict(wood=(150, 112, 84), paint=(206, 214, 200), rubber=(62, 62, 66), nail=(120, 92, 78)), (), [0, -2.6, 38], (LO, 45))
def save(c, parts, k, rgb, glow, lamp, span):
    f = f'{ideas2.OUT}/c{k}.json'; ideas2.save(c, parts, k, rgb, glow, lamp); J = json.load(open(f)); J['span'] = span; json.dump(J, open(f, 'w'))
if __name__ == '__main__':
    ideas.OUT = ideas2.OUT = sys.argv[1]
    for k in sys.argv[2:] or ('8', '9', '10', '11'): {'8': tubes, '9': stilt, '10': broom, '11': post}[k]()
