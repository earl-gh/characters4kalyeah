# Oriang, polished

- `oriang.json`: mesh, UV, skin weights, skeleton, face and hand shapes. Skeleton names and order are the same as in the original.
- `a.png` color, `n.png` normal, `r.png` roughness of skin, shirts and bag. `a2.png`, `n2.png`, `r2.png` the same for skirts, sash and trousers. `h.png` and `hn.png` hair, `w0` to `w2.png` folds that come with the movement.
- `oriang.js`: clothes, hair, sash, strap, bag and skirts in motion.
- `round.js` rounds the outlines, `armpit.js` is the armpit in motion, `tone.js` the light on skin and cloth.
- `film.html` with the scripts beside it shows the hero. Open it through a local web server.
- This is the working format. A Unity FBX is not made yet. The original files of the hero are not changed.
- Build scripts, checks and notes: `workshop/oriang_v2`.

Height: `height_cm` and `scale` in the json set the fixed height of 127.7 cm, the average of a nine year old Filipino child. It is the same for every hero. The model is drawn larger; multiply it by `scale` when it goes into the game.

Barefoot: in the 14 test clips no toe is more than 0.5 cm under the floor.

Known: when the neck bends far forward, a faint line can show low at the back of the neck.
