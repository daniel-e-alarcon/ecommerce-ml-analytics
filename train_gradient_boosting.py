from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import Pipeline
from itertools import product
from sklearn.base import clone

from split_data import load_partitions
from preprocess_data import preprocessing_pipeline, FEATURES
from model_evaluation import evaluate_model, save_metrics, print_metrics


# 1. Load data
train, validation, test = load_partitions()


# 2. Define predictors and target
X_train = train[FEATURES]
X_validation = validation[FEATURES]

y_train = train["late_delivery"]
y_validation = validation["late_delivery"]


# 3. Define model configurations

max_leaf_nodes_values = [3, 7, 15, 31]
min_samples_leaf_values = [20, 100, 200]

configurations = {}

for leaves, samples in product(
    max_leaf_nodes_values,
    min_samples_leaf_values
):

    if leaves == 31 and samples == 20:
        name = "Gradient boosting"

    elif leaves == 7 and samples == 100:
        name = "Gradient boosting - restricted complexity"

    else:
        name = f"Gradient boosting - leaves={leaves}, samples={samples}"

    configurations[name] = {
        "max_leaf_nodes": leaves,
        "min_samples_leaf": samples
    }


# 4. Train and evaluate each configuration
for name, parameters in configurations.items():
    print(f"\n{name}")

    model = Pipeline([
        ("preprocessing", clone(preprocessing_pipeline)),
        ("classifier", HistGradientBoostingClassifier(
            random_state=42,
            early_stopping=False,
            **parameters
        ))
    ])

    model.fit(X_train, y_train)

    # Validation performance
    validation_probabilities = model.predict_proba(X_validation)[:, 1]

    results = evaluate_model(
        name,
        y_validation,
        validation_probabilities,
        probabilities=validation_probabilities
    )

    save_metrics(results)
    print_metrics(results)

    # Training performance
    training_probabilities = model.predict_proba(X_train)[:, 1]

    training_results = evaluate_model(
        name,
        y_train,
        training_probabilities,
        probabilities=training_probabilities
    )

    save_metrics(training_results, partition="training")
    print_metrics(training_results, partition="training")