# Hugging Face Transformers Trainers

These trainers implement sequence classification and masked language model domain adaptation using Hugging Face Transformers.

## Sequence classification

The sequence classification trainer reads labeled `.txt` files from subdirectories or a corpus directory, derives labels from filename prefixes, splits the data into train and test sets, and trains a sequence classification model.

### ::: lexos.embeddings.training.transformers.TransformersSequenceClassificationTrainer
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.embeddings.training.transformers.TransformersSequenceClassificationTrainer.train
    rendering:
      show_root_heading: true
      heading_level: 3

## Masked language model

The MLM trainer adapts a base model to the vocabulary and conventions of a text corpus.

### ::: lexos.embeddings.training.transformers.TransformersMLMTrainer
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.embeddings.training.transformers.TransformersMLMTrainer.train
    rendering:
      show_root_heading: true
      heading_level: 3
