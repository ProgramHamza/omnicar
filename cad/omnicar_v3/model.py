"""OmniCar, chassis v3: v2 with the drivers inside the wheels, screwed on with SG90 screws.

Everything sits on top of a low deck and is pushed in from above:
  * motors drop into cradles: the gearbox pin falls into a slot (locks front/back),
    a low curb holds the outer edge, a snap lip on the inner wall clicks over the gearbox top;
  * each L298N stands on 4 pads and is held by 4 of the SG90's own screws (the only screws on the car);
  * the breadboard drops between low stops (same 56 mm width as the example STL);
  * the SG90 presses into a pocket; its own 2 screws are optional, its horn screws hold the sonar holder.
Axes: X forward, Y left, Z up, ground Z=0.  Run from the cad-kit folder:
    .venv\\Scripts\\python -B projects\\omnicar_v3\\model.py [--now deck] [--export]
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

AXLE_X = 85.0               # wheelbase 170 (track 168): motors move out so the drivers fit between them
AXLE_Z = WHEEL_D / 2
GB_Z0, GB_Z1 = AXLE_Z - M_H / 2, AXLE_Z + M_H / 2
GB_IN_Y = 46.0              # gearbox inner face: encoder tips stay outside the breadboard

DECK_T = 4.0
DECK_TOP = GB_Z0            # gearboxes sit straight on the deck
DECK_X = (-102.0, 105.0)    # 207 x 135: fits the Ender 3 V3 SE bed (220 x 220) lying flat
DECK_HW = 67.3
CORNER_R = 8.0

WALL = 2.4                  # print rule minimum (breadboard stops, servo pocket)
M_WALL = 4.0                # motor cradle inner wall + front wall (stronger)
CURB_T = 3.2                # outer curb, limited by the wheel gap
CLR = 0.15                  # gearbox in cradle: snug slide
LIP = 1.2                   # inner snap lip over the gearbox top edge (wall strain ~1.4 %)
LIP_F = 1.0                 # front-wall snap lip over the gearbox front edge
CURB_H = 6.0
SLOT_CLR = 0.8              # spinning shaft stub in its slot, per side

BB = (165.0, 55.0, 10.0)    # MB-102 830 (protosupplies)
BB_POCKET = (167.0, 56.0)   # 56 wide as in the example STL; 1 mm play at the ends
BB_STOP_H = 6.0
BB_STOP_SEGS = ((0.0, 24.0), (40.0, 83.5))  # side stops only where the encoder boards are not (|x| 25-39)

L298 = (43.0, 43.0, 28.0)   # 43 x 43, 28 tall with heatsink
L298_HOLES = 37.0           # hole square (36.6 on some boards); holes 3.0-3.2
SG90_SCREW = (1.6, 9.0)     # pilot dia + depth for the SG90's own mounting screws (self-tapping, about M2 x 8)
L298_PAD = (6.0, 3.0)       # pad dia (horizontal, prints without support), length (room for solder joints)
L298_WALL_Y = 63.3          # inner face of the side wall: board + heatsink end inside the wheels' outer face
L298_WALL_T = 4.0           # pad 3 + wall 4 = 7 mm for the screw to bite
L298_ZC = None              # set below: board centre height

SG90 = (22.7, 12.1, 27.1)   # body L x W x H to boss top (TowerPro drawing)
SG90_TAB = (32.4, 2.4, 15.9)  # tab span, thickness, underside height
SG90_SHAFT_OFF = 5.8        # shaft centre from the near body end
SG90_HOLES = 28.6
SERVO_X = 95.0              # servo lies across the car (long side along Y), shaft at y = 0
SERVO_FIT = 0.1             # press fit per side
SERVO_END_T = 4.0           # end walls carry the optional screw pilots
CABLE = (5.0, 4.0)          # cable notch w x h in both end walls

SRF = (45.0, 21.0, 1.6)     # HY-SRF05
SRF_EYE = (16.0, 12.0)
SRF_GAP = 8.0               # not published: room for header pins behind the board
HORN_TOP = 3.6 + 1.5        # spline above body + single-arm horn
FIT = 0.3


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
    return bx(-BB[0] / 2, BB[0] / 2, -BB[1] / 2, BB[1] / 2, DECK_TOP, DECK_TOP + BB[2])


def l298_geo(s):
    y_wall = s * (L298_WALL_Y + L298_WALL_T)          # outer face of the side wall
    y_pcb = y_wall + s * L298_PAD[1]                  # back of the board
    zc = DECK_TOP + 1.5 + L298[1] / 2                 # board stands 1.5 mm above the deck
    return y_wall, y_pcb, zc


def l298(s):
    """Stands on its edge outside the side wall, components facing out."""
    _yw, yp, zc = l298_geo(s)
    b = bx(-L298[0] / 2, L298[0] / 2, yp, yp + s * L298[2], zc - L298[1] / 2, zc + L298[1] / 2)
    for hx in (1, -1):           # its 4 mounting holes (3.2)
        for hz in (1, -1):
            b -= cyl_y(hx * L298_HOLES / 2, yp - s, yp + s * (L298[2] + 1), zc + hz * L298_HOLES / 2, 3.2)
    return b


def servo_box():
    """Body along Y: shaft end at +Y side, shaft centre at y = 0."""
    y1 = SG90_SHAFT_OFF
    y0 = y1 - SG90[0]
    return y0, y1, (y0 + y1) / 2


def servo():
    y0, y1, yc = servo_box()
    body = bx(SERVO_X - SG90[1] / 2, SERVO_X + SG90[1] / 2, y0, y1, DECK_TOP, DECK_TOP + SG90[2])
    tz = DECK_TOP + SG90_TAB[2]
    tabs = bx(SERVO_X - SG90[1] / 2, SERVO_X + SG90[1] / 2, yc - SG90_TAB[0] / 2, yc + SG90_TAB[0] / 2,
              tz, tz + SG90_TAB[1])
    return body + tabs


def horn_top():
    return DECK_TOP + SG90[2] + HORN_TOP


def sonar_boards():
    z0 = horn_top() + 3 + 2
    out = []
    for e in (1, -1):
        xb = SERVO_X + e * (1.5 + SRF_GAP)
        board = bx(xb, xb + e * SRF[2], -SRF[0] / 2, SRF[0] / 2, z0, z0 + SRF[1])
        for yy in (-SRF[0] / 2 + 10, SRF[0] / 2 - 10):
            board += cyl_x(xb + e * SRF[2], xb + e * (SRF[2] + SRF_EYE[1]), yy, z0 + SRF[1] / 2, SRF_EYE[0])
        out.append(board)
    return out


# --- printed: deck -----------------------------------------------------------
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
    # breadboard: end stops + side stops away from the encoder boards
    px, py = BB_POCKET[0] / 2, BB_POCKET[1] / 2
    for e in (1, -1):
        d += bx(e * px, e * (px + WALL), -py - WALL, py + WALL, DECK_TOP, DECK_TOP + BB_STOP_H)
        for s in (1, -1):
            for x0, x1 in BB_STOP_SEGS:
                d += bx(e * x0, e * x1, s * py, s * (py + WALL), DECK_TOP, DECK_TOP + BB_STOP_H)
    # L298N: side wall between the wheels, board screwed on with 4 SG90 screws
    for s in (1, -1):
        yw, yp, zc = l298_geo(s)
        hw = L298[0] / 2 + 3
        d += bx(-hw, hw, s * L298_WALL_Y, yw, DECK_TOP, zc + L298_HOLES / 2 + 5)          # wall
        for hx in (1, -1):
            d += bx(hx * 15.5, hx * 18.5, s * 52.0, s * L298_WALL_Y, DECK_TOP, DECK_TOP + 14)  # ribs, clear of magnet + encoder
            for hz in (1, -1):
                x, z = hx * L298_HOLES / 2, zc + hz * L298_HOLES / 2
                d += cyl_y(x, yw, yp, z, L298_PAD[0])
    for s in (1, -1):              # pilot holes, cut after all pads, walls and ribs are in
        _yw, yp, zc = l298_geo(s)
        for hx in (1, -1):
            for hz in (1, -1):
                d -= cyl_y(hx * L298_HOLES / 2, yp + s * 0.5, yp - s * SG90_SCREW[1], zc + hz * L298_HOLES / 2, SG90_SCREW[0])
    d += servo_pocket()
    for e, s, _n in corners():
        tail = e * (AXLE_X - M_SHAFT_FROM_TAIL)
        # the encoder board hangs 3.7 mm below the gearbox: slot through the deck
        d -= bx(tail + e * 2.5, tail + e * 12.3, s * (GB_IN_Y + 46.22 - 63.6), s * (GB_IN_Y + 46.22 - 28.8),
                DECK_TOP - DECK_T - 1, DECK_TOP + 1)
        # keep the deck away from the spinning magnet
        d -= cyl_x(tail - e * MAG_KEEP, tail + e * 3, s * (GB_IN_Y + M_T / 2), AXLE_Z, MAG_D + 2 * MAG_KEEP)  # not +1: would graze the deck edge (bad mesh)
    return d


def servo_pocket():
    y0, y1, yc = servo_box()
    hx = SG90[1] / 2 + SERVO_FIT
    h = SG90_TAB[2]
    sides = bx(SERVO_X - hx - WALL, SERVO_X + hx + WALL, y0 - SERVO_FIT - SERVO_END_T, y1 + SERVO_FIT + SERVO_END_T,
               DECK_TOP, DECK_TOP + h) \
        - bx(SERVO_X - hx, SERVO_X + hx, y0 - SERVO_FIT, y1 + SERVO_FIT, DECK_TOP, DECK_TOP + h + 1)
    for ye in (y0 - SERVO_FIT - SERVO_END_T - 1, y1 + SERVO_FIT + SERVO_END_T + 1):
        sides -= bx(SERVO_X - CABLE[0] / 2, SERVO_X + CABLE[0] / 2, ye, (y0 + y1) / 2 + (ye - (y0 + y1) / 2) * 0.3,
                    DECK_TOP, DECK_TOP + CABLE[1])
    for sy in (1, -1):         # pilots for the SG90's own screws (optional)
        sides -= Pos(SERVO_X, yc + sy * SG90_HOLES / 2, DECK_TOP + h - 4) * Cylinder(0.8, 8.1)
    return sides


def sonar_holder():
    z = horn_top()
    depth = 1.5 + SRF_GAP + SRF[2] + 0.6 + 2
    hw = SRF[0] / 2 + FIT
    base = bx(SERVO_X - depth, SERVO_X + depth, -hw - 3, hw + 3, z, z + 3)
    core = bx(SERVO_X - 1.5, SERVO_X + 1.5, -hw - 3, hw + 3, z + 3, z + 5 + SRF[1])
    ledge = bx(SERVO_X - depth, SERVO_X + depth, -hw - 3, hw + 3, z + 3, z + 5)
    h = base + core + ledge
    for sy in (1, -1):
        post = bx(SERVO_X - depth, SERVO_X + depth, sy * hw, sy * (hw + 3), z + 3, z + 5 + SRF[1])
        for e in (1, -1):
            xb = SERVO_X + e * (1.5 + SRF_GAP)
            post -= bx(xb - e * 0.3, xb + e * (SRF[2] + 0.3), sy * (hw - 0.1), sy * (hw + 1.5), z + 5, z + 6 + SRF[1])
        h += post
    for yy in (6, 10):           # single-arm horn holes (R4..R14, 2 mm pitch): SG90 horn screws
        h -= Pos(SERVO_X, yy, z + 1.5) * Cylinder(0.8, 4)
    return h


# --- main --------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--now", default=None)
    a = ap.parse_args()
    parts = [("deck", deck(), "lightgray"), ("sonar_holder", sonar_holder(), "orange")]
    refs = [("breadboard", breadboard(), "white")]
    refs += [(f"magnet_{n}", magnet_zone(e, s), "red") for e, s, n in corners()]
    refs += [(f"wheel_{n}", wheel(e, s), "black") for e, s, n in corners()]
    refs += [("l298_L", l298(1), "red"), ("l298_R", l298(-1), "red"), ("sg90", servo(), "blue")]
    refs += [(f"srf05_{i}", b, "green") for i, b in enumerate(sonar_boards())]
    size_report(parts)
    clashes(parts + refs + [(f"motor_{n}", motor_envelope(e, s), "yellow") for e, s, n in corners()])
    push(parts, refs + [(f"motor_{n}", motor(e, s), "yellow") for e, s, n in corners()], now=a.now)
    if a.export:
        export(parts, os.path.join(os.path.dirname(__file__), "out"))


if __name__ == "__main__":
    main()
