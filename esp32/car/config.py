# config.py - všetky čísla auta na jednom mieste.
# Keď niečo nesedí (koleso sa točí opačne, auto je pomalé), meníme len tento súbor.

# ---------- MOTORY ----------
# Na L298N necháme jumpery ENA a ENB nasadené (motor je stále "povolený").
# Rýchlosť aj smer riadime len cez IN piny: jeden pin dostane PWM, druhý 0.
# Každý motor = (pin pre IN "dopredu", pin pre IN "dozadu")
MOTOR_PINS = {
    "FL": (25, 26),   # predné ľavé   -> predný L298N, IN1 IN2 (OUT1 OUT2)
    "FR": (27, 13),   # predné pravé  -> predný L298N, IN3 IN4 (OUT3 OUT4)
    "RL": (32, 33),   # zadné ľavé    -> zadný L298N,  IN1 IN2
    "RR": (4, 16),    # zadné pravé   -> zadný L298N,  IN3 IN4
}

# Ak sa koleso pri teste "dopredu" točí dozadu, prepíš jeho hodnotu na True
# (alebo prehoď jeho dva drôty na L298N, výsledok je rovnaký).
MOTOR_INVERT = {"FL": False, "FR": False, "RL": False, "RR": False}

MOTOR_PWM_HZ = 1000   # ako rýchlo sa PWM zapína a vypína (1000x za sekundu)
MIN_DUTY = 0.35       # pod týmto výkonom sa motor ani nepohne (zmeriame na hodine 10)

# ---------- ENKÓDERY A KOLESÁ ----------
# Enkóder pošle "tick" (impulz) zakaždým, keď sa motor kúsok pootočí.
# Z datasheetu FIT0450: 8 tickov na otáčku motora x prevodovka 120 = 960 tickov na otáčku kolesa.
# Over: otoč kolesom rukou presne 10-krát v motor_live.py, počet / 10 má byť okolo 960.
COUNTS_PER_WHEEL_REV = 960
WHEEL_DIAMETER_MM = 60       # mecanum koleso DFRobot FIT0765
# Kanál A enkódera každého kolesa (každý cez delič 1k / 2k, enkóder má 5 V).
# Smer pri jazde berieme z toho, ktorým smerom motor točíme, preto stačí jeden pin na koleso.
ENCODER_PINS = {"FL": 21, "FR": 22, "RL": 5, "RR": 15}
ENCODER_B_TEST = 14          # kanál B, len pre motor_live.py (ukážka, ako enkóder pozná smer)
# Rozmery auta z modelu v4, merané od stredu auta k stredu kolesa:
HALF_WHEELBASE_MM = 70       # dopredu / dozadu (rázvor 140 mm)
HALF_TRACK_MM = 84           # doľava / doprava (rozchod asi 168 mm)

# ---------- SERVÁ (SG90) ----------
SERVO_PINS = {"front": 17, "rear": 18}
SERVO_CENTER = 90     # uhol, pri ktorom sonar pozerá rovno

# ---------- SONARY (HY-SRF05) ----------
# (TRIG, ECHO). ECHO piny 34 a 35 vedia byť len vstupy, preto sú ideálne na ECHO.
SONAR_PINS = {"front": (19, 34), "rear": (23, 35)}
STOP_CM = 15          # bližšie ako toto auto nepustí do prekážky
SONARS_USED = ("front",)   # ktoré sonary sú zapojené; keď pribudne zadný: ("front", "rear")

# ---------- RADAR: predné servo otáča sonar sem a tam ----------
SWEEP = True          # False = sonar pozerá len rovno
SWEEP_FROM = 30       # uhol serva na jednom kraji (stupne)
SWEEP_TO = 150        # uhol serva na druhom kraji
SWEEP_STEP = 10       # o koľko stupňov sa posunie medzi dvoma meraniami
SWEEP_WAIT_MS = 80    # čas, kým servo dôjde na nový uhol a sonar zmeria
SERVO_LEFT_IS_HIGH = True   # väčší uhol serva = sonar pozerá doľava. Ak je radar
                            # v telefóne zrkadlovo otočený, prepni na False.
FRONT_CONE = 20       # meranie do ±20° od stredu sa počíta ako "vpredu" (brzda)

# ---------- WIFI ----------
# ESP32 si vytvorí vlastnú WiFi sieť. Telefón sa na ňu pripojí a otvorí 192.168.4.1
WIFI_NAME = "OmniCar"
WIFI_PASSWORD = "mecanum123"   # aspoň 8 znakov, pokojne si ho zmeň
COMMAND_TIMEOUT_MS = 500       # keď pol sekundy nepríde príkaz, auto zastaví
