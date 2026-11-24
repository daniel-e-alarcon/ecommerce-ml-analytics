from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from model_evaluation import evaluate_model, save_metrics

from split_data import load_partitions
from preprocess_data import preprocessing_pipeline, FEATURES


# 1. Load data
train, validation, test = load_partitions()

X_train = train[FEATURES]
X_validation = validation[FEATURES]

y_train = train["late_delivery"]
y_validation = validation["late_delivery"]


# 2. Build model
model = Pipeline([
    ("preprocessing", preprocessing_pipeline),
    ("classifier", LogisticRegression(max_iter=1000))
])


# 3. Train
model.fit(X_train, y_train)

classifier = model.named_steps["classifier"]

print("Iterations:", classifier.n_iter_)
print("Maximum iterations:", classifier.max_iter)


# 4. Predict validation probabilities
validation_probabilities = model.predict_proba(X_validation)[:, 1]


# 5. Evaluate

results = evaluate_model(
    "Logistic regression",
    y_validation,
    validation_probabilities,
    probabilities=validation_probabilities
)

save_metrics(results)

print(results)

# Evaluate training performance
training_probabilities = model.predict_proba(X_train)[:, 1]

training_results = evaluate_model(
    "Logistic regression",
    y_train,
    training_probabilities,
    probabilities=training_probabilities
)

save_metrics(training_results, partition="training")

print(training_results)