"""Fit and evaluate the summit success models.

Reads the training and test sets written by ``clean_split_data.py`` and:

1. scores a dummy baseline with grouped cross-validation (grouped by expedition);
2. tunes logistic regression over C, with and without the expedition oxygen
   indicator, and saves its largest coefficients;
3. tunes a histogram-based gradient boosting classifier with a randomised search;
4. compares the models on their cross-validation scores;
5. evaluates the final gradient boosting model once on the test set.

Every figure is saved as a PNG in ``<results-to>/figures/``, every table as a CSV
in ``<results-to>/tables/``, and the fitted final model as a pickle in
``<results-to>/models/``.

Example (from the root of the repository, in the container):

    uv run python scripts/fit_evaluate_model.py \\
        --train-data data/processed/himalaya_train.csv \\
        --test-data data/processed/himalaya_test.csv \\
        --results-to results \\
        --seed 522
"""

import pickle
from pathlib import Path

import altair as alt
import click
import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint
from sklearn.compose import make_column_transformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import (
    GridSearchCV,
    GroupKFold,
    RandomizedSearchCV,
    cross_validate,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["year", "age", "team_size", "hired_staff", "peak_height_m"]
CATEGORICAL = ["season", "sex", "citizenship", "expedition_role"]
BINARY = ["hired", "solo", "expedition_oxygen"]
TARGET = "success"
GROUP = "expedition_id"

# Categorical levels seen fewer times than this in the training data are
# grouped into a single "infrequent" level.
MIN_CATEGORY_COUNT = 100
C_GRID = np.logspace(-3, 2, 6)

# Plain-English names for the coefficient table.
FEATURE_TITLES = {
    "year": "Year",
    "age": "Age",
    "team_size": "Team size",
    "hired_staff": "Number of hired staff",
    "peak_height_m": "Peak height",
    "season": "Season",
    "sex": "Sex",
    "citizenship": "Citizenship",
    "expedition_role": "Expedition role",
    "hired": "Hired staff",
    "solo": "Solo climb",
    "expedition_oxygen": "Expedition used oxygen",
}
LEVEL_LABELS = {
    "bc manager": "base camp manager",
    "h-a worker": "high-altitude worker",
    "h-a assistant": "high-altitude assistant",
    "exp doctor": "expedition doctor",
    "sirdar": "sirdar (head of the hired staff)",
    "S Korea": "South Korea",
    "S Africa": "South Africa",
    "F": "female",
    "M": "male",
    "infrequent_sklearn": "other (rare levels)",
}


def make_preprocessor(binary=BINARY):
    """Build the preprocessing step. `binary` lets us drop a binary feature."""
    return make_column_transformer(
        (make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERIC),
        (
            make_pipeline(
                SimpleImputer(strategy="constant", fill_value="Unknown"),
                OneHotEncoder(
                    handle_unknown="infrequent_if_exist",
                    min_frequency=MIN_CATEGORY_COUNT,
                    sparse_output=False,
                ),
            ),
            CATEGORICAL,
        ),
        (OneHotEncoder(drop="if_binary", sparse_output=False), binary),
    )


def readable_name(feature_name):
    """Turn a name such as 'pipeline-2__season_Summer' into 'Season: Summer'."""
    column_part = feature_name.split("__", 1)[1]
    for column, title in FEATURE_TITLES.items():
        if column_part in (column, f"{column}_True"):
            return title
        if column_part.startswith(f"{column}_"):
            level = column_part[len(column) + 1 :]
            return f"{title}: {LEVEL_LABELS.get(level, level)}"
    return column_part


@click.command()
@click.option(
    "--train-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the training set CSV, e.g. data/processed/himalaya_train.csv.",
)
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
    help="Path to the test set CSV, e.g. data/processed/himalaya_test.csv.",
)
@click.option(
    "--results-to",
    type=click.Path(file_okay=False),
    required=True,
    help="Folder to save results in; figures/, tables/ and models/ "
    "are created inside it.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for gradient boosting and its randomised search.",
)
def main(train_data, test_data, results_to, seed):
    """Fit, compare and evaluate the summit success models."""
    figures_dir = Path(results_to) / "figures"
    tables_dir = Path(results_to) / "tables"
    models_dir = Path(results_to) / "models"
    for folder in (figures_dir, tables_dir, models_dir):
        folder.mkdir(parents=True, exist_ok=True)

    train_df = pd.read_csv(train_data)
    test_df = pd.read_csv(test_data)
    X_train = train_df[NUMERIC + CATEGORICAL + BINARY]
    y_train = train_df[TARGET]
    groups_train = train_df[GROUP]
    cv = GroupKFold(n_splits=5)

    # 1. Dummy baseline
    dummy_cv = cross_validate(
        make_pipeline(make_preprocessor(), DummyClassifier()),
        X_train,
        y_train,
        groups=groups_train,
        cv=cv,
        scoring="balanced_accuracy",
    )

    # 2. Logistic regression, tuned over C, with and without expedition oxygen
    def tune_logistic_regression(features, binary):
        search = GridSearchCV(
            make_pipeline(make_preprocessor(binary), LogisticRegression(max_iter=2000)),
            {"logisticregression__C": C_GRID},
            cv=cv,
            scoring="balanced_accuracy",
            n_jobs=1,
        )
        search.fit(train_df[features], y_train, groups=groups_train)
        return search

    lr_search = tune_logistic_regression(NUMERIC + CATEGORICAL + BINARY, BINARY)
    lr_no_oxygen_search = tune_logistic_regression(
        NUMERIC + CATEGORICAL + ["hired", "solo"], ["hired", "solo"]
    )

    lr_scores = pd.DataFrame(
        {
            "C": lr_search.cv_results_["param_logisticregression__C"].astype(float),
            "mean_cv_balanced_accuracy": lr_search.cv_results_["mean_test_score"],
            "sd_cv_balanced_accuracy": lr_search.cv_results_["std_test_score"],
        }
    )
    lr_scores.to_csv(tables_dir / "lr_cv_scores.csv", index=False)

    dummy_score = dummy_cv["test_score"].mean()
    lr_band = (
        alt.Chart(lr_scores)
        .transform_calculate(
            lower="datum.mean_cv_balanced_accuracy - datum.sd_cv_balanced_accuracy",
            upper="datum.mean_cv_balanced_accuracy + datum.sd_cv_balanced_accuracy",
        )
        .mark_area(opacity=0.2, color="#7570b3")
        .encode(
            x=alt.X("C:Q", scale=alt.Scale(type="log")),
            y="lower:Q",
            y2="upper:Q",
        )
    )
    lr_line = (
        alt.Chart(lr_scores)
        .mark_line(point=True, color="#7570b3")
        .encode(
            x=alt.X(
                "C:Q",
                title="Regularisation hyperparameter C (log scale)",
                scale=alt.Scale(type="log"),
            ),
            y=alt.Y(
                "mean_cv_balanced_accuracy:Q",
                title="Mean CV balanced accuracy",
                scale=alt.Scale(domain=[0.45, 0.75]),
            ),
        )
    )
    dummy_rule = (
        alt.Chart(pd.DataFrame({"mean_cv_balanced_accuracy": [dummy_score]}))
        .mark_rule(strokeDash=[4, 4], color="black")
        .encode(y="mean_cv_balanced_accuracy:Q")
    )
    (lr_band + lr_line + dummy_rule).properties(width=450, height=250).save(
        figures_dir / "lr_tuning.png", scale_factor=2
    )

    best_lr = lr_search.best_estimator_
    coefficients = pd.DataFrame(
        {
            "Feature": [readable_name(n) for n in best_lr[0].get_feature_names_out()],
            "Coefficient": best_lr[-1].coef_[0],
        }
    )
    coefficients.to_csv(tables_dir / "lr_coefficients.csv", index=False)
    top_coefficients = (
        coefficients.reindex(
            coefficients["Coefficient"].abs().sort_values(ascending=False).index
        )
        .head(10)
        .assign(
            **{
                "Effect on chance of summiting": lambda d: np.where(
                    d["Coefficient"] > 0, "Higher", "Lower"
                )
            }
        )
    )
    top_coefficients.round(2).to_csv(
        tables_dir / "lr_top_coefficients.csv", index=False
    )

    # 3. Gradient boosting, tuned with a randomised search
    hgb_search = RandomizedSearchCV(
        make_pipeline(
            make_preprocessor(), HistGradientBoostingClassifier(random_state=seed)
        ),
        {
            "histgradientboostingclassifier__max_depth": [3, 5, 8, None],
            "histgradientboostingclassifier__max_iter": randint(100, 500),
            "histgradientboostingclassifier__learning_rate": loguniform(0.01, 0.3),
        },
        n_iter=20,
        cv=cv,
        scoring="balanced_accuracy",
        n_jobs=1,
        random_state=seed,
    )
    hgb_search.fit(X_train, y_train, groups=groups_train)
    hgb_best = hgb_search.best_params_
    pd.DataFrame(
        {
            "Hyperparameter": [
                "Maximum tree depth",
                "Number of trees",
                "Learning rate",
            ],
            "Value": [
                hgb_best["histgradientboostingclassifier__max_depth"] or "No limit",
                hgb_best["histgradientboostingclassifier__max_iter"],
                round(hgb_best["histgradientboostingclassifier__learning_rate"], 3),
            ],
        }
    ).to_csv(tables_dir / "hgb_best_params.csv", index=False)

    # 4. Model comparison on the cross-validation scores
    def best_cv_sd(search):
        return search.cv_results_["std_test_score"][search.best_index_]

    pd.DataFrame(
        {
            "Model": [
                "Dummy baseline (most frequent class)",
                "Logistic regression without expedition oxygen",
                "Logistic regression",
                "Gradient boosting",
            ],
            "Mean CV balanced accuracy": [
                dummy_score,
                lr_no_oxygen_search.best_score_,
                lr_search.best_score_,
                hgb_search.best_score_,
            ],
            "SD across folds": [
                dummy_cv["test_score"].std(),
                best_cv_sd(lr_no_oxygen_search),
                best_cv_sd(lr_search),
                best_cv_sd(hgb_search),
            ],
        }
    ).round(3).to_csv(tables_dir / "model_comparison.csv", index=False)

    # 5. Evaluate the final model once on the test set
    final_model = hgb_search.best_estimator_
    with open(models_dir / "final_model.pickle", "wb") as f:
        pickle.dump(final_model, f)

    y_test = test_df[TARGET]
    y_pred = final_model.predict(test_df[NUMERIC + CATEGORICAL + BINARY])
    tn, fp, fn, tp = confusion_matrix(y_test, y_pred, labels=[False, True]).ravel()
    pd.DataFrame(
        {
            "Metric": [
                "Test members",
                "Test expeditions",
                "Balanced accuracy",
                "Recall for members who summited",
                "Recall for members who did not summit",
                "Precision when predicting summit",
                "Precision when predicting no summit",
            ],
            # object dtype keeps the counts as integers next to the decimals
            "Value": pd.Series(
                [
                    len(test_df),
                    test_df[GROUP].nunique(),
                    round(balanced_accuracy_score(y_test, y_pred), 3),
                    round(tp / (tp + fn), 3),
                    round(tn / (tn + fp), 3),
                    round(tp / (tp + fp), 3),
                    round(tn / (tn + fn), 3),
                ],
                dtype="object",
            ),
        }
    ).to_csv(tables_dir / "test_scores.csv", index=False)

    confusion = pd.DataFrame(
        {
            "Actual outcome": [
                "Did not summit",
                "Did not summit",
                "Summited",
                "Summited",
            ],
            "Predicted outcome": [
                "Did not summit",
                "Summited",
                "Did not summit",
                "Summited",
            ],
            "Members": [tn, fp, fn, tp],
        }
    )
    confusion.to_csv(tables_dir / "confusion_matrix.csv", index=False)

    outcome_order = ["Summited", "Did not summit"]
    confusion_base = alt.Chart(confusion).encode(
        x=alt.X("Predicted outcome:N", sort=outcome_order, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Actual outcome:N", sort=outcome_order),
    )
    confusion_cells = confusion_base.mark_rect().encode(
        color=alt.Color("Members:Q", scale=alt.Scale(scheme="purples"), legend=None),
    )
    confusion_text = confusion_base.mark_text(fontSize=16).encode(
        text=alt.Text("Members:Q", format=","),
        color=alt.condition(
            alt.datum.Members > confusion["Members"].max() / 2,
            alt.value("white"),
            alt.value("black"),
        ),
    )
    (confusion_cells + confusion_text).properties(width=300, height=220).save(
        figures_dir / "confusion_matrix.png", scale_factor=2
    )


if __name__ == "__main__":
    main()
