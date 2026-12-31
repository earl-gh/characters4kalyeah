"""One normal bamboo pole for poking the Bridge. Straight, no twigs, no mechanism, nothing tied to it. python3 pole.py OUT [0..3]
Only what a cut bamboo really has: joints with two ridges, white wax under every joint, hollow at the top, closed by a joint at the bottom, and a bottom edge that is mashed from poking.
The four states are one and the same pole: only the depth changes. z of the pole: 0 the bottom, 96 the top."""
from states import *
SHORT = 'short' in sys.argv                                # short: 40 cm, thicker, older yellow bamboo. It fits under the back of a shirt
LEN, NODES, DEEP = (40., [3.4, 14.6, 26.2, 36.2], [0, 10, 24, 17]) if SHORT else (96., [4.2, 20.5, 38.0, 56.5, 74.5, 90.0], [0, 14, 47, 29])
def pole(k):
    m = Model(); g = np.random.default_rng(12); K = 112; z = np.unique(np.r_[np.linspace(0, LEN, 620 if SHORT else 1150)] ); n = len(z); th = np.arange(K)/K*2*PI; TH = th[None]*np.ones((n, 1)); Z = z[:, None]*np.ones((1, K))
    ax = ay = np.zeros(n)
    base = (np.interp(z, [0, LEN], [2.85, 2.62]) if SHORT else np.interp(z, [0, 40, LEN], [2.45, 2.28, 1.95])); r = base[:, None]*np.ones((1, K))
    for i, a in enumerate(NODES):
        w = a+.10*np.sin(TH*2+i)+.07*np.sin(TH*3+2*i); d = Z-w; r += .20*np.exp(-(d/.13)**2)-.09*np.exp(-((d-.34)/.16)**2)+.22*np.exp(-((d-.95)/.42)**2)-.05*np.exp(-((d+.7)/.5)**2)
    mash = noise((n, K), (3, 1.6), 5); low = 1-sm(Z, 0, 1.5); r = r*(1-.05*low)+low*(.10*mash+.10)-.35*(1-sm(Z, 0, .35)); no = noise((n, K), (40, 1.4), 6); r += .012*no
    P = np.stack([ax[:, None]+r*np.cos(TH), ay[:, None]+r*np.sin(TH), Z+low*.18*np.roll(mash, 9, 1)], -1)
    s1, s2, s3, s4 = noise((n, K), (60, .9), 1), noise((n, K), (24, 6), 2), noise((n, K), (4, 2.2), 3), noise((n, K), (90, 12), 7); C = mix((206, 162, 76), (228, 190, 104), sm(s4+.5*s2, -1.0, 1.3)) if SHORT else mix((134, 152, 74), (186, 176, 96), sm(s4+.5*s2, -1.0, 1.3)); C = mix(C, (176, 126, 58) if SHORT else (104, 128, 60), .50*sm(s1, .4, 1.7)); C = mix(C, (244, 218, 150) if SHORT else (212, 200, 128), .42*sm(-s1, .7, 1.9))
    for i, a in enumerate(NODES):
        d = Z-a-.10*np.sin(TH*2+i)-.07*np.sin(TH*3+2*i); C = mix(C, (222, 220, 190), .80*np.exp(-((d+.95)/.60)**2)*sm(s3, -1.6, .6)); C = mix(C, (92, 78, 46), .92*np.exp(-(d/.10)**2)); C = mix(C, (124, 104, 58), .55*np.exp(-((d-.36)/.17)**2)); C = mix(C, (196, 184, 116), .40*np.exp(-((d-.98)/.30)**2)); C = mix(C, (120, 98, 58), .45*sm(s1+.4*s3, .5, 1.6)*np.exp(-((d-.4)/1.3)**2))
    C = mix(C, (96, 80, 48), .75*sm(s3+.5*s2, 2.15, 2.5)); C = mix(C, (176, 180, 160), .55*sm(noise((n, K), (5, 3), 9)+.6*s2, 1.75, 2.1))        # spots and lichen
    for i in range(14): a0, z0, L = g.uniform(0, 2*PI), g.uniform(8, 90), g.uniform(1.5, 6); dd = np.abs(np.angle(np.exp(1j*(TH-a0)))); C = mix(C, (216, 204, 146), .5*np.exp(-(dd/.045)**2)*sm(1-np.abs(Z-z0)/L, 0, .3))
    C = mix(C, (176, 152, 104), .8*sm(2.4-Z+.7*mash, 0, 1.5)); C = mix(C, (104, 84, 64), .70*sm((7 if SHORT else 13)-Z+3.0*s2+1.2*s3, -3, 9)); m.grid(P, C)
    m.cap(P[0], (0, 0, -1), lambda f, a: mix(mix((150, 124, 86), (118, 96, 70), sm(np.sin(a*31+f*3)+.6*np.sin(a*53), .2, 1.3)), (92, 74, 58), .6*(1-sm(f, .3, .8))))
    # the open top: a sawn ring, the pale inside, the wall that closes the joint further down
    wall = .56; q = np.linspace(0, 1, 9)[:, None]; ro = r[-1][None]; ring = ro-wall*q; zt = LEN+.035*np.sin(th*26)[None]*np.sin(q*PI); fib = noise((9, K), (.8, .7), 20); cx, cy = ax[-1], ay[-1]; m.grid(np.stack([cx+ring*np.cos(th), cy+ring*np.sin(th), zt], -1), mix(mix((224, 206, 154), (196, 168, 112), sm(fib, 0, 1.4)), (188, 146, 70) if SHORT else (130, 138, 74), sm(.12-q, 0, .1)*np.ones((1, K))), True, False); up_ = (m.N[-1][:, 2].mean() < 0)
    if up_: m.N[-1] = -m.N[-1]; m.I[-1] = m.I[-1][:, ::-1]
    zi = np.linspace(LEN, NODES[-1]+.5, 50)[:, None]; ri = ring[-1:]*np.ones((50, 1)); m.grid(np.stack([cx+ri*np.cos(th), cy+ri*np.sin(th), zi*np.ones((1, K))], -1), mix((214, 196, 146), (150, 124, 82), sm(LEN-zi, .3, 4)*np.ones((1, K))), True); m.N[-1] = -m.N[-1]; m.I[-1] = m.I[-1][:, ::-1]; m.cap(np.stack([cx+ri[-1]*np.cos(th), cy+ri[-1]*np.sin(th), NODES[-1]+.5+0*th], -1), (0, 0, 1), lambda f, a: mix((176, 148, 98), (140, 112, 72), f))
    for P_ in m.P: P_[:, 2] -= DEEP[k]
    zz = lambda a: a-DEEP[k]
    return m, dict(**({} if SHORT else dict(tall=1)), lone=1, close=[[0, 0, zz(LEN-6)], 17, 34], close2=[[1.0, 0, zz(NODES[-3]+1)], 17, 8], close3=[[0, 0, 5], 22, 6])
if __name__ == '__main__':
    for k in map(int, [a for a in sys.argv[2:] if a != 'short'] or '0123'): m, meta = pole(k); m.save(f'{sys.argv[1]}/s{"f" if SHORT else "e"}{k}.json', meta)
