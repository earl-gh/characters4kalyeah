# Jopay, second start

Work scripts for polishing hero 4 from the original model. They run in a scratch copy of the hero kit, never on the original files.

- headj2.py: clean head from the original surface, lids, lips and outline traced from the sheet
- facepic.py, headpaint.py, bake.py: face paint, skin and eyes on the clean head
- ovl.py, pic2.sh, see.js: sheet over model, and pictures

Status: head in work. Nothing here is in the game.

## Bag, strap and bands

`bagk.py OUT` builds the creature with the prop kit, `woolk.py OUT` its white wool, `gearj.py` places the bag straight beside her left hip and makes the strap and the two wrist bands, `asmj.py` joins all parts. `bagshot.js` shows the result in the light of the hero page. `bagj.py` is the first version of the bag and no longer used.

Decided by the user: the bag hangs beside her, and because the strap pulls, its top leans toward the strap (to the upper left when she faces the camera). It never stands upright at her side. `ROLL` in `gearj.py` is that lean.

## Paint, page and motion

`all.sh` runs everything after a change: `rask.py` (rays), `mkpaint.py` (writes `paintk.py`, the paint), `mkhero.py` (writes `jopay.js`, the motion class, from the class of the third hero, the hair of the first and `bagswing.js`), `pagek.py` (the page). `film.py` turns the film light round: it finds the paint that looks like the sheet under that light. `see.js` takes pictures of any moment of any clip.

## Body: use what the first three heroes solved

Shoulder, elbow, wrist, knee and ankle, armpit, light and head shape were solved on Narda, Jumong and Inggo. Do not invent new steps for them. What was wrong here, and how it was found:

- The page was built from an old copy without `tone.js` and `armpit.js`. Hard light made every fold look carved. `pagek.py` now takes both.
- `legprof.py` compares the leg ring by ring: her calf began too wide right under the knee.
- The elbow of the original sits too high (forearm 1.12 of the upper arm, the others 0.77 to 0.91). `fitj.py` sets 0.86.
- Extra smoothing of the legs took kneecap and shin away. It is out.
- The armpit web of the bare shoulder class blew the upper arm up by 42 percent. She wears sleeves, so there is none, as on Narda.
- `jelly.js` tests if a limb is firm in a move. Forearm and shin must read 1.00.
- `headsil.py` lays head and hair of all four over each other. `hairfit.py` brings the hair to 3 cm off the skull behind, closes it at the nape and gives it the width of the sheet. `scalpj.py` makes the skull full and round.
- Hair shadow of the sheet is not skin. `headpaint.py` takes over the brow only, not the gray around it.

## Slingshot arm and bag

The bag hangs where the slingshot arm swings back. Springs that push the arm away lag behind and lift the hand in front of the face. What works is a plain limit on the angle: the arm swings freely forward, and the backswing ends softly in front of the bag (`sm`, `sk` in `bagset.js`). `handall.js` measures hand and forearm against the bag in every move, `hand.js` one move frame by frame, `handup.js` the height of the hand.

A stiffer arm spring (`la` 55) breaks at 60 frames a second. Leave it at 28.



Cheeks: the soft shade of the sheet became a gray patch on her right cheek. `headpaint.py` uses plain skin on cheeks and jaw. A faint light line that stays there is sun between two locks of hair, it is gone with cast shadows off.

Hair against shirt: `clipk.js` goes by the nearest point and overstates the depth at folds (2.1 cm). `hairdbg.js` measures to the surface at that worst moment: nothing is more than 1 cm over its rest depth.

Hips: `hipprof.py` measures waist, hip, thigh and knee of all four heroes as parts of the thigh. The hip joints of the original sat 0.77 of a thigh apart, on the first three 0.44 to 0.53, so the legs hung off too wide a pelvis. `narrow()` in `clothj.py` moves both legs in by 2.3 cm as a whole, with sandals and joints, and pelvis and clothes follow up to the waist. Hip joints are now 0.57 of the shoulder joints, as on Narda and Jumong. The shape of the leg is not changed.

Back pockets: over a raised leg the denim stretches to twice its length and pulled the pocket along. `stiff()` in the class keeps the pocket at its size and place. `pock.js` measures it. The inner layer of the pocket lies deeper now, it looked through the front.

Arm after a shot: `clear()` runs after the bag has given way and turns the arm forward at the shoulder, only as far as needed. Deepest point in the measured moves 0.3 cm.

Lips: the sheet draws them almost in skin color. `headpaint.py` puts a natural rose brown inside the outline of the sheet (`LIP`).

Arms: `armprof.py` measures all four heroes from shoulder to fingertip in arm lengths, `armpic.py` draws the bare arm mesh side by side. The upper arm was a quarter too thin inside the sleeve and the elbow thinner than the arm over it. `armshape()` in `fitj.py` rounds the rings and sets width and depth between the three finished heroes, forearm fullest right below the elbow, narrower wrist. Hand and fingers are not changed.

Shirt at the armpit: some triangles beside the armhole had almost no room in the picture, which smeared into streaks and ticks on the seam. `arap()` in `asmj.py` flattens the four shirt pieces with least stretch.

Hair on the shoulder: the contact test took the skin of the shoulder as an endless plane, so hair that swung free beside the body counted as deep inside and folded up like a lid while the arm was raised. `over_()` now drops points that lie far to the side of the nearest skin. A lock moves only outward from the head and up, never across the neck. The older push on single points (`drape`) is off for Jopay, it flipped a lock from one side of the shoulder to the other. Deepest point in the measured moves 0.7 cm (`hairdeep.js`), `locktrack.js` follows one lock.

Skin through the shirt: `peek.js` draws part numbers from 24 views and lists small patches of skin with shirt or hair all round. The shoulder came through a fold of the shirt with the arm raised; `under2()` pushes skin in wherever a shirt point sinks into a triangle of it. What is left in the list lies 8 cm or more behind the shirt, a look into sleeve or collar.

Skin at temple and ear under the side locks has the colour of the hair roots. The lining of the shorts is blue like the denim.

Time: `ftime.js`, 299 ms for a step in node against 239 on Inggo.

Joints against the first three (`jointprof.py`): the shoulder joint sat at .84 of the torso, on them at .86 to .94. `lift()` in `clothj.py` takes arm, sleeve and armpit up 3.7 cm as one, now .90. The ankle sat at .28 of the knee height, on them at .21 to .24, now .23 (`FZ` in `fitj.py`).

Back pocket: moves as on Inggo, without the stiff rule. It sits further out and lower, over the thigh. It lies 1.3 mm over the cloth and small waves of the pants are smoothed out of it along the cloth. `pokep.js` counts pants that come through it: 0 in the kneel.

Kneel: the shared motion keeps the back sole flat while the shin lies flat, which folds the ankle to about 100 degrees. `kneel.py` adds a rule to Jopay's copy of `core.js` (switch `K.ank`): with the knee low the ankle stops at 28 degrees, the heel lifts round the ball of the foot, the toes stay flat and bend at their own joint, the foot stands further back so the knee keeps its place, and it stays there until the next step. `core0.js` is the untouched shared file from `workshop/inggo`. `ankle.js` and `slip.js` measure. The other three heroes still have the old kneel.

Shirt: `drapej.py` hangs it on her. The old tee stood 2.6 to 4.6 cm off the hips and the sleeves had twice the radius of the arm. It is taken in to her body plus 1 to 1.5 cm, sleeves to 5.2 cm radius, then settles as cloth: threads keep their length, gravity pulls, shoulders, arms and shorts hold it, the rope draws it in. Result in `drape.npz`, read by `tank()`. Start from `pre0.pkl`, the parts before the drape. Edges are rolled, 4 mm thick, the inner layer goes in 1.5 cm (`thick.py`, `gap.py`). Folds are only those of the shared cloth, at the strength of Inggo. `foldj.py` holds stronger folds that were tried and taken out again: too much.

Limbs: `limbs.py` measures arm and leg of all four heroes along the bones. Against the length of the limb Jopay was as thick as the others, against her shoulders 11 to 26 percent thinner in the arm and 8 to 17 percent in the leg. `fitj.py` makes the arms up to 17 and the legs up to 11 percent thicker (`ATH`, `LTH`), now 92 to 98 percent of the mean of the three against the shoulders in the leg. Length and joints did not change. `leg.sh` hangs the shirt again after each change of the body.

Round outlines: `round.js` adds points on shirt, arms, legs and shoulders as the last step before the picture, 1.5 ms, 125 to 170 thousand triangles. It also evens out the cap of the sleeve.
Speed: `speed.py` finds near points in a box grid. One step 187 to 80 ms in the same test where Inggo takes 143, shape the same (`same.js`, 0.0000 cm).
Skin: `skinout.js` looks for covered skin outside the shirt. What `peek.js` reports at the collar (place 0,-8,128 and -4,-4,128) is the open neckline seen from the side, not a hole.
Kneel: only for a slow body and a knee near the floor (`K.ank` 15, 7). Also given to Narda, Jumong and Inggo. `kdiff.js` compares old and new in every clip.

Kneel, final: works only in a crouch (`K.ank` 26, 10), most bent ankle 56 to 60 degrees on all four, toes stay on the floor. `K.toe` is the side outline of Jopay's toes: in every move they bend or curl until they are free of the floor, and a foot that turns over on its tip in the slide is lifted. Jopay only. The three others have no `K.toe`, so their jog, run, slide and jump are as accepted. There the toes still tip under the floor in the slide (6 to 7 cm for some frames), and on Narda also up to 4 cm when stopping. Checks: `toe2.js`, `toediff.js`, `tipz.js`.

Slippers: `slipper.js`, shared by all four, one step 1.2 ms. Checks: `strapin.js`, `gof.sh`.

Face: `unfold.py` takes folded triangles out of the throat and the mouth corners, `headpaint.py` clears the marks at the mouth corners, the dotted line under the chin was the outline shader (`pagek.py`).
