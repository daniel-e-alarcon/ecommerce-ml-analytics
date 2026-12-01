from xgboost import XGBClassifier
from sklearn.pipeline import Pipeline
from sklearn.base import clone

from split_data import load_partitions
from preprocess_data import preprocessing_pipeline, FEATURES
from model_evaluation import evaluate_model, save_metrics, print_metrics


# 1. Load data (test partition is not evaluated)
train, validation, _ = load_partitions()

# 2. Define predictors and target
X_train = train[FEATURES]
X_validation = validation[FEATURES]

y_train = train["late_delivery"]
y_validation = validation["late_delivery"]

# 3. Define initial model configuration
name = "XGBoost"

model = Pipeline([
    ("preprocessing", clone(preprocessing_pipeline)),
    ("classifier", XGBClassifier(
        n_estimators=100,
        random_state=42,
        n_jobs=4,
        objective="binary:logistic",
        tree_method="hist",
        eval_metric="logloss"
    ))
])

# 4. Train model
model.fit(X_train, y_train)
print(f"\n{name}")

# 5. Validation performance
validation_probabilities = model.predict_proba(X_validation)[:, 1]

results = evaluate_model(
    name,
    y_validation,
    validation_probabilities,
    probabilities=validation_probabilities
)

save_metrics(results)
print_metrics(results)

# 6. Training performance
training_probabilities = model.predict_proba(X_train)[:, 1]

training_results = evaluate_model(
    name,
    y_train,
    training_probabilities,
    probabilities=training_probabilities
)

save_metrics(training_results, partition="training")
print_metrics(training_results, partition="training")
