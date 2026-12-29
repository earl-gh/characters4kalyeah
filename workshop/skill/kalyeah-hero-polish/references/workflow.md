# The workflow for one hero

This page decides the order. The user set the five main steps on 2026-12-29 [U]. The steps in `SKILL.md` and the sections of the guide say how to do each part.

**The idea:** first a complete, bald body that works alone. Then hair, then the face match. Then clothes and props as separate pieces on top. The body never depends on the clothes, and a piece of clothing can come off or change without touching the body.

| Step | Result | It is done when |
|---|---|---|
| 0 Prepare | Fault map, targets, a safe copy | Every fault has a cause |
| 1 Body | Bald body: shape, net, rig, texture, collision | It bends in every move without a dent, a gap or a clip |
| 2 Hair | Sculpted hair on a correct skull, with texture | No bald place, normal head from the side |
| 3 Face | Silhouette match with the sheet | The overlay has no mismatch left that can be fixed |
| 4 Clothes and props | Separate pieces, each with its own net, texture and collision | The user confirmed the list, and each piece passes alone and on the body |
| 5 Test | All moves with everything on | No visible clip, same motion as the other heroes |
| 6 Finish | Game files, git, lessons | The user says yes |

Each step ends with one picture for the user. Go on after the user agrees. A step that is accepted is locked.

## Step 0: Prepare

- Read `user-direction.md`, the part of this hero in `heroes.md`, and the first-day list in `SKILL.md`.
- Keep the original untouched. Work on copies. Connect the original to the shared motion to see it move.
- Write a fault map: part, cause, how bad.
- Set the targets: the sheet for the look, the original for the build and the height, real child measurements for the anatomy. No sheet has a side view, so draw one from `profile-study.md`.
- Look for brand or TV art on the design and ask the user about it.

## Step 1: The body, bald and in gray

Build a new body the way the first three got theirs: the shared net gives the rows, and **this hero's own surface and sheet give the shape**. The body of another hero is never pushed towards this one. Leave out hair, cloth, accessories and props.

1. **Big shapes.** Skull, neck, torso, pelvis, arms, hands, legs, feet. Child proportions. Compare front, side and back.
2. **Anatomy.**
   - Head: a normal skull, a child's side profile, no duck face, a soft jaw, ears in the right place.
   - Neck slim and straight, small neck muscles, small shoulder muscles, no dip on top of the shoulder.
   - Armpit 5 to 7 cm under the shoulder joint, no skin wing.
   - Neck, arms and legs flow into the torso without a ring, a gap or a doll joint.
   - Hands with right finger lengths, fist, grip and open hand. Feet with toes or a clean foot for the shoe.
   - One closed body. The pelvis is a smooth doll shape with plain painted undershorts.
3. **Retopology.** Quads, closed rings at eyes, mouth, neck, shoulders, elbows, wrists, fingers, hips, knees and ankles. Dense where it bends or shows on the outline, light where it is flat. No long thin triangles, no poles in a joint, no loose points, no hidden double faces. The shape does not change. Gates: `meshq.py`, `loops.py`.
4. **Rig,** from big to small: pelvis, spine, clavicle, shoulder, upper arm, elbow, forearm, wrist, palm, then each finger joint. The same for hip, knee, ankle and toes, then neck, head, jaw and eyes. Bone names and order stay. Check each pivot in the middle of its joint, twist bones with weight, no point without weight, at most 4 bones for each point.
5. **Bend it in gray.** Raise the arm, twist the forearm, squat, run, aim, close each finger. Volume stays, nothing dents or bulges. Paint starts only after this passes.
6. **UV and texture.** Skin, eyes, lids, brows, lips, nails, soft painted shades. Skin tone measured beside the other heroes. No stray marks, no dark armpit lines.
7. **Collision of the body.** Simple shapes on the bones: head, neck, chest, belly, pelvis, upper arms, forearms, hands, thighs, calves, feet, and small ones for the fingers. They do three jobs:
   - The body does not go into itself: arm and ribs, thigh and belly, calf and thigh, fingers and palm. Joint limits do most of this, the shapes catch the rest.
   - Clothes, hair and props are pushed out of them.
   - The game gets the outer capsule and these shapes for walls, floors, stairs and props.

The bare body is a work view only. The user sees it with a plain gray shirt and shorts on, head, neck, hands and lower legs visible.

## Step 2: The hair

1. Check the skull first (`headtrace.py`). The top and the back of the head are anatomically right before any hair goes on, or the hair looks too high or too long.
2. Trace the sheet, front and back. Plan where the hair starts and the 3 to 7 big masses.
3. Sculpt one solid in gray (`hair-cloth-library.md`, part 1b). Hair grows from crown, parting and hairline, over and behind the ears, and ends naturally at the nape.
4. Hair also grows where a band or goggles will sit later. Leave the room for them, never a bald place.
5. Net, UV, texture, color. Color the skin under the hair.
6. Long hair gets motion, body collision and self-collision. Short hair stays stiff.

## Step 3: The face match

1. Same camera and size as the sheet. Turn each part of both faces into a flat silhouette: face outline, ears, brows, eyes, iris, nose, lips.
2. Lay them on top of each other and mark every mismatch, small ones too.
3. Fix, score, repeat (`facematch.sh`, `score.py`) until a round no longer makes it better. Keep the best version, not the last one.
4. After each round look at 30, 60 and 90 degrees. The match from the front must not bring back a duck face or a sharp jaw.
5. Face expression of the sheet, blink, eyes that turn, the left eye that shuts and the crunch at the aim.
6. If the match moves the hairline or the ears, fit the hair again.

## Step 4: Clothes and props, as separate pieces

1. **Scan the sheet.** Enlarge each item, front and back. Write for each one: what it is, the material, how it is made, what holds it, how thick it is, which layer it is, what moves, and how sure you are.
2. **Ask before you build.** Send the user the list with your best guess for each item, in one message. Name what the sheet does not show. Build after the answer.
3. **Make each piece with `kalyeah-prop-craft`:** references, shape in gray, net, UV, texture, check.
4. **Modular.** Each piece is its own object with its own net, texture and name, on the shared skeleton. It fits the locked body, and it can come off without a hole in the body or in another piece. The hidden skin under it is a switch, never a cut in the body.
5. **Enough rows to move like cloth.** Close rows at the armpit, elbow, waist, seat, knee, hems and openings. Few rows on flat parts. Loose cloth gets an even fine net, because it folds everywhere. More rows only where a move shows the need. Stiff things such as wood, glass and metal do not bend at all.
6. **Collision** with the nine rules below. Tight clothes follow the skin, loose clothes collide with the body and with themselves.
7. Dress from the inside to the outside: bottom, shirt, belt or cord, towel or bag, band, glasses or goggles, wrist items, shoes, pouch, slingshot. Check each layer before the next one goes on.

## Step 5: Test every move, fully dressed

- Stand, jog, run, sudden stop, turns, back step, crouch, crouch walk, slide, jumps, aim, shot and reload. A shot in every move, and the skills of the hero when they exist.
- Look for: clipping of body, hair, clothes and props, dents at the joints, cloth that shakes or flips, feet that slide, a slingshot too near to the face, hands that miss the pouch.
- Speed, jump and timing are the same as on every hero.
- One set of pictures, the same for all heroes, beside the finished ones, near and from the game camera.
- A fault goes back to the step that made it. Repair the cause there, then test again from that step on.
- Walls, floors, stairs and the camera are tested in the game. The hero brings the capsule, the shapes and a pose that pulls the slingshot in near a wall.

## Step 6: Finish

- Game files: simpler versions for far away, texture sizes for the phone, few materials. Only after the user accepts the look.
- Push to git. Write each new correction into `user-direction.md` and the first-day list. Look for the same fault on the finished heroes.
- A video only when the user asks.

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
3. **Hidden skin sits deeper.** The body stays complete. Just under a cloth edge the skin goes in by 0.4 to 0.65 cm (`collarskin.py`, `strapskin.py`). Never lift the cloth instead. This small shift is saved with the piece of clothing, not in the locked body, and it goes away when the piece comes off.

**Loose parts (towel, ribbon, long hair, bag, hanging cord)**
4. **Body collision.** The part is pushed out of the shapes from step 1 in every frame.
5. **Self-collision.** Two places of one cloth never come nearer than the thickness of the cloth. This rule ended the fold in Jumong's towel. Tuning weight and stiffness only moved it.
6. **A limit** for how far the part lifts, so a jump or a dash cannot throw it over.

**Cloth on cloth**
7. Decide which layer is outside, and step the outer one off the inner one at the end of each frame.
8. **Hems are tied down last.** Every step after that frays them again.

**Props**
9. The slingshot stays 2 cm or more from the face, also in the reload. Only the hands touch it. The pouch rests on the clothes.

**When a clip is found:** name the two parts, the move and the moment. Find which of the nine rules is broken and repair the rule, not the spot. Then look at the same place in every move and on the other heroes. A visible clip means the hero does not pass.

**Where to look:** collar, armpit, sleeve or armhole, waist, seat, leg opening, back of the knee, ears, shoulder under hair or ribbon. At stand, run, stop, turn, crouch, slide, jump, aim and reload. The stand alone hides most of it. The checks that exist are separate ones: `cloth_check.js`, `poke_shirt.js`, `skin_out.js`, `towel_check.js`, `slingshot_gap.js`, `rib.js` in the work folder of Inggo. Run all that fit the hero.

## Three fixed rules

1. **One build order.** The hero is built from the original in the same order each time, so no fix gets lost.
2. **Locked means locked.** After each change compare the locked parts with their accepted files. If one moved, stop and find out why.
3. **The user's eye beats the score.**

**Stay on the request.** A change of the workflow or the skill is writing. Do not start tests or repairs on the heroes for it unless the user asks.

## Progress card

Copy this into the work folder of the hero as `PROGRESS.md` and keep it true. Any conversation can go on from it.

| Part | State (open, in loop, locked) | Score | Accepted file | Seen by the user |
|---|---|---|---|---|
| 0 Fault map and targets | | | | |
| 1 Body: shape and side profile | | | | |
| 1 Body: net | | | | |
| 1 Body: rig, big parts to fingers | | | | |
| 1 Body: texture | | | | |
| 1 Body: collision shapes | | | | |
| 2 Hair | | | | |
| 3 Face match | | | | |
| 4 List of items, confirmed by the user | | | | |
| 4 One row for each piece | | | | |
| 5 All moves, fully dressed | | | | |
| 6 Game files, git, lessons | | | | |
