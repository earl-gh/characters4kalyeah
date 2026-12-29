# The head from the side: study

2026-12-29. The user: "the head resembles a duckface, forehead and nose to jaw look pushed to the front, like a monkey when viewed from the side", and "research anatomically good looking side profiles and how to apply it with the model's realism style".
Marks: **[S]** study or page, read in full. **[E]** read only as an extract of a search. **[M]** measured on our heroes. **[G]** my reading.

## 1. The cause on the first three heroes

**It is not the lips and not the chin.** The line forehead, nose base, chin is normal on all three (165, 170, 164 degrees, children 169 +-5) [M]. Four things make the ape look:

1. **The face mask sits too far in front of the ear.** Ear to nose base is 1.11 times the face height (nose root to chin). About 0.9 is right [M] [G, worked out from the angles below]. The three original models have the same fault [M].
2. **The underside of the jaw is long and flat,** 0.7 to 0.8 of the face height from chin to throat, like a snout [M]. Adults have 38 to 48 mm [E], about 0.4.
3. **Head down, neck forward.** In idle the head tips 9 degrees and the neck leans 12 degrees more than at rest [M]. A tipped head puts the forehead in front and the chin behind. Forward head posture goes together with a more convex face in children too, weakly (r = 0.37) [E].
4. **No sheet has a side view.** Depth was guessed, and every check looked from the front. A front view cannot show this fault.

An ape has a face in front of its brain case: facial angle 40 to 50 degrees in a chimpanzee, about 87 in a human [E]. So a face reads human when it hangs under the forehead, close to the ear.

## 2. Numbers of a real child of 12, side view

278 children in Hong Kong, natural head posture [S, Leung 2014]. Boys and girls together, mean and spread. Angles do not depend on size, so they work on a drawn head.

| Angle | Child | Narda | Jumong | Inggo |
|---|---|---|---|---|
| Nose root, ear, nose base | 28.8 +-2.3 | 22.4 | 25.0 | 20.8 |
| Nose base, ear, chin | 36.8 +-2.8 | 29.1 | 27.2 | 31.6 |
| Brow, nose base, chin | 168.8 +-5 | 165 | 170 | 164 |
| Brow, nose tip, chin | 147.8 +-5 | 148 | 153 | 147 |
| Brow, nose root, nose tip | 144 +-5 | 137 | 148 | 137 |
| Brow to chin against the vertical | 3.7 +-2.5 | 4.3 | 4.0 | 1.5 |

The two angles at the ear are the test for this fault: small means the face is too far in front. Point the numbers at the ear hole, not at the rim of the ear.

Other numbers: ear to nose base 10.8 cm, ear to chin 11.5, nose root to chin about 10.6, cheek to cheek 11.3 at 9 to 10 years [E]. Tragus over the seventh neck bone: 47 to 52 degrees above level at 8 to 12 years, under 50 counts as a head carried forward in one study [E]. Jaw corner about 126 to 130 degrees in children, more open than in adults [E]. Cornea 8 to 10 mm behind the brow edge [E].

## 3. What makes a profile good looking

- **Straight to slightly convex wins** with young people and adults, and with children who judge children [E]. A dished or a strongly convex one loses.
- **Lips on or a little behind the line from nose tip to chin** win. Lips 6 mm in front come last [E]. In a child they may touch the line: a mouth on it reads young, a mouth far behind it reads sharp and adult.
- **Filipino faces are naturally a little convex, with slightly fuller lips and a softer chin** [E]. Keep that. Do not push the heroes to the numbers of European surgery books (nose to forehead 115 to 130 degrees, nose to chin 120 to 132 [E]): those describe adults with a high nose.
- Child: round forehead, small nose, soft chin, short jaw, ear near the middle of the head and as high as brow to nose base [E].

## 4. How modelers work on it

- The common advice: almost every wrong head is wrong from the side, because the front view hides depth. Check the side all the time, block the skull first, put the ear hole near the middle of the skull [E].
- Stylized game heads begin with a normal face, then harden nose, lips and cheekbones and shift proportions [S, 80.lv, Salazar]. "Even if the character is cartoonish or stylized, anatomy and proportions are super important."
- Put the eyes in early: they show where the skull is [S, 80.lv, Schoch].
- From one drawing: match the camera to the drawing, not the model, then make the head look good from all angles [S, 80.lv, Ritsema].
- A liked trick from the side: the nose drops straight, then pops out at the tip [S, 80.lv, Hoarau, a piece in the style of Overwatch].
- **VALORANT:** no page by Riot about head profiles was found. What the official portraits show [G]: flat face planes, a short nose, the ear far back, a clear jaw corner, forehead and chin nearly over each other. They are painted pictures, not the game models.

## 5. How to apply it here

1. **Draw the side view first** when the sheet has none: brow, nose tip, lips, chin and ear hole from the table, at the height of the traced front.
2. **Measure** with `sidenum.py`, look at `sideplot.py` (bare cut) and at 90 degrees in motion. Find the ear hole by eye and put it into `TR`.
3. **Move the depth, not the face.** `facedepth.py HERO IN OUT CM` slides face, eyes, hair front, band, glasses and goggles back by one common field and shortens only the cheek between eye corner and ear. Points move only along the depth, so the front view keeps the traced lines, and nothing clips. 1.7 cm on Narda, 2.2 on Jumong, 2.3 on Inggo, at drawing size. The cheek must not shorten by more than about 0.55 on the way. The eye with its lids moves as one piece. A loose ribbon moves as one piece, or it gets a kink.
4. **Then the posture.** Give the lean of the chest back at the foot of the neck, not under the skull: neck shares .62, .92, 1 instead of .30, .65, 1, and the head 5 degrees up, both fading out while aiming (`sh.wr`) and while the body leans in a run. This is in the shared motion, so it needs the word of the user.
5. **Then soften the jaw [the user: "refrain them from looking like their jaw can kill someone because too much sharpness in their side profile"].** A child has no hard jaw. Three things make it sharp: a square corner at the chin made of few flat steps, a deep groove under the lower lip that turns the chin into a knob, and a hard notch where the jaw meets the throat. `softjaw.py HERO IN OUT 8` rounds all three. Points never move sideways, and the lowest line of the chin from the front goes back to its place (0.06 cm or less on all three), so the traced face stays. Too many rounds (14) melt the jaw into the neck and take Jumong's chin away. The corner to the throat takes about half of the rounding. Set `TH` in front of the throat of each hero, or the tool takes the neck for the chin and tears it.
6. Look at 0, 30, 60 and 90 degrees, idle, run and aim. Look at the hair at the back in the run: a neck that is upright there pushes hair tips into the clothes. The upright neck therefore fades out when chest and head stand more than 13 degrees apart (idle 5 to 10, jog and run 33 to 46).

Result on copies: ear angles 26.4 and 31.9 (Narda), 29.5 and 30.7 (Jumong), 24.8 and 35.7 (Inggo), ear to face 0.95, 0.94, 0.93, head 4 degrees down instead of 9. The lower angle stays a little small on Narda and Jumong, because their faces are short like on the sheet. **State: trial. The user has not accepted it yet.**

For a hero in work (Jopay, Oriang): do steps 1 to 3 before hair, glasses and paint.

## 6. Sources

- Leung and others 2014, side profile of 12 year old children: https://pmc.ncbi.nlm.nih.gov/articles/PMC4298958/
- Face depth of school children: https://www.mdpi.com/1648-9144/62/11/2227
- Neck angle and profile, 10 to 12 years: https://pmc.ncbi.nlm.nih.gov/articles/PMC10897618/
- Best profile by age: https://pmc.ncbi.nlm.nih.gov/articles/PMC6421325/ and lips of children: https://www.dovepress.com/article/download/26083
- Filipino norms: https://www.researchgate.net/publication/6764693_Linear_and_angular_Filipino_cephalometric_norms_according_to_age_and_sex
- Ape and human: https://medicaljournalssweden.se/actaodontologica/article/download/35600/40694/92844
- Sculpting: https://www.mixos.io/learn/how-to-sculpt-a-face , https://polycount.com/discussion/67579/character-head
- 80.lv: https://80.lv/articles/stylized-character-sculpting-in-zbrush , https://80.lv/articles/002mrs-working-on-stylized-characters-with-christoph-schoch , https://80.lv/articles/stylized-character-from-2d-to-3d , https://80.lv/articles/etugen-sculpting-and-texturing-a-stylized-3d-character

Not found: a full table of head depth for Filipino children, and a word from Riot about profiles.

## The side view on the board is a render, not a flat drawing (Jopay)

- A flat outline drawn from the child numbers fits every number and still looks ugly: helmet hair, drooping nose, cartoon eye. The user rejects it at once [U].
- Bend the real 3D head to the target instead (depth only), light it, keep its hair, and show old, target and a turned view side by side.
- The numbers find faults. The eye decides beauty. Look at the picture as the user does before it is sent.
- Teeth and scalp are separate parts. They move with the face, or they stick out of it.
