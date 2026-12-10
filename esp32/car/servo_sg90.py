# servo_sg90.py - natočenie serva SG90 na uhol 0..180 stupňov.
# Servo chce 50 impulzov za sekundu (50 Hz). Dĺžka impulzu určí uhol:
#   0.5 ms = 0 stupňov,  1.5 ms = 90 stupňov,  2.5 ms = 180 stupňov
from machine import Pin, PWM

PERIOD_US = 20000      # 50 Hz = jeden impulz každých 20 ms


class Servo:
    def __init__(self, pin, angle=90):
        self.pwm = PWM(Pin(pin), freq=50, duty_u16=0)
        self.angle(angle)

    def angle(self, degrees):
        degrees = max(0, min(180, degrees))
        pulse_us = 500 + degrees * 2000 / 180          # 500..2500 us
        self.pwm.duty_u16(int(pulse_us / PERIOD_US * 65535))
