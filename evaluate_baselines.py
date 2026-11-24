import numpy as np

from split_data import load_partitions
from model_evaluation import evaluate_model, save_metrics


# 1. Load data and target

train, validation, test = load_partitions()

y_train = train["late_delivery"]
y_validation = validation["late_delivery"]


# 2. Constant-probability baseline

constant_probabilities = np.full(
    len(validation),
    y_train.mean()
)

constant_results = evaluate_model(
    "Constant-probability baseline",
    y_validation,
    constant_probabilities,
    probabilities=constant_probabilities
)

save_metrics(constant_results)


# 3. Promised-days heuristic

heuristic_scores = -validation["promised_days"]

heuristic_results = evaluate_model(
    "Promised-days heuristic",
    y_validation,
    heuristic_scores
)

save_metrics(heuristic_results)


# 4. Display results

print(constant_results)
print(heuristic_results)

