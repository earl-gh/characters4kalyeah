# Brief for the first playable version (MVP)

## What the user asked for, 2027-01-02, word for word
> spawn a new conversation for making the mvp
>
> branch map, 5 characters (narda to oriang), slingshot only (no skills) for now, both teams will have the 5 characters so technically its a character mirror match for now.
>
> use this image as exact HUD overlay during gameplay. copy rules from the kalyeah docs regarding scoring.
>
> use the hungry root splitter model from the props: splitter conversation.

The image is `hud_reference.png` beside this file, 2400 x 1080.

## Where things are

| Thing | Place |
|---|---|
| Game project, Unity 6 URP, with the map Branch V10 | `earl-gh/maps4kalyeah`, branch `claude/tender-heisenberg-fh7v62-ewbul1`, commit `63b9f53`. The newest map. Its last three rounds of fixes were never in a web build |
| What the project already has | `Assets/_Project/Scripts/Runtime`: round manager, splitter (`BranchSpikeController`), touch input, radar, zone names, HUD, hero controller, camera. Read them before writing new ones |
| Web build for the phone | `.github/workflows/v10-corner.yml`, `[build]` in the commit message. It runs only on the branches named in it. One Unity licence, over an hour a build |
| The five polished heroes | `earl-gh/characters4kalyeah`, branch `character-polish-oriang-fresh`, `characters/C01_Narda` to `C05_Oriang`, folder `polish` in each |
| The Splitter, "The hungry root" | `earl-gh/characters4kalyeah`, branch `prop-splitter`, `shared/props/SM_Prop_Splitter` (FBX, GLB, textures). Notes: `workshop/splitter/README.md` |
| Rules | The Kalyeah doc, tab Mechanics. Also Interface, Technical Design, Map Design, Art Direction, Definition of Terms: https://claude.ai/artifact/7fnAyNaAz2PjguoinZPBng |

Use the hungry root, not the short yellow bamboo pole. The pole is a later concept in the same branch and was never approved.

## Known gaps
- The polished heroes are not Unity files yet. They are a json with mesh, weights and skeleton, and their motion and cloth run in JavaScript (`core.js` and the hero's own script). The heroes in the Unity project now are the old ones. Skeleton names and order are the same in old and polished.
- Every hero is 127.7 cm tall. The `scale` in each json gives it. Older map notes say 1.30 m.
- The HUD picture is a layout. Its numbers (8, 02:15, 10, 5 / 7, 100, 50) and names are samples; the game puts its own in.
- The picture shows two skill buttons and the Ultimate. There are no skills yet.
- The docs and the picture do not say who plays the other nine heroes.

## Rules from the doc, tab Mechanics, read 2027-01-02. The doc wins if it changed
- Two teams of five, Keepers and Breakers, starting side at random. A Youngstar can be picked once per team, so the mirror match fits the rules.
- First to win 7 rounds wins. Regulation is at most 12 rounds. Teams swap sides after round 6 and everyone loses Tansan and gear.
- 6-6 goes to overtime: up to two sets of two rounds. First set on the second-half sides, then a swap for the second set. Winning both rounds of a set wins the match. If both sets tie, one Sudden Death round on the sides of the second set. Never more than 17 rounds.
- Breakers win a round when the Splitter cracks a Bridge or all Keepers are eliminated. Keepers win when they pull the Splitter, eliminate all Breakers before a plant, or the clock runs out before a plant. A planted Splitter still cracks after all Breakers are eliminated unless it is pulled.
- Buy Phase 30 seconds, 45 in the first round of each half, of each overtime set and in Sudden Death, behind barriers. Action phase 100 seconds. 5 seconds of break after each round.
- Splitter: lies near the Breakers' spawn, only Breakers carry it, can be dropped, drops when the carrier is eliminated, Keepers do not see it dropped. Plant 4 seconds without checkpoint, in any Bridge Area. The plant freezes the round clock, 45 seconds until the Bridge cracks. Pull 7 seconds with a checkpoint at 3.5. Damage does not stop a pull.
- After a plant the timer becomes a Splitter icon that pulses faster, without numbers (tab Interface).
- 100 health. Lite armor 25, full armor 50, armor takes damage first. One life per round. Eliminated players watch living teammates. No damage to teammates.
- Slingshot: tap fire, a real projectile with travel time. 4 body shots eliminate without armor, headshots do more, about a quarter less damage at long range. 7 shots, 3 seconds to reload once the pouch is empty.
- Jump, crouch, slide out of a run, jump out of a slide, speed boost when leaving the spawn.
- Economy (start 500 Tansan, at most 2,000, win 750, losses 450, 550, 650, kill 50, plant 100 for every Breaker, armor 300 and 600) is in the same tab.

## How the user works
- Result first, in short plain English. They read on a phone. One idea per sentence. Say faults openly.
- Do not stop at every step. Fix known faults instead of listing them. Look at every picture before sending it. If it looks bad, fix it, do not send it.
- Measure and trace against the reference before changing something.
- Stylized like VALORANT in craft only, not dark, not realistic. Copy no design, name or sound of another game.
- The heroes are children: always modest and fully clothed, no view under a skirt or into clothes. "Eliminated" has no blood.
- Everything works on a budget phone: 30 fps with 3 GB of memory, 60 on better ones.

## Limits
- Both repos are public: no secrets, no private details, no real people.
- Work and push only on the MVP branch of `maps4kalyeah`. `characters4kalyeah` is read only. Never change the finished heroes, the approved Splitter or the map layout; change a copy and tell the user.
- No merge to main and no pull request until the user asks. Never force a push.
