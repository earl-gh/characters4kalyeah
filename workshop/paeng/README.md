# Paeng, hero 6

Work in progress. Nothing here is in the game, and nothing is final until the look is accepted.

The work starts from the original model in `characters/C06_Paeng`. The sheet `sheets/C6 Paeng.jpg` is for study only.

## Head (`head/`)

1. `h0b.py` (Blender) turns the original head into quads. `h1.py` makes both sides the same.
2. `headp.py` lays eyes, mouth and jaw on the lines of the sheet, moves the face back under the forehead, and builds new clean rings round the eyes and the mouth.
3. `teeth.py` (called by `headp.py`) makes the teeth with the gap, the gums and the tongue.
4. `ovl.py` lays the sheet over the model. `view.js` takes the pictures.

His skull is fully visible, so he keeps his own head net and does not use the shared one.
5. `headk.py` finishes the head: lids that close, a frown, eyeballs. `uvh.py` (Blender) lays out face, cap and ears.

## Body (`body/`)

`bodyp.py` carries the quad body of hero 3 bone by bone to his joints and presses it on his own surface. `joinp.py` joins neck, chest and sando. `shortp.py` makes the shorts with a sewn hem.

## Paint (`paint/`)

`allp.sh` runs everything after a change of shape: `asmp.py` joins the parts and writes `paeng.json`, `rasp.py` bakes, `paintp.py` and `facep.py` paint. The stubble is painted on the skull and fades into the skin. No separate hair.

## Page and motion (`motion/`)

`mkhero.py` writes `paeng.js` from the class of hero 3, `pagep.py` builds the page from the page of hero 4. The cloth file is that of hero 2 with two own entries. `look.js` takes still pictures, `tog.js` switches parts of the code off to find what makes a mark.

What is his own in the motion class:

- The sando lies over a lifted thigh (`lift`), and fades out when the knee is at the chest.
- His legs are short and his body is round, so a knee that would go into the belly swings outward for a moment (`knee`). The foot stays where it is.
- The creases of the armpit are half as strong as on the others.

`frownp.py` makes the pull of the brows for the aim, `crunchp.py` the small folds between the eyes. Both run last in `allp.sh`. `nump.json` holds the numbers of his slingshot: resting arm lower, pull at the cheek.

## Checks (`checks/`)

The checks of hero 3 set to him. `__WORK__` stands for the work folder. `aimm.js` in `motion/` measures the hand against the face and the pouch.

Head against the sheet: `head/sil2.py` lays the painted head on the sheet, `head/prof.py` measures the side view against `profile-study.md`. The stubble reaches the ears, as on both views of the sheet.

The face is matched part by part. `head/trace_f.py` holds every part of the face traced on the sheet in cm: outline of the lids, dark band of the lashes, whites, fold of the lid, brows, nostrils, lips, mouth, each tooth, hairline, hollow of the ear. The head (`headp.py`, `teeth.py`, `matchp.py`) and the paint (`facep.py`, `paintp.py`) are built from these lines. `head/marks.py` lays the finished model over the sheet and marks what differs: green both, red only the sheet, blue only the model, with the distance of the edges in cm. `head/backm.py` does the same from behind. After a change run `allh.sh`, then `marks.py`.

Cloth: with a thigh at the belly (`fast` in the cloth file) the shorts lie on the leg and do not lag. `motion/_lb.txt` holds the rule that keeps the skin under the shorts behind the cloth.
