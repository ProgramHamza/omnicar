# main.py - sonar na ESP32 (MicroPython)
# Servo otáča ultrazvukový senzor (HC-SR04 alebo HY-SRF05) tam a späť a ESP32 po USB
# posiela do počítača riadky "uhol,vzdialenosť_cm". Program na PC (sonar_pc.py) z nich kreslí radar.
# Súbor sa musí volať main.py: ESP32 ho po každom zapnutí spustí samo.

from machine import Pin, PWM, time_pulse_us   # Pin = nožička čipu, PWM = rýchle zapínanie/vypínanie,
                                              # time_pulse_us = zmeria, ako dlho trvá impulz
import time                                   # čakanie: sleep (s), sleep_ms (ms), sleep_us (µs)

# ---------- Nastavenia (tu si môžeš všetko upraviť) ----------
TRIG_PIN = 19       # TRIG sonaru: sem pošleme krátky impulz, ktorým "pípne" (rovnaký pin ako predný sonar v aute)
ECHO_PIN = 34       # ECHO sonaru: je zapnutý, kým sa ozvena nevráti. Cez delič 1k/2k, lebo sonar dáva 5 V
                    # a ESP32 znesie 3,3 V. Pin 34 vie byť len vstup, preto je na ECHO ideálny.
SERVO_PIN = 17      # oranžový (signálny) vodič serva SG90

# Servo chce každých 20 ms jeden impulz (to je 50-krát za sekundu, 50 Hz).
# Dĺžka impulzu povie uhol: 0,5 ms = 0°, 1,5 ms = 90°, 2,5 ms = 180°.
# duty() v MicroPythone berie čísla 0 až 1023 (0 = stále vypnuté, 1023 = stále zapnuté), preto:
#   duty = dĺžka_impulzu / 20 ms * 1023
#   0,5 ms -> 0.5 / 20 * 1023 = asi 26    (0 stupňov)
#   2,5 ms -> 2.5 / 20 * 1023 = asi 128   (180 stupňov)
DUTY_MIN = 26       # duty pre 0°   (ak servo na kraji bzučí alebo narazí, trochu zväčši)
DUTY_MAX = 128      # duty pre 180° (ak servo na kraji bzučí alebo narazí, trochu zmenši)

STEP = 2            # o koľko stupňov sa servo posunie medzi dvoma meraniami
SETTLE_MS = 40      # koľko ms počkáme, kým servo dôjde na nový uhol (inak by sme merali "po ceste")
MAX_CM = 400        # sonar ďalej ako 4 m spoľahlivo nevidí, väčšie číslo berieme ako "nič"

# ---------- Príprava pinov ----------
trig = Pin(TRIG_PIN, Pin.OUT, value=0)   # TRIG je výstup (my ním ovládame sonar), na začiatku 0
echo = Pin(ECHO_PIN, Pin.IN)             # ECHO je vstup (sonar nám ním odpovedá)
servo = PWM(Pin(SERVO_PIN), freq=50)     # na pine serva zapneme PWM s frekvenciou 50 Hz


def set_angle(a):
    """Natočí servo na uhol a (0-180 stupňov)."""
    # Priamka medzi DUTY_MIN (0°) a DUTY_MAX (180°): pri 90° je to presne v strede, asi 77.
    duty = DUTY_MIN + (DUTY_MAX - DUTY_MIN) * a / 180
    servo.duty(int(duty))          # duty musí byť celé číslo, preto int()


def measure_cm():
    """Zmeria vzdialenosť v cm. Ak nič nevidí, vráti -1."""
    # 1. Pípnutie: TRIG na chvíľu vypneme (čistý začiatok), potom ho na 10 µs zapneme.
    #    Sonar na to odpovie tak, že vyšle 8 zvukových vĺn s frekvenciou 40 kHz (človek ich nepočuje).
    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    # 2. Čakanie na ozvenu: sonar zapne ECHO a vypne ho, keď sa zvuk vráti.
    #    time_pulse_us zmeria, ako dlho bol ECHO zapnutý (hodnota 1), v mikrosekundách.
    #    Najviac čakáme 30 000 µs = 30 ms. Za ten čas zvuk prejde asi 10 m, tam a späť je to 5 m,
    #    čo je viac, ako sonar vôbec vidí. Keď nič nepríde, funkcia vráti záporné číslo.
    t = time_pulse_us(echo, 1, 30000)
    if t < 0:                       # vypršal čas: nič sa nevrátilo
        return -1                   # -1 a nie 0: 0 cm by znamenalo "prekážka tesne pri senzore"

    # 3. Prepočet: zvuk letí 343 m/s = 0,0343 cm za mikrosekundu.
    #    Prejde cestu tam AJ späť, preto delíme dvomi.
    cm = t * 0.0343 / 2
    if cm > MAX_CM:                 # príliš ďaleko = nespoľahlivé, berieme ako "nič"
        return -1
    return cm


def scan(angle):
    """Natočí servo, počká, zmeria a pošle jeden riadok do PC."""
    set_angle(angle)
    time.sleep_ms(SETTLE_MS)        # servo potrebuje chvíľu, kým dôjde na nový uhol
    cm = measure_cm()
    # print() ide cez USB kábel do počítača. Jeden riadok = jedno meranie, napr. "90,42.5".
    # %d vloží celé číslo (uhol), %.1f desatinné číslo s jedným miestom za bodkou (cm).
    if cm < 0:
        print("%d,-1" % angle)
    else:
        print("%d,%.1f" % (angle, cm))


# ---------- Hlavný program ----------
print("# sonar start")              # riadok s # program na PC ignoruje, je len pre nás v Thonny
set_angle(90)                       # na začiatku pozeráme rovno dopredu
time.sleep(1)                       # sekunda na to, aby servo došlo do stredu

while True:                                 # opakuj stále dookola, kým ESP32 nevypneme
    for a in range(0, 181, STEP):           # tam: 0, 2, 4 ... 180 (181, lebo range koniec nezahŕňa)
        scan(a)
    for a in range(180 - STEP, 0, -STEP):   # späť: 178, 176 ... 2 (krajné 180 a 0 by sme merali dvakrát)
        scan(a)
