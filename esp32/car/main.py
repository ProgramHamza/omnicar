# main.py - auto ovládané z telefónu. ESP32 spustí tento súbor sám po zapnutí.
#
# Čo sa tu deje naraz (preto asyncio, "viac úloh naraz"):
#   1. web server: posiela telefónu stránku s joystickom a prijíma príkazy
#   2. strážca:    keď pol sekundy nepríde príkaz (telefón vypadol), auto zastaví
#   3. sonary:     stále merajú vzdialenosť vpredu a vzadu
#
# Telefón posiela asi 10x za sekundu adresu typu  /cmd?x=0.5&y=0&r=0&s=0.8
#   x = dopredu/dozadu, y = doľava/doprava, r = otáčanie, s = rýchlosť (0..1)
# ESP32 odpovie vzdialenosťami sonarov a radarom, napr.
#   {"front": 42.0, "rear": null, "a": 20, "scan": [[-60, 80.5], [-50, null], ...]}
#   scan = zoznam [smer, vzdialenosť]; smer v stupňoch, 0 = rovno, + = doľava, - = doprava
#   a    = kam sonar práve pozerá (na kreslenie lúča)
import asyncio
import json
import time

import network

import config
from motor import Motor
from mecanum import MecanumDrive
from sonar import Sonar
from servo_sg90 import Servo

# ---------- hardvér ----------
car = MecanumDrive(Motor("FL"), Motor("FR"), Motor("RL"), Motor("RR"))
sonars = {side: Sonar(*config.SONAR_PINS[side]) for side in config.SONARS_USED}
servos = {side: Servo(pin, config.SERVO_CENTER) for side, pin in config.SERVO_PINS.items()}
distance = {"front": None, "rear": None}       # posledné namerané hodnoty
scan = {}           # radar: smer -> vzdialenosť (posledné meranie v každom smere)
looking = 0         # kam predný sonar práve pozerá
last_command_ms = time.ticks_ms()


# ---------- WiFi: ESP32 si spraví vlastnú sieť ----------
def start_wifi():
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    ap.config(essid=config.WIFI_NAME, password=config.WIFI_PASSWORD, authmode=network.AUTH_WPA2_PSK)
    while not ap.active():
        time.sleep_ms(100)
    print("WiFi:", config.WIFI_NAME, " otvor v telefóne: http://" + ap.ifconfig()[0])


# ---------- jazda s ochranou pred nárazom ----------
def safe_drive(vx, vy, w, speed):
    """Ako car.drive, ale nepustí auto do prekážky bližšej ako STOP_CM."""
    front, rear = distance["front"], distance["rear"]
    if vx > 0 and front is not None and front < config.STOP_CM:
        vx = 0          # vpredu stena: dopredu nie, bokom a otáčať sa môže
    if vx < 0 and rear is not None and rear < config.STOP_CM:
        vx = 0
    car.drive(vx, vy, w, speed)


def number(params, key, low, high):
    """Bezpečne prečíta číslo z adresy; nezmysel = 0, a nikdy mimo rozsahu."""
    try:
        return max(low, min(high, float(params.get(key, 0))))
    except ValueError:
        return 0.0


def parse_path(path):
    """'/cmd?x=0.5&y=0' -> ('/cmd', {'x': '0.5', 'y': '0'})"""
    route, _, query = path.partition("?")
    params = {}
    for pair in query.split("&"):
        if "=" in pair:
            key, value = pair.split("=", 1)
            params[key] = value
    return route, params


# ---------- web server ----------
async def send(writer, status, content_type, body):
    writer.write("HTTP/1.1 {}\r\nContent-Type: {}\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n"
                 .format(status, content_type))
    writer.write(body)
    await writer.drain()


async def handle_client(reader, writer):
    global last_command_ms
    try:
        request = await reader.readline()                 # b"GET /cmd?x=1 HTTP/1.1"
        while (await reader.readline()) not in (b"\r\n", b""):
            pass                                          # zvyšok hlavičky nepotrebujeme
        parts = request.decode().split(" ")
        if len(parts) < 2:
            return
        route, params = parse_path(parts[1])

        if route == "/":
            with open("index.html") as f:
                await send(writer, "200 OK", "text/html; charset=utf-8", f.read())
        elif route == "/cmd":
            last_command_ms = time.ticks_ms()
            safe_drive(number(params, "x", -1, 1), number(params, "y", -1, 1),
                       number(params, "r", -1, 1), number(params, "s", 0, 1))
            reply = {"front": distance["front"], "rear": distance["rear"], "a": looking,
                     "scan": sorted([b, d] for b, d in scan.items())}
            await send(writer, "200 OK", "application/json", json.dumps(reply))
        elif route == "/look":                            # natočenie serva: /look?side=front&a=45
            side = params.get("side", "front")
            if side in servos:
                servos[side].angle(int(number(params, "a", 0, 180)))
            await send(writer, "200 OK", "application/json", "{}")
        else:
            await send(writer, "404 Not Found", "text/plain", "nie je")
    except OSError:
        pass                                              # telefón sa odpojil uprostred, nevadí
    finally:
        writer.close()
        await writer.wait_closed()


# ---------- strážca: bez príkazu auto stojí ----------
async def watchdog():
    while True:
        if time.ticks_diff(time.ticks_ms(), last_command_ms) > config.COMMAND_TIMEOUT_MS:
            car.stop()
        await asyncio.sleep_ms(100)


# ---------- radar: predný sonar sa otáča sem a tam ----------
def bearing(servo_angle):
    """Uhol serva -> smer od auta: 0 = rovno, + = doľava, - = doprava."""
    b = servo_angle - config.SERVO_CENTER
    return b if config.SERVO_LEFT_IS_HIGH else -b


def front_distance():
    """Najbližšia prekážka v kuželi vpredu (to používa brzda v safe_drive)."""
    near = [d for b, d in scan.items() if abs(b) <= config.FRONT_CONE and d is not None]
    return min(near) if near else None


def sweep_angles():
    """30, 40, ... 150, 140, ... 40: tam a späť, kraje len raz."""
    up = list(range(config.SWEEP_FROM, config.SWEEP_TO + 1, config.SWEEP_STEP))
    return up + up[-2:0:-1]


async def sonar_loop():
    global looking
    angles = sweep_angles() if config.SWEEP else [config.SERVO_CENTER]
    while True:
        for angle in angles:
            if "front" in sonars:
                servos["front"].angle(angle)
                await asyncio.sleep_ms(config.SWEEP_WAIT_MS)   # servo dôjde na miesto
                looking = bearing(angle)
                scan[looking] = sonars["front"].distance_cm()
                distance["front"] = front_distance()
            if "rear" in sonars:                               # zadný len rovno, ak je zapojený
                await asyncio.sleep_ms(30)                     # ozvena predného doznie
                distance["rear"] = sonars["rear"].distance_cm()
            if not sonars:
                await asyncio.sleep_ms(200)


async def main():
    car.stop()
    start_wifi()
    await asyncio.start_server(handle_client, "0.0.0.0", 80)
    asyncio.create_task(watchdog())
    asyncio.create_task(sonar_loop())
    while True:
        await asyncio.sleep(1)


try:
    asyncio.run(main())
finally:
    car.stop()          # pri chybe alebo Ctrl+C motory vždy zastaviť
