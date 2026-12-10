# 3D models

Each version has `model.py` (the parametric source, build123d) and a `print/` folder with
STL (for the slicer), STEP (for editing in Onshape / Fusion) and `all.3mf` (all parts in one file).

**Print `omnicar_v4`.** The older versions are kept to show how the design developed.

| Version | Idea |
|---|---|
| v1 | Motors and drivers held by screws, drivers under the breadboard |
| v2 | Screwless: motors snap into the deck |
| v3 | Drivers in the side walls (not used: they stuck out to the sides) |
| **v4** | Two floors: drivers lie flat between the motors (4 SG90 screws each), breadboard tray on 6 pillars, servo + sonar at the front and at the back |

## v4 parts (`omnicar_v4/print/`)

| File | Part |
|---|---|
| `deck.stl` | Bottom floor with the motor snap-fits and driver pads |
| `tray.stl` | Top floor for the breadboard and the two servos |
| `sonar_holder_front.stl`, `sonar_holder_rear.stl` | Sonar holders: two holes for the transmitter and receiver, held by 2 SG90 screws |

Every part fits a 220 × 220 mm bed (Ender 3 V3 SE) lying flat. PLA, 0.2 mm layers, at least 3 walls,
about 20 % infill. Print a small test of one motor holder first to check the fit.

**Still to be measured** (guesses in the model): spacing of the HY-SRF05 transmitter and receiver
(26 mm in the model), how far the wheel hub sticks in, whether the SG90 screw heads pass the 3.2 mm
L298N holes (use a washer if they do).

## Rebuilding from `model.py`

The models are built with [build123d](https://github.com/gumyr/build123d) and a small private helper
module `cadkit` (viewer, clash check, export), which is not part of this repository. They also load the
motor's STEP file from DFRobot (FIT0450), which you can download from DFRobot's product page into
`datasheets/fit0450/FIT0450.STEP` next to `model.py`. The STL/STEP files in `print/` are ready to use
without any of this.
