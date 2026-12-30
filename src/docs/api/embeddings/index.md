# Embeddings

The `embeddings` module provides a common interface for generating document embeddings from multiple backends while returning a consistent NumPy array or DataFrame output shape.

## Module API

### ::: lexos.embeddings.get_embedder
    rendering:
      show_root_heading: true
      heading_level: 3

## Core abstractions

- [Base Embedder](base.md)

## Model training

- [Training overview](training/index.md)
- [Base trainers and results](training/base.md)
- [Evaluation helpers](training/evaluation.md)
- [Hugging Face Transformers trainers](training/transformers.md)
- [Sentence Transformers trainers](training/sentence_transformers.md)

## Backend implementations

- [spaCy](spacy.md)
- [Transformers](transformers.md)
- [Sentence Transformers](sentence_transformers.md)
- [FastEmbed](fastembed.md)
- [Ollama](ollama.md)
