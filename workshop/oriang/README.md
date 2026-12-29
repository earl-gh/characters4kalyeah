# Oriang, hero 5

Scripts for the polish of Oriang. The finished files go to `characters/C05_Oriang/polish`.

`audit` holds the first look at the original file. Put the folder beside `ORI`, the output of `scripts/connect/connect.sh`, and replace `__REPO__` with the path of this repo.

| File | Job |
|---|---|
| `dump.py`, `rest.js` | Rest pose of the original from any angle, no perspective: `node rest.js out.png tex 0 76 80 640 0 90 180`. Modes: tex, flat, gray, wire |
| `mesh.py` | Loose pieces, open edges, texture dots per cm, skin color, empty bones, left against right |
| `ov.py` | Face of the sheet and of the original on top of each other, 48 dots per cm |
| `pouch.py` | Where the default pouch meets the black bag, for each angle round the waist |
