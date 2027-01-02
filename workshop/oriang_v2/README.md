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

## Cloth in the moves: what was learned
- Count only what can be seen. `scan.js` looks from eight sides and finds small islands of one cloth inside another. Counting points through planes gave big numbers for things nobody sees.
- A torn or huge hem over a raised knee came from the softened, late copy of the sheet, not from the cloth itself. Where the late copy is pulled long it goes back to the solved sheet (`skirto.js`).
- Every layer needs its own rule: skirts under the shirt, lower skirt under the upper one, trousers under both (`order()` in `body_o.js`).
- The top band of the skirts is always under the shirt, so it is not drawn.
- On a raised thigh the upper hem lies flatter. Pushing it harder under the sash only drove it through the lower skirt.
- Deeper folds at rest need the trousers moved in at rest too (`gearo.py`).

## The head, second pass: what was measured and what was wrong

Tools: `ceph.py` (side view in numbers, all finished heroes against her), `pfc.py` (side silhouettes next to each other), `pw.py` (how the face turns to the side, by height), `h360.py` and `hnum.py` (bare heads all round), `gridh.py` (sheet and model with a cm grid), `lipv.sh` (nose to chin close up). The correction is `headfix.py`: only broad soft warps, so the skin stays smooth.

- Snout: lips and the strip under the nose stood in front of the brow, and the nose ran down into the lip without an underside.
- Split lip look: a keel in the middle of the strip under the nose, with the dark nose shadow painted on it. The nose now ends about 1 cm above the lip.
- Pushed in look: too much of a good thing. Forehead forward, strip under the nose back, cheeks beside the mouth back, chin forward. The angle brow, nose base, chin was 188 degrees, that is hollow. Now 175. Jopay has 162.
- Milk on the lip: the sheet has a painted light edge above the lip. In that zone the paint may not be lighter than plain skin.
- Sharp jaw: the front outline was right, the skin fell back too fast towards the jaw corner. Only the rim is filled.
- Bald places: sideburn and temple hair in one piece with the fringe, a lock that rests on the ear, hair right behind it, and the roots painted on the skin.
- Do not trust one side view. Check numbers, silhouette, close up and game light, each time.

## Shading of the face: why it looked like chalk

An early step took the light and shadow out of the sheet and kept only the flat color. `shade.py` compares the sheet with the game view at 21 places, `shademap.py` takes the missing light and shadow back from the sheet (soft, the same left and right, without eyes, brows and hair) and `headpaint.light` puts it on.

- Keep the sheet's shadow: edge of the face, sides of the nose, under the lower lip, under the chin and on the neck.
- The game light is cold. Cheekbone and nose bridge need a warmer, deeper base color, or the shine reads as white powder.
- Shine is a soft spot on nose tip and lower lip, never on the edge where the lips meet.
- From the side, do not use the dark rim of the front view. It becomes a stripe on the cheek.
- Arms and feet follow the new tone of the face.
- The last ring of the neck exists twice, on the head and on the body. Both must keep the same bones and must not be pulled under the shirt, or the neck opens when the character bends forward.

## Face against the sheet, third pass: small tests first

- `facecam.js` takes the head straight from the front in game light, in the same frame as the sheet: 40 dots a cm, whatever the body does.
- `facefit.py` searches 44 small patches of the sheet in that picture and says in mm how far each part is off. `lines.py` draws the form lines of the mesh over the sheet.
- Found: the game file held an older head than the one the paint was made for, up to 12 mm apart at the nose. `asmo.py` now always takes the face from `headj.npz`.
- Found: `asmo.py` also moves dots at the corners of the mouth after the paint was placed, which tore the paint there. `painto.py` now looks up the sheet at the final place of every dot.
- Found: the nose was a folded shelf with hard edges. It is now one round form with wings and an underside. Her left eye sat 3 mm too close to the nose.
- `tonemap.py` closes the loop: it compares face and sheet dot by dot in game light and writes what still differs into the paint. `bash loop.sh 3` runs it three times. Mean difference of the skin went from 13 to under 3 of 255.

## Hair: why it looked like a wig

- The fringe was one fused shell. The sculpt rounds off everything thinner than 0.3 cm, so it had one long rim, one tip, and no skin between the ends.
- It ran as a brim from the forehead over the ears to the back, and it threw no shadow on the skin.
- Now `hairwisp.py` builds 28 long locks as clean quads, traced from the sheet, each with its own pointed end and its own height. Near the root they take the paint of the hair they grow out of, so no seam shows.
- The copper follows each lock. The black tuft in the middle stays black. The hair throws a narrow warm shadow on the skin.

## Hair ends, color, corners of the mouth, sleeve

- The sculpt cannot make thin ends, so the long locks at the back and sides are now built in `hairwisp.py` too, traced from the back view of the sheet. Each one starts near the crown, swings in its own S and ends in a thin flick.
- The copper at the back is read from the back view, lock by lock. Lock edges and the layer between the locks stay dark.
- Place along and across a lock comes from its own net. Taking it from the nearest dot gave dashes along the edges.
- A wide lock that hangs straight shows its dark edge as a black line. Give it the same swing as its neighbours.
- Light spot at the corners of the mouth, three causes: the edge of the lower lip stood 3 mm proud there and caught the light (`heado.py` now lets it fade flat), the old corner shade took out green and blue only, and `tonemap.py` spilled light over the line of the lips. Look at the corners with `mc.py`.
- The lips meet at row 3 of the mouth, not at row 2. Moving row 2 onto the line ruins both lips.
- The purple sleeve has rounder folds and a plum shade in them, never black. `sleeve.py` rebuilds only the sleeves. `scan.js` reports skin at this sleeve, but it counts the arm inside the open cuff; check with a picture.
- `hl.sh` rebuilds only the long locks, `pb.sh` puts sheet and game side by side.

## Why the face looked like a mask, and the shadow of the bangs

- The front of the face matched the sheet, but the tone loop (`tonemap.py`) only ever looked from the front. At the side of the face the skin fell from light to dark within 2 cm and then stayed flat, too dark and too red. That edge was the mask.
- The ears were too red. The neck was evenly dark. On the sheet only the strip right under the chin is dark, then the neck opens up toward the collar.
- `round360.js` takes the head and neck from any side without hair, `r360.py` gives the texel under every pixel, `around.py` compares the tones with the sheet and writes one soft correction in space. `ring.sh` takes 14 views, `aloop.sh rounds strength` repeats it. The sheet has no side view, so the side targets carry on from the edge of the face, the ear and the neck on the front portrait.
- Keep the correction off the hair roots and off the front of the face, and limit its color part. Otherwise red wedges at the temple and a purple forehead appear.
- Bangs: on the sheet every lock has a soft warm shadow about 1 cm wide on the skin. `hairshade.py` works it out per texel from the real locks. Run it again after every change of the hair (`full3.sh` does).
- The layer of hair over the ear had a light rim like the edge of a cap. It now lies in shade.
- The pale sliver at the corners of the mouth was a real gap: the last ring of the mouth was open by half a millimetre and one looked through the head. `asmo.py` now shuts it. The ridge named above was only part of it.
- Look from behind with a bent neck too. The correction had turned the hair roots at the nape grey-green, and the body part of the neck was a step greener than the head part, which showed as a band above the collar. `painto.py` now keeps the color correction off the roots and gives the body the tone of the head at the seam.

## Shoulders: arms on top of the torso

Measured first. Her shoulder joints were the widest of the five heroes (20.7 percent of her height, the others 17 to 20), and the shoulder line lay 2 to 3 cm lower than on the sheet. So the shirt slid from the neck like a cape and the arms seemed to start at the chest.

- `shtrace.py` traces the top line of the shoulder on the sheet and compares it with the model and the four finished heroes.
- `shoulder_o.py` lifts shoulder, shirt and joint together in one smooth field. The joint went from 15.7 out and 108.3 high to 14.0 and 109.5. Sash and strap keep their place at the neck.
- The sleeve follows the arm down to its hem. Before, it stood off more and more.
- The purple sleeve hangs on arm bones only. Before, it took rib bones at the armpit and tore into sharp pieces when the arm went up.
- The turned in edge lies deeper, and the hidden skin at the armpit lies deeper and takes the bones of the shirt, so nothing comes through.
- The hidden arm is slimmer, but the hidden ribs next to it stay where they are. First they were drawn outward too and came through the shirt under the arm.
- `hidep.js` and `ray.js` tell which part a strange spot in a picture belongs to.
- `poke2.js` lists points that stand outside the shirt near the armpit.

## One fixed height

Every hero is 127.7 cm from the sole to the top of the hair, standing straight. This is the mean height of Filipino children of 9.0 to 10.0 years, boys and girls together (boys 127.1, girls 128.4): 2018-2019 Expanded National Nutrition Survey, FNRI-DOST, table A.5.

The workshop draws each hero larger. `height.js` gives the factor of each one and draws all five at one scale. Narda 0.85365, Jumong 0.79214, Inggo 0.77645, Jopay 0.69348, Oriang 0.84027. Every hero file carries its own factor as `scale`, and the height as `height_cm`. The older study notes say 1.30 m; 127.7 cm replaces that.

## One paint style for all five

Lights, tone and materials were already the same for all five. The difference was in the paint. The first four carry nearly flat skin color and let the game light model the form. Oriang's skin had the light and shadow of the sheet painted into it.

Measured straight from the textures (`style.py`): light of the arm 95 before, 109 now (Jopay 106, Jumong and Inggo 115). Spread of light on the shirt 1.50 before, 1.24 now. Middle of the hair black 37 before, the others 25 to 27.

- `family.py` takes the painted light and shadow out of the skin (a quarter stays) and keeps the fine lines of brows, lids, lips and nostrils. The shadow of the bangs stays at about half.
- `headpaint.py` eye2: the eyes are drawn clean like on the first four. Place, size, color and light are traced from Oriang's own sheet.
- `paintc.py`, `painto.py`: fewer painted creases and no stains on shirt, sash, skirt and trousers. The real folds and the game light do the work.
- `hairpaint_o.py`: the black is as deep as the others, the copper is clearer.
- `five.sh` draws the five side by side. `tonemap.py 0` only measures now, it no longer writes.

The face is now lighter than the sheet on purpose, because the sheet itself is darker than the style of the first four. `tonemap.py` and the corrections it writes must not be fitted to the sheet again after this step.
