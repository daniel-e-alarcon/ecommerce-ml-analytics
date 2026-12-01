from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from model_evaluation import evaluate_model, save_metrics, print_metrics
from sklearn.base import clone

from split_data import load_partitions
from preprocess_data import (
    preprocessing_pipeline,
    FEATURES,
    build_final_preprocessor
)

def build_final_model():
    """Construct the selected, uncalibrated logistic regression model."""

    return Pipeline([
        ("preprocessing", build_final_preprocessor()),
        ("classifier", LogisticRegression(C=10, max_iter=1000))
    ])

if __name__ == "__main__":
    # 1. Load data
    train, validation, test = load_partitions()

    X_train = train[FEATURES]
    X_validation = validation[FEATURES]

    y_train = train["late_delivery"]
    y_validation = validation["late_delivery"]

    # 2. Define hyperparameter grid
    C_values = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]

    # 3. Train and evaluate each configuration
    for C in C_values:

        model_name = "Logistic regression" if C == 1.0 else f"Logistic regression (C={C})"

        # print(f"\nTraining: {model_name}")

        model = Pipeline([
            ("preprocessing", clone(preprocessing_pipeline)),
            ("classifier", LogisticRegression(C=C, max_iter=1000))
        ])

        model.fit(X_train, y_train)

        classifier = model.named_steps["classifier"]

        print(f"\n{model_name} - Iterations: {classifier.n_iter_[0]}")

        # Evaluate validation performance
        validation_probabilities = model.predict_proba(X_validation)[:, 1]

        results = evaluate_model(
            model_name,
            y_validation,
            validation_probabilities,
            probabilities=validation_probabilities
        )

        save_metrics(results)
        print_metrics(results)

        # Evaluate training performance
        training_probabilities = model.predict_proba(X_train)[:, 1]

        training_results = evaluate_model(
            model_name,
            y_train,
            training_probabilities,
            probabilities=training_probabilities
        )

        save_metrics(training_results, partition="training")
        print_metrics(training_results, partition="training")




















