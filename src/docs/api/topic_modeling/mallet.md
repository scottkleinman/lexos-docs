
# Mallet

Topic modeling is a statistical method for discovering abstract themes or "topics" within a collection of documents. MALLET is a mature tool for topic modeling used widely in the Humanities. It is a Java package that needs to be installed separately from Lexos. The Lexos `mallet` module provides a straightforward wrapper for running MALLET, managing outputs, and creating visualizations of your topic model.

The current public API is exported from `lexos.topic_modeling.mallet` and includes both the Java-backed `Mallet` implementation and the optional `PyRMallet` backend.

## Public API

### ::: lexos.topic_modeling.mallet.MALLET_BINARY_PATH
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.read_file
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.read_dirs
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.import_files
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.import_docs
    rendering:
      show_root_heading: true
      heading_level: 3

## Model Classes

### ::: lexos.topic_modeling.mallet.Mallet
    rendering:
      show_root_heading: true
      heading_level: 3

`JavaMallet` is an alias for `Mallet` retained for callers that prefer an explicit
backend name.

### ::: lexos.topic_modeling.mallet.PyRMallet
    rendering:
      show_root_heading: true
      heading_level: 3

## Import and Preprocessing Methods

### ::: lexos.topic_modeling.mallet.Mallet.import_data
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.import_dir
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.import_docs
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.import_file
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.prune
    rendering:
      show_root_heading: true
      heading_level: 3

## Training and Inference Methods

### ::: lexos.topic_modeling.mallet.Mallet.train
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.infer
    rendering:
      show_root_heading: true
      heading_level: 3

## Result Methods

### ::: lexos.topic_modeling.mallet.Mallet.load_topic_term_distributions
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.get_keys
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.get_top_docs
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.get_topic_term_probabilities
    rendering:
      show_root_heading: true
      heading_level: 3

## Visualization Methods

### ::: lexos.topic_modeling.mallet.Mallet.plot_termite
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.plot_termite_plotly
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.plot_categories_by_topic_boxplots
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.plot_categories_by_topics_heatmap
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.topic_clouds
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.Mallet.plot_topics_over_time
    rendering:
      show_root_heading: true
      heading_level: 3

## Metadata Methods

### ::: lexos.topic_modeling.mallet.Mallet.set_metadata
    rendering:
      show_root_heading: true
      heading_level: 3

## PyRMallet overrides

`PyRMallet` overrides the following methods so that they use its Rust-backed
implementation and output MALLET-compatible artifacts.

### ::: lexos.topic_modeling.mallet.PyRMallet.import_data
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.PyRMallet.prune
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.PyRMallet.train
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.PyRMallet.infer
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.PyRMallet.set_metadata
    rendering:
      show_root_heading: true
      heading_level: 3

## Backend implementation notes

The default `Mallet` class uses the Java MALLET backend, while the optional `PyRMallet` backend is exposed as `PyRMallet` and can be selected by passing `backend="pyrmallet"` to `Mallet` or by instantiating `PyRMallet` directly.
