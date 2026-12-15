# motor.py - jeden DC motor na jednom kanáli drivera L298N.
#
# Čo tento súbor robí: dostane jedno číslo od -1.0 do +1.0 ("ako rýchlo a ktorým smerom")
# a zmení ho na signály na dvoch pinoch ESP32, ktoré idú do drivera.
#   +1.0 = plno dopredu     +0.5 = polovicou dopredu     0 = stoj
#   -1.0 = plno dozadu      -0.5 = polovicou dozadu
#
# Ako driver počúva dva piny (IN1, IN2) jedného motora:
#   IN1 = PWM, IN2 = 0   -> motor ide jedným smerom, rýchlosť podľa PWM
#   IN1 = 0,   IN2 = PWM -> motor ide opačným smerom
#   IN1 = 0,   IN2 = 0   -> motor stojí (voľne dobehne)
#   IN1 = 1,   IN2 = 1   -> brzda (tú nepoužívame)
#
# PWM: pin sa 1000-krát za sekundu zapne a vypne. "Duty" hovorí, akú časť času je zapnutý.
#   duty 25 % = motor dostáva v priemere štvrtinu napätia = ide pomaly
#   duty 100 % = pin je stále zapnutý = motor ide naplno

from machine import Pin, PWM    # Pin = nožička ESP32, PWM = rýchle zapínanie a vypínanie pinu
import config                   # všetky čísla auta (piny, MIN_DUTY ...) sú v config.py

FULL = 65535  # duty_u16 berie čísla 0 až 65535: 0 = stále vypnuté, 65535 = stále zapnuté (100 %)


class Motor:
    """Jeden motor. Trieda je "plán": z neho spravíme 4 motory, ktoré sa líšia len pinmi."""

    def __init__(self, name, encoder=None):
        # __init__ sa spustí raz, keď napíšeme napr. Motor("FL"). name je "FL", "FR", "RL" alebo "RR".
        # encoder je nepovinný: keď ho dáme, motor mu bude hlásiť, ktorým smerom sa točí.
        pin_a, pin_b = config.MOTOR_PINS[name]     # zo slovníka vyberieme dva piny, napr. (25, 26)
        self.name = name                           # self.niečo = premenná, ktorú si tento motor pamätá
        self.invert = config.MOTOR_INVERT[name]    # True = tento motor je zapojený "naopak", otočíme ho v kóde
        self.encoder = encoder
        # Na oboch pinoch zapneme PWM, zatiaľ s duty 0, takže motor stojí.
        self.a = PWM(Pin(pin_a), freq=config.MOTOR_PWM_HZ, duty_u16=0)   # pin "dopredu" (IN1 alebo IN3)
        self.b = PWM(Pin(pin_b), freq=config.MOTOR_PWM_HZ, duty_u16=0)   # pin "dozadu"  (IN2 alebo IN4)

    def set(self, speed):
        """speed od -1.0 (plno dozadu) cez 0 (stoj) po +1.0 (plno dopredu)."""
        # 1. Orezanie: keby niekto poslal 1.7 alebo -3, spravíme z toho 1.0 alebo -1.0.
        #    min(1.0, speed) zoberie menšie z dvoch čísel, max(-1.0, ...) väčšie.
        speed = max(-1.0, min(1.0, speed))

        # Enkóder s jedným pinom nevie smer, tak mu ho povieme (smer kolesa z pohľadu auta).
        if self.encoder is not None and abs(speed) >= 0.02:
            self.encoder.direction = 1 if speed > 0 else -1

        # 2. Otočenie: ak je motor zapojený naopak (alebo je zrkadlovo na druhej strane auta),
        #    otočíme znamienko. Zvyšok programu sa o tom nemusí dozvedieť.
        if self.invert:
            speed = -speed

        # 3. Skoro nula = stoj. Pri 0.01 by motor len pišťal a nepohol sa.
        if abs(speed) < 0.02:          # abs() = číslo bez znamienka: abs(-0.5) je 0.5
            self.stop()
            return                     # return = koniec funkcie, ďalej nepokračujeme

        # 4. Natiahnutie na MIN_DUTY..1. Motor sa pri malom duty nepohne (trenie v prevodovke).
        #    Preto "trochu" neznamená 10 % výkonu, ale MIN_DUTY plus kúsok.
        #    Príklad s MIN_DUTY = 0.35:
        #      speed 0.02 -> duty 0.35 + 0.65 * 0.02 = 0.36   (práve sa rozbehne)
        #      speed 0.5  -> duty 0.35 + 0.65 * 0.5  = 0.675
        #      speed 1.0  -> duty 0.35 + 0.65 * 1.0  = 1.0    (naplno)
        duty = config.MIN_DUTY + (1 - config.MIN_DUTY) * abs(speed)
        value = int(duty * FULL)       # 0.675 * 65535 = 44236, duty_u16 chce celé číslo

        # 5. Smer: znamienko rozhodne, ktorý pin dostane PWM. Druhý pin musí byť 0.
        #    Najprv vždy vypneme ten druhý, až potom zapneme ten správny.
        #    Keby sme to spravili naopak, na chvíľu by boli zapnuté oba a motor by zabrzdil.
        if speed > 0:
            self.b.duty_u16(0)
            self.a.duty_u16(value)     # dopredu: PWM na pin a
        else:
            self.a.duty_u16(0)
            self.b.duty_u16(value)     # dozadu: PWM na pin b

    def stop(self):
        """Oba piny na 0: motor nedostáva prúd a voľne dobehne."""
        self.a.duty_u16(0)
        self.b.duty_u16(0)
