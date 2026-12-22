# Mattilda's wardrobe for Elven Woman

Keep `wardrobe.gd` and `Mattilda.glb` together. Instance the original player model once. The helper loads the parts library and shares the player's existing skeleton. Placing the catalog itself in a scene would display overlapping variants.

In a script on the player's parent, adapt both example paths to your folder and node names.

```gdscript
const Wardrobe = preload("res://Elven Woman/Wardrobe/wardrobe.gd")
@onready var wardrobe = Wardrobe.new($Elven_Woman)
```

Use `wardrobe.set_piece("chest", "Mattilda")` in a method to equip and `wardrobe.set_piece("chest")` to restore. Available slots are `face`, `chest`, `necklace`, `bracers`, `belt`, `leggings` and `boots`. All are optional. The face includes the head, ears, eyes and skin tone. Hair and weapons stay independent.

See the full guide `08-elven-woman-wardrobe.md` inside either ZIP. In the source workspace, the guide is in `For the Developer to integrate/`.
