"""Sonar / radar display for the ESP32 + HC-SR04 + SG90 project.

Install:  pip install pyserial pygame

Run:      python sonar_pc.py COM5        (port given explicitly)
          python sonar_pc.py             (auto-detect the ESP32 port)
          python sonar_pc.py --demo      (fake data, no hardware needed)

          python sonar_pc.py COM5 --range 70   (start with a 70 cm radar)

Keys: + / -  zoom range (min 10 cm)    C  clear dots    Esc  quit
Red dots stay until the sweep passes the same angle again.
"""

import argparse
import math
import queue
import sys
import threading
import time
from collections import deque

import pygame
import serial
from serial.tools import list_ports

# ---------------- Settings ----------------
BAUD = 115200
MAX_RANGE_CM = 200        # start range; also --range 70 on the command line
RANGE_MIN_CM = 10         # smallest range you can zoom in to
RANGE_LIMIT_CM = 400      # sensor limit (same as MAX_CM on the ESP32)
FLIP = False              # True if the servo is mounted the other way round
# Red dots stay until the sweep passes the same angle again (no time fade).
TRAIL_S = 0.8             # length of the fading sweep trail

WIDTH, HEIGHT = 1000, 620
FPS = 60

GREEN = (0, 255, 70)
DIM_GREEN = (0, 90, 30)
RED = (255, 50, 50)
BLACK = (0, 0, 0)

PORT_HINTS = ("cp210", "ch340", "ch910", "usb serial", "usb jtag", "esp32", "silicon labs")


# ---------------- Serial input ----------------
def list_all_ports():
    ports = list(list_ports.comports())
    print("Available serial ports:")
    if not ports:
        print("  (none found)")
    for p in ports:
        print(f"  {p.device}: {p.description}")
    return ports


def find_esp_port(ports):
    for p in ports:
        text = f"{p.description} {p.manufacturer or ''}".lower()
        if any(h in text for h in PORT_HINTS):
            return p.device
    return None


def parse_line(line):
    """Return (angle, distance) for 'int,float' lines, otherwise None."""
    parts = line.strip().split(",")
    if len(parts) != 2:
        return None
    try:
        return int(parts[0]), float(parts[1])
    except ValueError:
        return None


def serial_reader(ser, out_q, stop, status):
    """Background thread: read lines and push parsed samples into the queue."""
    while not stop.is_set():
        try:
            raw = ser.readline()
        except (serial.SerialException, OSError) as exc:
            status["text"] = f"Disconnected ({exc})"
            return
        sample = parse_line(raw.decode("ascii", errors="ignore"))
        if sample is not None:
            out_q.put(sample)


def demo_reader(out_q, stop):
    """Background thread: fake sweep with a couple of objects."""
    objects = [(60, 80.0), (125, 140.0), (95, 170.0)]   # (angle, distance)
    angle, direction = 0, 2
    while not stop.is_set():
        dist = -1.0
        for obj_angle, obj_dist in objects:
            if abs(angle - obj_angle) <= 6:
                dist = obj_dist + 3 * math.sin(angle)
        out_q.put((angle, dist))
        angle += direction
        if angle >= 180 or angle <= 0:
            direction = -direction
        time.sleep(0.04)


# ---------------- Drawing helpers ----------------
def polar(cx, cy, radius, angle_deg):
    """Servo angle -> screen point. 90 = up, 0 = right, 180 = left."""
    a = math.radians(180 - angle_deg if FLIP else angle_deg)
    return cx + radius * math.cos(a), cy - radius * math.sin(a)


def scaled(color, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(c * k) for c in color)


def ring_step(max_cm):
    """Pick a 'nice' ring spacing so there are at most about 5 rings."""
    for step in (1, 2, 5, 10, 20, 25, 50, 100):
        if max_cm / step <= 5:
            return step
    return 100


def next_range(max_cm, direction):
    """Zoom step for +/- keys: 5 cm up to 50, 10 cm up to 100, then 50 cm."""
    edge = max_cm if direction < 0 else max_cm + 1   # zooming out from 50 -> 45, not 40
    step = 5 if edge <= 50 else (10 if edge <= 100 else 50)
    return max(RANGE_MIN_CM, min(RANGE_LIMIT_CM, max_cm + direction * step))


def draw_grid(screen, font, cx, cy, radius, max_cm):
    rect_for = lambda r: pygame.Rect(cx - r, cy - r, 2 * r, 2 * r)
    step = ring_step(max_cm)
    rings = [cm for cm in range(step, max_cm, step) if max_cm - cm > step * 0.3]
    rings.append(max_cm)                     # outer edge is always drawn and labelled
    for cm in rings:
        r = int(radius * cm / max_cm)
        pygame.draw.arc(screen, DIM_GREEN, rect_for(r), 0, math.pi, 2)
        label = font.render(f"{cm} cm", True, GREEN)
        screen.blit(label, (cx + 4, cy - r - 16))
    for ang in range(0, 181, 30):
        pygame.draw.line(screen, DIM_GREEN, (cx, cy), polar(cx, cy, radius, ang), 1)
        lx, ly = polar(cx, cy, radius + 22, ang)
        label = font.render(f"{ang}°", True, GREEN)
        screen.blit(label, label.get_rect(center=(lx, ly)))
    pygame.draw.line(screen, DIM_GREEN, (cx - radius, cy), (cx + radius, cy), 2)


def draw_panel(screen, font, lines):
    for i, text in enumerate(lines):
        screen.blit(font.render(text, True, GREEN), (16, 14 + i * 22))


# ---------------- Main program ----------------
def run(args):
    status = {"text": "Demo mode" if args.demo else ""}
    out_q = queue.Queue()
    stop = threading.Event()
    ser = None

    if args.demo:
        thread = threading.Thread(target=demo_reader, args=(out_q, stop), daemon=True)
    else:
        ports = list_all_ports()
        port = args.port or find_esp_port(ports)
        if port is None:
            sys.exit("No ESP32-like port found. Pass it explicitly: python sonar_pc.py COM5")
        try:
            ser = serial.Serial(port, BAUD, timeout=0.1)
        except (serial.SerialException, OSError) as exc:
            sys.exit(f"Cannot open {port}: {exc}\n"
                     "The port is probably busy - close Thonny (or any serial monitor) and retry.")
        status["text"] = f"Connected: {port}"
        thread = threading.Thread(target=serial_reader, args=(ser, out_q, stop, status),
                                  daemon=True)
    thread.start()

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sonar")
    font = pygame.font.SysFont("consolas", 18)
    clock = pygame.time.Clock()

    cx, cy = WIDTH // 2, HEIGHT - 50
    radius = min(cx - 70, cy - 50)
    max_cm = max(RANGE_MIN_CM, min(RANGE_LIMIT_CM, args.range))

    dots = {}                      # angle -> (distance, timestamp)
    trail = deque(maxlen=60)       # (angle, timestamp)
    cur_angle, cur_dist = 90, -1.0
    direction = 0
    sweep_samples = []             # (distance, angle) of the sweep in progress
    closest = None                 # closest object of the last full sweep

    running = True
    try:
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_c:
                        dots.clear()
                        closest = None
                    elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                        max_cm = next_range(max_cm, +1)
                    elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                        max_cm = next_range(max_cm, -1)

            now = time.time()
            while True:
                try:
                    angle, dist = out_q.get_nowait()
                except queue.Empty:
                    break
                step_dir = (angle > cur_angle) - (angle < cur_angle)
                if step_dir and direction and step_dir != direction:
                    # sweep turned around -> previous pass is complete
                    valid = [s for s in sweep_samples if s[0] <= max_cm]
                    closest = min(valid) if valid else None
                    sweep_samples = []
                if step_dir:
                    direction = step_dir
                cur_angle, cur_dist = angle, dist
                trail.append((angle, now))
                if 0 <= dist <= RANGE_LIMIT_CM:
                    dots[angle] = (dist, now)
                    sweep_samples.append((dist, angle))
                else:
                    dots.pop(angle, None)   # sweep passed here, nothing there now

            screen.fill(BLACK)
            draw_grid(screen, font, cx, cy, radius, max_cm)

            for ang, ts in trail:
                age = now - ts
                if age < TRAIL_S:
                    pygame.draw.line(screen, scaled(GREEN, 1 - age / TRAIL_S), (cx, cy),
                                     polar(cx, cy, radius, ang), 3)
            pygame.draw.line(screen, GREEN, (cx, cy), polar(cx, cy, radius, cur_angle), 3)

            for ang in list(dots):
                dist, _ts = dots[ang]
                if dist <= max_cm:           # dots beyond the range come back when zooming out
                    pos = polar(cx, cy, radius * dist / max_cm, ang)
                    pygame.draw.circle(screen, RED, pos, 6)

            dist_text = f"{cur_dist:.1f} cm" if cur_dist >= 0 else "--"
            closest_text = (f"{closest[1]}°, {closest[0]:.1f} cm" if closest else "--")
            draw_panel(screen, font, [
                f"Angle:    {cur_angle}°",
                f"Distance: {dist_text}",
                f"Closest (last sweep): {closest_text}",
                f"Range:    {max_cm} cm",
                f"Status:   {status['text']}",
            ])
            pygame.display.flip()
            clock.tick(FPS)
    finally:
        stop.set()
        if ser is not None:
            ser.close()
        pygame.quit()


def main():
    parser = argparse.ArgumentParser(description="ESP32 sonar radar display")
    parser.add_argument("port", nargs="?", help="serial port, e.g. COM5 (auto-detect if omitted)")
    parser.add_argument("--demo", action="store_true", help="fake data, no hardware")
    parser.add_argument("--range", type=int, default=MAX_RANGE_CM,
                        help=f"radar range in cm (default {MAX_RANGE_CM})")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
