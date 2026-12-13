# Wavy Bin and Stand for the Eufy X10 Pro Omni

A garbage bin on a stand that straddles the Eufy X10 Pro Omni station, so the robot's
dock and the bin share the same patch of floor. Vertical flutes run over every outer
surface. The bin lifts off the stand. It sits in a shallow pocket in the top that
locates it.

![Stand and bin over the dock (dock shown as a grey box)](preview-iso.png)

| | |
|---|---|
| ![Front view](preview-front.png) | ![The bin](preview-bin.png) |

## Sizes

- **Stand:** 474 W × 306 D mm (312 mm with the wall brackets), with the top at 800 mm.
- **Bin:** 19 L. It is 272 mm square at the base and 290 mm at the rim (300 mm over its grip rim), and 270 mm tall. The rim sits at 1065 mm.
- **Clearance under the top:** 760 mm. Eufy gives the station as 366 W × 480 D × 460 H mm. Its lid opens to 662 mm, and the water tanks need another 270 mm to lift out (730 mm). That leaves 30 mm of headroom over the tanks, so you can open the lid and change the tanks without moving the bin.
- **Gap at each side of the station:** 15 mm, which leaves 396 mm between the panels. The robot is 353 mm wide and drives straight in.

## Parts (Bambu H2D for the big ones, P2S for the small ones)

| File | Print | Printer | Settings baked into the 3MF |
|---|---|---|---|
| `wavy_bin_stand-foot_block.3mf` | 2 | H2D | PETG, 0.2 mm, 4 walls, 10% gyroid |
| `wavy_bin_stand-panel_block.3mf` | 4 | H2D | PETG, 0.2 mm, 4 walls, 10% gyroid |
| `wavy_bin_stand-top_half.3mf` | 2 (identical) | H2D | PETG, 0.2 mm, 4 walls, 15% gyroid |
| `wavy_bin_stand-bin.3mf` | 1 | H2D | PETG, 0.2 mm, 6 walls |
| `wavy_bin_stand-plate_small_parts.3mf` | 1 plate (2 wall brackets + 2 bow-tie keys) | P2S | PETG, 0.2 mm, 4 walls, 40% gyroid |

Print the large parts on a single nozzle. The H2D's single-nozzle area is 325 × 320 mm. Every part prints without supports, in the orientation it is in. STLs are included for other slicers.

There is a lot of PETG in this. The blocks and the top halves are solid shapes, so slice them to get an actual weight before you buy filament. A rough estimate is 6–9 kg.

**Hardware**

- 4 × M8 threaded rod: two cut to 809 mm for the front, two to 815 mm for the back (the back ones also pass through the brackets)
- 8 × M8 nuts
- 4 × M8 washers
- 2 × 4 mm wall screws with plugs

## Assembly

1. Lay a foot block on its side and press an M8 nut into each hex pocket. A strip of tape holds it in place.
2. Lock two nuts together on the top end of each rod to use as a handle, and thread the rod down into the nut in the foot.
3. Stand the foot block up and slide two panel blocks down over the rods. Spigots on top of each block locate the next one.
4. Lay both top halves on, then tap the two bow-tie keys down into the seam. The bin sits on their heads and keeps them in.
5. Put a wall bracket over each back rod.
6. Fit a washer and nut on all four rods and tighten firmly. The nuts sit on the top surface, outside the bin.
7. Screw the brackets to the wall. They are the anti-tip restraint, so fit them. The stand is 1 m tall on a 300 mm deep base.
8. Re-tighten the rod nuts after a week, because PETG creeps a little under the clamp.

**Before printing the brackets,** check what's behind the dock. If there's a baseboard thicker than about 9 mm, raise `wall_gap`.

## Changing it

Everything is parametric in `wavy_bin_stand.py`. Common edits:

- **Lower the stand:** change `clear_h`. Going below 760 mm means the tanks can't lift straight out.
- **Shallower or deeper flutes:** `wave_amp` and `wave_pitch`.
- **Different bin size:** `bin_w0`, `bin_w1` and `bin_h`.

The header lists the full set. For a 256 mm bed (P2S only), the header gives a `-D` override set that makes 4 blocks per side and a 12 L bin.

Build, check and export it like this:

```sh
python .claude/skills/3d-print-designer/verify-model.py "3d-models/eufy-x10-wavy-bin-stand/wavy_bin_stand.py" --build-volume 325x320x325 --export .
```

The gate builds every part and checks the fits. It covers the dock clearance box, the bin seat, the stacked joints, the keys, the brackets, and a screwdriver path to each wall screw.

## Still to prove with a real print

- How firm the bow-tie keys are (0.15 mm per side, meant to be tapped in) and the 0.6 mm bin seat.
- Side-to-side sway. The rod clamp across each joint resists it, and so do the wall brackets once they are screwed in.
- Whether the 272 mm bin base stays flat (PETG warp). Use a brim if the corners lift.
- Liquid spilled in the seat can drip through the centre seam onto the dock.

## Design history

| Version | AI model | Date | Change |
|---|---|---|---|
| v1 | claude-opus-5-5 (reviews: claude-sonnet-5-5, final review: claude-fable-5-2) | 2026-12-13 | Initial design |
