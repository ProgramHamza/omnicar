"""OmniCar, chassis v4: two floors.

Ground floor (deck): the 4 motors snap in (same cradles as v2/v3) and the two L298N lie flat
between them, face up, like in v1 - each on 4 pads with 4 of the SG90's own screws.
First floor: a breadboard tray on 6 pillars; pegs on the pillars press into its holes
(lift it off to reach the drivers).  A servo at each end of the tray, each turning one HY-SRF05.
Only screws: SG90 screws (drivers; servo tabs optional; horn screws for the sonar holders).
Axes: X forward, Y left, Z up, ground Z=0.  Run from the cad-kit folder:
    .venv\\Scripts\\python -B projects\\omnicar_v4\\model.py [--now deck] [--export]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from build123d import Box, Cylinder, Pos, Rot, fillet, Axis, import_step  # noqa: E402
from cadkit import push, clashes, export, size_report  # noqa: E402

# --- PARAMS (mm) -------------------------------------------------------------
# FIT0450 motor, measured from DFRobot's STEP (datasheets/fit0450/FIT0450.STEP)
MOTOR_STEP = os.path.join(os.path.dirname(__file__), "datasheets", "fit0450", "FIT0450.STEP")
STEP_SHAFT = (24.98, None, 39.6)   # shaft centre in the STEP file (X, -, Z)
STEP_GB_IN = 46.22                 # STEP Y of the gearbox face that points into the car
M_T = 18.60                 # gearbox thickness along the shaft
M_H = 22.5                  # gearbox height
M_SHAFT_FROM_TAIL = 59.28   # shaft -> magnet end
M_SHAFT_TO_FRONT = 11.2     # shaft -> gearbox front face
M_GB_BACK = 32.4            # shaft -> back end of the gearbox block
M_SHAFT_OUT = 9.0           # double shaft, 9 mm out of both faces
M_SHAFT_D = 5.4             # D-shaft 5.4 / 3.7 flat
PIN = (5.0, 3.0, 5.0)       # front locating pin: length (x), width (y), height (z), centred on the motor axis
PIN_Y = 9.3                 # pin centre from the gearbox inner face (STEP Y 36.92)
MAG_D = 17.0                # encoder magnet disc at the tail
MAG_KEEP = 3.0

WHEEL_D = 60.0
WHEEL_W = 30.62             # DFRobot FIT0765
WHEEL_GAP = 4.0             # gearbox face -> wheel (room for the 3.2 mm outer curb)


AXLE_X = 70.0               # wheelbase 140
AXLE_Z = WHEEL_D / 2
GB_Z0, GB_Z1 = AXLE_Z - M_H / 2, AXLE_Z + M_H / 2
GB_IN_Y = 46.0              # gearbox inner face

DECK_T = 4.0
DECK_TOP = GB_Z0            # gearboxes sit straight on the deck
DECK_X = (-88.0, 88.0)      # ground floor 176 x 135
DECK_HW = 67.3
CORNER_R = 8.0

WALL = 2.4                  # print rule minimum
M_WALL = 4.0                # motor cradle inner wall + front wall
CURB_T = 3.2                # outer curb, limited by the wheel gap
CLR = 0.15                  # gearbox in cradle: snug slide
LIP = 1.2                   # inner snap lip over the gearbox top edge (wall strain ~1.4 %)
LIP_F = 1.0                 # front-wall snap lip over the gearbox front edge
CURB_H = 6.0
SLOT_CLR = 0.8              # spinning shaft stub in its slot, per side

L298 = (43.0, 43.0, 28.0)   # 43 x 43, 28 tall with heatsink
L298_HOLES = 37.0           # hole square (36.6 on some boards); holes 3.0-3.2
L298_X = 46.5               # same spot as v1: between the motors, front and rear
L298_PAD = (6.5, 4.0)       # pad dia, height (room for solder joints)
SG90_SCREW = (1.6, 7.5)     # pilot dia + depth for the SG90's own screws (about M2 x 8); 0.5 mm skin left under

FLOOR_Z0 = 53.0             # tray underside: 2 mm above the drivers' heatsinks
FLOOR_T = 3.0
PILLAR = 8.0                # square pillars
PILLARS = ((0.0, 33.0), (0.0, -33.0), (76.0, 25.0), (76.0, -25.0), (-76.0, 25.0), (-76.0, -25.0))
PEG = (5.0, 3.0)            # peg dia, length (= tray thickness)
PEG_FIT = 0.1               # press fit per side

BB = (165.0, 55.0, 10.0)    # MB-102 830 (protosupplies)
BB_POCKET = (175.0, 56.0)   # copied from the example STL (175 x 56)
BB_STOP_H = 6.0
TONGUE_HW = 20.0            # servo tongues at both ends of the tray

SG90 = (22.7, 12.1, 27.1)   # body L x W x H to boss top (TowerPro drawing)
SG90_TAB = (32.4, 2.4, 15.9)  # tab span, thickness, underside height
SG90_SHAFT_OFF = 5.8        # shaft centre from the near body end
SG90_HOLES = 28.6
SERVO_X = 96.3              # both servos lie across the car (long side along Y), shaft at y = 0; body clears the rim
SERVO_FIT = 0.1             # press fit per side
SERVO_END_T = 4.0           # end walls carry the optional screw pilots
CABLE = (5.0, 4.0)          # cable notch w x h in both end walls

SRF = (45.0, 21.0, 1.6)     # HY-SRF05
SRF_EYE = (16.0, 12.0)      # transducer dia, height above the board
SRF_EYE_PITCH = 26.0        # not published for HY-SRF05: HC-SR04 nominal 26 - check on the real board
EYE_HOLE = 18.0             # 1 mm slack around each transducer
PLATE_T = 3.0
BOSS = (6.0, 4.0)           # screw bosses on the front of the plate: dia, depth
CLAMP_Y = 23.9              # screw axis: its head (about 4 mm) overlaps the board edge by ~0.6 mm
SRF_GAP = 8.0               # not published: room for header pins behind the board
HORN_TOP = 3.6 + 1.5        # spline above body + single-arm horn
FIT = 0.3

FLOOR_TOP = FLOOR_Z0 + FLOOR_T

def bx(xa, xb, ya, yb, za, zb):
    x0, x1, y0, y1, z0, z1 = min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb), min(za, zb), max(za, zb)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl_y(x, y0, y1, z, d):
    return Pos(x, (y0 + y1) / 2, z) * (Rot(90, 0, 0) * Cylinder(d / 2, abs(y1 - y0)))


def cyl_x(x0, x1, y, z, d):
    return Pos((x0 + x1) / 2, y, z) * (Rot(0, 90, 0) * Cylinder(d / 2, abs(x1 - x0)))


def corners():
    for e in (1, -1):
        for s in (1, -1):
            yield e, s, ("F" if e > 0 else "R") + ("L" if s > 0 else "R")


# --- references --------------------------------------------------------------
_CACHE = {}


def motor(e, s):
    """DFRobot STEP model placed at this corner (shown in the viewer)."""
    if "m" not in _CACHE:
        fl = import_step(MOTOR_STEP).rotate(Axis((0, 0, 0), (1, 0, -1)), 180)   # (X,Y,Z) -> (-Z,-Y,-X)
        _CACHE["m"] = Pos(AXLE_X + STEP_SHAFT[2], GB_IN_Y + STEP_GB_IN, AXLE_Z + STEP_SHAFT[0]) * fl
    m = _CACHE["m"]
    if s < 0:
        m = m.rotate(Axis((0, 0, AXLE_Z), (1, 0, 0)), 180)
    if e < 0:
        m = m.rotate(Axis.Z, 180)
    return m


def motor_envelope(e, s):
    """Simple solids measured from the STEP, for the clash check."""
    sx, ax = e * AXLE_X, AXLE_Z
    yi, yo = s * GB_IN_Y, s * (GB_IN_Y + M_T)
    yc = s * (GB_IN_Y + M_T / 2)
    yp = s * (GB_IN_Y + PIN_Y)
    front = sx + e * M_SHAFT_TO_FRONT
    gb = bx(front, sx - e * M_GB_BACK, yi, yo, GB_Z0, GB_Z1)
    pin = bx(front, front + e * PIN[0], yp - PIN[1] / 2, yp + PIN[1] / 2, ax - PIN[2] / 2, ax + PIN[2] / 2)
    shafts = cyl_y(sx, yo, yo + s * M_SHAFT_OUT, ax, M_SHAFT_D) + cyl_y(sx, yi, yi - s * M_SHAFT_OUT, ax, M_SHAFT_D)
    can = cyl_x(sx - e * M_GB_BACK, sx - e * 50.4, yc, ax, 20.0)
    tail = sx - e * M_SHAFT_FROM_TAIL
    enc = bx(tail + e * 3.05, tail + e * 11.7, s * (GB_IN_Y + 46.22 - 63.0), s * (GB_IN_Y + 46.22 - 29.42),
             ax - 14.95, ax + 14.95)
    mag = cyl_x(tail, tail + e * 3.1, yc, ax, MAG_D)
    return gb + pin + shafts + can + enc + mag


def magnet_zone(e, s):
    tail = e * (AXLE_X - M_SHAFT_FROM_TAIL)
    yc = s * (GB_IN_Y + M_T / 2)
    return cyl_x(tail - e * MAG_KEEP, tail + e * 3, yc, AXLE_Z, MAG_D + 2 * MAG_KEEP) - motor_envelope(e, s)


def wheel(e, s):
    y0 = s * (GB_IN_Y + M_T + WHEEL_GAP)
    bore = cyl_y(e * AXLE_X, y0 - s, y0 + s * (WHEEL_W + 1), AXLE_Z, M_SHAFT_D)
    return cyl_y(e * AXLE_X, y0, y0 + s * WHEEL_W, AXLE_Z, WHEEL_D) - bore



def breadboard():
    return bx(-BB[0] / 2, BB[0] / 2, -BB[1] / 2, BB[1] / 2, FLOOR_TOP, FLOOR_TOP + BB[2])


def l298(e):
    z0 = DECK_TOP + L298_PAD[1]
    b = bx(e * L298_X - L298[0] / 2, e * L298_X + L298[0] / 2, -L298[1] / 2, L298[1] / 2, z0, z0 + L298[2])
    for hx in (1, -1):
        for hy in (1, -1):
            b -= Pos(e * L298_X + hx * L298_HOLES / 2, hy * L298_HOLES / 2, z0 + 0.8) * Cylinder(1.6, 1.7)
    return b


# servo + sonar: built for the front end, the rear one is the same turned 180 deg about Z
def at_end(shape, e):
    return shape if e > 0 else shape.rotate(Axis.Z, 180)


def servo_box():
    y1 = SG90_SHAFT_OFF
    y0 = y1 - SG90[0]
    return y0, y1, (y0 + y1) / 2


def servo(e):
    y0, y1, yc = servo_box()
    body = bx(SERVO_X - SG90[1] / 2, SERVO_X + SG90[1] / 2, y0, y1, FLOOR_TOP, FLOOR_TOP + SG90[2])
    tz = FLOOR_TOP + SG90_TAB[2]
    tabs = bx(SERVO_X - SG90[1] / 2, SERVO_X + SG90[1] / 2, yc - SG90_TAB[0] / 2, yc + SG90_TAB[0] / 2, tz, tz + SG90_TAB[1])
    return at_end(body + tabs, e)


def horn_top():
    return FLOOR_TOP + SG90[2] + HORN_TOP


def srf_geo():
    """Front end: board face presses against the back of the plate, eyes poke out through it."""
    z = horn_top()
    x_plate = SERVO_X + SRF_GAP + SRF[2]          # back face of the plate = front face of the board
    z_eye = z + 3 + 0.5 + SRF[1] / 2
    return z, x_plate, z_eye


def sonar_board(e):
    _z, xp, ze = srf_geo()
    board = bx(xp - SRF[2], xp, -SRF[0] / 2, SRF[0] / 2, ze - SRF[1] / 2, ze + SRF[1] / 2)
    for yy in (-SRF_EYE_PITCH / 2, SRF_EYE_PITCH / 2):
        board += cyl_x(xp, xp + SRF_EYE[1], yy, ze, SRF_EYE[0])
    return at_end(board, e)


# --- printed: ground floor -----------------------------------------------------
def cradle(e, s):
    """Snap-in motor cradle (part of the deck).
    The car HANGS from its motors (wheels push the gearboxes up, the deck pulls down), so the
    lips carry the weight: inner lip along the whole gearbox + front lip over the front edge."""
    sx = e * AXLE_X
    front = sx + e * M_SHAFT_TO_FRONT
    xa, xb_ = sx - e * (M_GB_BACK - 2), front              # along the gearbox block
    yi = s * (GB_IN_Y - CLR)                                 # inner face of the slot
    yo = s * (GB_IN_Y + M_T + CLR)
    lip_z0, lip_z1 = GB_Z1 + 0.1, GB_Z1 + 1.2
    top = lip_z1 + LIP                                       # 45 deg lead-in on top of each lip
    # inner wall with snap lip
    wall = bx(xa, xb_, yi, yi - s * M_WALL, DECK_TOP, top)
    lip = bx(xa, xb_, yi, yi + s * LIP, lip_z0, lip_z1)
    lead = bx(xa, xb_, yi, yi + s * LIP, lip_z1, top)
    lead -= Pos(0, yi + s * LIP, top) * (Rot(45, 0, 0) * Box(400, LIP * 2.83, LIP * 2.83))
    c = wall + lip + lead
    # slot for the spinning inner shaft stub (comes down from the top)
    c -= bx(sx - 3.5, sx + 3.5, yi + s, yi - s * (M_WALL + 1), AXLE_Z, top + 1)
    c -= cyl_y(sx, yi + s, yi - s * (M_WALL + 1), AXLE_Z, M_SHAFT_D + 2 * SLOT_CLR + 0.4)
    # outer curb under the gearbox edge
    c += bx(xa, xb_, yo, yo + s * CURB_T, DECK_TOP, DECK_TOP + CURB_H)
    # front wall, as tall as the gearbox, with its own snap lip and a slot for the locating pin
    xf = front + e * CLR
    fw = bx(xf, xf + e * M_WALL, yi - s * M_WALL, yo + s * CURB_T, DECK_TOP, top)
    fw += bx(xf, xf - e * LIP_F, yi, yo, lip_z0, lip_z1)
    flead = bx(xf, xf - e * LIP_F, yi, yo, lip_z1, lip_z1 + LIP_F)
    flead -= Pos(xf - e * LIP_F, 0, lip_z1 + LIP_F) * (Rot(0, 45, 0) * Box(LIP_F * 2.83, 400, LIP_F * 2.83))
    fw += flead
    yp = s * (GB_IN_Y + PIN_Y)
    fw -= bx(front, xf + e * (M_WALL + 1), yp - PIN[1] / 2 - 0.2, yp + PIN[1] / 2 + 0.2,
             AXLE_Z - PIN[2] / 2 - 0.2, top + 1)
    return c + fw


def deck():
    d = bx(*DECK_X, -DECK_HW, DECK_HW, DECK_TOP - DECK_T, DECK_TOP)
    d = fillet(d.edges().filter_by(Axis.Z), CORNER_R)
    for e, s, _n in corners():
        d += cradle(e, s)
    # L298N pads (drivers lie flat, face up)
    for e in (1, -1):
        for hx in (1, -1):
            for hy in (1, -1):
                d += Pos(e * L298_X + hx * L298_HOLES / 2, hy * L298_HOLES / 2, DECK_TOP + L298_PAD[1] / 2) \
                    * Cylinder(L298_PAD[0] / 2, L298_PAD[1])
    # pillars for the tray, with a press-fit peg on top
    h = FLOOR_Z0 - DECK_TOP
    for x, y in PILLARS:
        d += bx(x - PILLAR / 2, x + PILLAR / 2, y - PILLAR / 2, y + PILLAR / 2, DECK_TOP, FLOOR_Z0)
        d += Pos(x, y, FLOOR_Z0 + PEG[1] / 2) * Cylinder(PEG[0] / 2, PEG[1])
    for e, s, _n in corners():
        tail = e * (AXLE_X - M_SHAFT_FROM_TAIL)
        # the encoder board hangs 3.7 mm below the gearbox: slot through the deck
        d -= bx(tail + e * 2.5, tail + e * 12.3, s * (GB_IN_Y + 46.22 - 63.6), s * (GB_IN_Y + 46.22 - 28.8),
                DECK_TOP - DECK_T - 1, DECK_TOP + 1)
        # keep the deck away from the spinning magnet
        d -= cyl_x(tail - e * MAG_KEEP, tail + e * 3, s * (GB_IN_Y + M_T / 2), AXLE_Z, MAG_D + 2 * MAG_KEEP)
    # pilot holes for the driver screws (cut last)
    for e in (1, -1):
        for hx in (1, -1):
            for hy in (1, -1):
                d -= Pos(e * L298_X + hx * L298_HOLES / 2, hy * L298_HOLES / 2,
                         DECK_TOP + L298_PAD[1] - SG90_SCREW[1] / 2 + 0.01) * Cylinder(SG90_SCREW[0] / 2, SG90_SCREW[1])
    return d


# --- printed: first floor (breadboard tray) -----------------------------------
def servo_pocket():
    y0, y1, yc = servo_box()
    hx = SG90[1] / 2 + SERVO_FIT
    h = SG90_TAB[2]
    sides = bx(SERVO_X - hx - WALL, SERVO_X + hx + WALL, y0 - SERVO_FIT - SERVO_END_T, y1 + SERVO_FIT + SERVO_END_T,
               FLOOR_TOP, FLOOR_TOP + h) \
        - bx(SERVO_X - hx, SERVO_X + hx, y0 - SERVO_FIT, y1 + SERVO_FIT, FLOOR_TOP, FLOOR_TOP + h + 1)
    for ye in (y0 - SERVO_FIT - SERVO_END_T - 1, y1 + SERVO_FIT + SERVO_END_T + 1):
        sides -= bx(SERVO_X - CABLE[0] / 2, SERVO_X + CABLE[0] / 2, ye, (y0 + y1) / 2 + (ye - (y0 + y1) / 2) * 0.3,
                    FLOOR_TOP, FLOOR_TOP + CABLE[1])
    for sy in (1, -1):         # pilots for the SG90's own tab screws (optional)
        sides -= Pos(SERVO_X, yc + sy * SG90_HOLES / 2, FLOOR_TOP + h - 4) * Cylinder(0.8, 8.1)
    return sides


def tray():
    px, py = BB_POCKET[0] / 2, BB_POCKET[1] / 2
    x_end = SERVO_X + SG90[1] / 2 + SERVO_FIT + WALL + 1.0
    t = bx(-px - WALL, px + WALL, -py - WALL, py + WALL, FLOOR_Z0, FLOOR_TOP)
    t += bx(-x_end, x_end, -TONGUE_HW, TONGUE_HW, FLOOR_Z0, FLOOR_TOP)
    t = fillet(t.edges().filter_by(Axis.Z), 1.5)
    rim = bx(-px - WALL, px + WALL, -py - WALL, py + WALL, FLOOR_TOP, FLOOR_TOP + BB_STOP_H) \
        - bx(-px, px, -py, py, FLOOR_TOP, FLOOR_TOP + BB_STOP_H + 1)
    for s in (1, -1):          # finger notches to lift the breadboard out
        rim -= bx(-15, 15, s * (py - 1), s * (py + WALL + 1), FLOOR_TOP + 2, FLOOR_TOP + BB_STOP_H + 1)
    t += rim
    for e in (1, -1):
        t += at_end(servo_pocket(), e)
    for x, y in PILLARS:       # holes for the pillar pegs (press fit)
        t -= Pos(x, y, FLOOR_Z0 + FLOOR_T / 2) * Cylinder(PEG[0] / 2 + PEG_FIT, FLOOR_T + 1)
    return t


def teardrop_x(x0, x1, y, z, d):
    """Horizontal hole along X that prints without support: circle + 45 deg point on top."""
    r = d / 2
    k = r * 2 ** 0.5 / 2
    tip = Pos((x0 + x1) / 2, y, z + k) * (Rot(45, 0, 0) * Box(abs(x1 - x0), r, r))
    return cyl_x(x0, x1, y, z, d) + tip


def sonar_holder(e):
    """L bracket on the servo horn (2 horn screws).  Front plate with a hole for each transducer;
    the board sits behind it on the base and 2 SG90 screws, heads over the board edges, hold it."""
    z, xp, ze = srf_geo()
    hw = SRF[0] / 2 + FIT + 3.5
    top = ze + SRF[1] / 2 + 2
    base = bx(SERVO_X - 6, xp + PLATE_T, -hw, hw, z, z + 3)
    plate = bx(xp, xp + PLATE_T, -hw, hw, z, top)
    h = base + plate
    for sy in (1, -1):
        h += cyl_x(xp + PLATE_T, xp + PLATE_T + BOSS[1], sy * CLAMP_Y, ze, BOSS[0])
    for yy in (-SRF_EYE_PITCH / 2, SRF_EYE_PITCH / 2):
        h -= teardrop_x(xp - 1, xp + PLATE_T + BOSS[1] + 1, yy, ze, EYE_HOLE)  # also trims the bosses
    for sy in (1, -1):           # pilots for the 2 SG90 screws, driven in from behind
        h -= cyl_x(xp - 1, xp + PLATE_T + BOSS[1] - 0.6, sy * CLAMP_Y, ze, SG90_SCREW[0])
    for yy in (6, 10):           # single-arm horn holes (R4..R14, 2 mm pitch): SG90 horn screws
        h -= Pos(SERVO_X, yy, z + 1.5) * Cylinder(0.8, 4)
    return at_end(h, e)


# --- main --------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--now", default=None)
    a = ap.parse_args()
    parts = [("deck", deck(), "lightgray"), ("tray", tray(), "lightblue"),
             ("sonar_holder_front", sonar_holder(1), "orange"), ("sonar_holder_rear", sonar_holder(-1), "orange")]
    refs = [("breadboard", breadboard(), "white")]
    refs += [(f"magnet_{n}", magnet_zone(e, s), "red") for e, s, n in corners()]
    refs += [(f"wheel_{n}", wheel(e, s), "black") for e, s, n in corners()]
    refs += [("l298_front", l298(1), "red"), ("l298_rear", l298(-1), "red")]
    refs += [("sg90_front", servo(1), "blue"), ("sg90_rear", servo(-1), "blue")]
    refs += [("srf05_front", sonar_board(1), "green"), ("srf05_rear", sonar_board(-1), "green")]
    size_report(parts)
    clashes(parts + refs + [(f"motor_{n}", motor_envelope(e, s), "yellow") for e, s, n in corners()])
    push(parts, refs + [(f"motor_{n}", motor(e, s), "yellow") for e, s, n in corners()], now=a.now)
    if a.export:
        export(parts, os.path.join(os.path.dirname(__file__), "out"))


if __name__ == "__main__":
    main()
