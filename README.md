# IoT Communication Pipeline — Socket & MQTT

A complete IoT data pipeline built with Python, demonstrating how a sensor node
communicates with an edge device over TCP sockets, and how the edge device
forwards that data to a cloud server using MQTT messaging.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         LAB 3 FULL PIPELINE                 │
│                                                             │
│   ┌──────────────────────┐                                  │
│   │  LAPTOP 1 (Sensor)   │                                  │
│   │  IP: auto-assigned   │                                  │
│   │  Script: socket_     │                                  │
│   │          sensor.py   │                                  │
│   └──────────┬───────────┘                                  │
│              │                                              │
│              │  TCP Socket (Port 5000)                      │
│              │  Raw temperature string                      │
│              ▼                                              │
│   ┌──────────────────────┐                                  │
│   │  LAPTOP 2 (Edge)     │                                  │
│   │  IP: 192.168.1.195   │                                  │
│   │  Script: edge_       │                                  │
│   │          device.py   │                                  │
│   └──────────┬───────────┘                                  │
│              │                                              │
│              │  MQTT Publish                                │
│              │  broker.emqx.io:1883                         │
│              │  topic: savonia/iot/temperature              │
│              ▼                                              │
│   ┌──────────────────────┐                                  │
│   │  MQTT Broker         │                                  │
│   │  broker.emqx.io      │                                  │
│   └──────────┬───────────┘                                  │
│              │                                              │
│              │  MQTT Subscribe                              │
│              ▼                                              │
│   ┌──────────────────────┐                                  │
│   │  LAPTOP 1 (Cloud)    │                                  │
│   │  Script: mqtt_       │                                  │
│   │          subscriber.py│                                 │
│   └──────────────────────┘                                  │
└─────────────────────────────────────────────────────────────┘
```

---

## Network Details

| Device              | Role                       | IP Address     |
|---------------------|----------------------------|----------------|
| Laptop 1            | Sensor Node + Cloud Server | (DHCP assigned)|
| Laptop 2            | Edge Device                | 192.168.1.195  |

| Parameter    | Value                        |
|--------------|------------------------------|
| MQTT Broker  | broker.emqx.io               |
| MQTT Port    | 1883                         |
| MQTT Topic   | savonia/iot/temperature      |
| Socket Port  | 5000                         |

---

## Prerequisites

Install the MQTT library on both laptops:

```bash
pip install paho-mqtt
```

---

## Lab 1 — Socket Communication

### Goal
Send simulated temperature data from Laptop 1 (sensor) to Laptop 2 (edge device) over a raw TCP socket.

### Step 1 — Run the server on Laptop 2

Open a terminal on **Laptop 2** and run:

```bash
python socket_server.py
```

Expected output:
```
[EDGE] Socket server started. Listening on port 5000...
[EDGE] Waiting for sensor connection...
```

### Step 2 — Run the sensor on Laptop 1

Open a terminal on **Laptop 1** and run:

```bash
python socket_sensor.py
```

Expected output on **Laptop 1**:
```
[SENSOR] Connecting to edge device at 192.168.1.195:5000...
[SENSOR] Connected to edge device.

[SENSOR] Value sent: 27.43 °C
[SENSOR] Value sent: 31.05 °C
[SENSOR] Value sent: 22.87 °C
```

Expected output on **Laptop 2**:
```
[EDGE] Sensor connected from: 192.168.x.x:XXXXX

[EDGE] Sensor data received: 27.43 °C
[EDGE] Sensor data received: 31.05 °C
[EDGE] Sensor data received: 22.87 °C
```

> 📸 **Screenshot**: Take a screenshot showing both terminals side-by-side with data flowing.

---

## Lab 2 — MQTT Messaging

### Goal
Test standalone MQTT publish/subscribe between Laptop 2 (publisher) and Laptop 1 (subscriber) via the public broker.

### Step 1 — Start the subscriber on Laptop 1

```bash
python mqtt_subscriber.py
```

Expected output:
```
[CLOUD] Connecting to broker.emqx.io:1883...
[CLOUD] Connected to broker: broker.emqx.io
[CLOUD] Subscribed to topic: savonia/iot/temperature
[CLOUD] Waiting for messages...
```

### Step 2 — Start the publisher on Laptop 2

```bash
python mqtt_publisher.py
```

Expected output on **Laptop 2**:
```
[MQTT-PUB] Connecting to broker.emqx.io:1883...
[MQTT-PUB] Connected to broker: broker.emqx.io
[MQTT-PUB] Publishing to topic: savonia/iot/temperature

[MQTT-PUB] Published: 24.11 °C  → topic: savonia/iot/temperature
[MQTT-PUB] Published: 29.73 °C  → topic: savonia/iot/temperature
```

Expected output on **Laptop 1**:
```
[CLOUD] Message received — Topic: savonia/iot/temperature  |  Temperature: 24.11 °C
[CLOUD] Message received — Topic: savonia/iot/temperature  |  Temperature: 29.73 °C
```

> 📸 **Screenshot**: Take a screenshot showing both terminals with MQTT messages flowing.

---

## Lab 3 — Full IoT Pipeline (Integration)

### Goal
Connect all three parts: Sensor → Edge Device (socket) → MQTT Broker → Cloud Subscriber.

### Step 1 — Start the subscriber on Laptop 1

```bash
python mqtt_subscriber.py
```

### Step 2 — Start the edge device on Laptop 2

```bash
python edge_device.py
```

Expected output on **Laptop 2**:
```
[EDGE] Connecting to MQTT broker broker.emqx.io:1883...
[EDGE] MQTT connected to broker: broker.emqx.io
[EDGE] Socket server listening on port 5000...
[EDGE] Waiting for sensor connection...
```

### Step 3 — Start the sensor on Laptop 1

```bash
python socket_sensor.py
```

Expected output on **Laptop 2** after sensor connects:
```
[EDGE] Sensor connected from: 192.168.x.x:XXXXX

[EDGE] Received from sensor:  25.62 °C
[EDGE] Forwarded to MQTT:     25.62 °C  → savonia/iot/temperature

[EDGE] Received from sensor:  30.17 °C
[EDGE] Forwarded to MQTT:     30.17 °C  → savonia/iot/temperature
```

Expected output on **Laptop 1** (subscriber window):
```
[CLOUD] Message received — Topic: savonia/iot/temperature  |  Temperature: 25.62 °C
[CLOUD] Message received — Topic: savonia/iot/temperature  |  Temperature: 30.17 °C
```

> 📸 **Screenshot**: Take a screenshot showing all three terminals (sensor, edge device, cloud subscriber) simultaneously with live data flowing end-to-end.

---

## File Overview

| File                  | Runs On  | Purpose                                      |
|-----------------------|----------|----------------------------------------------|
| `socket_server.py`    | Laptop 2 | Lab 1 — Receives socket data from sensor     |
| `socket_sensor.py`    | Laptop 1 | Lab 1 — Sends temperature data via socket    |
| `mqtt_publisher.py`   | Laptop 2 | Lab 2 — Publishes temperature via MQTT       |
| `mqtt_subscriber.py`  | Laptop 1 | Lab 2 & 3 — Receives MQTT messages           |
| `edge_device.py`      | Laptop 2 | Lab 3 — Bridges socket input to MQTT output  |

---

## Troubleshooting

| Problem                              | Fix                                                                 |
|--------------------------------------|---------------------------------------------------------------------|
| `Connection refused` on sensor       | Make sure `socket_server.py` or `edge_device.py` is running first  |
| No MQTT messages received            | Confirm both devices use the same topic string exactly             |
| `pip install` fails                  | Run as administrator or add `--user` flag                          |
| Firewall blocking port 5000          | Allow port 5000 in Windows Defender Firewall for private networks  |
