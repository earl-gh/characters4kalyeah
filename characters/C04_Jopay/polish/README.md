# Jopay, polished

- `jopay.json`: mesh, UV, skin weights, skeleton, face and hand shapes. Skeleton names and order are the same as in the original.
- `a.png` color, `n.png` normal, `r.png` roughness, `h.png` and `hn.png` hair, `w0` to `w2.png` folds that come with the movement, `bag.png` the creature bag.
- `jopay.js`: her clothes, hair, bag, strap and wrist bands in motion. `drape.js` holds the cloth settings of her shirt and shorts.
- `round.js` rounds the outlines, `armpit.js` is the armpit in motion, `tone.js` the light on skin and cloth.
- `film.html` with the scripts beside it shows the hero. Open it through a local web server.
- This is the working format. A Unity FBX is not made yet. The original files of the hero are not changed.
- Build scripts, checks and notes: `workshop/jopay_v2`.

Creature bag: one white, soft round bag at her left hip, face ahead, leaning 20 degrees toward the strap.

Kneel: the back foot stands on its toes with the heel up, the ankle bends at most 60 degrees (`K.ank` in the json, `workshop/jopay_v2/kneel.py`).

Toes: `K.toe` is the side outline of her toes. In every move they bend or curl until they are free of the floor. In the 14 test clips no toe is more than 0.5 cm under it.

Slipper: `slipper.js` holds the band between the toes and at both edges of the sole and lays it tight over the bent foot.

Height: `height_cm` and `scale` in the json set the fixed height of 127.7 cm, the average of a nine year old Filipino child, the same for every hero. The model is drawn larger; multiply it by `scale` when it goes into the game.
