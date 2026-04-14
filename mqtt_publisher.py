"""
mqtt_publisher.py — Lab 2: MQTT Publisher
Runs on: Laptop 2 (Edge Device)
Role: Simulates the edge device independently publishing temperature
      readings directly to the MQTT broker (standalone test, no socket).
"""

import paho.mqtt.client as mqtt
import random
import time

# ── Configuration ──────────────────────────────────────────────────────────────
BROKER   = "broker.emqx.io"          # Public MQTT broker
PORT     = 1883                       # Default unencrypted MQTT port
TOPIC    = "savonia/iot/temperature"  # MQTT topic for this pipeline
INTERVAL = 5                          # Seconds between each publish
# ───────────────────────────────────────────────────────────────────────────────

def on_connect(client, userdata, flags, rc):
    """Callback: triggered when the client connects to the broker."""
    if rc == 0:
        print(f"[MQTT-PUB] Connected to broker: {BROKER}")
    else:
        print(f"[MQTT-PUB] Connection failed. Return code: {rc}")

def start_publisher():
    client = mqtt.Client()
    client.on_connect = on_connect

    try:
        print(f"[MQTT-PUB] Connecting to {BROKER}:{PORT}...")
        client.connect(BROKER, PORT, keepalive=60)

        # Start the network loop in background thread
        client.loop_start()
        time.sleep(1)  # Allow time for connection to establish

        print(f"[MQTT-PUB] Publishing to topic: {TOPIC}\n")

        while True:
            # Simulate a temperature reading
            temperature = round(random.uniform(20.0, 35.0), 2)
            payload = str(temperature)

            result = client.publish(TOPIC, payload)

            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                print(f"[MQTT-PUB] Published: {temperature} °C  → topic: {TOPIC}")
            else:
                print(f"[MQTT-PUB] Publish failed. Code: {result.rc}")

            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("\n[MQTT-PUB] Stopped by user.")

    except Exception as e:
        print(f"[MQTT-PUB] Error: {e}")

    finally:
        client.loop_stop()
        client.disconnect()
        print("[MQTT-PUB] Disconnected from broker.")


if __name__ == "__main__":
    start_publisher()
