from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.pipeline import Pipeline

from split_data import load_partitions
from preprocess_data import preprocessing_pipeline, FEATURES
from model_evaluation import evaluate_model, save_metrics


# 1. Load data
train, validation, test = load_partitions()


# 2. Define predictors and target
X_train = train[FEATURES]
X_validation = validation[FEATURES]

y_train = train["late_delivery"]
y_validation = validation["late_delivery"]


# 3. Create and train model
model = Pipeline([
    ("preprocessing", preprocessing_pipeline),
    ("classifier", HistGradientBoostingClassifier(
        random_state=42,
        early_stopping=False
    ))
])

model.fit(X_train, y_train)


# 4. Generate predictions
validation_probabilities = model.predict_proba(X_validation)[:, 1]


# 5. Evaluate
results = evaluate_model(
    "Gradient boosting",
    y_validation,
    validation_probabilities,
    probabilities=validation_probabilities
)

save_metrics(results)

print(results)

# Evaluate training performance
training_probabilities = model.predict_proba(X_train)[:, 1]

training_results = evaluate_model(
    "Gradient boosting",
    y_train,
    training_probabilities,
    probabilities=training_probabilities
)

save_metrics(training_results, partition="training")

print(training_results)