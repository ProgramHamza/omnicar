# jazda_bez_enkoderov.py - jazda bez enkóderov: dopredu, dozadu, doprava, doľava a šikmo doprava dopredu.
#
# Potrebuje v ESP32 len: config.py a motor.py. Enkódery nemusia byť zapojené.
# Spusti v Thonny (F5). Auto daj najprv na krabičku, aby kolesá boli vo vzduchu.
#
# Rýchlosť je výkon motora od 0 do 1 (0.6 = 60 %). Bez enkóderov nevieme zmerať,
# ako rýchlo auto naozaj ide, dá sa to len odhadnúť:
#   naplno asi 160 ot/min, obvod kolesa 6π cm = 18,85 cm
#   -> 160 / 60 * 0,1885 m = asi 0,5 m/s, pri 60 % teda zhruba 0,3 m/s
#
# Tabuľka (+1 = koleso dopredu, -1 = dozadu, 0 = stojí), poradie FL, FR, RL, RR:
#
#   dopredu         +1  +1  +1  +1
#   dozadu          -1  -1  -1  -1     (dopredu s otočenými znamienkami)
#   doprava         +1  -1  -1  +1
#   doľava          -1  +1  +1  -1     (doprava s otočenými znamienkami)
#   šikmo doprava   +1   0   0  +1     (dopredu + doprava, FR a RL sa vyrušia)
#
# Prečo šikmo: každé koleso ťahá auto šikmo (vektor). FL a RR ťahajú dopredu-doprava,
# FR a RL dopredu-doľava. Keď točíme len FL a RR, ostanú len vektory dopredu-doprava.

import time

from motor import Motor

RYCHLOST = 0.6     # 0 = stoj, 1 = naplno
CAS = 1.5          # koľko sekúnd trvá jeden pohyb

# Štyri motory: meno povie, ktoré piny z config.py použiť
fl = Motor("FL")   # predné ľavé
fr = Motor("FR")   # predné pravé
rl = Motor("RL")   # zadné ľavé
rr = Motor("RR")   # zadné pravé


def kolesa(a, b, c, d):
    """Nastaví všetky štyri kolesá naraz v poradí FL, FR, RL, RR."""
    fl.set(a)
    fr.set(b)
    rl.set(c)
    rr.set(d)


def dopredu(v=RYCHLOST):
    kolesa(v, v, v, v)


def dozadu(v=RYCHLOST):
    kolesa(-v, -v, -v, -v)


def doprava(v=RYCHLOST):
    kolesa(v, -v, -v, v)


def dolava(v=RYCHLOST):
    kolesa(-v, v, v, -v)


def sikmo_doprava_dopredu(v=RYCHLOST):
    kolesa(v, 0, 0, v)


def stoj():
    kolesa(0, 0, 0, 0)


pohyby = [
    ("dopredu", dopredu),
    ("dozadu", dozadu),
    ("doprava", doprava),
    ("doľava", dolava),
    ("šikmo doprava dopredu", sikmo_doprava_dopredu),
]

try:
    for meno, pohyb in pohyby:
        print(meno)
        pohyb()
        time.sleep(CAS)
        stoj()
        time.sleep(0.7)
    print("hotovo")
finally:
    stoj()   # aj keď stlačíš Stop v Thonny alebo nastane chyba, motory sa zastavia
