"""
Quick test script — simulates multiple devices sending UDP commands.
Usage: python send_test.py
"""
import socket
import time
import random
import sys

HOST = "127.0.0.1"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 9000

DEVICES = ["sensor-01", "sensor-02", "gateway-A", "controller-X", "cam-roof"]
COMMANDS = [
    "PING", "STATUS_OK", "TEMP:23.5", "MOTION_DETECTED",
    "DOOR_OPEN", "LIGHT_ON", "LIGHT_OFF", "BATTERY:87%",
    "ERROR:timeout", "REBOOT", "HEARTBEAT", "ALARM:fire",
]

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
print(f"Sending test UDP packets to {HOST}:{PORT}  (Ctrl+C to stop)")

try:
    while True:
        device = random.choice(DEVICES)
        command = random.choice(COMMANDS)
        msg = f"{device}:{command}".encode()
        sock.sendto(msg, (HOST, PORT))
        print(f"  → {device}: {command}")
        time.sleep(random.uniform(0.3, 1.2))
except KeyboardInterrupt:
    print("\nDone.")
finally:
    sock.close()
