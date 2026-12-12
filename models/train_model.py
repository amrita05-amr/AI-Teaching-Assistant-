
import pandas as pd
import pickle
import os


from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Load dataset
data = pd.read_csv("dataset/student_data.csv")

# Create performance categories
def categorize_performance(grade):
    if grade < 10:
        return "Weak"
    elif grade < 13:
        return "Average"
    elif grade < 17:
        return "Good"
    else:
        return "Excellent"

data["Performance"] = data["G3"].apply(categorize_performance)

# Select input features
X = data[["studytime", "absences", "G1", "G2"]]

# Target variable
y = data["Performance"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# Train Random Forest model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Test model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("Model Training Completed!")
print("Accuracy:", accuracy)
print(classification_report(y_test, predictions))

# Save model
os.makedirs("models", exist_ok=True)

with open("models/model.pkl", "wb") as file:
    pickle.dump(model, file)

print("Model saved successfully!")
