import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

FILE_NAME = "neurovoice_dataset.csv"

# Load dataset
data = pd.read_csv(FILE_NAME)

# Keep only genuine labelled recordings
data = data[data["Signal_Type"] == "REAL"]

if len(data) < 20:
    print("Not enough real labelled recordings.")
    print("Collect genuine EMG samples before training.")
    raise SystemExit

# Input features
X = data[["RMS", "MAV", "WL"]]

# Expected command labels
y = data["Command"]

if y.nunique() < 2:
    print("At least two different command classes are needed.")
    raise SystemExit

# Split training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create AI model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train
model.fit(X_train, y_train)

# Test
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nNEUROVOICE AI TRAINING COMPLETE")
print("Test accuracy:", round(accuracy * 100, 2), "%")