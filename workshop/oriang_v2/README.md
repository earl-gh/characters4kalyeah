# Oriang, polish from a fresh start

Work in progress. The model is not in `characters/C05_Oriang/polish` yet: that waits until the user is happy.

Order of the steps:

1. `clotho.py`, `bodyo.py`, `gearo.py`: clean nets for body, clothes, sash, bag and strap, traced over the sheet
2. `hairo.py ha`, then `hairo.py ha paint`: hair sculpt, light net, paint
3. `asmo.py`: joins all parts, bones, weights, blink and joint shapes
4. `rasko.py A`, `rasko.py B`, `painto.py`, `paintc.py`: two painted sheets
5. `mkheroo.py`, `pageo.py`: motion code (`body_o.js`, `skirto.js`, `bago.js`) and the page

How the clothes move: the skirt is one simulated cloth, and both layers are drawn from it. The shirt only gives way outward and hangs over the top of the skirt. The bag swings like a pendulum.

Checks: `safe.js` (shirt hem over skirt top), `toe2.js` (toes and floor), `ord2.js` (sudden jumps of the skirt), `spd.js` (time per frame), `whoq2.js` (which part a dot in a picture belongs to), `see.js` (pictures of any moment).
