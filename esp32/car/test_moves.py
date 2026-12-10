# test_moves.py - DRUHÝ test: auto na zemi, okolo voľné miesto.
# Prejde všetky pohyby po 1 sekunde. Keď ide "doľava" doprava, ľavé a pravé
# mecanum kolesá sú nasadené naopak (prehoď ich, valčeky majú tvoriť X zhora).
import time
from motor import Motor
from mecanum import MecanumDrive

car = MecanumDrive(Motor("FL"), Motor("FR"), Motor("RL"), Motor("RR"))

moves = [
    ("dopredu", car.forward),
    ("dozadu", car.backward),
    ("doľava bokom", car.left),
    ("doprava bokom", car.right),
    ("šikmo dopredu doľava", lambda: car.diagonal(1, 1)),
    ("otočka doľava", car.spin_left),
    ("otočka doprava", car.spin_right),
]

for name, move in moves:
    print(name)
    move()
    time.sleep(1)
    car.stop()
    time.sleep(0.7)

print("Hotovo")
