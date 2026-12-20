import csv
import random

FILE_NAME = "neurovoice_demo_dataset.csv"

commands = ["YES", "NO", "WATER", "HELP"]

# Demonstration-only feature ranges
feature_ranges = {
    "YES": (10, 20),
    "NO": (25, 35),
    "WATER": (40, 50),
    "HELP": (55, 65)
}

with open(FILE_NAME, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "RMS",
        "MAV",
        "WL",
        "Command",
        "Signal_Type"
    ])

    for command in commands:

        for i in range(50):

            base = random.uniform(
                *feature_ranges[command]
            )

            rms = base
            mav = base * 0.7
            wl = base * 2.5

            writer.writerow([
                round(rms, 2),
                round(mav, 2),
                round(wl, 2),
                command,
                "SIMULATED_DEMO"
            ])

print("NEUROVOICE DEMO DATASET CREATED")
print("Commands: YES, NO, WATER, HELP")
print("Total records: 200")
print("File:", FILE_NAME)
print("NOTE: These are synthetic demonstration values.")