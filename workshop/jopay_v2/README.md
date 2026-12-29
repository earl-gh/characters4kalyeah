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

Open: moves are not checked yet, a far version of the bag is missing.
