# test_motors.py - PRVÝ test po zapojení. Auto daj na krabičku, kolesá vo vzduchu!
# Spusti v Thonny (F5). Každé koleso sa 1 s točí "dopredu", potom stojí.
# Ak sa niektoré točí dozadu, v config.py mu nastav MOTOR_INVERT na True.
import time
from motor import Motor

for name in ("FL", "FR", "RL", "RR"):
    m = Motor(name)
    print("Teraz sa točí:", name, "- má ísť dopredu")
    m.set(0.5)
    time.sleep(1)
    m.stop()
    time.sleep(1)

print("Hotovo. Potom spusti test_moves.py")
