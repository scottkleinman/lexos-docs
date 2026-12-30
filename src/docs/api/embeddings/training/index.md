# Embedding Training

The `lexos.embeddings.training` submodule provides a shared interface for fine-tuning embedding and language models. It supports sequence classification and masked language model (MLM) domain adaptation.

Use [`get_trainer`](#lexos.embeddings.training.get_trainer) for a validated backend-specific trainer. The function accepts a supported backend and task, then constructs the appropriate trainer implementation.

## Creating a trainer

```python
from lexos.embeddings.training import get_trainer

trainer = get_trainer(
    backend="transformers",
    task="sequence_classification",
    model_id="Livingwithmachines/bert_1760_1900",
    source_dir="sources",
    output_path="models/custom-bert",
)

result = trainer.train()
```

Supported training backends are Transformers and Sentence Transformers. FastEmbed, ONNX, Ollama, and spaCy training are not implemented.

## Module API

### ::: lexos.embeddings.training.get_trainer
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.embeddings.training.BaseTrainer
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.embeddings.training.TrainingResult
    rendering:
      show_root_heading: true
      heading_level: 3

## Training API

- [Base trainers and results](base.md)
- [Evaluation helpers](evaluation.md)
- [Hugging Face Transformers trainers](transformers.md)
- [Sentence Transformers trainers](sentence_transformers.md)
