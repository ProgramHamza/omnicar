# mecanum.py - ako z "kam chcem ísť" spraviť rýchlosti 4 kolies.
#
# Tri čísla, každé od -1 do +1:
#   vx = dopredu (+) / dozadu (-)
#   vy = doľava (+)  / doprava (-)      (bokom, auto sa neotáča)
#   w  = otáčanie doľava (+) / doprava (-)  (na mieste)
#
# Mecanum koleso tlačí šikmo (pod 45 stupňami). Keď sčítame šikmé sily
# všetkých 4 kolies, vyjde z toho pohyb celého auta. Výsledné vzorce:
#   FL = vx - vy - w        FR = vx + vy + w
#   RL = vx + vy - w        RR = vx - vy + w
# Kombinácie fungujú samé: vx a vy naraz = šikmo, vx a w naraz = oblúk.


def mix(vx, vy, w):
    """Vráti rýchlosti kolies (FL, FR, RL, RR), každú v rozsahu -1..+1."""
    fl = vx - vy - w
    fr = vx + vy + w
    rl = vx + vy - w
    rr = vx - vy + w
    # Ak niektoré koleso vyjde viac ako 1, zmenšíme VŠETKY rovnakým pomerom,
    # aby sa nezmenil smer jazdy, len rýchlosť.
    biggest = max(abs(fl), abs(fr), abs(rl), abs(rr), 1.0)
    return fl / biggest, fr / biggest, rl / biggest, rr / biggest


class MecanumDrive:
    def __init__(self, fl, fr, rl, rr):
        self.motors = (fl, fr, rl, rr)

    def drive(self, vx, vy, w, speed=1.0):
        """Hlavná funkcia: všetky pohyby idú cez ňu. speed = celková rýchlosť 0..1."""
        for motor, s in zip(self.motors, mix(vx, vy, w)):
            motor.set(s * speed)

    def stop(self):
        for motor in self.motors:
            motor.stop()

    # Pohodlné skratky. Každá je len drive() s inými číslami.
    def forward(self, speed=0.6):
        self.drive(1, 0, 0, speed)

    def backward(self, speed=0.6):
        self.drive(-1, 0, 0, speed)

    def left(self, speed=0.6):           # bokom doľava, predok stále pozerá dopredu
        self.drive(0, 1, 0, speed)

    def right(self, speed=0.6):
        self.drive(0, -1, 0, speed)

    def diagonal(self, forward, left, speed=0.6):
        """forward a left = +1 alebo -1, napr. diagonal(1, 1) = šikmo dopredu doľava."""
        self.drive(forward, left, 0, speed)

    def spin_left(self, speed=0.5):      # otočka na mieste proti smeru hodiniek
        self.drive(0, 0, 1, speed)

    def spin_right(self, speed=0.5):
        self.drive(0, 0, -1, speed)
