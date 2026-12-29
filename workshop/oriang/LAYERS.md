# Oriang: how clothes and accessories lie on each other

Measured on the character sheet, front and back, at 8.9 dots per cm of the drawn figure. Marks: [U] the user decided it, [V] seen on the sheet, [M] measured, [E] read in a search extract only.

## Order, from the skin outward

| Layer | Lies on | Lies under | What holds it |
|---|---|---|---|
| Plum shirt: collar and bunched sleeves | skin | cream shirt | neck and elbow |
| Dark red pants, rolled cuffs | legs | green skirt | waist |
| Green skirt | pants | orange skirt | waist |
| Orange skirt | green skirt | cream shirt | waist |
| Cream shirt | plum shirt, orange skirt | strap, sash | shoulders |
| Bag strap | cream shirt | **sash, in front and behind [U]** | left shoulder, pulled tight by the bag |
| Checked sash | strap and shirt, on the right shoulder | nothing | right shoulder, hangs loose at the left hip |
| Black bag | orange skirt, right hip | nothing | strap |

The sheet draws the strap under the sash in front and over the sash behind. No one can put both on that way. The user decided on 2026-12-29: under the sash on both sides. The bag goes on first, then the cloth.

## Measures [M]

- Orange skirt: half as wide as 15.6 cm at the hem of the shirt (height 70), 21.2 at height 56. One straight line, no pipe and no bell.
- Green skirt: 19.9 at height 54, 23.0 at height 44.
- Strap: 1.6 cm wide, close to a straight line in both views.
- The lower end of the sash covers the hem of the shirt at the left hip [V].

## How the layers are built

- Each layer is placed from the layer under it, never from the body. Gaps: strap 0.3 cm over the shirt, sash 0.8 cm over the strap where they cross, skirts 1.1 cm apart, pants 1.5 cm inside the green skirt.
- The sash rises softly over the strap, 2.6 cm to each side. Without that the crossing looks printed.
- The strap is a rubber band between fixed places: it takes the shortest way and lies on the shirt. A strap drawn by hand through many points wobbles.
- A skirt hangs in one line from the hem above it to its own hem. Folds are nothing at the top and full at the bottom.
- In motion the order is fixed beforehand: only the green skirt is simulated, the orange one rides on it. Games fix the order of two skirt layers beforehand as well, so no layer has to search for the other [E] (Frostbite talk on cloth, GDC 2018).
- `work/layers.py` tests every pair. A hit in a deep fold can be false: look at the picture too.
