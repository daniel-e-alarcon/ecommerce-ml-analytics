from pathlib import Path

import joblib
import numpy as np

from split_data import load_partitions
from train_logistic_regression import build_final_model


PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_ROOT / "models" / "final_logistic_regression.joblib"


def main():
    train, validation, _ = load_partitions()

    # Fit the frozen model configuration using training data only.
    model = build_final_model()
    model.fit(train, train["late_delivery"])

    # Generate reference validation probabilities.
    reference_probabilities = model.predict_proba(validation)[:, 1]

    # Serialize the complete fitted pipeline.
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    # Reload the pipeline and verify prediction equivalence.
    loaded_model = joblib.load(MODEL_PATH)
    loaded_probabilities = loaded_model.predict_proba(validation)[:, 1]

    np.testing.assert_array_equal(
        reference_probabilities,
        loaded_probabilities
    )

    print(f"Model saved: {MODEL_PATH}")
    print(f"Validation orders checked: {len(validation):,}")
    print("Prediction reload equivalence: PASSED")


if __name__ == "__main__":
    main()