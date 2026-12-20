from flask import Flask, jsonify, send_from_directory, request
import serial
import threading
import time
import os
import joblib
from scipy import signal

app = Flask(__name__)

# FILE LOCATION
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ESP32 SETTINGS
SERIAL_PORT = "COM5"
BAUD_RATE = 115200

# DEMONSTRATION SAMPLING SETTINGS
FS = 200

# LOAD AI MODEL
MODEL_PATH = os.path.join(
    BASE_DIR,
    "neurovoice_demo_model.pkl"
)

ai_model = joblib.load(MODEL_PATH)

print("NEUROVOICE DEMO AI MODEL LOADED!")

# SIGNAL FILTERS
sos = signal.butter(
    4,
    [20, 80],
    btype="bandpass",
    fs=FS,
    output="sos"
)

b_notch, a_notch = signal.iirnotch(
    50,
    30,
    fs=FS
)

notch_state = signal.lfilter_zi(
    b_notch, a_notch
) * 0

band_state = signal.sosfilt_zi(sos) * 0

# LATEST ESP32 DATA
latest_data = {
    "signal_type": "WAITING",
    "timestamp": 0,
    "value": 0,
    "filtered_value": 0
}


# READ ESP32 DATA
def read_esp32():

    global latest_data
    global notch_state, band_state

    try:

        esp32 = serial.Serial(
            SERIAL_PORT,
            BAUD_RATE,
            timeout=1
        )

        time.sleep(2)

        print("ESP32 Connected!")

        while True:

            line = esp32.readline().decode(
                "utf-8",
                errors="ignore"
            ).strip()

            parts = line.split(",")

            if len(parts) == 3 and parts[0] == "SIM":

                try:

                    timestamp = int(parts[1])
                    raw_value = float(parts[2])

                    # NOTCH FILTER
                    notch_output, notch_state = signal.lfilter(
                        b_notch,
                        a_notch,
                        [raw_value],
                        zi=notch_state
                    )

                    # BANDPASS FILTER
                    filtered_output, band_state = signal.sosfilt(
                        sos,
                        notch_output,
                        zi=band_state
                    )

                    latest_data = {
                        "signal_type": "SIMULATED",
                        "timestamp": timestamp,
                        "value": raw_value,
                        "filtered_value": float(
                            filtered_output[0]
                        )
                    }

                except ValueError:
                    pass

    except Exception as error:

        print("Serial connection error:", error)


# WEBSITE HOME
@app.route("/")
def home():

    return send_from_directory(
        BASE_DIR,
        "index.html"
    )


# WEBSITE FILES
@app.route("/<path:filename>")
def website_files(filename):

    return send_from_directory(
        BASE_DIR,
        filename
    )


# LIVE DATA API
@app.route("/data")
def get_data():

    return jsonify(latest_data)


# AI PREDICTION API
@app.route("/predict", methods=["POST"])
def predict_command():

    try:

        data = request.get_json()

        rms = float(data["rms"])
        mav = float(data["mav"])
        wl = float(data["wl"])

        features = [[rms, mav, wl]]

        prediction = ai_model.predict(features)[0]

        return jsonify({

            "prediction": str(prediction),

            "source": "SIMULATED DEMO MODEL"

        })

    except Exception as error:

        return jsonify({

            "error": str(error)

        }), 400


# START SERVER
if __name__ == "__main__":

    threading.Thread(
        target=read_esp32,
        daemon=True
    ).start()

    print("NEUROVOICE SERVER STARTING...")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )