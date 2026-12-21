"""
Virtual vehicle for the IoT Vehicle Tracking & Theft Prevention project.
Replaces ESP32 + NEO-6M GPS + relay + buzzer with software.

Publishes : veh/<id>/data    {"lat","lon","speed","sats","relay","buzzer"}
            veh/<id>/status  text messages (retained)
Subscribes: veh/<id>/control "LOCK" | "UNLOCK"

Run:  pip install "paho-mqtt>=2.0"
      python vehicle_simulator.py --scenario normal
      python vehicle_simulator.py --scenario theft
"""
import argparse
import json
import math
import random
import time

import paho.mqtt.client as mqtt

BASE = (12.9716, 77.5946)  # parked location (same base as the project document)
ROUTE = [
    (12.9716, 77.5946),
    (12.9740, 77.5946),
    (12.9740, 77.5990),
    (12.9760, 77.6020),
    (12.9716, 77.6020),
    (12.9716, 77.5946),
]
SAFE_LOCK_SPEED = 5.0  # km/h: refuse LOCK above this speed (safety)


def haversine_m(a, b):
    r = 6371000.0
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp = p2 - p1
    dl = math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


class VirtualVehicle:
    def __init__(self, args):
        self.a = args
        self.pos = BASE
        self.wp = 1
        self.speed = 0.0
        self.locked = args.scenario == "theft"  # theft demo starts locked
        self.buzzer = False
        self.t0 = time.time()
        self.t_data = f"veh/{args.id}/data"
        self.t_status = f"veh/{args.id}/status"
        self.t_ctrl = f"veh/{args.id}/control"
        self.c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, f"sim-{args.id}")
        self.c.on_connect = self.on_connect
        self.c.on_message = self.on_message
        if args.user:
            self.c.username_pw_set(args.user, args.password)

    # ---- MQTT callbacks -------------------------------------------------
    def on_connect(self, client, userdata, flags, reason_code, properties):
        print("Connected to broker:", reason_code)
        client.subscribe(self.t_ctrl)
        self.status("Engine Locked" if self.locked else "Engine Unlocked")

    def on_message(self, client, userdata, msg):
        cmd = msg.payload.decode().strip().upper()
        print("Command received:", cmd)
        if cmd == "LOCK":
            if self.speed > SAFE_LOCK_SPEED:
                self.status("LOCK refused: vehicle is moving")
            else:
                self.locked = True
                self.status("Engine Locked")
        elif cmd == "UNLOCK":
            self.locked = False
            self.buzzer = False
            self.status("Engine Unlocked")

    def status(self, text):
        print("STATUS:", text)
        self.c.publish(self.t_status, text, retain=True)

    # ---- Simulation -----------------------------------------------------
    def target_speed(self, elapsed):
        if self.a.scenario == "normal":
            if elapsed < 10:
                return 0.0
            return 0.0 if self.locked else 30.0  # relay cuts the engine
        # theft: vehicle is towed/pushed while locked after 15 s
        return 12.0 if elapsed > 15 else 0.0

    def step(self, dt):
        elapsed = (time.time() - self.t0)
        self.speed = self.target_speed(elapsed)
        step_m = self.speed / 3.6 * dt * self.a.speedup
        while step_m > 0:
            target = ROUTE[self.wp]
            d = haversine_m(self.pos, target)
            if d <= step_m:
                self.pos = target
                step_m -= d
                self.wp = (self.wp + 1) % len(ROUTE)
            else:
                f = step_m / d
                self.pos = (
                    self.pos[0] + (target[0] - self.pos[0]) * f,
                    self.pos[1] + (target[1] - self.pos[1]) * f,
                )
                step_m = 0
        was = self.buzzer
        self.buzzer = self.locked and self.speed > SAFE_LOCK_SPEED
        if self.buzzer and not was:
            self.status("THEFT ALERT: movement while engine locked")

    def publish(self):
        jitter = lambda: random.uniform(-0.000008, 0.000008)  # ~1 m GPS noise
        spd = max(0.0, self.speed + random.uniform(-0.4, 0.4)) if self.speed else 0.0
        payload = {
            "lat": round(self.pos[0] + jitter(), 6),
            "lon": round(self.pos[1] + jitter(), 6),
            "speed": round(spd, 2),
            "sats": random.randint(7, 10),
            "relay": 0 if self.locked else 1,
            "buzzer": int(self.buzzer),
        }
        self.c.publish(self.t_data, json.dumps(payload))
        print("DATA:", payload)

    def run(self):
        self.c.connect(self.a.host, self.a.port, 60)
        self.c.loop_start()
        try:
            while True:
                self.step(1.0)
                self.publish()
                time.sleep(1.0)
        except KeyboardInterrupt:
            print("Stopped.")
        finally:
            self.c.loop_stop()
            self.c.disconnect()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=1883)
    p.add_argument("--id", default="node1")
    p.add_argument("--user")
    p.add_argument("--password")
    p.add_argument("--scenario", choices=["normal", "theft"], default="normal")
    p.add_argument("--speedup", type=float, default=1.0, help="time multiplier for movement")
    VirtualVehicle(p.parse_args()).run()
