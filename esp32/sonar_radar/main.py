# main.py - sonar na ESP32 (MicroPython)
# Servo otáča ultrazvukový senzor HC-SR04 a po USB posiela riadky "uhol,vzdialenosť_cm".

from machine import Pin, PWM, time_pulse_us
import time

# ---------- Nastavenia (tu si môžeš všetko upraviť) ----------
TRIG_PIN = 19       # HC-SR04 TRIG (rovnaké piny ako predný sonar v aute)
ECHO_PIN = 34      # HC-SR04 ECHO (cez delič 1k/2k)
SERVO_PIN = 17     # signál servo SG90

# Servo dostáva impulz 0,5 ms až 2,5 ms každých 20 ms (50 Hz).
# duty = pulse_ms / 20 * 1023   (rozsah duty() je 0-1023)
#   0,5 ms -> 0.5 / 20 * 1023 = ~26   (0 stupňov)
#   2,5 ms -> 2.5 / 20 * 1023 = ~128  (180 stupňov)
DUTY_MIN = 26       # duty pre 0°   (ak servo narazí, trochu zväčši)
DUTY_MAX = 128      # duty pre 180° (ak servo narazí, trochu zmenši)

STEP = 2            # krok otáčania v stupňoch
SETTLE_MS = 40      # ako dlho čakáme, kým sa servo ustáli
MAX_CM = 400        # za touto hranicou je výsledok neplatný

# ---------- Príprava pinov ----------
trig = Pin(TRIG_PIN, Pin.OUT, value=0)
echo = Pin(ECHO_PIN, Pin.IN)
servo = PWM(Pin(SERVO_PIN), freq=50)


def set_angle(a):
    """Natočí servo na uhol a (0-180 stupňov)."""
    duty = DUTY_MIN + (DUTY_MAX - DUTY_MIN) * a / 180
    servo.duty(int(duty))


def measure_cm():
    """Zmeria vzdialenosť v cm. Ak nič nevidí, vráti -1."""
    # 10 mikrosekundový impulz na TRIG spustí meranie
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    # čas, počas ktorého bol ECHO vo vysokej úrovni (v mikrosekundách)
    t = time_pulse_us(echo, 1, 30000)
    if t < 0:                       # vypršal čas (timeout)
        return -1
    cm = t * 0.0343 / 2             # rýchlosť zvuku 0,0343 cm/us, tam aj späť
    if cm > MAX_CM:
        return -1
    return cm


def scan(angle):
    """Natočí servo, počká a pošle jeden riadok do PC."""
    set_angle(angle)
    time.sleep_ms(SETTLE_MS)
    cm = measure_cm()
    if cm < 0:
        print("%d,-1" % angle)
    else:
        print("%d,%.1f" % (angle, cm))


# ---------- Hlavný program ----------
print("# sonar start")
set_angle(90)                       # na začiatku pozeráme rovno dopredu
time.sleep(1)

while True:
    for a in range(0, 181, STEP):           # sprava doľava
        scan(a)
    for a in range(180 - STEP, 0, -STEP):   # a späť (bez opakovania krajných bodov)
        scan(a)
