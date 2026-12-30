# Classification

Text classification is the process of assigning categories, called **labels**, to texts based on patterns learned from examples. Labels might identify authors, genres, time periods, topics, or attitudes. You begin with texts whose labels are already known, use them to train a model, and then ask the model to predict labels for new or uncertain texts. A prediction should be treated as evidence to interpret alongside close reading and historical context, not as proof of the category.

The Lexos `classification` module implements some of the more complex backend logic by exposing a public `Classifier` API. The `Classifier` takes input data, labels, and a classification pipeline. The pipeline implements different classification strategies with settings specific to each backend. Lexos ships with three built-in pipelines: `SpaCyTextCategorizerPipeline` wraps spaCy's text categorizer, `SklearnClassifierPipeline` wraps scikit-learn's classification models, and `MLPClassifierPipeline` provides a multilayer perceptron.

!!! note
    The `MLPClassifierPipeline` is currently experimental.

Typically, you will begin your classification workflow by configuring a pipeline using it to create a `Classifier` instance. Here is an example usage:

```python
from lexos.classification import Classifier, SpaCyTextCategorizerPipeline

# Configure a spaCy TextCategorizer Pipeline with options
pipeline = SpaCyTextCategorizerPipeline(
    language="en",
    epochs=10,
)

# Create a Classifier instance with texts, labels, and pipeline
classifier = Classifier(
    data=texts, # A list of text strings or spaCy Docs
    labels=labels, # A list of labels corresponding to the data items
    pipeline=pipeline,
)
```

Next, you will split your data into training and test sets.

```python
# Split the data into training and test sets
split = classifier.train_test_split(test_size=0.2, random_state=42)
```

The `test_size` parameter specifies the proportion of the dataset to include in the test split, and `random_state` ensures reproducibility of the split. In the example above, we set `test_size` to `0.2`, meaning 20% of the data will be used for testing. If we need to reproduce the exact split, we should use the same `random_state` value.

Finally, you will train ("fit") the model using the training data and then make predictions on the test data.

```python
# Train the model
classifier.fit(
    data=split["train"]["data"],
    labels=split["train"]["labels"],
)

# Predict labels for the test data
predictions = classifier.predict(split["test"]["data"])
```

The example above assumes that there is one label per document. Multiple label classification is also supported and will be discussed below.

Each document's active categories are converted internally to the spaCy `cats` score map where every positive label is set to `1.0` and all others remain `0.0`. Predicted categories are passed back to the pipeline. This allows you to pass a new text to that pipeline's model to see the predicted categories for that text:

```python
doc = pipeline.model("Some text from outside the training data.")
print(doc.cats)
```

---

## `Classifier` Constructor Options

- `data`: Normally a list of text strings or spaCy `Docs`, but a list containing a list of tokens or a Lexos `DTM`-like object can also be used.
- `labels`: For single-label classification (one label per document), a list of strings. For multiple labels per document, the input should be a list of lists with one list per document.
- `pipeline`: An instance of `BaseClassificationPipeline`. Lexos ships with `SpaCyTextCategorizerPipeline`, `SklearnClassifierPipeline`, and `MLPClassifierPipeline`.

By default, when `data` contains spaCy `Doc` objects or a Lexos `DTM`, the classifier preserves the document's tokenization. Otherwise, the text will be tokenized on the fly using the logic defined in the pipeline. Pipeline objects can be instantiated without configuration, but their settings can also be configured, as discussed below.

!!! note
    You can pass vectors from the Lexos `embedding` module as the input data. Just observe the following guidelines:

    - The embedding matrix must have shape `(n_documents, n_dimensions)`.
    - The easiest input format is a `numpy.ndarray`. If your vectors are in a pandas DataFrame, it is a good idea to convert it with `df.to_numpy()` before passing it through `Classifier`.
    - spaCy classification pipelines expect raw text/`Doc` data, so use a `scikit-learn` pipeline for precomputed embeddings.

## The SpaCy Backend

The spaCy backend is invoked by supplying a `SpaCyTextCategorizerPipeline` instance. This pipeline trains spaCy's [`TextCategorizer`](https://spacy.io/api/textcategorizer){target="_blank"} component on raw text or spaCy `Doc` objects. It preserves spaCy's tokenization when `Doc` objects are supplied, can handle either one label or several labels per text, and returns confidence scores for the categories it has learned.

The spaCy backend is a good fit when its language-processing workflow is already part of your project or when you want to work directly with spaCy `Doc` objects. This generally the case when using Lexos. It also provide access to spaCy's various built-in architectures for comparing a simple word-pattern model with more expressive neural text models.

It has the following configuration settings:

- `language`: If the model is not already available, spaCy will create a blank language object for that setting. This mainly determines which tokenizer and language pipeline are used for text preprocessing if the data is supplied as raw strings. The default language is English (`"en"`).
- `nlp`: This setting allows you to pass a specific spaCy language model like "en_core_web_sm". Note that you must first load the model with something like `nlp = spacy.load("en_core_web_sm")`, then specify it with `SpaCyTextCategorizerPipeline(nlp=nlp)`. If omitted, the class creates a blank spaCy model for the selected language.
- `exclusive_classes`: Controls whether a document is treated as single-label or multi-label. If set to `True` (the default), the spaCy component uses the single-label `textcat` pipeline. If set to `False`, it uses the multi-label `textcat_multilabel` pipeline. In normal use, Lexos automatically switches to multi-label mode when the labels are supplied as a list of lists, so you usually do not need to set this manually.
- `score_ranking`: Controls how output labels are ranked for multi-label predictions. Use `"document"` (default) to rank labels within each document, or `"global"` to rank from the overall score distribution across the full batch.
- `architecture`: Specifies a bag-of-words categorizer ("bow"), a convolutional text categorizer ("cnn"), an "ensemble" categorizer, or a dictionary containing custom architecture settings. See below for further notes on architecture configuration.
- `epochs`: Sets how many training passes the spaCy model performs over the examples. Higher values can improve performance, but also increase runtime. Small datasets often benefit from a modest number of epochs. The default is 10.

### SpaCy `TextCategorizer` Architectures

SpaCy's `TextCategorizer` supports a number of different classification models. Supported string values in the current Lexos wrapper are:

- `"bow"` — linear bag-of-words text categorizer
- `"cnn"` — convolutional text categorizer using spaCy's CNN reduce configuration
- `"ensemble"` — spaCy's ensemble-style text categorizer configuration

#### Bag of Words (`"bow"`)

The bag-of-words categorizer represents a text through word and n-gram counts. It does not preserve sentence structure or word order beyond the chosen n-gram pattern.

Choose `"bow"` for a simple baseline, a small teaching corpus, or an experiment where recurring vocabulary is expected to distinguish the categories. It is usually easier to interpret and less computationally demanding than the neural alternatives.

#### Convolutional Neural Network (`"cnn"`)

The convolutional categorizer uses token and sequence representations to learn patterns over local stretches of text before producing category scores.

Choose `"cnn"` when useful signals may depend on combinations or sequences of words rather than isolated vocabulary alone. It can capture more expressive patterns, but it generally requires more data, memory, and training time.

#### Ensemble (`"ensemble"`)

The ensemble combines bag-of-words and neural sequence models so that the final categorizer can draw on both vocabulary patterns and contextual patterns.

Choose `"ensemble"` when you want spaCy to combine the strengths of simple and neural approaches, especially when your corpus contains texts of varied lengths. It is a flexible general-purpose option, but it is also the most computationally demanding of the three preset architectures.

Lexos uses preset configurations when setting up the classification architecture, but you can modify them by passing a custom spaCy architecture dictionary. The dictionary is validated and merged with Lexos defaults such as `exclusive_classes` and `no_output_layer` if they are not already supplied. Here is an example:

```python
custom_pipeline = SpaCyTextCategorizerPipeline(
    exclusive_classes=False,
    architecture={
        "@architectures": "spacy.TextCatBOW.v3",
        "exclusive_classes": False,
        "ngram_size": 2,
        "length": 262144,
    },
)
```

For information on spaCy text classification architectures and their settings, see [https://spacy.io/api/architectures#textcat](https://spacy.io/api/architectures#textcat){target="_blank"}.

### Multi-Label Classification

When a document can legitimately belong to more than one category, provide labels as a list of lists, where each sublist contains the categories for one document. Lexos automatically detects this pattern and switches the spaCy backend to `textcat_multilabel` without requiring any manual `exclusive_classes` configuration. The `exclusive_classes` field is retained as an explicit override when you want to force single-label behavior, but most users can leave it at its default value.

Here is an example of a multi-label classification setup:

```python
texts = [
    "medieval cathedral architecture and stonework",
    "industrial factories and workers",
    "medieval history and political change",
]
labels = [
    ["history", "architecture"],
    ["economics", "industry"],
    ["history", "politics"],
]

pipeline = SpaCyTextCategorizerPipeline()

classifier = Classifier(data=texts, labels=labels, pipeline=pipeline)
classifier.fit(data=texts, labels=labels)
```

### Inspecting Raw Scores

The public classifier API exposes `predict_scores()` so you can inspect the underlying confidence values before the final label selection step. Scores are ranked according to the configured `score_ranking` mode, and the returned labels reflect the selected top-scoring categories for each document.

```python
scores = classifier.predict_scores(texts)
print(scores)
```

This is especially helpful for multi-label tasks when you want to see which labels are strongly activated for a document and how the rank order is decided.

!!! note "How Score Ranking Works"
    The `score_ranking` parameter determines how the predicted labels are ordered for multi-label classification tasks.
    - `"document"`: Ranks labels within each document based on their confidence scores. This is the default behavior.
    - `"global"`: Ranks labels according to their scores across the entire batch of predictions.

    Document ranking is the default and generally aligns better with human intuition for multi-label classification tasks. Each document gets its own top labels, preserving its document-specific signal and avoiding corpus-wide bias from dominating a single document's prediction.

    Global ranking, on the other hand, can be useful for understanding label importance across the entire dataset. It favors labels that are consistently strong across the dataset and is useful when you want corpus-level priors to dominate. However, it can sometimes suppress labels that are important for individual documents, thereby obscuring document-specific nuances.

---

## The scikit-learn Backend

Lexos also includes a `SklearnClassifierPipeline`, which allows you to use scikit-learn's vectorizers and estimators for textual classification. By default, the pipeline converts raw text into TF-IDF word features and fits a logistic regression model. It can also accept an existing Lexos `DTM`, a matrix of document embeddings, or a custom scikit-learn vectorizer and estimator.

Choose scikit-learn when you want a conventional, reproducible text-classification workflow with extensive control over feature construction and the classifier itself. It is a good fit for comparing models, inspecting weighting choices, using precomputed features, or applying a well-understood statistical baseline to a corpus.

The scikit-learn backend has the following configuration settings:

- `vectorizer`: Optional text vectorizer to transform raw text before fitting. The default `TfidfVectorizer` is not mandatory: users can pass a custom scikit-learn `vectorizer`, or provide a precomputed Lexos `DTM` whose weighting has already been configured (that will override the default).
- `estimator`: Underlying scikit-learn estimator (for example `RandomForestClassifier` or `LinearSVC`).
- `max_iter`: Maximum number of optimization iterations for iterative solvers such as `LogisticRegression` and `LinearSVC`. An iterative solver repeatedly updates the model coefficients until it converges or reaches this limit. The default is 1000.
- `score_ranking`: Controls the ordering of labels for multi-label predictions. Use `"document"` (default) to rank labels within each document, or `"global"` to rank labels according to their scores across the full prediction batch.
- `multi_label_wrapper`: Optional factory that wraps a base estimator for multi-label tasks. Receives a base estimator and returns a multi-label-compatible estimator.

Here is an example of basic usage:

```python
from lexos.classification import Classifier, SklearnClassifierPipeline

pipeline = SklearnClassifierPipeline()
classifier = Classifier(data=texts, labels=labels, pipeline=pipeline)
classifier.fit(data=texts, labels=labels)
predictions = classifier.predict(texts)
print(predictions)
```

!!! note "Technical Note"
    Internally, `SklearnClassifierPipeline` performs single-label tasks using [`TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html#tfidfvectorizer){target="_blank"} for feature extraction and [`LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html){target="_blank"} for classification. However, `TfidfVectorizer` can be overridden by configuring a different vectorizer or passing the data as a Lexos `DTM`. Multi-label tasks use [`MultiLabelBinarizer`](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.MultiLabelBinarizer.html){target="_blank"} to encode the labels and [`OneVsRestClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.multiclass.OneVsRestClassifier.html){target="_blank"} (with a default `LogisticRegression` base estimator) for classification.

### Weighting Through a DTM vs a scikit-learn Vectorizer

A Lexos `DTM` (or pretrained embedding) can also be used to control the feature weighting *before* the classifier is called. When you build a `DTM` with parameters such as `tf_type`, `idf_type`, `dl_type`, or `norm`, you are choosing the upstream weighting scheme in advance. If you then pass a fitted `DTM` to `Classifier` without setting a `vectorizer` in `SklearnClassifierPipeline`, the pipeline will consume the already weighted matrix directly and not apply a new scikit-learn vectorizer at prediction time.

This is functionally similar to setting a custom scikit-learn vectorizer on the pipeline, but the weighting is fixed earlier in the `DTM`-building step rather than inside the classifier itself. In other words: a `DTM` gives you a way to bake the normalization policy into the feature matrix, while a custom scikit-learn `vectorizer` lets you choose the tokenization and weighting policy inside the classifier backend.

!!! note "Tokenization and `Doc` Preservation"
  If the input data consists of spaCy `Doc` objects, or a Lexos `DTM` carrying spaCy docs, the scikit-learn backend preserves the original spaCy tokenization by default. However, if a scikit-learn vectorizer is configured explicitly, the text is passed to that vectorizer and the tokenization policy is effectively overridden by the scikit-learn pipeline. You should supply a custom vectorizer only when you want to replace the spaCy-derived tokenization with a different downstream tokenization strategy.

### Single- and Multi-Label Training

This backend supports both single-label and multi-label training.

Example multi-label usage:

```python
texts = [
    "medieval architecture and history",
    "industrial labor and economics",
]
labels = [
    ["history", "architecture"],
    ["economics", "industry"],
]

classifier = Classifier(
    data=texts,
    labels=labels,
    pipeline=SklearnClassifierPipeline(),
)

classifier.fit(data=texts, labels=labels)
print(classifier.predict(texts))
```

When multi-label predictions are returned, the pipeline keeps each document's predicted labels as a Python list of strings. This makes the user-facing output easier to read and matches the underlying per-document label structure used during training and scoring.

### Using a Specialized Estimator

You can swap in a different scikit-learn estimator by passing it to `SklearnClassifierPipeline` when you construct the pipeline. The following examples use a `RandomForestClassifier` and then substitute a linear SVM for `LogisticRegression`.

```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC

# Single-label example: use a Random Forest instead of LogisticRegression
rf_pipeline = SklearnClassifierPipeline(
    vectorizer=TfidfVectorizer(ngram_range=(1, 2)),
    estimator=RandomForestClassifier(
        n_estimators=200,
        random_state=42,
    ),
)

# Single-label example: use a linear SVM instead of LogisticRegression
svc_pipeline = SklearnClassifierPipeline(
    vectorizer=TfidfVectorizer(),
    estimator=LinearSVC(C=1.0),
)

classifier = Classifier(data=texts, labels=labels, pipeline=rf_pipeline)
classifier.fit(data=texts, labels=labels)
```

The `vectorizer` controls how raw text is converted into features, and the `estimator` controls the actual classification model. This is the cleanest way to plug in a specialized model for ordinary single-label tasks.

!!! note
    Choosing a custom estimator is task specific. For literary, historical, and archival text analysis, the most useful classifiers are usually the ones that handle sparse, high-dimensional text features well. A practical shortlist would include:

    - [`LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html){target="_blank"} (easy to interpret and good for genre, period, authorship, topic, and sentiment tasks)
    - [`LinearSVC`](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html){target="_blank"} (good for large corpora with sparse feature space)
    - [`MultinomialNB`](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.MultinomialNB.html){target="_blank"} (fast and simple, particularly useful for short texts or smaller exploratory corpora)
    - [`ComplementNB`](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.ComplementNB.html){target="_blank"} (good alternative to MultinomialNB for texts of different lengths)
    - [`OneVsRestClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.multiclass.OneVsRestClassifier.html){target="_blank"} with LogisticRegression or LinearSVC (best choice for multi-label DH tasks such as multiple genres, themes, or subject tags per document)

### What the Common Estimators Do

- **Logistic regression** learns a weighted combination of features for each category. Choose it as a dependable and comparatively interpretable baseline; its learned coefficients can help show which terms contribute to a prediction.
- **Linear SVM (`LinearSVC`)** separates categories with a high-dimensional linear boundary. Choose it for a large corpus with many sparse term features when predictive performance is the priority.
- **Multinomial naive Bayes** uses simple assumptions about word counts and category frequencies. Choose it for a fast baseline, short texts, or an exploratory project with limited computing time.
- **Complement naive Bayes** adjusts naive Bayes to account better for uneven class sizes and text lengths. Choose it when common categories or long documents might dominate a regular Multinomial naive Bayes model.
- **Random forest** combines many decision trees, each trained on a different sample of data or features. Choose it when experimenting with non-linear relationships or mixed numerical features, but do not assume it will outperform simpler linear models on high-dimensional TF-IDF text.
- **One-vs-rest** trains a separate binary classifier for each label. Choose it when one document may receive several labels, such as genre, theme, and geographic setting.

### Custom Multi-label Wrappers (Advanced Usage)

For multi-label data, the default behavior is to build a `OneVsRestClassifier` around a logistic regression base estimator. If you want to customize that wrapper, you can pass a configured estimator with the `multi_label_wrapper`.

```python
from sklearn.ensemble import RandomForestClassifier

multi_pipeline = SklearnClassifierPipeline(
    vectorizer=TfidfVectorizer(),
    multi_label_wrapper=lambda base_estimator: OneVsRestClassifier(
        RandomForestClassifier(n_estimators=200, random_state=42)
    ),
)
```

## The MLP Backend

`MLPClassifierPipeline` provides an experimental multilayer perceptron classification backend built on scikit-learn's `MLPClassifier`. The pipeline accepts raw text, tokenized items, or a pandas DataFrame of precomputed features. For raw text it creates a document-term matrix, optionally includes adjacent-word bigrams, scales the features, and trains a neural network. Its `execute_training()` method can additionally calculate a holdout report, cross-validation metrics, and a final model fitted on all training texts.

Choose the MLP when you want to explore a non-linear neural classifier while continuing to work with Lexos text features and scikit-learn. It can be useful for a small, controlled experiment comparing a neural method with logistic regression, SVM, or spaCy.

Do not choose it solely because it is neural. The current implementation runs through scikit-learn on the CPU, and MLP models generally require more tuning and are harder to interpret than linear baselines. They can also be unstable on small humanities corpora. For an ordinary single-label project, begin with `SklearnClassifierPipeline`; move to the MLP when you have enough data to evaluate and compare it meaningfully.

```python
from lexos.classification import MLPClassifierPipeline

pipeline = MLPClassifierPipeline(
    hidden_layer_sizes=(64,),
    min_df=2,
    include_bigrams=True,
    run_holdout=True,
    run_cv=True,
    cv_splits=2,
    random_state=42,
)

results = pipeline.execute_training(texts, labels)
print(results["holdout_metrics"])
print(results["cv_mean_metrics"])
```

## Saving and Loading Trained Models

The built-in backend pipelines expose `save()` and `load()` methods, so you can persist a fitted classifier and reuse it later without re-fitting the model. This is useful for repeated experiments, long-running training jobs, and deployment pipelines where you want a trained model to be reusable across sessions.

The `save()` and `load()` methods live on the pipeline object itself and preserve both the fitted model state and the configuration used to create it.

!!! tip "When to Save a Model"
    Use `save()` when you want to reuse a trained model later without retraining, especially when you are working with a fixed corpus or when the model will be applied to new texts across multiple sessions. Retraining is still the right choice when your labels, training data, or pipeline configuration have changed and you want to update the model to reflect the newest source material.

Here are some examples:

```python
from lexos.classification import SpaCyTextCategorizerPipeline

pipeline = SpaCyTextCategorizerPipeline(
    language="en",
    epochs=10,
    score_ranking="document",
)

# fit the model as usual
classifier = Classifier(data=texts, labels=labels, pipeline=pipeline)
classifier.fit(data=texts, labels=labels)

pipeline.save("./saved_models/my_spacy_pipeline")
restored = SpaCyTextCategorizerPipeline.load("./saved_models/my_spacy_pipeline")
print(restored.predict(texts))
```

The same pattern works for the scikit-learn backend:

```python
from lexos.classification import SklearnClassifierPipeline

pipeline = SklearnClassifierPipeline(
    max_iter=2000,
    score_ranking="document",
)

classifier = Classifier(data=texts, labels=labels, pipeline=pipeline)
classifier.fit(data=texts, labels=labels)

pipeline.save("./saved_models/my_sklearn_pipeline")
restored = SklearnClassifierPipeline.load("./saved_models/my_sklearn_pipeline")
print(restored.predict(texts))
```

Lexos saves the backend configuration together with the trained model. For spaCy, this means the textual classification component configuration and model weights are preserved on disk. For scikit-learn, the fitted estimator, vectorizer, label encoder, and pipeline settings are serialized together. In both cases, reloading restores the same classification behavior and ranking mode without requiring the original training script.

!!! important
    For the spaCy backend, use a directory path like `my_model/`. The scikit-learn backend saves a single `joblib` file. No file extension is not required, but common extensions are `.joblib` and `.pkl`.
