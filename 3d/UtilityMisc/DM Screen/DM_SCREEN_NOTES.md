# Folding DM screen

Updated `DmScreen.blend` in place. Original scene preserved in `DmScreen_before_iteration.blend`.

- 56 cm stationary center, 22 cm tall, two independently hinged covers.
- Closed covers lie parallel over the center with a 1.5 mm middle seam and clearance for the lining.
- Grained brown leather, shallow embossed artwork, flat beige linen lining and tan stitching.
- Packed artwork also saved as `dm_screen_leather_v2.png`. Original texture retained.
- Action: `DM_Screen_Open_Close_Loop`, 30 fps, frames 1–200.
- Frames 1–25: open; 25–85: closing; 85–115: closed; 115–175: opening; 175–200: open.
- Press Space in the Blender timeline to play. Markers identify each phase.
- `Hinge_0` and `Hinge_3` drive the wings about bone local Y. The two center panels remain stationary.
- Presentation cameras: `DM_Camera_Interior`, `DM_Camera_Closed`, `DM_Camera_Exterior`.
- Preview PNGs: `dm_screen_open_preview.png`, `dm_screen_closed_preview.png`.

Artwork generated with the built-in imagegen tool using the original PNG as a style reference.

Generation prompt:

Use case: stylized-concept. Asset type: flat rectangular albedo texture for a fantasy leather dungeon master screen. Create a new original design similar to the reference: symmetrical bronze embossed dragon wings framing a centered sun and crescent moon medallion, fine fantasy rune border, dark warm brown pebbled leather background rather than wood. Landscape aspect ratio 2.545:1 to fit a 56 cm wide by 22 cm high cover. Orthographic straight-on texture fills entire image, uniform diffuse illumination, no perspective, no scene or objects outside the texture. Fine shallow tooling, restrained antique gold/bronze highlights, elegant detailed craftsmanship. Center the celestial medallion precisely horizontally so it can split across two folding covers. No watermark, no signature, no logos, no white sparkle. Reference image is style inspiration only.
