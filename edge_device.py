"""
edge_device.py — Lab 3: Full IoT Pipeline (Edge Device)
Runs on: Laptop 2 (Edge Device)
Role: Bridges the socket layer and the MQTT layer.
      1. Starts a TCP socket server and waits for the sensor (Laptop 1).
      2. Every temperature value received over the socket is immediately
         forwarded (published) to the MQTT broker.

Data flow handled by this file:
    Sensor (Laptop 1) ──socket──► Edge Device (Laptop 2) ──MQTT──► Cloud (Laptop 1)
"""

import socket
import paho.mqtt.client as mqtt

# ── Configuration ──────────────────────────────────────────────────────────────
HOST   = "0.0.0.0"                   # Listen on all interfaces
PORT   = 5000                         # TCP port for incoming sensor connection
BUFFER = 1024                         # Max bytes to read per socket message

BROKER = "broker.emqx.io"            # Public MQTT broker
MQTT_PORT = 1883                      # Default MQTT port
TOPIC  = "savonia/iot/temperature"    # MQTT topic to publish data to
# ───────────────────────────────────────────────────────────────────────────────

# ── MQTT Callbacks ─────────────────────────────────────────────────────────────

def on_mqtt_connect(client, userdata, flags, rc):
    """Triggered when MQTT client connects to the broker."""
    if rc == 0:
        print(f"[EDGE] MQTT connected to broker: {BROKER}")
    else:
        print(f"[EDGE] MQTT connection failed. Return code: {rc}")

def on_mqtt_publish(client, userdata, mid):
    """Triggered after a message is successfully published."""
    pass  # Optional: log publish confirmations here if needed

# ───────────────────────────────────────────────────────────────────────────────

def start_edge():
    # ── Step 1: Set up and connect the MQTT client ──────────────────────────
    mqtt_client = mqtt.Client()
    mqtt_client.on_connect = on_mqtt_connect
    mqtt_client.on_publish  = on_mqtt_publish

    try:
        print(f"[EDGE] Connecting to MQTT broker {BROKER}:{MQTT_PORT}...")
        mqtt_client.connect(BROKER, MQTT_PORT, keepalive=60)
        mqtt_client.loop_start()  # Run MQTT in background thread

        # Give the MQTT connection a moment to establish
        import time
        time.sleep(1)

    except Exception as e:
        print(f"[EDGE] Failed to connect to MQTT broker: {e}")
        return

    # ── Step 2: Set up the TCP socket server ────────────────────────────────
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server.bind((HOST, PORT))
        server.listen(1)
        print(f"[EDGE] Socket server listening on port {PORT}...")
        print(f"[EDGE] Waiting for sensor connection...\n")

        # Block until the sensor connects
        conn, addr = server.accept()
        print(f"[EDGE] Sensor connected from: {addr[0]}:{addr[1]}\n")

        # ── Step 3: Receive data and forward to MQTT ─────────────────────
        while True:
            data = conn.recv(BUFFER)

            if not data:
                # Sensor closed the connection
                print("[EDGE] Sensor disconnected.")
                break

            value = data.decode().strip()
            print(f"[EDGE] Received from sensor:  {value} °C")

            # Publish the same value to the MQTT broker
            result = mqtt_client.publish(TOPIC, value)

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                print(f"[EDGE] Forwarded to MQTT:      {value} °C  → {TOPIC}\n")
            else:
                print(f"[EDGE] MQTT publish failed. Code: {result.rc}\n")

    except KeyboardInterrupt:
        print("\n[EDGE] Edge device stopped by user.")

    except Exception as e:
        print(f"[EDGE] Error: {e}")

    finally:
        conn.close() if 'conn' in dir() else None
        server.close()
        mqtt_client.loop_stop()
        mqtt_client.disconnect()
        print("[EDGE] Shutdown complete.")


if __name__ == "__main__":
    start_edge()
