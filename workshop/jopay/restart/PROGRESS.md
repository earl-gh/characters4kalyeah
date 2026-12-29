# Jopay, restart with the workflow of 2026-12-29

The user asked for a full redo that follows the skills. The version before it stays as the old version. Movement, speed and shot timing stay.

## Progress

| Part | State (open, in loop, locked) | Tries | Number | Accepted file | Seen by the user |
|---|---|---|---|---|---|
| 0 Fault map and targets | done | 1 | below | this page | no |
| 0 Beauty board, approved | waiting for the user | 1 | | private, not in the repository | sent |
| 1 Gray shape and frame of the head, approved | open | | | | |
| 1 Net | open | | | | |
| 1 Rig, big parts to fingers | open | | | | |
| 1 Skin | open | | | | |
| 1 Collision shapes | open | | | | |
| 2 Hair | open | | | | |
| 3 Face match, blink, aim | open | | | | |
| 4 List of items, confirmed | open | | | | |
| 5 All moves, fully dressed | open | | | | |
| 6 Game files, git, lessons | open | | | | |

## Fault map

| Part | Fault | Cause | How bad | Repaired in step |
|---|---|---|---|---|
| Head from the side | Face too far in front of the ear: ear to nose base is 1.21 of the face height, right is about 0.9 | The original file has it (1.26), no sheet shows the side, depth was never checked | High | 1 |
| Chin and throat | Chin slides back, flat jaw underside, hard kink at the throat | Shared head net pushed onto the front lines only | High | 1 |
| Neck | Failed its likeness check (mean 0.76 cm, worst 2.47) and was left | Work went on without the gate | High | 1 |
| Body net | Ears and jaw have large uneven faces | No own retopology step before paint | Middle | 1 |
| Face | Flat, one tone, the half smile of the sheet is almost gone | Shading done before the shape was right, no board | High | 3 |
| Hair | Dull gray black, ragged small tips | Many small locks, rough surface in the texture | High | 2 |
| Shirt and shorts | Plain color, hardly any fold, stitch or cloth feel | Not made with the steps of the prop skill, no own texture sheet | High | 4 |
| Bag, strap, ballers | Wool looks like noise, flat mouth | Not made with the steps of the prop skill | High | 4 |
| Right arm | Twists more than on Inggo in fast shots (about 80 degrees against 48) | Arm net and weights, not found yet | Middle | 1, 5 |
| Berry pouch | Lifts up to 77 degrees when the thigh pushes the wide shorts | Loose shorts leg pushes it | Middle | 4, 5 |

## Targets

- Look: the sheet. Build and height: the original. Side view: `sidedraw.py`, from children of 12, at the heights of the traced front. Ear to nose base 0.92, nose root to nose base 31 degrees, nose base to chin 36 degrees.
- Expression: calm, sure, a little cheeky. Small closed smile, higher on one side. Never angry, smug, sad or grown up.
- Skin: one step deeper than Inggo and less orange, close to the sheet.
- Shading: rich and soft like the first three, no dirty shadow.
- Decided by the user: NEVER GIVE UP on the shirt, collar off the left shoulder, fluffy round cube bag at the left side with the face ahead, tall mouth, chubby chin, small round carabao horns, thick white and red rubber ballers, stiff palm.
