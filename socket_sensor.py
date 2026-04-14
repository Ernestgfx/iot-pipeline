"""
socket_sensor.py — Lab 1: Sensor Client
Runs on: Laptop 1 (Sensor Node)
Role: Simulates a temperature sensor. Sends random temperature readings
      every 5 seconds to the edge device via TCP socket.
"""

import socket
import random
import time

# ── Configuration ──────────────────────────────────────────────────────────────
SERVER_IP = "192.168.1.195"   # IP address of Laptop 2 (Edge Device)
PORT      = 5000              # Must match the port in socket_server.py
INTERVAL  = 5                 # Seconds between each sensor reading
# ───────────────────────────────────────────────────────────────────────────────

def start_sensor():
    # Create a TCP/IP socket
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        print(f"[SENSOR] Connecting to edge device at {SERVER_IP}:{PORT}...")
        client.connect((SERVER_IP, PORT))
        print(f"[SENSOR] Connected to edge device.\n")

        while True:
            # Simulate a temperature reading between 20.00 and 35.00 °C
            temperature = round(random.uniform(20.0, 35.0), 2)
            message = str(temperature)

            # Send the value as encoded bytes
            client.send(message.encode())
            print(f"[SENSOR] Value sent: {temperature} °C")

            time.sleep(INTERVAL)

    except ConnectionRefusedError:
        print(f"[SENSOR] Connection refused. Make sure socket_server.py is running on {SERVER_IP}.")

    except KeyboardInterrupt:
        print("\n[SENSOR] Stopped by user.")

    except Exception as e:
        print(f"[SENSOR] Error: {e}")

    finally:
        client.close()
        print("[SENSOR] Socket closed.")


if __name__ == "__main__":
    start_sensor()
