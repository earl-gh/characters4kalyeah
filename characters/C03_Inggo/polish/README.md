# Inggo, polished

- `inggo.json`: mesh, UV, skin weights, skeleton, face and hand shapes. Skeleton names and order are the same as in the original.
- `a.png` color, `n.png` normal, `r.png` roughness, `h.png` and `hn.png` hair, `w0` to `w2.png` folds that come with the movement.
- `goggles.js` with `gog_c.png`, `gog_n.png` and `gog_r.png`: the carved wood and black rubber of the goggles. The mesh is in `inggo.json` under `gog`.
- `glass.js` builds the solid clear lenses of the goggles. `drape.js` holds the cloth settings of his sando and his folded denim.
- `tone.js` is the light on skin and cloth: three soft tones.
- `film.html` with the scripts beside it shows the hero. Open it through a local web server.
- `work/`: source meshes.
- This is the working format. A Unity FBX is not made yet. The original files of the hero are not changed.
- Build scripts, checks and the guide: maps4kalyeah, branch `claude/character-polish-inggo`, `SourceArt/CHARACTERS`.
- `armpit.js` is the armpit in motion: stretch, spring and soft creases.

## New hair (folder `hair`)

One sculpted solid traced from the character sheet, about 17,800 triangles. The back follows the head of a normal person.

- `hair.json`: base64 arrays. `p`, `n`, `u`, `i` are the hair (points, normals, texture places, triangles). `hp` to `hi` are the head and shirt, `gp` to `gi` the goggles, both for the still pictures.
- `c.png`, `n.png`, `r.png`: color, normal and roughness of the hair.
- `skin.png`: skin texture with the root color under the hair. It replaces `a.png` when the new hair goes on.

The film page shows the new hair in motion. It was checked for places that sink into skin or clothes over a take with running, jumping, shooting and reloading.

Kneel: the back foot stands on its toes with the heel up. Before, the sole lay flat under a lying shin and the ankle bent 84 to 104 degrees. Now it bends 27 to 40 in the full kneel and at most 57 on the way down and up, and the toes stay on the floor. Switch `K.ank` in the json, code `ankle()`, `toes()` and `leg()` in `core.js` (written by `workshop/jopay_v2/kneel.py`). It works only in a crouch.

Toes: `K.toe` in the json is the side outline of the toes, measured with `workshop/jopay_v2/toehull.js`. In every move the toes bend or curl until they are free of the floor. Before, they went up to 7 cm into it. In the knee slide a foot that turns over on its tip is lifted, the knee moves up to 9 cm for about 8 frames. Hips, head and timing are as before.

Slipper: `slipper.js` holds the band between the toes and at both edges of the sole and lays it tight over the bent foot. Before, it followed the folding skin, broke in the middle and sank in. On a flat foot only the edges that lay under the skin moved out.

Height: `height_cm` and `scale` in the json set the fixed height of 127.7 cm, the average of a nine year old Filipino child, the same for every hero. The model is drawn larger; multiply it by `scale` when it goes into the game.
