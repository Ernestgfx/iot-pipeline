"""
mqtt_subscriber.py — Lab 2: MQTT Subscriber (Cloud Server)
Runs on: Laptop 1 (Cloud / Main Server)
Role: Subscribes to the MQTT topic and prints every message received
      from the broker — simulating a cloud application ingesting IoT data.
"""

import paho.mqtt.client as mqtt

# ── Configuration ──────────────────────────────────────────────────────────────
BROKER = "broker.emqx.io"           # Public MQTT broker
PORT   = 1883                        # Default unencrypted MQTT port
TOPIC  = "savonia/iot/temperature"   # Topic to subscribe to
# ───────────────────────────────────────────────────────────────────────────────

def on_connect(client, userdata, flags, rc):
    """Callback: triggered when client connects to the broker."""
    if rc == 0:
        print(f"[CLOUD] Connected to broker: {BROKER}")
        # Subscribe inside on_connect so it re-subscribes on reconnect
        client.subscribe(TOPIC)
        print(f"[CLOUD] Subscribed to topic: {TOPIC}")
        print(f"[CLOUD] Waiting for messages...\n")
    else:
        print(f"[CLOUD] Connection failed. Return code: {rc}")

def on_message(client, userdata, msg):
    """Callback: triggered every time a message arrives on the subscribed topic."""
    value = msg.payload.decode().strip()
    print(f"[CLOUD] Message received — Topic: {msg.topic}  |  Temperature: {value} °C")

def on_disconnect(client, userdata, rc):
    """Callback: triggered when the client disconnects."""
    if rc != 0:
        print("[CLOUD] Unexpected disconnection. Attempting to reconnect...")

def start_subscriber():
    client = mqtt.Client()

    # Assign callbacks
    client.on_connect    = on_connect
    client.on_message    = on_message
    client.on_disconnect = on_disconnect

    try:
        print(f"[CLOUD] Connecting to {BROKER}:{PORT}...")
        client.connect(BROKER, PORT, keepalive=60)

        # loop_forever() handles reconnection automatically
        client.loop_forever()

    except KeyboardInterrupt:
        print("\n[CLOUD] Subscriber stopped by user.")

    except Exception as e:
        print(f"[CLOUD] Error: {e}")

    finally:
        client.disconnect()
        print("[CLOUD] Disconnected from broker.")


if __name__ == "__main__":
    start_subscriber()
