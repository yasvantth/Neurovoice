from flask import Flask, jsonify, send_from_directory
import serial
import threading
import time
import os

app = Flask(__name__)

SERIAL_PORT = "COM5"
BAUD_RATE = 115200

latest_data = {
    "signal_type": "WAITING",
    "timestamp": 0,
    "value": 0
}

def read_esp32():
    global latest_data

    try:
        esp32 = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)

        print("ESP32 Connected!")

        while True:
            line = esp32.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            parts = line.split(",")

            if len(parts) == 3 and parts[0] == "SIM":
                try:
                    latest_data = {
                        "signal_type": "SIMULATED",
                        "timestamp": int(parts[1]),
                        "value": int(parts[2])
                    }
                except ValueError:
                    pass

    except Exception as error:
        print("Serial connection error:", error)


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/<path:filename>")
def website_files(filename):
    return send_from_directory(".", filename)


@app.route("/data")
def get_data():
    return jsonify(latest_data)


if __name__ == "__main__":
    threading.Thread(
        target=read_esp32,
        daemon=True
    ).start()

    print("NEUROVOICE server starting...")
    app.run(host="127.0.0.1", port=5000, debug=False)