"""
socket_server.py — Lab 1: Edge Device Socket Server
Runs on: Laptop 2 (Edge Device)
Role: Listens for incoming sensor data sent over TCP socket from Laptop 1.
"""

import socket

# ── Configuration ──────────────────────────────────────────────────────────────
HOST = "0.0.0.0"   # Listen on all available network interfaces
PORT = 5000        # Must match the port used in socket_sensor.py
BUFFER = 1024      # Max bytes to read per message
# ───────────────────────────────────────────────────────────────────────────────

def start_server():
    # Create a TCP/IP socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Allows reuse of the port immediately after the program exits
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server.bind((HOST, PORT))
        server.listen(1)  # Allow 1 queued connection
        print(f"[EDGE] Socket server started. Listening on port {PORT}...")
        print(f"[EDGE] Waiting for sensor connection...\n")

        # Block here until a sensor connects
        conn, addr = server.accept()
        print(f"[EDGE] Sensor connected from: {addr[0]}:{addr[1]}\n")

        while True:
            # Wait for data from the sensor
            data = conn.recv(BUFFER)

            if not data:
                # Empty data means the sensor disconnected
                print("[EDGE] Sensor disconnected.")
                break

            value = data.decode().strip()
            print(f"[EDGE] Sensor data received: {value} °C")

    except KeyboardInterrupt:
        print("\n[EDGE] Server stopped by user.")

    except Exception as e:
        print(f"[EDGE] Error: {e}")

    finally:
        server.close()
        print("[EDGE] Socket closed.")


if __name__ == "__main__":
    start_server()
