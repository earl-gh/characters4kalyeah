# Oriang, progress card

Restarted on 2026-12-29 with `references/workflow.md`. The first version stays as the old version, to compare and to take solved parts from. The user found it clearly worse than the first three heroes.

| Part | State | Tries | Number | Accepted file | Seen by the user |
|---|---|---|---|---|---|
| 0 Fault map and targets | done | 1 | side view: ear to nose angle 25 in the old version, target 28.8 | this page, `work/prof.py` | in the board |
| 0 Beauty board, approved | done | 1 | | private, not in the repo | sent |
| 1a Gray head, side view first | done, the user said continue | 1 | forehead to nose base to chin 169.3 (target 168.8), over the nose 146.9 (147.8), nose root 148 (144, held back because a deeper root gives a frown), ears 0.3 cm closer to the head on each side | `work/1_body/sculpt.py` | sent |
| 1a Gray body in a plain shirt and shorts | done, the user said continue | 1 | forearm 7.1, 6.4, wrist 4.9 and neck 10.1 cm wide on the sheet; armpit 6.8 cm below the joint (rule 5 to 7) | `work/1_body/bodyg_locked.py` | sent |
| 1 Net | waits for the user | 1 | 5495 faces, 98.3 percent quads, one closed skin, open only at eyes and mouth; bent faces only at the soles | `work/1_body/net1.py` | sent |
| 1 Rig, big parts to fingers | waits for the user | 2 | same bones and order; volume kept: arms up 1.02, arms forward .99, elbows 1.00, squat .95, head turn 1.00 | `work/1_body/weights1.py` | sent |
| 1 Skin | open | | | | |
| 1 Collision shapes | done | 1 | 24 shapes, middle distance to the skin .6 cm | `work/1_body/collide.py` | numbers only |
| 2 Hair | open | | | | |
| 3 Face match, blink, aim | open | | | | |
| 4 List of items, confirmed | open | | | | |
| 5 All moves, fully dressed | open | | | | |
| 6 Game files, git, lessons | open | | | | |

## Fault map of the old version

| Part | Fault | Cause | Step |
|---|---|---|---|
| Face, side | Pushed forward, no nose base, chin falls away | Depth was guessed, only the front was traced | 1 |
| Face, front | Puffy, sleepy eyes, flat | Lids too low, almost no painted shade, no score rounds | 1 and 3 |
| Neck, shoulder, armpit | Never measured against the sheet | Steps of the skill were left out | 1 |
| Body net | Gate ran after the paint | Wrong order | 1 |
| Hair | Blunt blocks in the fringe, ends like ropes | Many equal thin locks instead of few full waves | 2 |
| Skirts | Too bright, print looks like clip art, few gathers | Flat vector shapes, no gathers in the shape | 4 |
| Shirt | Almost empty | Folds without a cause left out, none with a cause put in | 4 |
| Sash | Looks like gray noise | Weave too strong, plaid too weak | 4 |

## Targets

- Look: the character sheet. Mood, appeal, skin and shade: the beauty board.
- Expression: calm, warm, sure. Vibe: a steady protector. Never sleepy, puffy, doll-like, angry or adult.
- Skin: one small step deeper than Jumong and Inggo.
- Side view: `work/prof.py`, heights from the sheet, depth from `profile-study.md`.

## Solved parts to take over after a new check

- The layer order of clothes and the strap under the sash, front and back (`LAYERS.md`). The black bag hangs a little behind the hip, decided by the user.
- Skirts, sash, strap and bag in motion. Equal speed and jump. Slingshot clear of the face with `il`, `fl` and the new number `fr` (`work/corep.py`), which leaves the other heroes as they are.
- Black bag and its texture.
