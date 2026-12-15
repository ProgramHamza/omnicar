# mecanum.py - ako z "kam chcem ísť" spraviť rýchlosti 4 kolies.
#
# Tri čísla, každé od -1 do +1, opisujú pohyb celého auta:
#   vx = dopredu (+) / dozadu (-)
#   vy = doľava (+)  / doprava (-)       (bokom, predok stále pozerá dopredu)
#   w  = otáčanie doľava (+) / doprava (-)   (na mieste, proti / v smere hodiniek)
#
# Prečo to ide: mecanum koleso má po obvode valčeky pootočené o 45 stupňov.
# Keď sa koleso točí dopredu, netlačí auto rovno dopredu, ale ŠIKMO.
# Zhora vyzerajú valčeky všetkých 4 kolies ako písmeno X a šikmé sily vyzerajú takto:
#   FL tlačí dopredu-doprava    FR tlačí dopredu-doľava
#   RL tlačí dopredu-doľava     RR tlačí dopredu-doprava
# Keď sa točia všetky dopredu, bočné časti sa vyrušia (dve doprava, dve doľava) a auto ide rovno.
# Keď niektoré točíme dozadu, vyrušia sa iné časti a auto ide bokom alebo sa otáča.
#
# Pre každý pohyb vieme, ako sa má točiť každé koleso (+1 dopredu, -1 dozadu):
#              dopredu (vx)   doľava (vy)   otočka doľava (w)
#   FL              +1            -1              -1
#   FR              +1            +1              +1
#   RL              +1            +1              -1
#   RR              +1            -1              +1
# Keď chceme viac pohybov naraz (dopredu A doľava = šikmo), čísla v riadku jednoducho sčítame.
# Riadky tabuľky sú presne tieto vzorce:
#   FL = vx - vy - w        FR = vx + vy + w
#   RL = vx + vy - w        RR = vx - vy + w

import config


def mix(vx, vy, w):
    """Vráti rýchlosti kolies (FL, FR, RL, RR), každú v rozsahu -1..+1."""
    fl = vx - vy - w       # predné ľavé
    fr = vx + vy + w       # predné pravé
    rl = vx + vy - w       # zadné ľavé
    rr = vx - vy + w       # zadné pravé
    # Problém: šikmo dopredu doľava (vx=1, vy=1) dá FR = 2, ale motor vie najviac 1.
    # Keby sme len FR orezali na 1, zmenil by sa pomer medzi kolesami a auto by išlo inam.
    # Preto VŠETKY vydelíme najväčším číslom: smer ostane rovnaký, len je to pomalšie.
    # Jednotka v max() zaručí, že malé čísla (napr. 0.3) nezväčšíme, keď nie je treba.
    biggest = max(abs(fl), abs(fr), abs(rl), abs(rr), 1.0)
    return fl / biggest, fr / biggest, rl / biggest, rr / biggest


def car_speed(fl, fr, rl, rr):
    """Opak mix(): z rýchlostí 4 kolies v m/s (z enkóderov) vypočíta, ako sa hýbe celé auto.

    Vráti (vx, vy, w): vx dopredu v m/s, vy doľava v m/s, w otáčanie doľava v stupňoch za sekundu.
    Je to tá istá tabuľka znamienok, len čítaná opačne: spriemerujeme 4 kolesá.
    Pozor: bokom sa valčeky trochu šmýkajú, takže skutočné vy býva menšie, ako vyjde tu.
    """
    vx = (fl + fr + rl + rr) / 4          # všetky dopredu = auto dopredu
    vy = (-fl + fr + rl - rr) / 4         # znamienka zo stĺpca "doľava" v tabuľke
    # otáčanie: rýchlosť na obvode vydelená vzdialenosťou kolies od stredu = radiány za sekundu
    arm_m = (config.HALF_WHEELBASE_MM + config.HALF_TRACK_MM) / 1000
    w_rad = (-fl + fr - rl + rr) / (4 * arm_m)
    return vx, vy, w_rad * 180 / 3.14159265


class MecanumDrive:
    """Celé auto: 4 motory, ktoré sa ovládajú spolu."""

    def __init__(self, fl, fr, rl, rr):
        # Dostaneme 4 objekty Motor a uložíme ich v poradí FL, FR, RL, RR (rovnaké ako vracia mix).
        self.motors = (fl, fr, rl, rr)

    def drive(self, vx, vy, w, speed=1.0):
        """Hlavná funkcia: všetky pohyby idú cez ňu. speed = celková rýchlosť 0..1."""
        # zip spáruje motory s rýchlosťami: (FL motor, FL rýchlosť), (FR motor, FR rýchlosť) ...
        for motor, s in zip(self.motors, mix(vx, vy, w)):
            motor.set(s * speed)       # každému motoru pošleme jeho číslo, zmenšené o celkovú rýchlosť

    def stop(self):
        for motor in self.motors:
            motor.stop()

    # Pohodlné skratky. Každá je len drive() s inými číslami (vx, vy, w).
    def forward(self, speed=0.6):        # speed=0.6 = predvolená hodnota, keď nič nenapíšeme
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
