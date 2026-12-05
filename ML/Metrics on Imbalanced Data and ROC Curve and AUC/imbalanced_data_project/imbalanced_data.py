
# ==========================================================
# TASK 1: METRICS ON IMBALANCED DATA
# ==========================================================

# STEP 1: IMPORT LIBRARIES

import numpy as np

from sklearn.datasets import make_classification

from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ==========================================================
# STEP 2: CREATE IMBALANCED DATASET
# ==========================================================

X, y = make_classification(
    n_samples=1000,
    n_features=10,
    n_classes=2,
    weights=[0.95, 0.05],
    random_state=42
)

print("\n========== DATASET INFORMATION ==========")

print("Features shape:", X.shape)
print("Target shape:", y.shape)
print("Class distribution:", np.bincount(y))


# ==========================================================
# STEP 3: MAJORITY CLASS PREDICTION
# ==========================================================

# Always predict majority class (0)

y_pred_majority = np.zeros(len(y))

# Calculate metrics

accuracy = accuracy_score(y, y_pred_majority)

precision = precision_score(
    y, y_pred_majority, zero_division=0
)

recall = recall_score(
    y, y_pred_majority, zero_division=0
)

f1 = f1_score(
    y, y_pred_majority, zero_division=0
)

print("\n========== MAJORITY CLASS MODEL ==========")

print("Accuracy :", accuracy)
print("Precision:", precision)
print("Recall   :", recall)
print("F1 Score :", f1)


# ==========================================================
# STEP 4: LOGISTIC REGRESSION
# ==========================================================

model = LogisticRegression(random_state=42)

# Train model

model.fit(X, y)

# Make predictions

y_pred = model.predict(X)

print("\n========== LOGISTIC REGRESSION REPORT ==========")

print(classification_report(y, y_pred))


# ==========================================================
# STEP 5: CONFUSION MATRIX
# ==========================================================

cm = confusion_matrix(y, y_pred)

print("\n========== CONFUSION MATRIX ==========")

print(cm)

# Extract TN, FP, FN, TP

tn, fp, fn, tp = cm.ravel()

print("\n========== CONFUSION MATRIX VALUES ==========")

print("True Negative (TN):", tn)
print("False Positive (FP):", fp)
print("False Negative (FN):", fn)
print("True Positive (TP):", tp)


# ==========================================================
# STEP 6: LOGISTIC REGRESSION WITH CLASS_WEIGHT BALANCED
# ==========================================================

balanced_model = LogisticRegression(
    class_weight='balanced',
    random_state=42
)

# Train balanced model

balanced_model.fit(X, y)

# Make predictions

y_pred_balanced = balanced_model.predict(X)

print("\n========== BALANCED LOGISTIC REGRESSION REPORT ==========")

print(classification_report(y, y_pred_balanced))


# ==========================================================
# STEP 7: BALANCED CONFUSION MATRIX
# ==========================================================

cm_balanced = confusion_matrix(y, y_pred_balanced)

print("\n========== BALANCED CONFUSION MATRIX ==========")

print(cm_balanced)

# Extract values

tn, fp, fn, tp = cm_balanced.ravel()

print("\n========== BALANCED CONFUSION MATRIX VALUES ==========")

print("True Negative (TN):", tn)
print("False Positive (FP):", fp)
print("False Negative (FN):", fn)
print("True Positive (TP):", tp)


# ==========================================================
# STEP 8: COMPARE RECALL AND F1 SCORE
# ==========================================================

normal_recall = recall_score(y, y_pred)

normal_f1 = f1_score(y, y_pred)

balanced_recall = recall_score(y, y_pred_balanced)

balanced_f1 = f1_score(y, y_pred_balanced)

print("\n========== MODEL COMPARISON ==========")

print("Normal Logistic Regression:")
print("Recall:", normal_recall)
print("F1 Score:", normal_f1)

print("\nBalanced Logistic Regression:")
print("Recall:", balanced_recall)
print("F1 Score:", balanced_f1)
