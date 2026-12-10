# motor.py - jeden DC motor na jednom kanáli L298N.
#
# H-mostík má pre každý motor dva vstupy (IN1, IN2):
#   IN1 = PWM, IN2 = 0   -> motor ide dopredu, rýchlosť podľa PWM
#   IN1 = 0,   IN2 = PWM -> motor ide dozadu
#   IN1 = 0,   IN2 = 0   -> motor stojí (voľne dobehne)
from machine import Pin, PWM
import config

FULL = 65535  # duty_u16: 0 = stále vypnuté, 65535 = stále zapnuté


class Motor:
    def __init__(self, name):
        pin_a, pin_b = config.MOTOR_PINS[name]
        self.name = name
        self.invert = config.MOTOR_INVERT[name]
        self.a = PWM(Pin(pin_a), freq=config.MOTOR_PWM_HZ, duty_u16=0)
        self.b = PWM(Pin(pin_b), freq=config.MOTOR_PWM_HZ, duty_u16=0)

    def set(self, speed):
        """speed od -1.0 (plno dozadu) cez 0 (stoj) po +1.0 (plno dopredu)."""
        speed = max(-1.0, min(1.0, speed))          # nikdy nie viac ako 100 %
        if self.invert:
            speed = -speed
        if abs(speed) < 0.02:                        # skoro nula = stoj
            self.stop()
            return
        # Motor sa pod MIN_DUTY nepohne, preto rozsah 0..1 natiahneme na MIN_DUTY..1
        duty = config.MIN_DUTY + (1 - config.MIN_DUTY) * abs(speed)
        value = int(duty * FULL)
        if speed > 0:
            self.b.duty_u16(0)       # najprv vypnúť druhú stranu, nikdy nie obe naraz
            self.a.duty_u16(value)
        else:
            self.a.duty_u16(0)
            self.b.duty_u16(value)

    def stop(self):
        self.a.duty_u16(0)
        self.b.duty_u16(0)
