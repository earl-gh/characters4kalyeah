# Paeng, hero 6

Work in progress. Nothing here is in the game, and nothing is final until the look is accepted.

The work starts from the original model in `characters/C06_Paeng`. The sheet `sheets/C6 Paeng.jpg` is for study only.

## Head (`head/`)

1. `h0b.py` (Blender) turns the original head into quads. `h1.py` makes both sides the same.
2. `headp.py` lays eyes, mouth and jaw on the lines of the sheet, moves the face back under the forehead, and builds new clean rings round the eyes and the mouth.
3. `teeth.py` (called by `headp.py`) makes the teeth with the gap, the gums and the tongue.
4. `ovl.py` lays the sheet over the model. `view.js` takes the pictures.

His skull is fully visible, so he keeps his own head net and does not use the shared one.
