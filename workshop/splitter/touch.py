"""how deep the skin of the fist goes into the grip, in cm. python3 touch.py FOLDER. The place of the hand is the one of gray.js, view 1"""
import sys, json; from shape import *
h = np.array(json.load(open(sys.argv[1]+'/hand.json'))['p']).reshape(-1, 3); Z = nz(V(1, 0, -.11)); X = V(.05, -.30, 1); X = nz(X-Z*(X@Z)); Y = np.cross(Z, X); P = V(-.9, .04, 24.62)+h@np.stack([X, Y, Z])
A = np.array(ARM); A = A[A[:, 0] < 4.7]; d = []
for q in P[(P[:, 0] > -7) & (P[:, 0] < 4)]:
    k = [np.interp(q[0], A[:, 0], A[:, j]) for j in range(6)]; g = ring5(V(*k[:3]), V(1, 0, -.11), *k[3:])[:-1]-V(*k[:3]); an = np.arctan2(g[:, 2], g[:, 1]); o = np.argsort(an); v = q-V(*k[:3]); d.append(np.hypot(v[1], v[2])-np.interp(np.arctan2(v[2], v[1]), an[o], np.hypot(g[:, 1], g[:, 2])[o], period=2*np.pi))
d = np.array(d); print('deepest', d.min().round(2), '| points deeper than 0.1:', (d < -.1).sum(), 'of', len(d), '| within 0.15:', (abs(d) < .15).sum())
