
# =====================================================
# TASK 2: ROC CURVE AND AUC
# =====================================================

import numpy as np
import matplotlib.pyplot as plt

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    roc_curve,
    roc_auc_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    f1_score
)

from xgboost import XGBClassifier


# =====================================================
# STEP 1: CREATE IMBALANCED DATASET
# =====================================================

X, y = make_classification(
    n_samples=2000,
    n_features=10,
    n_informative=5,
    n_redundant=2,
    n_classes=2,
    weights=[0.95, 0.05],
    random_state=42
)

print("========== DATASET INFORMATION ==========")
print("Features shape:", X.shape)
print("Target shape:", y.shape)
print("Class distribution:", np.bincount(y))


# =====================================================
# STEP 2: SPLIT DATA INTO TRAINING AND TESTING
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\n========== TRAINING DATA ==========")
print("X_train shape:", X_train.shape)
print("y_train shape:", y_train.shape)

print("\n========== TESTING DATA ==========")
print("X_test shape:", X_test.shape)
print("y_test shape:", y_test.shape)

print("Training class distribution:", np.bincount(y_train))
print("Testing class distribution:", np.bincount(y_test))


# =====================================================
# STEP 3: TRAIN THREE MACHINE LEARNING MODELS
# =====================================================

# Model 1: Logistic Regression
lr_model = LogisticRegression(
    max_iter=1000,
    random_state=42
)

lr_model.fit(X_train, y_train)

lr_prob = lr_model.predict_proba(X_test)[:, 1]


# Model 2: Random Forest
rf_model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)

rf_model.fit(X_train, y_train)

rf_prob = rf_model.predict_proba(X_test)[:, 1]


# Model 3: XGBoost
xgb_model = XGBClassifier(
    n_estimators=200,
    max_depth=3,
    learning_rate=0.05,
    eval_metric="logloss",
    random_state=42
)

xgb_model.fit(X_train, y_train)

xgb_prob = xgb_model.predict_proba(X_test)[:, 1]


print("\n========== PREDICTION PROBABILITIES ==========")
print("Logistic Regression:", lr_prob[:5])
print("Random Forest:", rf_prob[:5])
print("XGBoost:", xgb_prob[:5])


# Store model probabilities
models = {
    "Logistic Regression": lr_prob,
    "Random Forest": rf_prob,
    "XGBoost": xgb_prob
}


# =====================================================
# STEP 4: ROC CURVE AND AUC
# =====================================================

plt.figure(figsize=(9, 6))

auc_results = {}

for model_name, probabilities in models.items():

    fpr, tpr, thresholds = roc_curve(
        y_test,
        probabilities
    )

    auc_value = roc_auc_score(
        y_test,
        probabilities
    )

    auc_results[model_name] = auc_value

    plt.plot(
        fpr,
        tpr,
        label=f"{model_name} (AUC = {auc_value:.3f})"
    )

# Random guessing reference line
plt.plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    label="Random Guessing"
)

plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate (Recall)")
plt.title("ROC Curve Comparison")
plt.legend()
plt.grid()
plt.show()


print("\n========== AUC SCORES ==========")

for model_name, auc_value in auc_results.items():
    print(model_name, ":", round(auc_value, 4))


# =====================================================
# STEP 5: F1 SCORE COMPARISON
# =====================================================

print("\n========== MODEL PERFORMANCE TABLE ==========")

print(f"{'Model':<25} {'AUC':<10} {'F1 Score':<10}")

f1_results = {}

for model_name, probabilities in models.items():

    predictions = (probabilities >= 0.5).astype(int)

    f1 = f1_score(
        y_test,
        predictions,
        zero_division=0
    )

    f1_results[model_name] = f1

    print(
        f"{model_name:<25} "
        f"{auc_results[model_name]:<10.4f} "
        f"{f1:<10.4f}"
    )


# =====================================================
# STEP 6: FIND THRESHOLD FOR AT LEAST 80% RECALL
# =====================================================

print("\n========== THRESHOLD SELECTION ==========")

# Using Logistic Regression for threshold selection
precision_values, recall_values, thresholds = precision_recall_curve(
    y_test,
    lr_prob
)

# Find thresholds that give at least 80% recall
eligible_indices = np.where(recall_values[:-1] >= 0.80)[0]

if len(eligible_indices) > 0:

    # Select the highest threshold that still achieves 80% recall
    best_index = eligible_indices[-1]

    selected_threshold = thresholds[best_index]

    predictions_at_threshold = (
        lr_prob >= selected_threshold
    ).astype(int)

    selected_precision = precision_score(
        y_test,
        predictions_at_threshold,
        zero_division=0
    )

    selected_recall = recall_score(
        y_test,
        predictions_at_threshold,
        zero_division=0
    )

    print("Selected Model: Logistic Regression")
    print("Selected Threshold:", round(selected_threshold, 4))
    print("Precision:", round(selected_precision, 4))
    print("Recall:", round(selected_recall, 4))

else:
    print("No threshold found with at least 80% recall.")


# =====================================================
# STEP 7: PRECISION-RECALL CURVE
# =====================================================

plt.figure(figsize=(9, 6))

for model_name, probabilities in models.items():

    precision, recall, thresholds = precision_recall_curve(
        y_test,
        probabilities
    )

    plt.plot(
        recall,
        precision,
        label=model_name
    )

plt.xlabel("Recall")
plt.ylabel("Precision")
plt.title("Precision-Recall Curve Comparison")
plt.legend()
plt.grid()
plt.show()


# =====================================================
# STEP 8: F1 SCORE VS AUC EXPLANATION
# =====================================================

print("\n========== F1 SCORE VS AUC ==========")

print("1. F1 score is useful when we need a balance between precision and recall.")
print("2. F1 score is useful when false positives and false negatives both matter.")
print("3. AUC measures how well a model separates positive and negative classes.")
print("4. AUC is useful when comparing models across different classification thresholds.")

print("\n========== TASK 2 COMPLETED ==========")
