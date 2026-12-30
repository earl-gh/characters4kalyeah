# Brief for polishing one hero

Read this whole page before the first step. It holds how the user wants the work done and what they corrected on the first four heroes.

## HOW TO WORK
- Polish the original. Do not sculpt a new head or body from zero. Work on a copy, never change the original files.
- Work the way the first four were done: take the original surface, clean it part by part, trace the sheet over the model, fix, look hard at the picture, repeat, show the user, take the correction. The user's eye leads. Accepted examples: `characters/C01_Narda/polish`, `C02_Jumong/polish`, `C03_Inggo/polish`, `C04_Jopay/polish`, with their scripts in `workshop/narda`, `workshop/jumong`, `workshop/inggo`, `workshop/jopay_v2`, `workshop/shared`. Jopay is the newest and has the newest shared motion code. Same methods, never their shapes.
- The skill `workshop/skill/kalyeah-hero-polish` is a guide only: look up a method, a tool or a known fault. It is not a checklist, and `references/workflow.md` does not decide your order. If skill and picture disagree, the picture and the user win. Passing numbers never make an ugly picture good.
- `references/user-direction.md` holds the decisions and dislikes of the user. Those stay binding. Read it first, with this hero's part of `references/heroes.md`. Use `workshop/skill/kalyeah-prop-craft` for clothes, accessories and props.
- Plan and look at references before each part. Research only what our notes do not have.
- Begin: look at the original and the sheet side by side, then the original in the shared motion, then send the user ONE picture of the original beside the sheet with a short plan (what stays, what you repair, in which order). Then go on with the first part. On Jopay the user said "just continue until you achieve same level of polish as the other 3", so do not stop for approval at every part. Send pictures as parts get good. Look at every picture before you send it. If it looks bad to you, do not send it, fix it.

## WHAT THE USER CORRECTED ON JOPAY. GET IT RIGHT THE FIRST TIME
- No trial and error on anatomy. Torso, pelvis, limbs, neck, shoulder, elbow, wrist, knee, ankle and armpit are solved on the first four. Measure against them: shoulder height and alignment, ankle height, thickness of arms and legs, hips and buttocks in line with the thighs. Read `workshop/jopay_v2/README.md`.
- Limbs stay firm. No snake or jelly movement.
- Head silhouette must stay good with the hair on. No unwanted shadows on the face, no pale lips, no marks at the mouth corners, no dotted lines at the seams.
- Cloth lies on the body with real thickness. Not floating, no air inside, and only few calm creases, as on Narda, Jumong and Inggo.
- Kneel: `K.ank` and `K.toe` in the hero json, `kneel.py` for `core.js`. Measure the toe outline of this hero with `workshop/jopay_v2/toehull.js`. No toe under the floor in any of the 14 moves (`toe2.js`).
- "why do keep on leaving things open instead of doing it": fix a known fault, do not list it.

## What the user ASKED FOR ON THE FIRST FOUR (also true here)
- Stylized in the art direction of VALORANT, not realistic, not dark. Study the craft, copy no design.
- No duck face or ape look from the side, a soft round child's jaw, no double chin, a face that does not look squeezed or pasted on.
- Slim straight neck, small child muscles, no pressed shoulders, natural armpit height, no doll joints. One closed body inside the clothes.
- Hair grows naturally, no scales, no bald place, natural at ears and nape, a normal head from the side.
- Good mesh and retopology. Nothing clips, in any move. Same movement, speed and timing as the other heroes.
- Same slingshot, pouch and berry as the others.
- Change only what the user names and keep the rest.

## LIMITS
- The heroes are children: every picture modest and fully clothed, no bare body, no looking into clothes. Never render these clips from the original files: Slide, SlideLoop, Jump, Knockout, Piko_BlinkDepart, Piko_Throw, Ult_BatoPik_CastWave, Ult_BatoPik_RunCastWave, CrouchWalk.
- Do not change the finished heroes or the shared files of other heroes. If a shared file needs a change, change your own copy and tell the user.
- The repo is public: no secrets, no private details, no names or photos of real people, no TV or brand art. The container disappears, so commit and push often, and send the user a private zip of the unfinished model.
- No merge to main and no pull request until the user asks. Never force a push.
- Nothing goes into the game. No video until the user asks. Do not start other agents.
- Repo text: plain English, no emojis, no em dashes, no model names except the commit trailer.

## REPLIES TO THE USER
The user reads on a phone. Short, plain English: result first, then the reason, then what is open. One idea per sentence. No wrap-up box, no greeting, no recap. Never leave out a fault to save words. Between tool calls at most one line. Use they/them for real people whose pronouns you do not know.
