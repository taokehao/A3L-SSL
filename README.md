# A3L-SSL

This repository contains the code and example data used for the manuscript
"Agent-Augmented Active Learning for Autonomous Materials Discovery in Small Data
Regimes". The implementation supports reviewer inspection and testing of the
machine-learning workflow, including the small-data semi-supervised training
experiments, LLM-derived feature generation, clustering utilities, and expected
output logs.

## Repository Contents

- `Database/`: benchmark datasets and training scripts. Each subdirectory
  contains the input feature file, label file, training script, and saved log from
  the corresponding experiment.
- `Database/*/train.py`: semi-supervised iterative training using the dataset's
  original features.
- `Database/*/train_combine.py`: semi-supervised iterative training using the
  combined feature representation, including LLM-assisted features where
  available.
- `Cluster/`: scripts and example files for enumerating candidate combinations
  and clustering them before experimental selection.
- `LLM-feature/`: scripts for querying an LLM service and converting formula and
  space-group inputs into three numerical features:
  `Performance_Score`, `Process_Sensitivity`, and `Self_Confidence`.

## System Requirements

The code is written in Python and has been tested on:

- Windows 10/11
- Linux
- Python 3.11.5 and Python 3.12.12

The scripts do not require non-standard hardware for the included demonstration
runs. A normal desktop or laptop CPU is sufficient. GPU acceleration is not
required. Some estimators, especially TabPFN and SHAP analysis, may take longer
or download model files on first use.

## Installation

Create and activate a fresh Python environment, then install the dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Linux or macOS, activate the environment with:

```bash
source .venv/bin/activate
```

Typical installation time on a normal desktop computer is 10-30 minutes,
depending on network speed and whether binary wheels are available for
`catboost`, `lightgbm`, `xgboost`, and `tabpfn`.

## Demo: Run A Training Experiment

Each dataset directory is self-contained. To run a small-data iterative training
experiment, enter one dataset directory and execute the training script. For
example:

```bash
cd Database/3-Perovskite
python train.py --train_ratio 0.8 --initial_confidence 0.9 --iterations 100 --confidence_decay 0.01
```

Expected outputs in the same directory:

- `training_log2.txt`: console log containing data loading, the full-data
  baseline accuracy, per-iteration validation accuracy, confidence threshold,
  pseudo-labelled sample count, and true-labelled sample count.
- `accuracy_curve2.png`: validation accuracy curve over the active-learning
  iterations.
- `result_data2.xlsx`: per-iteration validation accuracy values, with the
  full-data baseline appended.

For datasets with a combined-feature script, run:

```bash
python train_combine.py --train_ratio 0.8 --initial_confidence 0.9 --iterations 100 --confidence_decay 0.01
```

Expected combined-feature outputs include:

- `training_log_combine2.txt`
- `accuracy_curve_combine2.png`
- `result_data_combine2.xlsx`
- `shap_summary_scatter.png` when SHAP analysis is enabled and succeeds

Typical runtime for one dataset demo ranges from several minutes to less than
one hour on a normal desktop computer. Runtime depends on dataset size, the
selected model in `ProjectConfig.get_model()`, and whether SHAP analysis is run.

## Run On Your Own Data

To apply the workflow to a new tabular materials dataset:

1. Create a new directory under `Database/`.
2. Add a feature matrix file and a label file. The default scripts expect
   comma-separated or tab-separated text files with no header.
3. Copy a nearby `train.py` template.
4. Update `ProjectConfig.FEATURE_FILE` and `ProjectConfig.LABEL_FILE`.
5. If needed, update `ProjectConfig.get_model()` to choose the estimator used
   for that dataset.
6. Run the script with the command shown in the demo section.

The code uses a stratified train/validation split, then starts from a small
stratified subset of the training data. At each iteration, a small batch is
sampled from the remaining training pool. High-confidence predictions are added
with pseudo-labels, while low-confidence samples are added with their original
labels. The validation set remains fixed during the iterative process.

## LLM Feature Generation

The LLM feature workflow is in `LLM-feature/`.

Input:

- `Cluster/output/formulas.csv`, where each row contains a material formula and
  its space group.

Run:

```bash
cd LLM-feature
python main.py
```

Expected outputs:

- `../Cluster/feature.csv`: three numerical LLM-derived features per input row.
- `../Cluster/log_file.log`: raw LLM responses and processing log.

`LLM-feature/main.py` is configured for an OpenAI-compatible local or hosted API
endpoint. Before running, set the endpoint and API key in the `Client`
configuration. If reviewers do not have access to the same hosted model service,
the included feature files in the repository can be used to inspect and rerun the
downstream machine-learning steps.

## Clustering Utilities

The `Cluster/` directory provides candidate enumeration and clustering scripts.
For example:

```bash
cd Cluster
python combine.py
python Cluster.py
```

`Cluster.py` prompts for the number of clusters and writes/plots the clustering
result for candidate selection. The included `Cluster/output/` files provide a
small example input/output set for reviewer inspection.

## Reproducing Quantitative Results

The `Database/` subdirectories contain the scripts and logs used for the
manuscript's benchmark experiments. To reproduce a quantitative result, run the
corresponding `train.py` or `train_combine.py` inside that dataset directory
and compare the generated log and result files with the included
`training_log*.txt` files.

Because some models and third-party packages may differ slightly across library
versions and hardware, very small numerical differences can occur. The workflow,
data split strategy, output files, and evaluation procedure remain the same.

## Notes For Reviewers

- The repository includes source code rather than a compiled standalone
  application.
- A small simulated/test dataset is available through the existing dataset
  folders; `Database/3-Perovskite` is a convenient first demo because it contains
  both labels and feature files.
- The code and data required to inspect and test the software are available in
  this public repository: https://github.com/taokehao/A3L-SSL
- The project is intended for research use associated with the submitted
  manuscript.

## License And Use

This software is available for research and peer-review use associated with the
manuscript "Agent-Augmented Active Learning for Autonomous Materials Discovery in
Small Data Regimes". For other uses, please contact the corresponding author.
