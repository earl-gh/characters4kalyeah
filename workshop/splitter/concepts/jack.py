"""A real scissor jack, used upright: pushed into a crack, the screw drives the two sides apart. python3 jack.py OUT [0..3]
Every part is one that such a jack has, and all of it follows from one number, the width W. Measures of a small 1 to 1.5 ton jack: about 40 cm long, 10 cm shut, up to 37 cm open.
Parts: foot and head plate with ears, four pressed arms (the pair on the head is narrower and goes inside the pair on the foot), gear teeth where two arms meet, a bearing block and a nut block, screw, thrust bearing, eye, eight pins, crank with a loose sleeve.
x is the way it opens, z the screw, 0 the ground. States: 0 carried, 1 pushed in, 2 time runs out, 3 being taken out."""
from states import *
from skimage.measure import marching_cubes
VOL = [nd.gaussian_filter(np.random.default_rng(i).standard_normal((56,)*3), 1.1, mode='wrap') for i in range(3)]; VOL = [v/v.std() for v in VOL]
def n3(p, sc, i=0): return nd.map_coordinates(VOL[i], (np.asarray(p)/sc).reshape(-1, 3).T, order=1, mode='grid-wrap').reshape(p.shape[:-1])
box = lambda q, b, r=.06: (lambda d: np.linalg.norm(np.maximum(d, 0), axis=-1)+np.minimum(d.max(-1), 0)-r)(np.abs(q)-(np.array(b, float)-r))
cyl = lambda q, ax, r, h, e=.05: (lambda a, b: np.hypot(np.maximum(a, 0), np.maximum(b, 0))+np.minimum(np.maximum(a, b), 0)-e)(np.linalg.norm(np.delete(q, ax, -1), axis=-1)-r+e, np.abs(q[..., ax])-h+e)
cat = np.maximum; add = np.minimum
def smn(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
PAINT, EDGE, STEEL, RUST, GREASE = (98, 72, 136), (142, 118, 172), (168, 170, 172), (132, 84, 58), (58, 50, 44)
def paint(p, n, e, dirt=0., seed=0):
    """old paint: light on edges, chipped to steel on the sharpest places, rust round the chips, dirt from below"""
    a, b = n3(p+seed*7.3, .9), n3(p+seed*3.1, 3.2, 1); c = mix(PAINT, (80, 58, 110), .6*sm(b, .2, 1.8)); c = mix(c, (118, 94, 148), .5*sm(-b, .3, 1.8)); ch = e*1.45+.42*a+.24*b; c = mix(c, EDGE, .8*sm(ch, .35, .75)); c = mix(c, RUST, .9*sm(ch, .86, .95)); c = mix(c, STEEL, sm(ch, 1.0, 1.08)); sp = a+.5*n3(p+5, .45, 2); c = mix(c, RUST, .85*sm(sp, 1.75, 1.95)); return mix(c, (104, 88, 74), dirt*sm(n3(p, 1.6, 2)+.5*n3(p, .6)+.4*b, -.4, 1.6))
def steel(p, n, e, dark=0., seed=0): a = n3(p+seed, 1.0); c = mix(STEEL, (128, 130, 134), sm(a, -.6, 1.4)); c = mix(c, (206, 208, 208), .7*sm(e, .4, .9)); c = mix(c, RUST, .55*sm(n3(p+seed*2., 1.7, 1), .7, 1.8)); return mix(c, GREASE, dark)
def part(m, f, lo, hi, h, col, M=np.eye(3), t=(0, 0, 0), d=.13):
    lo, hi = np.array(lo, float), np.array(hi, float); ax = [np.arange(lo[k], hi[k]+h, h) for k in range(3)]; X = np.stack(np.meshgrid(*ax, indexing='ij'), -1); F = f(X).astype(np.float32); p, i, _, _ = marching_cubes(F, 0, spacing=(h,)*3); p = p+lo; s = lambda q: nd.map_coordinates(F, ((q-lo)/h).T, order=1, mode='nearest'); n = nz(np.stack([s(p+h*np.eye(3)[k])-s(p-h*np.eye(3)[k]) for k in range(3)], -1)); e = np.clip((s(p-n*d)+d)/d, 0, 1)
    if (np.cross(p[i[:, 1]]-p[i[:, 0]], p[i[:, 2]]-p[i[:, 0]])*n[i[:, 0]]).sum() < 0: i = i[:, ::-1]
    c = col(p, n, e); M = np.array(M, float)
    if np.linalg.det(M) < 0: i = i[:, ::-1]
    m.raw(p@M.T+V(*t), n@M.T, c, i)
LA, PG = 17., 1.5                                          # arm length from pin to pin, half the distance of the two pins at a plate
HALF = lambda W: PG+np.sqrt(LA**2-(W/2-2.)**2)
def arm(m, a, b, out, hy, seed):
    """a pressed arm, open to the inside. a: pin at the plate with the teeth, b: pin at the screw. out: the side the closed back shows"""
    a, b = V(*a), V(*b); s = nz(b-a); q = nz(V(*out)-s*(V(*out)@s)); y = np.cross(q, s); M = np.stack([s, y, q], 1); T = .27; ph = 0. if seed % 2 else PI/11
    def f(X):
        x, yy, z = X[..., 0], X[..., 1], X[..., 2]; th = np.arctan2(z, -x); teeth = np.hypot(x, z)-(PG+.17*np.clip(2.4*np.sin(11*th+ph*11), -1, 1)); eye = np.hypot(x-LA, z)-1.15; mid = np.maximum(np.abs(z-.05)-np.interp(x, [0, 3, 8.5, 14, LA], [1.1, 1.18, 1.32, 1.18, 1.0]), np.maximum(-x, x-LA)); o = smn(smn(teeth, mid, .25), eye, .25); fl = cat(o, np.abs(np.abs(yy)-(hy-T/2))-T/2); web = np.abs(z-(np.interp(x, [0, 3, 8.5, 14, LA], [1.1, 1.18, 1.32, 1.18, 1.0])+.05-T/2)); rib = .20*np.exp(-(yy/.62)**4)*sm(x, 3.4, 4.2)*(1-sm(x, 12.8, 13.6)); web = cat(cat(np.abs(z-(np.interp(x, [0, 3, 8.5, 14, LA], [1.1, 1.18, 1.32, 1.18, 1.0])+.05-T/2)+rib)-T/2, np.abs(yy)-hy), np.maximum(2.1-x+.35*(yy/hy)**2, x-(LA-2.3)-.35*(yy/hy)**2)); d = smn(fl, web, .14); hole = np.hypot((x-(LA-3.4))*1., yy)-.42; d = cat(d, -np.maximum(hole, -z)); pins = add(np.hypot(x, z), np.hypot(x-LA, z))-.42; return cat(d, -pins)
    part(m, f, (-2, -hy-.2, -1.9), (LA+1.5, hy+.2, 1.9), .075, lambda p, n, e: mix(paint(p, n, e, .25, seed), GREASE, .75*sm(1.9-np.hypot(p[:, 0], p[:, 2]), 0, .5)*sm(n3(p, .8), -1.2, .6)), M, a)
def pin(m, p, hy, r=.40):
    f = lambda X: smn(cyl(X, 1, r, hy+.12), cyl(np.stack([X[..., 0], np.abs(X[..., 1])-(hy+.22), X[..., 2]], -1), 1, .66, .17, .12), .05); part(m, f, (-.8, -hy-.6, -.8), (.8, hy+.6, .8), .07, lambda p_, n, e: steel(p_, n, e, .15, p[2]), t=p)
def plate(m, sg, W, zc):
    """sg -1: the foot, broad. sg 1: the head, with a notch and small teeth that bite"""
    hz, hy = (5.4, 3.9) if sg < 0 else (4.5, 3.1); ey = 2.36 if sg < 0 else 2.06; T = .30
    def f(X):                                              # z of the part looks to the inside, the outer face is at 0
        u, y, z = X[..., 0], X[..., 1], X[..., 2]; b = cat(cat(np.abs(u)-hz, np.abs(y)-hy), (np.abs(u)+np.abs(y))/1.414-(hz+hy-1.3)/1.414); em = .26*sm(-cat(np.abs(u)-hz+1.0, np.abs(y)-hy+.9), 0, .3); d = cat(b, np.abs(z-T/2-(em if sg < 0 else 0))-T/2); lip = cat(b, cat(-(b+T), z-.75), ) if sg < 0 else cat(cat(np.abs(u)-hz, np.abs(np.abs(y)-hy+T/2)-T/2), z-.95); lip = cat(lip, -z); ear = cat(smn(np.hypot(np.abs(u)-PG, z-2.)-.95, cat(np.abs(u)-2.45, z-1.75), .3), cat(np.abs(np.abs(y)-ey-T/2)-T/2, .02-z)); d = smn(smn(d, lip, .12), ear, .12); d = cat(d, .43-np.hypot(np.abs(u)-PG, z-2.))
        if sg > 0: bite = cat(cat(np.abs(np.abs(u)-2.9)-.9, np.abs(y)-2.4), np.abs(z+.02)-(.16+.16*np.cos(u*2*PI/.6))); d = add(d, bite); d = cat(d, -cat(cat(np.abs(u)-.55, np.abs(y)-9), z-.22))
        else: d = cat(d, .50-np.hypot(np.abs(u)-3.9, y))
        return d
    M = np.stack([V(0, 0, 1), V(0, 1, 0)*1., V(-sg, 0, 0)], 1); part(m, f, (-hz-.2, -hy-.2, -.45), (hz+.2, hy+.2, 3.1), .08, lambda p, n, e: mix(paint(p, n, e, .45, 5+sg), STEEL, .8*sm(-p[:, 2], -.05, .1)*sm(n3(p, 1.2), -.8, .8)), M, (sg*W/2, 0, zc))
def jack(k):
    m = Model(); W = [10., 15.5, 31., 22.][k]; H = HALF(W); zc = 18.2-14 if k == 0 else -4.6; zt, zb = zc+H, zc-H; turn = [0, .5, 2.2, 3.9][k]
    for sg, hy in ((-1, 2.12), (1, 1.80)):
        plate(m, sg, W, zc)
        for j, up in enumerate((1, -1)): arm(m, (sg*(W/2-2), 0, zc+up*PG), (0, 0, zc+up*H), (sg, 0, up*.0), hy, 2*(sg > 0)+j+1); pin(m, (sg*(W/2-2), 0, zc+up*PG), 2.62 if sg < 0 else 2.32)
    for z, top in ((zt, 1), (zb, 0)):                      # the blocks on the screw: bearing on top, nut below
        f = lambda X, top=top: cat(add(smn(cyl(X, 1, 1.12, 1.48, .12), cyl(X, 2, 1.18, 1.45 if top else 1.75, .1), .2), cyl(X, 1, .40, 2.35)), .60-np.hypot(X[..., 0], X[..., 1])); part(m, f, (-1.4, -2.5, -1.9), (1.4, 2.5, 1.9), .07, lambda p, n, e, top=top: steel(p, n, e, .30 if top else .45*np.clip(1.2-np.abs(p[:, 0]), 0, 1), 3+top), t=(0, 0, z)); f = lambda X: cyl(np.stack([X[..., 0], np.abs(X[..., 1])-2.27, X[..., 2]], -1), 1, .68, .15, .10); part(m, f, (-.9, -2.6, -.9), (.9, 2.6, .9), .07, lambda p, n, e: steel(p, n, e, .1, 9), t=(0, 0, z))
    SL = 39.6                                              # the screw keeps its length: what the nut leaves behind sticks out below
    def screw(X): z, r = X[..., 2], np.hypot(X[..., 0], X[..., 1]); w = np.cos(2*PI*z/.62-np.arctan2(X[..., 1], X[..., 0])); th = r-(.56+.11*np.clip(1.6*w, -1, 1)*(1-sm(z, -1.9, -1.6))); return cat(th, cat(z-3.4, -SL-z+.35*sm(r, .3, .7)))
    part(m, screw, (-.8, -.8, -SL-.1), (.8, .8, 3.5), .06, lambda p, n, e: mix(steel(p, n, .4*e, .12, 2), GREASE, .80*(1-sm(np.hypot(p[:, 0], p[:, 1]), .47, .60))*(p[:, 2] < -1.6)+.0), t=(0, 0, zt))
    for z, r, h, c in ((1.72, 1.12, .16, 0), (2.10, 1.02, .13, .55), (2.46, 1.12, .16, 0), (2.86, .92, .20, .1)): part(m, lambda X, r=r, h=h: cat(cyl(X, 2, r, h, .05), .5-np.hypot(X[..., 0], X[..., 1])), (-1.3, -1.3, -.4), (1.3, 1.3, .4), .06, lambda p, n, e, c=c: steel(p, n, e, c, z), t=(0, 0, zt+z))
    for i in range(12): a = i*PI/6; q = V(np.cos(a)*.98, np.sin(a)*.98, zt+2.10); u, v = np.meshgrid(np.linspace(.05, PI-.05, 8), np.arange(12)/12*2*PI, indexing='ij'); m.grid(q+.17*np.stack([np.sin(u)*np.cos(v), np.sin(u)*np.sin(v), np.cos(u)], -1), V(200, 202, 204)*np.ones((8, 12, 1)))
    eye = zt+4.35; C, S = np.cos(turn), np.sin(turn); Rz = np.array([[C, -S, 0], [S, C, 0], [0, 0, 1]]); f = lambda X: cat(smn(smn(cyl(X, 1, 1.25, .42, .14), cyl(X+V(0, 0, 1.1), 2, .62, .8), .3), 9+0*X[..., 0], .1), .62-np.hypot(X[..., 0], X[..., 2])); part(m, f, (-1.5, -.7, -2.1), (1.5, .7, 1.5), .06, lambda p, n, e: steel(p, n, e, .1, 12), Rz, (0, 0, eye))
    # the crank: one bent rod with a hook in the eye, a loose sleeve on the end
    g = V(0, 0, eye); K = curve([(0, -1.35, -.55), (0, -.75, -.18), (0, 0, .02), (0, .85, .15), (0, 1.12, .75), (0, .75, 1.55), (0, .15, 2.3), (0, 0, 3.6), (0, 0, 6.6), (0, 0, 8.6), (.45, 0, 9.55), (1.6, 0, 9.95), (4.0, 0, 9.95), (6.0, 0, 9.95), (7.1, 0, 10.35), (7.5, 0, 11.4), (7.5, 0, 14), (7.5, 0, 20.9)], 210); KW = K@Rz.T+g; q = nz(np.gradient(KW, axis=0)); a = np.arange(16)/16*2*PI; no = noise((210, 16), (7, 2), 4); c = mix(mix(STEEL, (120, 122, 126), sm(no, -.8, 1.2)), RUST, .7*sm(noise((210, 16), (10, 3), 5), .5, 1.5)); m.sweep(KW, rnd(16, .40)[None]*np.ones((210, 1, 1)), c, up=(.3, .2, 1), caps=(lambda f, a: mix((150, 152, 154), (120, 122, 124), f),)*2)
    def sleeve(X): z, r = X[..., 2], np.hypot(X[..., 0], X[..., 1]); th = np.arctan2(X[..., 1], X[..., 0]); R = np.interp(z, [-4.5, -4.2, -3.6, -3.2, 0, 3.3, 3.8, 4.3, 4.5], [1.35, 1.52, 1.52, 1.20, 1.36, 1.20, 1.45, 1.45, 1.25])-.07*np.clip(3*np.cos(16*th), -1, 1)*(np.abs(z) < 3.0); return cat(cat((r-R)*.9, np.abs(z)-4.5), .50-r)
    part(m, sleeve, (-1.7, -1.7, -4.7), (1.7, 1.7, 4.7), .07, lambda p, n, e: mix(mix((64, 64, 69), (50, 50, 55), sm(n3(p, 1.5), -.5, 1.2)), (104, 102, 102), .6*e), t=V(7.5, 0, 16.0)@Rz.T+g); part(m, lambda X: cat(cyl(X, 2, .85, .11, .05), .36-np.hypot(X[..., 0], X[..., 1])), (-1, -1, -.2), (1, 1, .2), .06, lambda p, n, e: steel(p, n, e, 0, 4), t=V(7.5, 0, 20.68)@Rz.T+g)
    return m, dict(gap=0 if k == 0 else W, close=[[0, 0, 5], 31, 26], close2=[[0, 0, zt+1.4], 15, 16], W=W, H=H)
if __name__ == '__main__':
    for k in map(int, sys.argv[2:] or '0123'): m, meta = jack(k); m.save(f'{sys.argv[1]}/sd{k}.json', meta)
