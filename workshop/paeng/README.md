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
