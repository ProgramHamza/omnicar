"""OmniCar, chassis prototype v1 (no batteries yet).

Axes: X forward, Y left, Z up, ground at Z=0.  Run from the cad-kit folder:
    .venv\\Scripts\\python -B projects\\omnicar_v1\\model.py [--now deck] [--export]

Printed parts: deck (breadboard tray + servo tongue), 4 motor brackets (cradle + zip ties),
8 driver spacers, sonar holder.  Everything else is a see-through reference.
Values marked TBC are NOT measured yet - see the list at the bottom of this file.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from build123d import Box, Cylinder, Pos, Rot, Compound, fillet, Axis, import_step  # noqa: E402
from cadkit import push, clashes, export, size_report  # noqa: E402

# --- PARAMS (mm) -------------------------------------------------------------
# FIT0450 motor: DFRobot's STEP model (datasheets/fit0450/FIT0450.STEP), measured:
MOTOR_STEP = os.path.join(os.path.dirname(__file__), "datasheets", "fit0450", "FIT0450.STEP")
STEP_SHAFT = (24.98, None, 39.6)   # shaft centre in the STEP file (X, -, Z)
STEP_GB_IN = 46.22                 # STEP Y of the gearbox face that points into the car
M_T = 18.60                 # gearbox thickness along the shaft
M_H = 22.5                  # gearbox height (STEP X 13.83..36.33)
M_SHAFT_FROM_TAIL = 59.28   # tail (magnet) 98.88 - shaft 39.6
M_SHAFT_TO_FRONT = 11.2     # shaft -> gearbox front face
M_SHAFT_OUT = 9.0           # double shaft: 9 mm out of BOTH faces (inner stub spins too)
M_SHAFT_D = 5.4             # D-shaft 5.4 / 3.7 flat (Kitronik + LC Dynamics TT drawings)
M_HOLES = (20.6, 8.75)      # 2 through holes dia 2.8: 20.6 mm behind shaft, +-8.75 from axle height
MAG_D = 17.0                # magnet disc dia, at the tail
MAG_KEEP = 3.0              # free space around the magnet

WHEEL_D = 60.0
WHEEL_W = 30.62             # DFRobot FIT0765 60 mm mecanum (other brands 30-32)
WHEEL_GAP = 3.0             # gearbox face -> wheel

AXLE_X = 70.0               # wheelbase 140
AXLE_Z = WHEEL_D / 2
GB_IN_Y = 42.0              # gearbox inner face; keeps the centre channel free for the drivers

DECK_T = 5.0                # floor, same as the example
DECK_Z0 = 47.0              # deck underside (encoder board top is ~44.9)
DECK_X = (-95.0, 95.0)
DECK_HW = 58.0
TONGUE = (95.0, 140.0, 25.0)  # x0, x1, half width (servo platform)

BB = (165.0, 55.0, 10.0)    # MB-102 830: 165 x 55 x 10 (protosupplies); SparkFun 165.1 x 54.3 x 9.7
POCKET = (175.0, 56.0)      # copied from the example STL (175 x 56, 10 deep)
RIM_T, RIM_H = 3.0, 10.0

BR_T = 3.0                  # bracket wall / shelf / flange
TIE_W, TIE_T = 5.0, 2.0     # zip-tie slot (for ties up to 4.8 x 1.5)
M3 = 3.4

L298 = (43.0, 43.0, 28.0)   # 43 x 43, 28 tall with heatsink (makerguides)
L298_HOLES = 37.0           # 37 square, holes 3.2 (makerguides; make.net.za says 36.6)
L298_X = 46.5
SPACER = (6.5, 6.0)         # OD, height
INSERT = (4.0, 4.0)         # TBC M3 heat-set insert hole dia, depth

SG90 = (22.7, 12.1, 27.1)   # body L x W x H to boss top (TowerPro CAD drawing, TA0233)
SG90_TAB = (32.4, 2.4, 15.9)  # tab span, thickness, tab underside above body bottom
SG90_SHAFT_OFF = 5.8        # shaft centre from the near body end
SG90_HOLES = (28.6, 2.2)    # tab hole spacing, dia
SERVO_X = 125.0
FIT = 0.3

SRF = (45.0, 21.0, 1.6)     # HY-SRF05 45 x 21 (protosupplies); thickness standard 1.6
SRF_EYE = (16.0, 12.0)      # transducer dia, height
SRF_GAP = 8.0               # TBC header pins behind the board (not published)
HORN_TOP = 3.6 + 1.5        # spline 3.6 above body + single-arm horn 1.5 thick

DECK_TOP = DECK_Z0 + DECK_T
GB_Z0, GB_Z1 = AXLE_Z - M_H / 2, AXLE_Z + M_H / 2


def bx(xa, xb, ya, yb, za, zb):
    x0, x1, y0, y1, z0, z1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb), min(za, zb), max(za, zb)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl_y(x, y0, y1, z, d):
    return Pos(x, (y0 + y1) / 2, z) * (Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0)))


def cyl_x(x0, x1, y, z, d):
    return Pos((x0 + x1) / 2, y, z) * (Rot(0, 90, 0) * Cylinder(d / 2, abs(x1 - x0)))


def corners():
    for e in (1, -1):          # +1 front, -1 rear
        for s in (1, -1):      # +1 left, -1 right
            yield e, s, ("F" if e > 0 else "R") + ("L" if s > 0 else "R")


# --- references --------------------------------------------------------------
_STEP_CACHE = {}


def motor(e, s):
    """DFRobot's own FIT0450 STEP model, placed at this corner.
    In the STEP file: Z = motor length (gearbox front 28.4, tail 98.88), Y = shaft
    (gearbox faces 27.62 / 46.22), X = gearbox height (centre 24.98), shaft centre Z = 39.6."""
    if "m" not in _STEP_CACHE:
        raw = import_step(MOTOR_STEP)
        fl = raw.rotate(Axis((0, 0, 0), (1, 0, -1)), 180)          # (X,Y,Z) -> (-Z,-Y,-X)
        _STEP_CACHE["m"] = Pos(AXLE_X + STEP_SHAFT[2], GB_IN_Y + STEP_GB_IN, AXLE_Z + STEP_SHAFT[0]) * fl
    m = _STEP_CACHE["m"]
    if s < 0:
        m = m.rotate(Axis((0, 0, AXLE_Z), (1, 0, 0)), 180)
    if e < 0:
        m = m.rotate(Axis.Z, 180)
    return m


def motor_envelope(e, s):
    """Simple solids measured from the STEP, used for the clash check (booleans on the
    STEP itself are too slow).  Gearbox, both shaft stubs, can, encoder board, magnet."""
    sx, ax = e * AXLE_X, AXLE_Z
    yi, yo = s * GB_IN_Y, s * (GB_IN_Y + M_T)
    yc = (yi + yo) / 2
    front = sx + e * M_SHAFT_TO_FRONT
    gb = bx(front, sx - e * 32.4, yi, yo, GB_Z0, GB_Z1)                 # STEP Z 28.4..72
    pin = bx(front, front + e * 5, yc - 1.5, yc + 1.5, ax - 2.5, ax + 2.5)
    shafts = cyl_y(sx, yo, yo + s * M_SHAFT_OUT, ax, M_SHAFT_D) + cyl_y(sx, yi, yi - s * M_SHAFT_OUT, ax, M_SHAFT_D)
    can = cyl_x(sx - e * 32.4, sx - e * 50.4, yc, ax, 20.0)              # STEP Z 72..90
    tail = sx - e * M_SHAFT_FROM_TAIL
    enc = bx(tail + e * 3.05, tail + e * 11.7, s * (GB_IN_Y + 46.22 - 63.0), s * (GB_IN_Y + 46.22 - 29.42),
             ax - 14.95, ax + 14.95)                                    # STEP Z 87.2..95.83
    mag = cyl_x(tail, tail + e * 3.1, yc, ax, MAG_D)
    return gb + pin + shafts + can + enc + mag


def magnet_zone(e, s):
    """Spinning magnet at the tail: nothing may touch it."""
    tail = e * (AXLE_X - M_SHAFT_FROM_TAIL)
    yc = s * (GB_IN_Y + M_T / 2)  # keep-out ring around the magnet
    return cyl_x(tail - e * MAG_KEEP, tail + e * 3, yc, AXLE_Z, MAG_D + 2 * MAG_KEEP) - motor_envelope(e, s)


def wheel(e, s):
    y0 = s * (GB_IN_Y + M_T + WHEEL_GAP)
    bore = cyl_y(e * AXLE_X, y0 - s, y0 + s * (WHEEL_W + 1), AXLE_Z, M_SHAFT_D)  # hub sits on the shaft
    return cyl_y(e * AXLE_X, y0, y0 + s * WHEEL_W, AXLE_Z, WHEEL_D) - bore


def breadboard():
    return bx(-BB[0] / 2, BB[0] / 2, -BB[1] / 2, BB[1] / 2, DECK_TOP, DECK_TOP + BB[2])


def l298(e):
    z1 = DECK_Z0 - SPACER[1]
    return bx(e * L298_X - L298[0] / 2, e * L298_X + L298[0] / 2, -L298[1] / 2, L298[1] / 2, z1 - L298[2], z1)


def servo_geo():
    x_front = SERVO_X + SG90_SHAFT_OFF
    x0 = x_front - SG90[0]
    z0 = DECK_TOP - SG90_TAB[2]
    xc = (x0 + x_front) / 2
    return x0, x_front, xc, z0


def servo():
    x0, x1, xc, z0 = servo_geo()
    body = bx(x0, x1, -SG90[1] / 2, SG90[1] / 2, z0, z0 + SG90[2])
    tabs = bx(xc - SG90_TAB[0] / 2, xc + SG90_TAB[0] / 2, -SG90[1] / 2, SG90[1] / 2,
              DECK_TOP, DECK_TOP + SG90_TAB[1])
    return body + tabs


def horn_top():
    return servo_geo()[3] + SG90[2] + HORN_TOP


def sonar_boards():
    z0 = horn_top() + 3 + 2          # disc + ledge
    out = []
    for e in (1, -1):
        xb = SERVO_X + e * (1.5 + SRF_GAP)
        board = bx(xb, xb + e * SRF[2], -SRF[0] / 2, SRF[0] / 2, z0, z0 + SRF[1])
        for yy in (-SRF[0] / 2 + 10, SRF[0] / 2 - 10):
            board += cyl_x(xb + e * SRF[2], xb + e * (SRF[2] + SRF_EYE[1]), yy, z0 + SRF[1] / 2, SRF_EYE[0])
        out.append(board)
    return out


# --- printed parts -----------------------------------------------------------
def deck():
    plate = bx(*DECK_X, -DECK_HW, DECK_HW, DECK_Z0, DECK_TOP)
    plate = fillet(plate.edges().filter_by(Axis.Z), 6)
    tongue = bx(DECK_X[1] - 5, TONGUE[1], -TONGUE[2], TONGUE[2], DECK_Z0, DECK_TOP)
    px, py = POCKET[0] / 2, POCKET[1] / 2
    rim = bx(-px - RIM_T, px + RIM_T, -py - RIM_T, py + RIM_T, DECK_TOP, DECK_TOP + RIM_H) \
        - bx(-px, px, -py, py, DECK_TOP, DECK_TOP + RIM_H)
    d = plate + tongue + rim
    # finger notches in the rim so the breadboard lifts out
    for s in (1, -1):
        d -= bx(-15, 15, s * py - 1, s * (py + RIM_T + 1), DECK_TOP + 3, DECK_TOP + RIM_H + 1)
    # servo body hole, tab screw holes TBC (2 mm pilot)
    x0, x1, xc, _ = servo_geo()
    d -= bx(x0 - FIT, x1 + FIT, -SG90[1] / 2 - FIT, SG90[1] / 2 + FIT, DECK_Z0 - 1, DECK_TOP + 1)
    for sx in (1, -1):
        d -= Pos(xc + sx * SG90_HOLES[0] / 2, 0, DECK_TOP - 3) * Cylinder(0.9, 8)  # pilot for the servo screws
    for e, s, _n in corners():
        # wire slot above encoder connector + driver wires
        d -= bx(e * 14, e * 44, s * 33, s * 45, DECK_Z0 - 1, DECK_TOP + 1)
        # bracket bolts
        for bxp in (52, 74):
            d -= Pos(e * bxp, s * (GB_IN_Y - BR_T - 4.5), DECK_TOP - 3) * Cylinder(M3 / 2, 10)
    # heat-set inserts for the driver spacers (blind, from below, under the breadboard)
    for e in (1, -1):
        for hx in (1, -1):
            for hy in (1, -1):
                d -= Pos(e * L298_X + hx * L298_HOLES / 2, hy * L298_HOLES / 2,
                         DECK_Z0 + INSERT[1] / 2) * Cylinder(INSERT[0] / 2, INSERT[1])
    return d


def bracket(e, s):
    """Cradle under the deck: flange (bolted to deck), wall along the gearbox inner face,
    shelf under the gearbox.  The motor is held by its own 2 holes: M3 x 20 screws through
    the wall, self-tapping into the gearbox (DFRobot holes are 2.8 mm)."""
    sx = e * AXLE_X
    xa, xb_ = sx - e * 30.0, sx + e * (M_SHAFT_TO_FRONT - 1.5)
    yi = s * GB_IN_Y
    wall = bx(xa, xb_, yi, yi - s * BR_T, GB_Z0 - BR_T, DECK_Z0)
    flange = bx(xa, xb_, yi - s * BR_T, yi - s * (BR_T + 9), DECK_Z0 - BR_T, DECK_Z0)
    shelf = bx(xa, xb_, yi - s * BR_T, s * (GB_IN_Y + M_T), GB_Z0 - BR_T, GB_Z0)
    b = wall + flange + shelf
    for bxp in (52, 74):
        b -= Pos(e * bxp, s * (GB_IN_Y - BR_T - 4.5), DECK_Z0 - 5) * Cylinder(M3 / 2, 10)
    # clearance for the spinning inner shaft stub
    b -= cyl_y(sx, yi + s, yi - s * (BR_T + 1), AXLE_Z, 10.0)
    for dz in (-M_HOLES[1], M_HOLES[1]):
        b -= cyl_y(sx - e * M_HOLES[0], yi + s, yi - s * (BR_T + 1), AXLE_Z + dz, M3)
    return b


def spacers():
    sp = []
    for e in (1, -1):
        for hx in (1, -1):
            for hy in (1, -1):
                c = Pos(e * L298_X + hx * L298_HOLES / 2, hy * L298_HOLES / 2, DECK_Z0 - SPACER[1] / 2)
                sp.append(c * (Cylinder(SPACER[0] / 2, SPACER[1]) - Cylinder(M3 / 2, SPACER[1])))
    return Compound(sp)


def sonar_holder():
    z = horn_top()
    depth0 = 1.5 + SRF_GAP + SRF[2] + 0.6 + 2
    disc = bx(SERVO_X - depth0, SERVO_X + depth0, -SRF[0] / 2 - FIT - 3, SRF[0] / 2 + FIT + 3, z, z + 3)  # flat base: prints without support
    depth = 1.5 + SRF_GAP + SRF[2] + 0.6 + 2      # centre -> outer edge of slot lips
    hw = SRF[0] / 2 + FIT
    core = bx(SERVO_X - 1.5, SERVO_X + 1.5, -hw - 3, hw + 3, z + 3, z + 5 + SRF[1])
    ledge = bx(SERVO_X - depth, SERVO_X + depth, -hw - 3, hw + 3, z + 3, z + 5)
    h = disc + core + ledge
    for sy in (1, -1):           # side posts with a groove for the board edge
        post = bx(SERVO_X - depth, SERVO_X + depth, sy * hw, sy * (hw + 3), z + 3, z + 5 + SRF[1])
        for e in (1, -1):
            xb = SERVO_X + e * (1.5 + SRF_GAP)
            post -= bx(xb - e * 0.3, xb + e * (SRF[2] + 0.3), sy * (hw - 0.1), sy * (hw + 1.5), z + 5, z + 6 + SRF[1])
        h += post
    for yy in (6, 10):           # single-arm horn holes sit at R4..R14, 2 mm pitch
        h -= Pos(SERVO_X, yy, z + 1.5) * Cylinder(0.8, 4)
    return h


# --- main --------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--now", default=None, help="part just changed (highlighted)")
    a = ap.parse_args()
    parts = [("deck", deck(), "lightgray")]
    parts += [(f"bracket_{n}", bracket(e, s), "orange") for e, s, n in corners()]
    parts += [("spacers", spacers(), "orange"), ("sonar_holder", sonar_holder(), "orange")]
    refs = [("breadboard", breadboard(), "white")]
    refs += [(f"magnet_{n}", magnet_zone(e, s), "red") for e, s, n in corners()]
    refs += [(f"wheel_{n}", wheel(e, s), "black") for e, s, n in corners()]
    refs += [("l298_front", l298(1), "red"), ("l298_rear", l298(-1), "red"), ("sg90", servo(), "blue")]
    refs += [(f"srf05_{i}", b, "green") for i, b in enumerate(sonar_boards())]
    size_report(parts)
    clashes(parts + refs + [(f"motor_{n}", motor_envelope(e, s), "yellow") for e, s, n in corners()])
    push(parts, refs + [(f"motor_{n}", motor(e, s), "yellow") for e, s, n in corners()], now=a.now)
    if a.export:
        export(parts, os.path.join(os.path.dirname(__file__), "out"))


if __name__ == "__main__":
    main()

# Still not published anywhere - check on the real parts:
#   HY-SRF05: which edge the header is on and how far the pins stick out (SRF_GAP)
#   wheel: how far the hub/coupler sticks inward (WHEEL_GAP)
