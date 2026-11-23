
import numpy as np
from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    brier_score_loss,
)

from split_data import load_partitions


# 1. Load data and target
train, validation, test = load_partitions()

y_train = train["late_delivery"]
y_validation = validation["late_delivery"]

print(f"Training late-delivery rate: {y_train.mean():.4f}")
print(f"Validation late-delivery rate: {y_validation.mean():.4f}")


# 2. Baseline 1: Constant probability
# Every order receives the training late-delivery rate.

constant_probabilities = np.full(
    len(validation),
    y_train.mean()
)


# 3. Baseline 2: Promised-days heuristic
# Shorter promised delivery windows imply higher risk.
# These are ranking scores, not probabilities.

heuristic_scores = -validation["promised_days"]


# 4. Evaluate both baselines on validation data

print("\nConstant-probability baseline")
print(f"PR-AUC: {average_precision_score(y_validation, constant_probabilities):.4f}")
print(f"ROC-AUC: {roc_auc_score(y_validation, constant_probabilities):.4f}")
print(f"Brier score: {brier_score_loss(y_validation, constant_probabilities):.4f}")

print("\nPromised-days heuristic")
print(f"PR-AUC: {average_precision_score(y_validation, heuristic_scores):.4f}")
print(f"ROC-AUC: {roc_auc_score(y_validation, heuristic_scores):.4f}")
