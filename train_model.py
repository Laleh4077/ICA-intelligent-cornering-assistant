
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    roc_auc_score,
    roc_curve
)


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "ICA_dataset.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "ica_model.pkl"


# Load dataset
df = pd.read_csv(DATA_PATH)

print("========== ICA MODEL TRAINING ==========")
print("Dataset size:", len(df))


# Select input features
X = df[
    [
        "Speed",
        "Corner Radius",
        "Tire Width",
        "Vehicle",
        "Road Condition",
        "Tire Compound"
    ]
].copy()

# Add engineered feature
X["Lateral Acceleration Demand"] = (
    (X["Speed"] / 3.6) ** 2
) / X["Corner Radius"]


# Target
y = df["Target"]


# Feature groups
numerical_features = [
    "Speed",
    "Corner Radius",
    "Tire Width",
    "Lateral Acceleration Demand"
]

categorical_features = [
    "Vehicle",
    "Road Condition",
    "Tire Compound"
]


# Split dataset: 70% train, 15% validation, 15% test
X_train, X_temp, y_train, y_temp = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=42,
    stratify=y
)

X_validation, X_test, y_validation, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.50,
    random_state=42,
    stratify=y_temp
)


print("\nDATA SPLIT")
print("------------------------------")
print("Training:", len(X_train))
print("Validation:", len(X_validation))
print("Testing:", len(X_test))


# Preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), numerical_features),
        (
            "cat",
            OneHotEncoder(
                drop="first",
                handle_unknown="ignore"
            ),
            categorical_features
        )
    ]
)


# Build model pipeline
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "classifier",
            LogisticRegression(max_iter=2000)
        )
    ]
)


# Train model
model.fit(X_train, y_train)


# Validation evaluation
validation_predictions = model.predict(X_validation)
validation_probabilities = model.predict_proba(X_validation)[:, 1]

print("\nVALIDATION RESULTS")
print("------------------------------")

print(
    "Accuracy:",
    f"{accuracy_score(y_validation, validation_predictions) * 100:.2f}%"
)

print("Confusion Matrix:")
print(confusion_matrix(y_validation, validation_predictions))

print("\nClassification Report:")
print(
    classification_report(
        y_validation,
        validation_predictions
    )
)

print(
    "ROC-AUC:",
    f"{roc_auc_score(y_validation, validation_probabilities):.4f}"
)


# Test evaluation
test_predictions = model.predict(X_test)
test_probabilities = model.predict_proba(X_test)[:, 1]

print("\nTEST RESULTS")
print("------------------------------")

print(
    "Accuracy:",
    f"{accuracy_score(y_test, test_predictions) * 100:.2f}%"
)

print("Confusion Matrix:")
print(confusion_matrix(y_test, test_predictions))

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        test_predictions
    )
)

print(
    "ROC-AUC:",
    f"{roc_auc_score(y_test, test_probabilities):.4f}"
)


# Feature coefficients
classifier = model.named_steps["classifier"]
feature_names = model.named_steps[
    "preprocessor"
].get_feature_names_out()

print("\nFEATURE COEFFICIENTS")
print("------------------------------")

for name, coefficient in zip(
    feature_names,
    classifier.coef_[0]
):
    print(f"{name}: {coefficient:.4f}")


# Plot ROC curve
false_positive_rate, true_positive_rate, thresholds = roc_curve(
    y_test,
    test_probabilities
)

plt.figure(figsize=(8, 6))

plt.plot(
    false_positive_rate,
    true_positive_rate,
    label="ICA Logistic Regression"
)

plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Random Classifier"
)

plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ICA Model - ROC Curve")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.show()


# Save model
MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully:")
print(MODEL_PATH)

print("\n========== TRAINING COMPLETED ==========")
