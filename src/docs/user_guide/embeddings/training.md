# Training Submodule

The `training` allows you to fine-tune an existing embedding model using your own data. It gives you a reusable model folder that you can apply to new texts or to the next step in your workflow.

Currently, trainers are available for the `transformers` and `sentence_transformers` backends. The easiest way to implement a trainer is with the `get_trainer` function. This function requires the following parameters:

- `backend`: Either "transformers" or "sentence_transformers". These are the only backends currently available.
- `task`: Either "sequence_classification" or "mlm" (see below for an explanation).
- `model_id`: The ID or path to the model you wish to fine-tune.
- `source_dir`: The path to the folder containing your training data.
- `output_path`: The path where you wish to save the trained model.

Lexos offers two types of training tasks:

- **Supervised sequence classification** trains a model to predict labels (for example: author, genre, period, topic) from text. Use `task="sequence_classification"` when you already have labelled examples and want direct predictions.
- **Masked-language-model (MLM) domain adaptation** continues pretraining on your own corpus by masking tokens and learning to recover them. Use `task="mlm"` when your corpus has specialised language (historical spelling, domain vocabulary, genre conventions) and you want a better in-domain base model before downstream tasks.

Here is an example of creating a sequence classification trainer with the `transformers` backend.

```python
trainer = get_trainer(
    backend="transformers",
    task="sequence_classification",
    model_id="Livingwithmachines/bert_1760_1900",
    source_dir="sources/data",
    output_path="model/CustomBERT",
)
```

The trainer is an instance of a backend-specific training class that inherits from `training.BaseTrainer`.

!!! note
  You can also instantiate backend-specific classes directly with

  - `TransformersSequenceClassificationTrainer`,
  - `TransformersMLMTrainer`
  - `SentenceTransformersSequenceClassificationTrainer`
  - `SentenceTransformersMLMTrainer`

To train the model, call the trainer's `train` function.

```python
result = trainer.train()
```

The result is an instance of the `TrainingResult` class. To evaluate the result, print its `metrics` property.

```python
print(result.metrics)
```

## Evaluation Metrics

You should always evaluate your model before using it for research.

For **sequence classification**, `TrainingResult.metrics` includes evaluation metrics such as:

- `eval_accuracy`: overall fraction of correct predictions.
- `eval_macro_precision`, `eval_macro_recall`, `eval_macro_f1`: average of per-label scores, giving each label equal weight.
- `eval_weighted_f1`: per-label F1 weighted by label frequency (useful for imbalanced classes).

Macro scores tell you whether minority labels are being handled well. Weighted scores can look good even if rare labels perform poorly. F1 is a single score that balances **precision** (how often predicted labels are correct) and **recall** (how many true examples were found). A high F1 usually means the model is both accurate when it predicts a label and good at finding that label in the corpus.

For **MLM/domain adaptation**, metrics are training-oriented (for example training loss and runtime fields returned by Hugging Face Trainer), and are mainly for monitoring optimisation progress rather than classification quality.

## Evaluation Helper Functions

The `training.evaluation` submodule contains helper functions to help you read your results more clearly after sequence-classification training:

- `build_classification_report`
- `build_per_label_metrics`
- `build_confusion_matrix`
- `per_label_metrics_to_dataframe`
- `confusion_matrix_to_dataframe`

For the examples below, assume:

- `y_true` = the real labels (the correct answers)
- `y_pred` = the model's predicted labels
- `label_names` = readable label names (for example `["POE", "MELVILLE", "HAWTHORNE"]`)

```python
from lexos.embeddings.training import (
    build_classification_report,
    build_per_label_metrics,
    build_confusion_matrix,
    per_label_metrics_to_dataframe,
    confusion_matrix_to_dataframe,
)
```

### `build_confusion_matrix`

Use this when you want to see **where the model confuses labels**.

```python
cm = build_confusion_matrix(y_true=y_true, y_pred=y_pred, num_labels=len(label_names))
```

The resulting matrix has the following shape:

- Rows = true labels
- Columns = predicted labels
- Diagonal numbers = correct predictions
- Off-diagonal numbers = mistakes

If many true `POE` passages appear in the `MELVILLE` column, the model often confuses those two authors.

### `build_per_label_metrics`

Use this when you want **score details for each label** (each author/category separately).

```python
per_label = build_per_label_metrics(confusion_matrix=cm, label_names=label_names)
```

The result is a dictionary with precision, recall, F1, and support for each label.

This helps answer questions like:
"Which author does the model handle well, and which author is hard?"

### `build_classification_report`

Use this when you want **one complete report** (overall + per-label + confusion matrix).

```python
report = build_classification_report(
    y_true=y_true,
    y_pred=y_pred,
    label_names=label_names,
)
```

The report is a dictionary with the following information:

- `summary`: overall scores (accuracy, macro/weighted precision/recall/F1)
- `per_label`: per-label metrics
- `confusion_matrix`: confusion matrix in list form

This is the most convenient single function for a full evaluation snapshot.

### `confusion_matrix_to_dataframe`

Use this when you want the confusion matrix in a readable labelled table for notebooks.

```python
cm_df = confusion_matrix_to_dataframe(report["confusion_matrix"], label_names)
print(cm_df)
```

This returns a pandas DataFrame with row/column names, easier to inspect and plot.

### `per_label_metrics_to_dataframe`

Use this when you want per-label metrics in a sortable/filterable table.

```python
per_label_df = per_label_metrics_to_dataframe(report["per_label"])
print(per_label_df.sort_values("f1", ascending=False))
```

This returns a pandas DataFrame where each row is one label and columns include precision, recall, F1, and support.

For sequence-classification trainer runs, Lexos also stores a detailed report at `TrainingResult.metadata["evaluation_report"]`.

## How to Use the Result

After training, the model files are saved in `TrainingResult.output_path`. Think of this folder as your model's "home folder".

To turn a trained model into a matrix for Lexos workflows, load it with `get_embedder` and then call `to_dataframe`:

```python
from lexos.embeddings import get_embedder

embedder = get_embedder(
    backend="transformers",
    model_name="model/CustomBERT",  # or TrainingResult.output_path
    pooling="mean",
)

df = embedder.to_dataframe(texts, labels=labels)
```

Here `df` is a document-by-dimension matrix (`dim_0`, `dim_1`, ...) that can be passed into downstream `classification` and `cluster` module workflows the same way you would use other embedding/DTM-like matrices.
