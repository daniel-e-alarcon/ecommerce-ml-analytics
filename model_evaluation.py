import numpy as np
import pandas as pd
from pathlib import Path

from sklearn.metrics import (
    average_precision_score,
    roc_auc_score,
    brier_score_loss,
    log_loss,
)


# 1. Calculate evaluation metrics

def evaluate_model(name, y_true, scores, probabilities=None):

    y_true = np.asarray(y_true)
    scores = np.asarray(scores)

    # Basic validation
    assert len(y_true) == len(scores)
    assert np.isfinite(scores).all()
    assert set(np.unique(y_true)) == {0, 1}

    # Ranking metrics
    results = {
        "model": name,
        "n_orders": len(y_true),
        "prevalence": y_true.mean(),
        "average_precision": average_precision_score(y_true, scores),
        "roc_auc": roc_auc_score(y_true, scores),
        "brier_score": np.nan,
        "log_loss": np.nan,
        "precision_at_10": np.nan,
        "recall_at_10": np.nan,
        "lift_at_10": np.nan,
    }

    # Probability metrics
    if probabilities is not None:

        probabilities = np.asarray(probabilities)

        assert len(probabilities) == len(y_true)
        assert np.isfinite(probabilities).all()
        assert ((probabilities >= 0) & (probabilities <= 1)).all()

        results["brier_score"] = brier_score_loss(
            y_true, probabilities
        )

        results["log_loss"] = log_loss(
            y_true, probabilities
        )

    # Operational metrics (only for nonconstant scores)
    if np.unique(scores).size > 1:

        n_top = int(np.ceil(len(y_true) * 0.10))

        top_indices = np.argsort(
            -scores, kind="stable"
        )[:n_top]

        top_actual = y_true[top_indices]

        results["precision_at_10"] = top_actual.mean()
        results["recall_at_10"] = top_actual.sum() / y_true.sum()
        results["lift_at_10"] = top_actual.mean() / y_true.mean()

    return results


# 2. Save evaluation results

def save_metrics(results, partition="validation"):
    path = Path(__file__).resolve().parent / "reports" / f"model_{partition}_metrics.csv"

    new_results = pd.DataFrame([results])

    if path.exists():

        existing_results = pd.read_csv(path)

        # Remove previous results for the same model
        existing_results = existing_results[
            existing_results["model"] != results["model"]
        ]

        new_results = pd.concat(
            [existing_results, new_results],
            ignore_index=True
        )

    new_results.to_csv(path, index=False)


# 3. Display evaluation results

def print_metrics(results, partition="validation"):

    print(
        f"{partition.capitalize():<10} | "
        f"AP: {results['average_precision']:.4f} | "
        f"ROC-AUC: {results['roc_auc']:.4f} | "
        f"Brier: {results['brier_score']:.4f}"
    )

# 4. Calculate subgroup evaluation metrics
def evaluate_subgroups(error_data, group_column):

    records = []

    for model_name, results in error_data.items():

        for group, subset in results.groupby(
            group_column, observed=True
        ):

            y = subset["late_delivery"]
            probabilities = subset["predicted_probability"]

            counts = subset["error_type"].value_counts()

            tp = counts.get("TP", 0)
            fp = counts.get("FP", 0)
            tn = counts.get("TN", 0)
            fn = counts.get("FN", 0)

            records.append({
                "model": model_name,
                group_column: group,
                "n_orders": len(subset),
                "n_late": y.sum(),
                "prevalence": y.mean(),
                "mean_probability": probabilities.mean(),
                "average_precision": (
                    average_precision_score(y, probabilities)
                    if y.nunique() == 2 else np.nan
                ),
                "roc_auc": (
                    roc_auc_score(y, probabilities)
                    if y.nunique() == 2 else np.nan
                ),
                "brier_score": brier_score_loss(y, probabilities),
                "flagged_proportion": (tp + fp) / len(subset),
                "precision": tp / (tp + fp) if tp + fp else np.nan,
                "recall": tp / (tp + fn) if tp + fn else np.nan,
                "false_negative_rate": fn / (tp + fn) if tp + fn else np.nan,
                "false_positive_rate": fp / (fp + tn) if fp + tn else np.nan
            })

    return pd.DataFrame(records)

# 5. Calculate bootstrap evaluation metrics

def calculate_metrics(
    y_true, probabilities, intervention_capacity=0.10
):

    n_flagged = int(np.ceil(
        len(y_true) * intervention_capacity
    ))

    flagged_indices = np.argsort(
        -probabilities, kind="stable"
    )[:n_flagged]

    true_positives = y_true[flagged_indices].sum()
    n_positive = y_true.sum()

    return {
        "average_precision": average_precision_score(
            y_true, probabilities
        ),
        "roc_auc": roc_auc_score(
            y_true, probabilities
        ),
        "brier_score": brier_score_loss(
            y_true, probabilities
        ),
        "log_loss": log_loss(
            y_true, probabilities
        ),
        "precision_at_10": true_positives / n_flagged,
        "recall_at_10": true_positives / n_positive
    }