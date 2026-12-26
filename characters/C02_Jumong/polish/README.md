# Jumong, polished

- `jumong.json`: mesh, UV, skin weights, skeleton, face and hand shapes. Skeleton names and order are the same as in the original.
- `t.png` and `tn.png` are the towel.
- `a.png` color, `n.png` normal, `r.png` roughness, `h.png` and `hn.png` hair, `w0` to `w2.png` folds that come with the movement.
- `tone.js` is the light on skin and cloth: three soft tones.
- `film.html` with the scripts beside it shows the hero. Open it through a local web server.
- `work/`: source meshes from before the face was laid on the character sheet. The newest face is in the `.json` and in `a.png`; `skill/kalyeah-hero-polish/scripts/match/facefit.py` makes that step.
- This is the working format. A Unity FBX is not made yet. The original files of the hero are not changed.
- Build scripts, checks and the guide: maps4kalyeah, branch `claude/character-polish-inggo`, `SourceArt/CHARACTERS`.
- `armpit.js` is the armpit in motion: stretch, spring and soft creases.
