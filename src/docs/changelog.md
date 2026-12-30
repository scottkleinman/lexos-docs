# Changelog

This page records notable changes to released versions of Lexos.

## v0.3.0 (forthcoming)

- Improved `llm_labeler` API in `topic_modeling.mallet` makes it easier to develop custom client classes for AI model access.
- New `scrubber.tags.extract_element` function to extract the first matching HTML/XML element and return it as a string (useful for pipelines when downstream steps should process only a selected sub-tree of the original document).
- New `mlp_pipeline` module for `classification` for multi-layer perceptron classification.
- New `embeddings` module for infering from pretrained language models and fine-tuning models for semantic similarity, classification, clustering, and related analyses.

## v0.2.2

- Minor bug fixes to spaCy model CLI installation.

## v0.2.1

- Smoother spaCy model installation process.
- A refactored `mallet` module now provides access to both Java and [`pyrmallet`](https://github.com/mimno/RustMallet/tree/main/pyrmallet){target="_blank"} backends. This allows users to install the Rust version of MALLET with `pip install pyrmallet`, rather than the more complicated procedure of installing and configuring MALLET and the JDK.

## v0.2.0

- Performance optimizations and bug fixes throughout.
- A simplified public API.
- Better HTML and XML tag handling in Scrubber.
- New and improved clustering visualizations.
- Improved plotting functions in Bootstrap Consensus clustering.
- Silhouette score analysis for KMeans clustering.
- More advanced topic modelling features, including termite plots, customisable labels, and LLM-generated labels with local or cloud-based models.
- A new Classification module that performs text classification using a variety of architectures.
- A new Structural Stylometry module that allows you to assess the significance of punctuation and whitespace patterns in your documentation.
- Language model training features.
- Improved documentation and tutorials for new users in a separate [lexos-docs](https://github.com/scottkleinman/lexos-docs){target="_blank"} repository.
