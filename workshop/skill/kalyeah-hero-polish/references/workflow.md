# The workflow for one hero

This page decides the order. The five main steps are the user's [U, 2026-12-29]. `SKILL.md` and the guide say how each part is done. Marks: [U] the user decided it, [E] read on a page, [G] our own judgment, not proved on a whole hero yet.

**The idea:** a complete bald body that works alone. Then hair, then the face match. Then clothes and props as separate pieces on top. A piece can change or come off without touching the body.

| Step | Result | Picture for the user |
|---|---|---|
| 0 Prepare | Fault map, targets, beauty board, safe copy | **The beauty board**, with the drawn side view |
| 1 Body, first half | Gray shape of head and body | **The gray shape, before net, rig and paint:** front, side, back, three quarter, and the head close |
| 1 Body, second half | Net, rig, skin, collision | Front, side, back and one bent pose, in a plain gray shirt and shorts |
| 2 Hair | Sculpted hair with texture | Front, side, back, three quarter |
| 3 Face | Silhouette match | The overlay map, then the face from the front and the side |
| 4 Clothes and props | Separate pieces with net, texture, collision | First the list with questions, later the dressed hero from all sides |
| 5 Test | All moves, fully dressed | Run, jump, crouch, aim, reload, beside the finished heroes |
| 6 Finish | Game files, git, lessons | The finished hero |

Each row ends with one picture. Go on after the user agrees. If the user corrects something, only that part goes back into its loop. The bare body is a work view and is never sent: the heroes are children.

## How a round runs

**The loop for every part**
1. **Recall** the user's corrections for this part, then our libraries. Search only for what is missing.
2. **Target:** the sheet, the original surface, or real child measurements. Never a guess when one of these exists.
3. **Trace** target and model on top of each other. Mark every mismatch.
4. **Cause** before any fix. Name the thing that makes the fault: shape, weight, order, light or paint.
5. **Fix** only that part, on a copy.
6. **Score and repeat.** Quick rounds first: one pose, one picture, under a minute. The full check runs once, before the lock.
7. **Look** from four angles, near and from the game camera, at stand, run and aim. Look as if somebody else made it.
8. **Lock:** save the accepted file under its own name, write it on the progress card, push.

**Rules that hold in every step**
- **Three failed tries: change the method,** not the numbers. After two versions that the user rejects, go back to the accepted one first.
- **Locked means locked.** After each change compare the locked parts with their accepted files. If one moved without a plan, stop and find out why.
- **Fix the rule, not the spot.** A fault on one side is looked for on the other side, in every move and on every finished hero.
- **The user's eye beats the score.** If the number is good and the picture looks wrong, the check is wrong. Repair the check, and prove with a planted fault that it can fail.
- **No open list.** A known fault is fixed in the same step, or the user hears why not.
- **Side work stays out.** A change of the workflow or the skill is writing. No tests or repairs on heroes for it unless the user asks.

## Step 0: Prepare

1. Read `user-direction.md`, the part of this hero in `heroes.md`, and the first-day list in `SKILL.md`.
2. Keep the original untouched. Connect a copy to the shared motion to see it move.
3. Write the fault map: part, cause, how bad, and the step that will repair it.
4. Set the targets. The sheet gives the look. The original gives build and height. Real child measurements give the anatomy. No sheet has a side view, so draw one from `profile-study.md`.
5. Look at the whole sheet once: note every item, also those that touch the head or neck, because hair and collar must leave room for them.
6. Look for brand or TV art. Ask the user about it, together with anything the sheet leaves open, in one message.
7. **Make the beauty board [U].** Silhouettes measure place, not appeal: a face can match the sheet and still look ugly. One picture, few parts, and one short line under each that says what we take from it:
   - **Expression:** the face of the sheet enlarged, and the feeling in three words, for example calm, kind, a little proud.
   - **Vibe:** what the player should feel about this child, and what the hero must never look like.
   - **Appeal of the face:** which two or three features make this face good looking, and which proportions keep it so from the front and the side.
   - **Skin:** the tone beside the finished heroes, as color patches.
   - **Shading:** the finished heroes that the user accepted come first. Official VALORANT pictures show the craft: big calm shapes, soft shades, clear edges. Take the craft, copy no design.
   Real people are only a general vibe. Their names and photos, and private pictures from the user, never go into the repository, and neither do pictures of others: keep the board private and write only the short lines into `heroes.md`.
   **The user approves the board before step 1.** From then on it is a target like the sheet: the sheet decides place and design, the board decides mood, appeal and shading.
8. Start the progress card.

*Ready when:* every fault has a cause and a step, every part has a target, and the user approved the board.

## Step 1: The body, bald and in gray

Built the way the first three got theirs: the shared net gives the rows, **this hero's own surface and sheet give the shape**. The body of another hero is never pushed towards this one. No hair, cloth, accessory or prop.

1. **Big shapes:** skull, neck, torso, pelvis, arms, hands, legs, feet. Child proportions, from the front, the side and the back.
2. **The frame of the head.** Skull, face outline, side profile, ears, hairline, and the places of eyes, nose and mouth. Hair needs these, so they are locked here. Step 3 only works on the small features inside this frame. No duck face, a soft round jaw.
3. **Anatomy.** Slim straight neck, small neck and shoulder muscles, no dip on top of the shoulder. Armpit 5 to 7 cm under the shoulder joint, no skin wing. Neck, arms and legs flow into the torso without a ring, a gap or a doll joint. Right finger lengths. One closed body, the pelvis a smooth doll shape with plain painted undershorts.
   **Stop: the user approves the gray shape here [U].** Head and body in gray, a plain gray shirt and shorts on, eyes as simple gray balls. Ask for shape only: head from the side, neck, shoulders, armpits, hands, build. No net, rig, UV or paint before the yes, because each of them is done again when the shape changes. A quick rough bend shows first that the shape can move. After the yes the shape is locked, and the next points may not change it.
4. **Retopology.** Quads. Closed rings at eyes, mouth, neck, shoulders, elbows, wrists, fingers, hips, knees and ankles, at least three rows over every bend. Dense where it bends or shows on the outline, light where it is flat. No long thin faces, no star of edges in a joint, no loose points, no double faces. The shape stays the same.
5. **Rig,** from big to small: pelvis, spine, clavicle, shoulder, upper arm, elbow, forearm, wrist, palm, each finger joint. Then hip, knee, ankle, toes, then neck, head and eyes. Bone names and order never change. Each pivot sits in the middle of its joint. Twist bones carry weight. At most 4 bones for each point, no point without weight.
6. **Bend it in gray, before any paint.** Arm up, front and side. Forearm twist. Squat, run, aim. Fist, grip, open hand, each finger alone. Volume stays, nothing dents or bulges. Where good weights are not enough, add a small shape that corrects the joint in that pose.
7. **UV, then skin.** One even base skin, eyes, lids, brows, lips, nails. Tone measured beside the other heroes. No stray marks, no dark armpit lines. The fine shading of the face waits for step 3.
8. **Collision of the body.** Only spheres and capsules, also cones between two spheres. Unity cloth accepts nothing else [E]. Head, neck, chest, belly, pelvis, upper arms, forearms, hands, thighs, calves, feet. Small ones for the fingers are only for our own checks.
   - Body against itself: joint limits first, shapes for the rest (arm and ribs, thigh and belly, fingers and palm).
   - Clothes, hair and props are pushed out of these shapes.
   - The game gets the outer capsule for walls, floors, stairs and props.

*Ready when:* the table of gates below passes and the body does every move alone.

## Step 2: The hair

1. Check the skull once more (`headtrace.py`). A wrong top or back of the head makes good hair look too high or too long.
2. Trace the sheet, front and back. Plan where it starts, the 3 to 7 big masses, and what moves.
3. Sculpt one solid in gray (`hair-cloth-library.md`, part 1b). It grows from crown, parting and hairline, over and behind the ears, and ends naturally at the nape. No scales.
4. Hair also grows under the later band or goggles. A stand-in of that item, right size and place, keeps the room for it.
5. Net, UV, texture, color. Then the color of the skin under the hair.
6. Long hair gets motion and collides with head, neck, shoulders and back. Short hair stays stiff.

*Ready when:* no bald place from any side, a normal head from the side, tips on their place on the sheet, no hair in skin or shoulder in the run.

## Step 3: The face match

1. Same camera and size as the sheet. Each part becomes a flat silhouette: outline, ears, brows, eyes, iris, nose, lips.
2. Lay both on top of each other. Mark every mismatch, small ones too.
3. Fix, score, repeat (`facematch.sh`, `score.py`) until a round no longer makes it better. Keep the best version, not the last one.
4. Look at 30, 60 and 90 degrees after each round. The front match must not bring back a duck face or a sharp jaw.
5. If the frame of the head itself is wrong, go back to step 1, part 2, and fit the hair again. Do not bend the features to hide it.
6. The face alive: expression of the sheet, blink, eyes that turn, left eye shut at the aim with the crunch beside it.
7. Lay the face beside the beauty board: same expression, same mood, still good looking? If the score is good and the face is not, the board wins. Change the smallest thing that brings the mood back, mostly brows, lids or the corners of the mouth.
8. Shades that follow the form, on one level with the other heroes. No smudges that make the face look pasted on. Look also in game light.

*Ready when:* the overlay shows no mismatch that can be repaired, the face fits the board, all angles look right, blink and aim work.

## Step 4: Clothes and props, as separate pieces

1. **Scan the sheet.** Enlarge each item, front and back.
2. **Ask before you build [U].** One message with this table, best guess first, the least sure ones on top. Wait for the answer.

| Item | My best guess | Material and how it is made | What holds it | What I can not see | How sure |
|---|---|---|---|---|---|

3. **Make each piece with `kalyeah-prop-craft`:** references, plan, gray shape, net, UV, texture, look.
4. **Modular.** Each piece is an own object with own net, texture and name, on the shared skeleton. It fits the locked body. It comes off without a hole in the body or in another piece.
5. **Skin under clothes.** The body stays whole. Each piece brings a list of the skin areas that it always covers. The game may switch those off: less to draw, and nothing can poke through. Skin that a player can see through an opening is never on the list.
6. **Rows for movement.** Close rows at armpit, elbow, waist, seat, knee, hems and openings. Few on flat parts. Loose cloth gets an even net, because it folds everywhere. More rows only where a move shows the need. Wood, glass and metal do not bend.
7. **How it moves:** tight pieces follow the skin, half loose pieces get one or two extra bones or a fold shape, only really loose pieces are simulated. Take the cheapest one that looks right.
8. **Dress from the inside to the outside:** bottom, shirt, belt or cord, towel or bag, band, glasses or goggles, wrist items, shoes, pouch, slingshot. Bend the hero after each layer, before the next one goes on.
9. **Final shade** where clothes touch skin: soft, never dirty.

*Ready when:* each piece passes alone, on the body, and beside its neighbors.

## Step 5: Test every move, fully dressed

- Stand, jog, run, sudden stop, turns, back step, crouch, crouch walk, slide, jumps, aim, shot, reload. A shot in every move. The skills of the hero when they exist.
- Look for: clipping, dents at joints, cloth that shakes or flips, feet that slide, a slingshot too near to the face, a hand that misses the pouch.
- Speed, jump and timing equal the other heroes.
- The same set of pictures for every hero, near and from the game camera, beside the finished ones and the beauty board.
- A fault goes back to the step that made it. Then test again from that step on.

*Ready when:* no visible clip in any move, and each point of the first-day list is looked at.

## Step 6: Finish

- Game files after the user accepts the look: simpler versions for far away, small textures for the phone, few materials, the collision shapes, the capsule, and a pose that pulls the slingshot in near a wall.
- Walls, floors, stairs and the camera are tested in the game, not here.
- Push. Write each new correction into `user-direction.md`, the first-day list, and the table of faults below. A solved part that others can use goes into the kit. Look for the same fault on the finished heroes.
- A video only when the user asks.

## Gates

Each gate needs the number and the eye. "By eye" means that no tool exists yet.

| Step | Number | Tool |
|---|---|---|
| 0 Beauty board | The user said yes | by eye |
| 1 Shape | The user said yes to the gray shape. Under 0.45 cm mean from the own surface, or a stated reason | `like.py`, `sil.py` |
| 1 Side view | Angles of a real child | `sidenum.py` |
| 1 Armpit | 5 to 7 cm under the joint in every move | `pitsec.py`, `pitcorner.py` |
| 1 Joined parts | No ring where neck, arms, legs start | `seam.py`, `seam.js` |
| 1 Closed body | No hole inside the clothes | `open.js` |
| 1 Net | Quads, closed rings | `meshq.py`, `loops.py` |
| 1 Rig | Shoulder, elbow and wrist inside human limits, twist bones used | `shoulder_check.js`, `twist.py`, fingers by eye |
| 1 Skin | No stray marks, right tone order | `skinview.py`, `skintone.py` |
| 1 Collision | Body does not enter itself | by eye |
| 2 Hair | Normal head under it, no hair in skin | `headtrace.py`, `wcheck.py` |
| 3 Face | Best score of all rounds | `facematch.sh`, `score.py`, `blink.py`, `crunch.py check` |
| 4 Clothes | Clean hems, no skin through cloth | `hemjag.py`, `cloth_check.js`, `poke_shirt.js`, `skin_out.js` |
| 5 Loose parts | No cut, no flip | `towel_check.js`, `rib.js` |
| 5 Slingshot | 2 cm or more from the face | `slingshot_gap.js` |
| 5 Same motion | Equal speed and pose, feet stay | `real_speed.js`, `same_moves.js`, `feet.js` |

Some of these scripts were written for one hero. Set the names of the parts for the new one first, and make sure that the check can fail.

## If this changes, look at that again

| Changed | Look again at |
|---|---|
| Skull, ears, hairline | hair, band, goggles, face match |
| Depth of the face | glasses, hair in front, side view, distance to the slingshot |
| Neck or shoulder | collar, straps, necklace, long hair, armpit, aim |
| Armpit or arm | sleeve or armhole, shirt weights, aim |
| Hip or leg | waistband, shorts or skirt, slide, crouch |
| Weights or pivots | every piece above that joint, in all moves |
| Net of a part | its UV, its texture, its blink or aim shapes |
| Skin texture | crunch at the aim (always baked last), skin tone beside the others |
| Motion of one hero | all heroes, and tell the user before it goes in |
| Any cloth step | hems, tied down last |

## Which step makes which fault

| The user sees | Look for the cause in |
|---|---|
| Duck face, ape look, sharp jaw | 1, frame of the head: depth of the face, neck posture |
| Right on the sheet but ugly or without mood | 0, the board is missing or unclear, then 3, expression |
| Face looks hit or squeezed | 3, features moved without the frame |
| Face looks pasted on, dirty or flat | 3, paint and shades |
| Head too long or too high | 1 skull, then 2 bulk of the hair |
| Hair like scales or a hat | 2, too many equal pieces, no crown |
| Wine glass neck, bulky child | 1, muscles |
| Skin wing, pressed shoulder | 1, armpit place and weights |
| Doll joints | 1, net and paint across the joint |
| Skin through a shirt | 4, different weights, no gap, skin not set back |
| Cloth folds into itself | 4, no self-collision, not the weight of the cloth |
| Frayed hem | 4, a later step moved it |
| One hero is faster | 5, size numbers of the motion |

## Anti-clipping, a rule of the build

Clipping means that one part goes through another. Do these while a part is built, not after the user sees it.

**Tight clothes (shirt, sando, pants, skirt at the waist)**
1. **Same bones.** The cloth takes the weights of the skin right below it. Different weights are the first cause at shoulder, armpit, hip and knee.
2. **A gap.** The cloth keeps a small distance to the skin, and more where a joint folds.
3. **Hidden skin sits deeper.** Just under a cloth edge the skin goes in by 0.4 to 0.65 cm (`collarskin.py`, `strapskin.py`). Never lift the cloth instead. This shift is saved with the piece of clothing, not in the locked body.

**Loose parts (towel, ribbon, long hair, bag, hanging cord)**
4. **Body collision.** The part is pushed out of the shapes from step 1 in every frame.
5. **Self-collision.** Two places of one cloth never come nearer than its thickness. This rule ended the fold in Jumong's towel. It costs much time in a phone game [E], so give it only to parts that really fold onto themselves, and keep its distance smaller than the gap between two points of the net, or the cloth shakes [E].
6. **A limit** for how far the part lifts, so a jump or a dash cannot throw it over.

**Cloth on cloth**
7. Decide which layer is outside, and step the outer one off the inner one at the end of each frame.
8. **Hems are tied down last.** Every step after that frays them again.

**Props**
9. The slingshot stays 2 cm or more from the face, also in the reload. Only the hands touch it. The pouch rests on the clothes.

**When a clip is found:** name the two parts, the move and the moment. Find which of the nine rules is broken and repair the rule. Then look at the same place in every move and on the other heroes. A visible clip means the hero does not pass.

**Where to look:** collar, armpit, sleeve or armhole, waist, seat, leg opening, back of the knee, ears, shoulder under hair or ribbon. The stand alone hides most of it.

## Files and progress

- Work folder of a hero: `0_original`, `1_body`, `2_hair`, `3_face`, `4_pieces/NAME`, `5_test`. The accepted file of each part has the word `locked` in its name and is never written over: a better one gets a new number.
- One build script runs the parts in the order of this page from the original to the finished hero. A repair by hand that is not in the script gets lost.
- Push after every lock. The container disappears, and other conversations work on the same branch: fetch and merge before the push.
- Copy the card into the work folder as `PROGRESS.md` and keep it true. A new conversation reads this page and the card, then goes on at the first part that is not locked.

| Part | State (open, in loop, locked) | Tries | Number | Accepted file | Seen by the user |
|---|---|---|---|---|---|
| 0 Fault map and targets | | | | | |
| 0 Beauty board, approved | | | | | |
| 1 Gray shape and frame of the head, approved | | | | | |
| 1 Net | | | | | |
| 1 Rig, big parts to fingers | | | | | |
| 1 Skin | | | | | |
| 1 Collision shapes | | | | | |
| 2 Hair | | | | | |
| 3 Face match, blink, aim | | | | | |
| 4 List of items, confirmed | | | | | |
| 4 One row for each piece | | | | | |
| 5 All moves, fully dressed | | | | | |
| 6 Game files, git, lessons | | | | | |

## Sources of 2026-12-29

Unity manual, page Cloth (shapes, one-way contact, cost and distance of self-collision): https://docs.unity3d.com/Manual/class-Cloth.html. Epic forum, hiding covered skin by parts or by a mask: https://forums.unrealengine.com/t/do-video-games-hide-the-player-model-underneath-the-clothing/33335. The rest comes from our own rounds, see the change log of the guide.
