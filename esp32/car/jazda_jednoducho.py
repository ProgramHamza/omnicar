# jazda_jednoducho.py - najjednoduchší program na jazdu: dopredu, dozadu, doľava a doprava bokom.
#
# Nič zložité: žiadne triedy, žiadne vzorce. Štyri motory a pre každý pohyb
# napíšeme rovno, ktorým smerom sa má točiť každé koleso.
#
# Potrebuje v ESP32 aj súbory config.py a motor.py.
# Spusti v Thonny (F5). Auto daj najprv na krabičku, aby kolesá boli vo vzduchu.
#
# Ako sa točia kolesá (+ = dopredu, - = dozadu), pohľad zhora:
#
#   dopredu        dozadu         doľava bokom     doprava bokom
#   FL+  FR+       FL-  FR-       FL-  FR+         FL+  FR-
#   RL+  RR+       RL-  RR-       RL+  RR-         RL-  RR+
#
# Bokom: kolesá na uhlopriečke (FL a RR, FR a RL) sa točia rovnako.

import time
from motor import Motor

RYCHLOST = 0.6     # 0 = stoj, 1 = naplno. Na začiatok stačí 0.6
CAS = 1.5          # koľko sekúnd trvá jeden pohyb

# Štyri motory podľa mien v config.py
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


def dopredu(r=RYCHLOST):
    kolesa(r, r, r, r)


def dozadu(r=RYCHLOST):
    kolesa(-r, -r, -r, -r)


def dolava(r=RYCHLOST):
    kolesa(-r, r, r, -r)


def doprava(r=RYCHLOST):
    kolesa(r, -r, -r, r)


def stoj():
    kolesa(0, 0, 0, 0)


# ---------- Program: každý pohyb raz, medzi nimi krátka pauza ----------
try:
    for meno, pohyb in [("dopredu", dopredu), ("dozadu", dozadu),
                        ("doľava", dolava), ("doprava", doprava)]:
        print(meno)
        pohyb()
        time.sleep(CAS)
        stoj()
        time.sleep(0.5)
    print("hotovo")
finally:
    stoj()   # aj keď stlačíš Stop v Thonny alebo nastane chyba, motory sa zastavia
