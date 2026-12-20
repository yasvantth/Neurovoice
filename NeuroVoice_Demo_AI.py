import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

# Load demonstration dataset
data = pd.read_csv("neurovoice_demo_dataset.csv")

# Select features and labels
X = data[["RMS", "MAV", "WL"]]
y = data["Command"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create demonstration model
model = make_pipeline(
    StandardScaler(),
    RandomForestClassifier(
        n_estimators=100,
        random_state=42
    )
)

# Train model
model.fit(X_train, y_train)

# Test model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nNEUROVOICE AI DEMONSTRATION")
print("---------------------------")

print("Commands:", list(model.classes_) if hasattr(model, "classes_") else list(model[-1].classes_))
print("Test accuracy:", round(accuracy * 100, 2), "%")

print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Save model
import joblib

joblib.dump(model, "neurovoice_demo_model.pkl")

print("Model saved successfully!")
print("File: neurovoice_demo_model.pkl")
print("\nNOTE: This model uses synthetic data only.")