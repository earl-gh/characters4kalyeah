# Splitter, work scripts

State: approved by the user as the default Splitter on 2026-12-30. Net, paint and Unity files are in `shared/props/SM_Prop_Splitter`. Not in the game. What the user said:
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

## Concepts

After version 6 the user said: "think of a concept first before making the object", then "render each concept in gray blockout so i can check it out", and that nothing half baked should be shown.

| Concept | What it is | Fist in the wood, deepest |
|---|---|---|
| 1 Two worlds, one branch | Two branches cross at the grip, are tied there, and twist into one point. The tear runs between them | 0.26 cm |
| 2 The hungry root | A young guava tree. Its roots hold a shard of the Bridge and twist into the spike | 0.48 cm |
| 3 The broken giant slingshot | The fork of a big slingshot. The snapped handle is the spike, the whole arm is the grip | 0.60 cm |

`concepts/clay.py` makes solid clay shapes, `concepts/ideas.py FOLDER [1 2 3]` holds the three, `concepts/sheet.js` draws a sheet. `GRID=.14` gives the fine version. It needs scipy and scikit-image, and hand.json from `grab.js` and `hand.py`. The clay is for choosing only: it is far too heavy for the game, the clean net comes after the choice.

The user chose 2: "i like the concept of 2 like its a root of the berry bush but make the grip or handle straight not a curve one". `python3 concepts/ideas.py FOLDER 4` makes it: the root of the berry bush with a straight handle in line with the point. The cut stems on top stop the hand, the roots close round a shard and twist into the spike. The game doc says the berry bushes grow from rift-touched soil, so the root fits. The shard and the leaves are proposals.

Then: "we need to finalize the splitter first and now would the player handle it". `node pose.js FOLDER shots.json` puts the clay in the hand and on the back of the real Narda with her own motion code, right hand, slingshot stays in the left. What it showed:

| Test | Result |
|---|---|
| First straight version, 53 cm, kneeling | The hand misses the handle by 10 cm and holds the top, wrist bent 82 degrees |
| Handle and roots 7 cm taller, 60 cm in all | The hand is on the handle |
| Body leans 24 degrees into the punch | Wrist 43 degrees, handle leans 20 degrees away from the player |
| Pull, 12 cm out of the ground | Wrist 22 degrees |
| Carried in the hand | Wrist 46 degrees, the leaves touch the shirt |
| On the back, under long hair | Top clears the shoulder, hair covers part of the roots. No strap yet |

The game doc does not say how it is carried. The place on the back is a proposal. Fist in the wood at 60 cm: 0.31 cm at the deepest.

## Finished prop

The user asked for the net and the texture like the slingshot and the other props, and then: "the stone inside must have same color as the rift at branch map also it must also emit light".

| Step | Run |
|---|---|
| Net, paint, light map, far version | `python3 splitter.py FOLDER` |
| Check for holes and turned faces | `node ../skill/kalyeah-prop-craft/scripts/look.js FOLDER OUT.png` |
| Picture sheet | `node show.js FOLDER OUT.png` |
| FBX, GLB, textures | `/opt/bl/v/bin/python export.py FOLDER OUT` (after `workshop/blender_linux.sh`) |

- LOD0 5,156 triangles, LOD1 1,858. Both use one sheet and one material. No open edge, no turned face in 24 views.
- Sheet 2048, 36 dots per cm, 91 percent used. At 1024 it is 18 dots per cm, so 1024 suits the far version only.
- 54.3 cm long. The origin is the ground line when planted, the point is 21.6 cm below it. Z goes up in the scripts, Y in the FBX and GLB.
- Stone: crack 46,222,255, hot core 204,250,255, depth 8,71,112, light strength 1.24. Read from the material BridgeRiftSeal V7 of the Branch map.
- Light: the light map (stone, and the light it throws on the roots) plus a small point light without shadow, `LGT_Splitter`, 6.6 cm above the origin. The light map alone still glows when the point light is off.
- The green channel of `Normal` points up, as Unity reads it. Soft dark between the roots is painted into the color, so there is no own AO picture.
- Not tested: Unity, a phone.

## Three more concepts, dropped

After the approval the user asked for three new concepts that could beat the root: split bamboo, tooth of the lightning, nail of the ancestors (`concepts/ideas2.py`, `concepts/sheet2.js`). The user: "why its always something to stab? why just a simple bamboo pole?" All three were a handle on top and a point below, so they were dropped. The approved root is unchanged.

## Four plain concepts, waiting for the user

The user: "i only used the term stab because you will force to push it to the bridge area and not literally necessary to be a sharp object. make more concepts like the bamboo pole", then "its not necessary to have something inside it can be normal". So `concepts/ideas3.py` makes four blunt, everyday objects with no stone and no light: stamping tubes, stilt, stick broom, fence post. Each is about 60 cm long, 14 cm of it in the ground.

The user: "more concepts please". `concepts/ideas4.py`: sugar cane, boat paddle, plunger, street sign. Also plain and blunt, each with its own outline. The plunger sits on the Bridge, the other three go 14 cm deep. Waiting for the user.

## Three concepts that change shape

The user: "make it very detailed, study first the structure of valorant spike before, during, and after planting, to make the concept more meaningful" and "make more concepts". `concepts/states.py` and `concepts/sheet3.js`: a the bamboo pole that opens, b banana heart, c street umbrella. Waiting for the user.

What the study gave (from what search results quote of guides and wikis; the wiki pages themselves could not be opened from here):

- Plant 4 seconds, defuse 7 seconds, half of the defuse is kept. The game plan has the same 4 and 7.
- During a defuse the lights change from blue to red and the outer shell rises from the floor to the top. If the player stops, it falls back, after the half only to the half. So the object is its own progress bar.
- The beeps get faster near the end.
- Not found: how it looks on the back and how it opens while planting.

What the concepts take from it is only the logic, no shape: closed when carried, open when it works, more open as time runs out, closed step by step when it is pulled, with a stop half way.

## The bamboo pole with a homemade mechanism

The user: "it must have realistic parts and some revised improvised mechanism". `concepts/machine.py` (states), `concepts/sheet3.js` (pictures, `PARTS=1` for the names of the parts). Waiting for the user.

- One handle, two moves. Down: the pole goes in, the wheel hub on the pipe goes down, iron bars push five bamboo strips open. Up: the bars pull them shut.
- Inner tube rubber pulls the hub down, so it opens more by itself as time runs out. The handle sinks with it.
- A nail on a string goes through a hole in the pipe: one hole for shut (yellow mark), one for half way (red mark).
- A piece of old tire stops the pole at the ground. Bottle caps rattle.
- All parts are stiff and only turn or slide. The bars are 11 cm in every state. Hub height: shut 32.1, half 29.3, planted 24.4, wide open 17.6 cm. Forces are not worked out, only the lengths.

## The jack, waiting for the user

The user on the bamboo pole that opens: "it must have realistic parts and not some revised improvised mechanism". So only real objects from here on, with the parts and the movement they really have. `concepts/jack.py`: a small scissor jack, used upright in a crack of the Bridge. The screw drives foot and head apart, and that opens the crack. Nothing about the mechanism is invented: four arms of 17 cm, pin to pin, a bearing block, a nut block, one screw of fixed length, gear teeth where the arms meet. All positions follow from the opening width: 10, 15.5, 31 and 22 cm in the four pictures. The screw stays where you stop, so half of the pulling is kept without a trick.

Measures of real small jacks from shop pages: about 37 to 46 cm long, 9 to 12 cm shut, 32 to 39 cm open. The crack in the pictures only shows the use. It is not part of the prop.

## The plain bamboo pole, waiting for the user

The user: "what if just a normal 1 pole of bamboo like for just poking the bridge area", then "no twigs just straight pole". `concepts/pole.py`: one straight pole, 96 cm, 4 to 5 cm thick, hollow on top, closed by a joint at the bottom. Nothing moves in it. Idea for the four states: only the depth changes, 14 cm when planted, 47 cm when time runs out, and up again when it is pulled. The joints are the marks.

## The short bamboo pole, waiting for the user

The user asked how the hero can carry it out of sight, as in Valorant, then: "its not necessary to be seen on the character". So the pole is never drawn on a hero while it is carried. The reason in the story: tucked into the back of the waistband, under the shirt, and pulled out from behind the back. 96 cm is too long for that, so `pole.py OUT short` makes it 40 cm, 5 to 6 cm thick, older yellow bamboo. Suggested depth: 10 cm planted, 24 cm when time runs out, 17 cm in the picture of the pulling. Only a concept: no game mesh yet, and the clothes of the heroes are not checked.
