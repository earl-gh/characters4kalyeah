# Jumong, polished

- `jumong.json`: mesh, UV, skin weights, skeleton, face and hand shapes. Skeleton names and order are the same as in the original.
- `gear_c.png`, `gear_n.png`, `gear_r.png`: bandana, wristband and bracelets. `towel_c.png`, `towel_n.png`, `towel_r.png`: the towel. Color, normal and roughness.
- `t.png` and `tn.png` belong to the hidden net that carries the motion of the towel.
- `items/gear` and `items/towel`: the same items alone, before they go on the hero. `bind.npz` says where each point of the towel hangs on the net.
- `a.png` color, `n.png` normal, `r.png` roughness, `h.png` and `hn.png` hair, `w0` to `w2.png` folds that come with the movement.
- `tone.js` is the light on skin and cloth: three soft tones.
- `film.html` with the scripts beside it shows the hero. Open it through a local web server.
- `work/`: source meshes from before the face was laid on the character sheet. The newest face (traced again from the sheet on both sides) is in the `.json` and in `a.png`; `skill/kalyeah-hero-polish/scripts/match/facefit.py` makes that step.
- This is the working format. A Unity FBX is not made yet. The original files of the hero are not changed.
- Build scripts, checks and the guide: maps4kalyeah, branch `claude/character-polish-inggo`, `SourceArt/CHARACTERS`.
- `armpit.js` is the armpit in motion: stretch, spring and soft creases.

## New hair (folder `hair`)

- `hair.json`: base64 arrays. `p`, `n`, `u`, `i` are the hair (points, normals, texture places, triangles). `hp` to `hi` are the body parts of the check picture. The bandana in `hp` is moved in at the back to fit a normal head. 
- `c.png`, `n.png`, `r.png`: color, normal and roughness of the hair.
- `skin.png`: skin texture with the root color under the hair. It replaces `a.png` when the new hair goes on.

The film page shows the new hair in motion. It was checked for places that sink into skin or clothes over a take with running, jumping, shooting and reloading.

Kneel: the back foot stands on its toes with the heel up. Before, the sole lay flat under a lying shin and the ankle bent 84 to 104 degrees. Now it bends 27 to 40 in the full kneel and at most 57 on the way down and up, and the toes stay on the floor. Switch `K.ank` in the json, code `ankle()`, `toes()` and `leg()` in `core.js` (written by `workshop/jopay_v2/kneel.py`). It works only in a crouch.

Toes: `K.toe` in the json is the side outline of the toes, measured with `workshop/jopay_v2/toehull.js`. In every move the toes bend or curl until they are free of the floor. Before, they went up to 7 cm into it. In the knee slide a foot that turns over on its tip is lifted, the knee moves up to 9 cm for about 8 frames. Hips, head and timing are as before.

Slipper: `slipper.js` holds the band between the toes and at both edges of the sole and lays it tight over the bent foot. Before, it followed the folding skin, broke in the middle and sank in. On a flat foot only the edges that lay under the skin moved out.

Height: `height_cm` and `scale` in the json set the fixed height of 127.7 cm, the average of a nine year old Filipino child, the same for every hero. The model is drawn larger; multiply it by `scale` when it goes into the game.
