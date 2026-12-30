# Splitter, work scripts

State: gray shape, version 6, waiting for the user. What the user said:
- "it must be a thicker guava branch than the slingshot"
- on version 1, a straight stake: "improve its shape, make it ergonomic and cool at the same time", and it must not look like an adult toy. So: no straight rod, no round ends, no soft bulge, no small nub on the side.
- on version 3, a crook held like a hand pick: "make its mechanism something like needs to be punch deep to the ground like shovel"
- on version 4, a fork with a push bar, a foot ledge and a flat blade: "not necessarily shovel". The punch deep into the ground stays, the shovel look goes.
- on version 5, a fork held with two fists: "not necessarily with 2 handles try a single grip"

Version 6 is one crooked branch: the twisted, notched spike below, a straight grip right above the point, one hard corner between them. A first try with a soft curve looked like a snake and was not sent. Rubber bands and any purple are proposals.

| Script | Does |
|---|---|
| `grab.js`, `hand.py` | Take the closed hand from Narda's film page and lay it on the grip line |
| `ideas.py` | The three gray shapes: guava stake, trumpo, rift thorn |
| `shape_v1.py` | The rejected straight stake |
| `shape_v3.py`, `gray_v3.js`, `touch_v3.py` | The crook, replaced. `shape.py` still uses its outline tools |
| `beside.js` | The gray prop planted beside Narda, for size |
| `shape_v4.py`, `gray_v4.js` | The fork with a flat blade, replaced |
| `shape_v5.py`, `gray_v5.js` | The fork for two fists, replaced |
| `touch.py` | How deep the fist goes into the grip: 0.64 cm at the deepest, 41 of 997 points deeper than 0.1 |
| `shape.py` | The twisted spike with one grip. Writes `gray.json` |
| `gray.js`, `sling.py` | One gray picture with six views. Run `beside.js` first |
| `ideas.js` | One picture: in the hand and planted. Set THREE to a `three.min.js` |

`grab.js FOLDER 1.95` closes the hand on the thicker grip. It copies the distances of flesh to wood from the approved slingshot grip.

Sizes are in the units of the slingshot (23 cm high). 0 is the middle of the grip, z goes up, the point looks down.

Source for the trumpo: Philippine tops are egg shaped with an iron nail driven in, and one way to play is to damage the top of the other player ([NCCA](https://ncca.gov.ph/?p=1756), read in a search extract).
