
# Predictor groups defined in docs/modeling_specification.md
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.preprocessing import StandardScaler
from sklearn.preprocessing import FunctionTransformer
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

from split_data import load_partitions
import numpy as np

NUMERIC_FEATURES = [
    "promised_days",
    "distinct_seller_states",
    "item_count",
    "distinct_products",
    "distinct_sellers",
    "total_item_price",
    "total_freight",
    "total_item_weight_g",
    "max_item_weight_g",
    "total_item_volume_cm3",
    "distinct_categories",
    "missing_weight_items",
    "missing_dimension_items",
    "missing_category_items",
    "missing_seller_state_items",
]

CATEGORICAL_FEATURES = [
    "purchase_month",
    "purchase_weekday",
    "purchase_hour",
    "customer_state",
    "seller_state",
    "single_product_category",
    "all_sellers_same_state",
    "has_boleto_payment",
]

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

assert len(FEATURES) == 23
assert len(FEATURES) == len(set(FEATURES))


### Numerical features requiring median imputation
NUMERIC_IMPUTE_FEATURES = [
    "total_item_weight_g",
    "max_item_weight_g",
    "total_item_volume_cm3",
]


### Seller-state missingness

def fill_seller_state(df):
    df = df.copy()

    multiple_states = (
        df["seller_state"].isna()
        & (df["distinct_seller_states"] > 1)
        & (df["missing_seller_state_items"] == 0)
    )

    df.loc[multiple_states, "seller_state"] = "MULTIPLE_STATES"
    df["seller_state"] = df["seller_state"].fillna("UNKNOWN_STATE")

    return df

### Product-category missingness

def fill_product_category(df):
    df = df.copy()

    multiple_categories = (
        df["single_product_category"].isna()
        & (df["distinct_categories"] > 1)
        & (df["missing_category_items"] == 0)
    )

    df.loc[multiple_categories, "single_product_category"] = "MULTIPLE_CATEGORIES"

    df["single_product_category"] = (
        df["single_product_category"].fillna("UNKNOWN_CATEGORY")
    )

    return df

### Nullable Boolean encoding

BOOLEAN_FEATURES = [
    "all_sellers_same_state",
    "has_boleto_payment",
]

def encode_booleans(df):
    df = df.copy()

    for col in BOOLEAN_FEATURES:
        df[col] = df[col].map({
            True: "TRUE",
            False: "FALSE"
        }).fillna("UNKNOWN")

    return df

# Complete preprocessing pipeline

NUMERIC_OTHER_FEATURES = [
    col for col in NUMERIC_FEATURES
    if col not in NUMERIC_IMPUTE_FEATURES
]

# Numerical processing
numerical_preprocessor = ColumnTransformer(
    transformers=[
        (
            "imputed_scaled",
            Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler())
            ]),
            NUMERIC_IMPUTE_FEATURES
        ),
        (
            "scaled",
            StandardScaler(),
            NUMERIC_OTHER_FEATURES
        )
    ]
)

# Categorical processing
categorical_encoder = OneHotEncoder(
    handle_unknown="ignore",
    drop=None,
    sparse_output=False
)

# Combine numerical and categorical processing
column_preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", numerical_preprocessor, NUMERIC_FEATURES),
        ("categorical", categorical_encoder, CATEGORICAL_FEATURES)
    ]
)

### Complete sequential preprocessing
preprocessing_pipeline = Pipeline([
    ("seller_state", FunctionTransformer(fill_seller_state)),
    ("product_category", FunctionTransformer(fill_product_category)),
    ("booleans", FunctionTransformer(encode_booleans)),
    ("columns", column_preprocessor)
])

# Fit on training data; transform validation data

if __name__ == "__main__":
    train, validation, test = load_partitions()
    X_train = preprocessing_pipeline.fit_transform(train)
    X_validation = preprocessing_pipeline.transform(validation)

    # Verification
    assert X_train.shape[0] == len(train)
    assert X_validation.shape[0] == len(validation)
    assert X_train.shape[1] == X_validation.shape[1]

    assert np.isfinite(X_train).all()
    assert np.isfinite(X_validation).all()

    print("Complete preprocessing pipeline passed.")
    print("Training:", X_train.shape)
    print("Validation:", X_validation.shape)

