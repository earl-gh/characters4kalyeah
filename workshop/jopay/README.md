# Jopay (C04_Jopay): polish scripts

State: body, clothes, bag, rubber ballers and stiff palms are built. Hair, face and all motion checks are open.

- `work/`: only the scripts that differ from `../inggo/work`.
- Generated files, never edit them by hand: `mkasm.py` writes `asmp.py`, `mkpaint.py` writes the paint scripts, `mkjs.py` writes `jopay.js`, `pagep.py` writes the page.
- `all.sh` builds everything, `gop.sh` only from the assembly on. Run it alone, it uses all cores.
- `bagp.py`, `bagfur.py`, `paintbag.py`: the fluffy bag. A round base with eleven thin layers. Each layer shows less, so the outline is soft.
- `stiff.py`: the back of the palm is one stiff piece. Only wrist, knuckles and finger joints bend. `palm.py` measures it.
- `eye.js`: pictures of the moving hero, many cameras in one call.
- `__WORK__` stands for the work folder, `__HEROES__` for this repo.
- Not here: the sheet, its crops, textures and meshes.

## Decided by the user

- The print NEVER GIVE UP stays. The collar hangs off the left shoulder.
- The bag hangs at the left side, its face looks ahead. It is a round cube, fluffy, with a tall wide mouth, a chubby chin and short round horns of a young carabao.
- The bands at the right wrist are thick rubber ballers.
- The finished model may go to `characters/C04_Jopay/polish`.

## Measured

- With the irises on top of each other, the original face is about 4 cm wider and 3 cm longer than the sheet, at drawing size.
- The original holds two bags. The second one is taken out.
