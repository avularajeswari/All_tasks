
# =====================================================
# ASSIGNMENT: WHEN ML IS THE WRONG CHOICE
# =====================================================

# STEP 1: IMPORT REQUIRED LIBRARIES

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score


# =====================================================
# PART 1: DECISION TABLE
# =====================================================

print("\n========== PART 1: DECISION TABLE ==========")

decision_table = pd.DataFrame({
    "Case": [
        "Calculate GST on an invoice",
        "Find order status for order 1042",
        "Predict customers who will leave next month",
        "Answer questions from a 60-page policy PDF",
        "Flag invoices above 1 lakh for approval"
    ],

    "Best Choice": [
        "Python rule",
        "SQL",
        "ML model",
        "LLM",
        "Python rule"
    ],

    "Justification": [
        "GST is a fixed mathematical calculation based on the tax rate.",
        "SQL retrieves order status directly from the database using order ID.",
        "ML learns patterns from historical customer data to predict customer churn.",
        "LLM understands document content and answers questions using PDF context.",
        "A simple condition checks whether the invoice amount exceeds 1 lakh."
    ]
})

print(decision_table.to_string(index=False))


# =====================================================
# PART 2: LOAD DIGITS DATASET
# =====================================================

print("\n========== PART 2: LOAD DATASET ==========")

digits = load_digits()

X = digits.data
y = digits.target

print("Dataset shape:", X.shape)
print("Total samples:", len(X))
print("Number of classes:", len(np.unique(y)))


# =====================================================
# STEP 3: SPLIT DATASET 80/20
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\n========== DATA SPLITTING ==========")

print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))


# =====================================================
# STEP 4: TRAIN MODELS WITH DIFFERENT SAMPLE SIZES
# =====================================================

print("\n========== TRAINING RESULTS ==========")

sample_sizes = [50, 100, 500, len(X_train)]

accuracies = []

for size in sample_sizes:

    # Select balanced training samples

    if size == len(X_train):

        X_subset = X_train
        y_subset = y_train

    else:

        X_subset, _, y_subset, _ = train_test_split(
            X_train,
            y_train,
            train_size=size,
            random_state=42,
            stratify=y_train
        )

    # Create Logistic Regression model

    model = LogisticRegression(max_iter=2000)

    # Train the model

    model.fit(X_subset, y_subset)

    # Predict test data

    y_pred = model.predict(X_test)

    # Calculate accuracy

    accuracy = accuracy_score(y_test, y_pred)

    accuracies.append(accuracy)

    print(
        "Samples:", size,
        "| Accuracy:", round(accuracy, 3)
    )


# =====================================================
# STEP 5: CREATE ACCURACY COMPARISON TABLE
# =====================================================

print("\n========== ACCURACY COMPARISON TABLE ==========")

results = pd.DataFrame({
    "Training Samples": sample_sizes,
    "Accuracy": accuracies
})

print(results.round(3).to_string(index=False))


# =====================================================
# STEP 6: PLOT ACCURACY VS SAMPLE SIZE
# =====================================================

plt.figure(figsize=(8, 5))

plt.plot(
    sample_sizes,
    accuracies,
    marker='o',
    linewidth=2
)

plt.xlabel("Number of Training Samples")
plt.ylabel("Accuracy")

plt.title("Accuracy vs Training Sample Size")

plt.xticks(sample_sizes)

plt.grid(True)

plt.tight_layout()

plt.show()


# =====================================================
# PART 3: THREE-LINE EXPLANATION
# =====================================================

print("\n========== OBSERVATIONS ==========")

print("1. Increasing training samples generally improves model accuracy.")
print("2. With fewer samples, the model may not learn enough useful patterns.")
print("3. More labelled data can improve performance, but the required amount depends on the problem.")


# =====================================================
# PART 4: CONCLUSION
# =====================================================

print("\n========== CONCLUSION ==========")

if accuracies[-1] > accuracies[0]:

    print("The model performs better with more training samples.")

else:

    print("Increasing the training samples did not improve accuracy in this experiment.")

print("Simple Python rules and SQL are better than ML for fixed calculations and database lookups.")
print("ML is useful for predictions, while LLMs are useful for understanding documents.")

print("\n========== ASSIGNMENT COMPLETED ==========")
