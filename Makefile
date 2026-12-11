# Makefile for the Himalayan summit success analysis.
#
# Run the whole analysis from the root of the repository, inside the container:
#     docker compose run --rm analysis-env make all
# Delete everything the analysis made and start again from scratch:
#     docker compose run --rm analysis-env make clean
#
# Each rule below reruns its command only when its script or input files have
# changed. Our Dockerfile does not put /opt/venv/bin on the PATH, so every
# command starts with `uv run` to use the project's environment.

.PHONY: all clean publish

# Files that each step makes. The report rule depends on all of them.
RAW_DATA = data/raw/members.csv data/raw/expeditions.csv data/raw/peaks.csv
PROCESSED_DATA = data/processed/himalaya_train.csv data/processed/himalaya_test.csv
SPLIT_SUMMARY = results/data_split_summary.csv
EDA_RESULTS = results/figures/eda_class_balance.png \
	results/figures/eda_success_rates.png \
	results/figures/eda_numeric_distributions.png \
	results/figures/eda_top_peaks.png \
	results/tables/eda_class_balance.csv \
	results/tables/eda_success_rates.csv \
	results/tables/eda_top_peaks.csv
MODEL_RESULTS = results/figures/lr_tuning.png \
	results/figures/confusion_matrix.png \
	results/tables/lr_cv_scores.csv \
	results/tables/lr_coefficients.csv \
	results/tables/lr_top_coefficients.csv \
	results/tables/hgb_best_params.csv \
	results/tables/model_comparison.csv \
	results/tables/test_scores.csv \
	results/tables/confusion_matrix.csv \
	results/models/final_model.pickle
REPORT = analysis/himalayan-summit-prediction.html

# Run the whole analysis, from downloading the data to publishing the report.
all: publish

# 1. Download the three raw tables from TidyTuesday. The `&:` means one run
#    of the command makes all three files.
$(RAW_DATA) &: scripts/download_data.py
	uv run python scripts/download_data.py \
		--url https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2020/2020-09-22/ \
		--write-to data/raw

# 2. Clean, validate and split the data by expedition, and save a summary of
#    the split for the report.
$(PROCESSED_DATA) $(SPLIT_SUMMARY) &: $(RAW_DATA) scripts/clean_split_data.py scripts/validate_data.py src/check_csv_file.py src/split_by_group.py
	uv run python scripts/clean_split_data.py \
		--raw-dir data/raw \
		--write-to data/processed \
		--results-to results \
		--seed 522

# 3. Make the exploratory figures and tables from the training set.
$(EDA_RESULTS) &: data/processed/himalaya_train.csv scripts/eda.py src/success_rate_by_group.py
	uv run python scripts/eda.py \
		--train-data data/processed/himalaya_train.csv \
		--results-to results

# 4. Tune, compare and evaluate the models, and save their figures, tables
#    and the fitted final model.
$(MODEL_RESULTS) &: $(PROCESSED_DATA) scripts/fit_evaluate_model.py src/readable_name.py
	uv run python scripts/fit_evaluate_model.py \
		--train-data data/processed/himalaya_train.csv \
		--test-data data/processed/himalaya_test.csv \
		--results-to results \
		--seed 522

# 5. Render the report. It reads the training set and every figure and table
#    above, and its citations come from references.bib.
$(REPORT): analysis/himalayan-summit-prediction.qmd analysis/references.bib \
		data/processed/himalaya_train.csv $(SPLIT_SUMMARY) $(EDA_RESULTS) $(MODEL_RESULTS)
	uv run quarto render analysis/himalayan-summit-prediction.qmd

# 6. Publish the report on GitHub Pages by copying it into docs/.
publish: docs/index.html

docs/index.html: $(REPORT)
	mkdir -p docs
	cp $(REPORT) docs/index.html
	touch docs/.nojekyll

# Delete everything the analysis made, so that `make all` starts fresh.
# docs/ is kept, because GitHub Pages serves the report from it.
clean:
	rm -rf data/raw data/processed results
	rm -f $(REPORT)
