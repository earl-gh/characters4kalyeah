# The workflow for one hero

This page decides the order. The steps in `SKILL.md` and the sections of the guide say how to do each part. It comes from the rounds of Narda, Jumong and Inggo: what failed there, and what worked in the end.

| What cost rounds on the first three heroes | What this workflow does |
|---|---|
| The user found many of the faults | A full scan comes first, and a check in every move comes before the user sees anything |
| The same fault came back on the next hero | A new hero starts with the solved fixes |
| A later fix undid an earlier one | One build order, and locked parts are compared after every change |
| Details were polished before the whole was right | The whole hero is rough first, then fine |
| Clipping was repaired place by place, after a complaint | Anti-clipping is a rule of the build, see below |

## The six steps

**1. Scan.** Go through the first-day list of `SKILL.md` and `user-direction.md` on the original model. Write a fault map: part, cause, how bad. Set the targets: the sheet, the child measurements, and a side view, because no sheet has one. *The user approves the side view and what must stay.*

**2. Inherit.** Bring in what is solved: the closed body net, armpits, neck, the setup of the clothes, the motion. Fit all of it to this hero's own surface. Only the solution is shared. Face, hair, build and the design of the clothes stay the hero's own.

**3. Rough whole hero, in gray.** All big shapes together: head from the side and the front, body, hair, clothes, props. Bend it early: run, crouch, jump, aim. *The user approves the gray hero from all sides.*

**4. Fine work, in three groups.** Every part goes through the loop below. A later group starts when the one before it is locked.
- A, in any order: the head (shape, then side, then front, then soft jaw), body and joints, worn items.
- B, in this order: hair, then clothes.
- C, in this order: skin, texture, shading, the crunch at the aim.

Retopology belongs to every part that changes shape. The net passes its gate before the part gets paint.

**5. Try to break it.** Every move, with and without a shot, and the reload. The same set of pictures for every hero, beside the finished ones. Compare with the list of corrections. A fault goes back to its part, not into a list for later. *The user approves the finished hero.*

**6. Teach.** Push to git. Write each new correction into `user-direction.md` and into the first-day list, so that step 1 finds it on the next hero. Look for the same fault on the finished heroes.

## The loop for every part

1. **Recall:** the user's corrections for this part, then our libraries. Search only for what is missing.
2. **Target:** the sheet, the original surface, or real child measurements.
3. **Trace:** target and model on top of each other. Mark every mismatch.
4. **Cause:** find what makes the fault before anything moves.
5. **Fix** only that part, on a copy.
6. **Score and repeat.** After three failed tries change the method, not the numbers.
7. **Look:** four angles, near and far, at stand, run and aim. A picture that looks wrong beats a good number.
8. **Lock:** keep the accepted file under its own name and write it on the progress card.

## Anti-clipping, a rule of the build

Clipping means that one part goes through another. Do these while a part is built, not after the user sees it.

**Tight clothes (shirt, sando, pants, skirt at the waist)**
1. **Same bones.** The cloth takes the weights of the skin right below it. Different weights are the first cause of clipping at shoulder, armpit, hip and knee.
2. **A gap.** The cloth keeps a small distance to the skin, and more where a joint folds.
3. **Hidden skin sits deeper.** The body stays complete. Just under a cloth edge the skin goes in by 0.4 to 0.65 cm (`collarskin.py`, `strapskin.py`). Never lift the cloth instead.

**Loose parts (towel, ribbon, long hair, bag, hanging cord)**
4. **Body collision.** The part is pushed out of simple shapes for head, neck, chest, arms and legs in every frame.
5. **Self-collision.** Two places of one cloth never come nearer than the thickness of the cloth. This rule ended the fold in Jumong's towel. Tuning weight and stiffness only moved it.
6. **A limit** for how far the part lifts, so a jump or a dash cannot throw it over.

**Cloth on cloth**
7. Decide which layer is outside, and step the outer one off the inner one at the end of each frame.
8. **Hems are tied down last.** Every step after that frays them again.

**Props**
9. The slingshot stays 2 cm or more from the face, also in the reload. Only the hands touch it. The pouch rests on the clothes.

**When a clip is found:** name the two parts, the move and the moment. Find which of the nine rules is broken and repair the rule, not the spot. Then look at the same place in every move and on the other heroes. A visible clip means the hero does not pass.

**Where to look:** collar, armpit, sleeve or armhole, waist, seat, leg opening, back of the knee, ears, shoulder under hair or ribbon. At stand, run, stop, turn, crouch, slide, jump, aim and reload. The stand alone hides most of it. The checks that exist are separate ones: `cloth_check.js`, `poke_shirt.js`, `skin_out.js`, `towel_check.js`, `slingshot_gap.js`, `rib.js` in the work folder of Inggo. Run all that fit the hero.

**The map is a different matter.** Walls, floors, stairs and the camera need environment collision in the game. It is not part of the hero polish.

## Three fixed rules

1. **One build order.** The hero is built from the original in the same order each time, so no fix gets lost.
2. **Locked means locked.** After each change compare the locked parts with their accepted files. If one moved, stop and find out why.
3. **The user's eye beats the score.**

**Stay on the request.** A change of the workflow or the skill is writing. Do not start tests or repairs on the heroes for it unless the user asks.

## Progress card

Copy this into the work folder of the hero as `PROGRESS.md` and keep it true. Any conversation can go on from it.

| Part | State (open, in loop, locked) | Score | Accepted file | Seen by the user |
|---|---|---|---|---|
| Fault map and targets | | | | |
| Gray whole hero | | | | |
| Head: shape, side, front, soft jaw | | | | |
| Neck, shoulders, armpits, joints | | | | |
| Closed body, hands, feet | | | | |
| Worn items and props | | | | |
| Hair | | | | |
| Clothes | | | | |
| Skin, texture, shading, crunch | | | | |
| Clipping in every move | | | | |
| Motion, shooting, reload | | | | |
