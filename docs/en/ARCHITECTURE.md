# Klipper Smart Recovery
[English](README.md) | [فارسی](README.fa.md)

Open-source assisted power-loss recovery for Klipper. **Design stage; not yet installable.**

## Planned workflow
1. Persist original G-code path, SHA-256, print identity and last two started-layer checkpoints atomically. Automatically retrieve original file via Moonraker; history is fallback only.
2. Calculate nominal layer Z from first layer height and subsequent heights, or parse variable layer heights. Distinguish nominal Z, actual physical Z and safe clearance Z.
3. Choose Z retained or Z lost/unknown. Verify mechanical reference, leveling and clearance before motion. Never automatically home Z onto the part.
4. Safely home XY independently, precision jog XYZ and capture the visible interruption point.
5. Show layer and adjacent-layer extrusion paths; snap to nearest line/arc, resolve ambiguous matches manually.
6. Reconstruct partial extrusion and modal state (G90/G91, M82/M83, G92, retraction, feed, flow, heaters, fan, PA, offsets and mesh). Optional overlap defaults to zero.
7. Generate a separate recovery file, preview safe approach, dry run at safe clearance, manual purge and explicit resume approval.

## Scope
Manual recovery without checkpoints; repeated interruptions; G2/G3; variable layers; multi-object support; history; webcam preview; emergency stop; original-file protection; offline bilingual RTL/LTR web UI compatible with Mainsail and Fluidd without core modifications.

Checkpoints do not prove physical execution. Never resume unattended. Unknown state must block unsafe motion.

[Roadmap](ROADMAP.md) · [Architecture](docs/en/ARCHITECTURE.md) · [MIT license](LICENSE)

## Architecture
Host-side service and local web frontend. Modules: print tracker, crash-safe checkpoint store, Moonraker adapter, streaming modal parser, printer profile, safety state machine, jog/capture, geometric matcher, recovery generator, localization. Checkpoint fields: schema version, print ID, path, SHA-256, one-based layer, nominal Z, offset hint, timestamp, layer_started event. Verify Moonraker endpoints against target version. Queue execution uncertainty requires visual confirmation. Test absolute/relative E, G92, arcs, ambiguity, Z-hop, mesh, corrupted checkpoint, missing file and repeated outages.
