# The Embeddings Module

The Lexos `embeddings` module provides for features for you to load vectors from pre-trained models and use them to generate embeddings (vector matrices) for your own documents.

An embedding is a list of numbers that represents the meaning of text.

- Similar terms (e.g. words) get similar number patterns (vectors).
- Similar documents get similar number patterns.
- This lets you measure similarity of terms, cluster documents, or build search tools.

You can think of an embedding as a list of coordinates on a map of meaning.

!!! important
    Before proceeding further, it is recommended that you read [Understanding Embeddings](understanding_embeddings.md), which introduces concepts and terminology that are used in the discussion below.

## Embeddings in Lexos

Lexos provides access both to individual word vectors and to full vectors for documents through the `dtm` and `embedding` modules:

- The `dtm` module provides access to count and frequency vectors for individual tokens.
- If you tokenise your documents using one of spaCy's `_md` or `_lg` models, you have access to static embeddings for individual terms, as well as pooled embeddings for spaCy `Doc` and `Span` objects.
- You can also load a variety of pre-trained models from other third parties to infer embeddings for of documents.

Regardless of which type of embedding you use, the embedding is a matrix of document rows and column values that can be fed to other Lexos functions, such as the tools in the [`clustering`](../clustering/) module. Many Lexos functions will accept a `DTM` object as input, and other types of embeddings can be transformed into a compatible format with minimal effort.

## Embedding Backends

Lexos uses a **backend** to connect to a specific embedding ecosystem (spaCy, ONNX/FastEmbed, Ollama, SentenceTransformers, or Hugging Face Transformers).

All backends share one public API:

- `embed(docs)` generates a NumPy array.
- `to_dataframe(docs, labels=...)` generates a DTM-like pandas DataFrame.

Switching backends changes the backend setup and model choice; it does not change your downstream clustering/similarity workflow.

The following backends are currently available:

1. `spacy`: The easiest setup, as it requires no additional dependencies.
2. `fastembed` (or alias `onnx`): For fast CPU performance on large corpora.
3. `sentence_transformers` (or alias `st`): For strong general semantic similarity quality.
4. `transformers` (or alias `hf`): For maximum model control over settings such as pooling and custom checkpoints.
5. `ollama`: For local-server workflows and model management outside Python.

Lexos works out of the box with the `spacy` backend; however, other backends must be installed separately. Installation instructions and backend-specific parameters are documented in each backend section below.

---

## Getting Embeddings

Lexos ships with the `spacy` backend installed. Other backends must be installed separately, and their usage will be discussed in separate sections below.

To generate embeddings for your documents, import the `get_embedder` function from the `embeddings` module and call it with a backend and model.

```python
from lexos.embeddings import get_embedder

embedder = get_embedder(backend="spacy", model="en_core_web_md")
```

`get_embedder` is a helper function that sets up an instance of a backend embedder class. All backends share a set of common parameters defined in the `BaseEmbedder` class. These parameters are detailed in the **Shared Parameters** section below.

!!! note
    You can also create instances of backend classes directly using the `FastEmbedder`, `OllamaEmbedder`, `SpacyEmbedder`, `SentenceTransformersEmbedder`, and `TransformersEmbedder` classes, which inherit from `BaseEmbedder`.

Once you have created an embedder instance, you can infer vectors for your documents in the form of a NumPy array using the `embed` method. In the example below, we use three short texts with labels so that we can also construct a DTM-compatible structure. This can be viewed as a pandas DataFrame with `to_dataframe`.

```python
texts = [
    "Call me Ishmael.",
    "It is a truth universally acknowledged...",
    "Happy families are all alike...",
]
labels = ["moby_dick.txt", "pride_and_prejudice.txt", "anna_karenina.txt"]

vectors = embedder.embed(docs)                # NumPy array
df = embedder.to_dataframe(docs, labels=labels)  # pandas DataFrame
```

---

### Shared Parameters

The shared parameters defined in `BaseEmbedder` are:

- `normalize`: If `True` (default), output vectors are L2-normalised to unit length. See below for further discussion.
- `long_doc_strategy`: Controls how long documents are handled with pooling. See below for further discussion.
- `chunk_size`: Target chunk size in tokens for chunk-based strategies (default is 350).
- `chunk_overlap`: Number of overlapping tokens between chunks (`chunk_overlap` must be `< chunk_size`). The default is 50.

If you are comparing whole books or long chapters, `mean_pool_chunks` is usually the best first choice.

All Lexos backends produce document-level vectors, so each document in your corpus gets one row in the matrix (or more than one row if you choose "expand" as your `long_doc_strategy`).

---

### Normalisation and Pooling

Normalisation is the process of rescaling the final vector length. By default, Lexos applies L2 normalization in `BaseEmbedder` so vectors have unit length. This makes cosine similarity comparisons more stable and keeps behavior consistent across backends. Set `normalize=False` only if you explicitly need raw vector magnitudes for a specific experiment.

Pooling refers to how token-level vectors become are converted to a single document vector. This is controlled by the `long_doc_strategy` setting. The three `long_doc_strategy` modes are:

- `truncate` (default): Sends the full text to the backend and lets the backend tokenizer/context limit truncate as needed.
- `mean_pool_chunks`: Splits long documents into overlapping word chunks, embeds each chunk, and averages chunk vectors back to one vector per document.
- `expand`: Splits long documents into overlapping chunks and keeps each chunk as its own row (useful when you want passage-level analysis).

The `sentence_transformers`, `fastembed`, `spacy`, and `ollama` backends use pooling behavior defined by their underlying model/library (not all expose a user parameter). For these backends, setting `long_doc_strategy="mean_pool_chunks"` functions as second pooling layer at the document-chunk level in Lexos.

The `transformers` backend allows you to set pooling behaviour directly with `pooling="mean"` or `pooling="cls"`. If the latter is set, Lexos uses the embedding of the first token (the special `[CLS]` token in BERT-like models) as the single representation of the whole text, instead of averaging all token embeddings.

---

## Saving and Loading Embeddings

`BaseEmbedder` includes backend-agnostic persistence helpers:

- `save(vectors, path, labels=None, metadata=None, compression="zstd")`
- `load(path)` -> `(vectors, labels, metadata)`

Embeddings are saved as a parquet file plus a JSON sidecar manifest (`*.meta.json`)
with backend/config metadata and shape information.

```python
embedder = get_embedder("fastembed", model_name="BAAI/bge-small-en-v1.5")
vectors = embedder.embed(texts)

embedder.save(
    vectors=vectors,
    path="cache/my_embeddings.parquet",
    labels=labels,
    metadata={"project": "my_experiment"},
)

loaded_vectors, loaded_labels, loaded_meta = embedder.load(
    "cache/my_embeddings.parquet"
)
```

---

## Backend Requirements and Use Cases

### SpaCy

The `spacy` backend is the simplest backend to set up and is a good choice if you are new to embeddings.

It requires you to download a compatible spaCy model with vectors (`_md`, `_lg`, or `_trf` preferred; `_sm` models usually have weak/no static vectors). To download a model, follow the [spaCy installation guide](https://spacy.io/usage/models){target="_blank"}.

Then create a spaCy embedder with your chosen model (`en_core_web_md`) in the example below:

```python
embedder = get_embedder("spacy", model="en_core_web_md")
```

You can also instantiate a `SpacyEmbedder` directly if needed.

---

### FastEmbed/ONNX

ONNX (Open Neural Network Exchange) is an open standard `.onnx` file format that stores a model's neural network architecture and weights. [ONNX Runtime](https://onnxruntime.ai/){target="_blank"} is the underlying execution engine that runs those files quickly on CPUs or GPUs without needing heavy training frameworks like PyTorch or TensorFlow installed. FastEmbed is an open-source Python library specifically designed for lightweight, fast text, sparse, and multimodal embedding generation. Under the hood, FastEmbed downloads pre-quantized `.onnx` models from the [Hugging Face](https://huggingface.co/models){target="_blank"} website, sets up the tokenizer, runs inference via ONNX Runtime, handles pooling and normalization automatically, and yields clean NumPy arrays.

The FastEmbed backend is ideal if you want very good speed on CPU or you want a scalable corpus embedding without a GPU. It requires that you install Lexos with ONNX extra support.

```bash
uv add "lexos[embeddings-onnx]"
```

or

```bash
pip install lexos[embeddings-onnx]
```

When creating the embedder, set the backend to `fastembed` or `onnx` and provide the path to the model.

```python
embedder = get_embedder("fastembed", model_name="BAAI/bge-small-en-v1.5")
```

You can use "onnx" as an alias of "fastembed" when creating the embedder. You can also instantiate a `FastEmbedder` directly if needed.

You can find a large catalogue of ONNX embeddings on the [Hugging Face](https://huggingface.co/models?library=onnx){target="_blank"} website.

!!! note
    Hugging Face also provides a method of converting standard BERT/RoBERTa/DeBERTa model to ONNX locally in one step using Hugging Face Optimum ONNX. This is especially useful for historical models. For example:

    ```bash
    pip install "optimum-onnx[onnxruntime]"
    optimum-cli export onnx --model Livingwithmachines/bert_1760_1900 --task feature-extraction ./bert_1760_1900_onnx/
    ```

    Once exported, load it directly in Python with `ORTModelForFeatureExtraction` from `optimum.onnxruntime` and PyTorch `AutoTokenizer`. This will give you identical embeddings to PyTorch with noticeably faster CPU throughput and zero PyTorch runtime overhead during inference.  For further information, see the [Optimum ONNX Runtime documentation](https://huggingface.co/docs/optimum-onnx/onnxruntime/overview){target="_blank"}

Here are a number of ready-to-Use ONNX Models by task:

**Semantic Clustering and Text Similarity:**

- [`onnx-community/multilingual-e5-base-ONNX`](https://huggingface.co/onnx-community/granite-embedding-97m-multilingual-r2-ONNX/blob/main/onnx/model.onnx){target="_blank"}: A 768-dimensional XLM-RoBERTa-based model supporting 94 languages. It works well for comparing translated editions, cross-lingual archival records, and non-English corpora without needing a GPU.
- [`onnx-community/granite-embedding-97m-multilingual-r2-ONNX`](https://huggingface.co/collections/adorkin/multilingual-text-embedding-models){target="_blank"}: A compact (~97M parameter) multilingual embedding model that runs quickly on standard laptop CPUs while keeping memory overhead low.
- [`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`](https://qdrant.github.io/fastembed/examples/Supported_Models/){target="_blank"}: Available directly in [FastEmbed's supported ONNX catalog](https://huggingface.co/onnx-community/multilingual-e5-base-ONNX){target="_blank"}, making it ideal for fast sentence-level clustering across European languages.

**Fast English Corpus Exploration and Stylometry:**

- [`BAAI/bge-small-en-v1.5`](https://github.com/qdrant/fastembed){target="_blank"}: At roughly 67 MB in quantized ONNX form, this 384-dimensional model processes thousands of literary chunks or essays on a CPU in seconds.
- [`nomic-ai/nomic-embed-text-v1.5`](https://qdrant.github.io/fastembed/examples/Supported_Models/)target="_blank"{}: Supports long context windows (up to 8,192 tokens) in ONNX, allowing you to embed full chapters, letters, or long essays without aggressive chunking.

**Zero-Shot Classification and Archival Tagging:**

- [`cross-encoder/nli-deberta-v3-small`](https://huggingface.co/models?library=onnx){target="_blank"}: Available with ONNX weights on [Hugging Face](https://huggingface.co/models?library=onnx&p=4&sort=downloads){target="_blank"}, this model lets you classify historical passages into custom thematic categories (e.g., political, religious, economic) without training data.

**Named Entity Recognition (NER):**

- [`harry-kpv-hf/ai-rec-ner-onnx-model`](https://huggingface.co/harry-kpv-hf/ai-rec-ner-onnx-model){target="_blank"}: A lightweight, pre-exported ONNX token-classification model useful as a fast baseline for extracting person names and geographic locations from digitized texts.

---

### Ollama

[Ollama](https://ollama.com/){target="_blank"} is an open-source tool that lets you download, manage, and run large language models and embedding models directly on your own computer — offline and without relying on cloud APIs. It bundles a model's weights, configuration, and optimized inference engine into a single package that you can download from the Ollama website and run from your terminal. It is a good choice if you want a local model on your own computer or if you want to host a model yourself for others to use. It requires that you install Lexos with Ollama client support:

 ```bash
 uv add "lexos[embeddings-ollama]"
 ```

or

```bash
pip install lexos[embeddings-ollama]
```

Next, install and run [Ollama](https://ollama.com/){target="_blank"}. The, from your terminal, "pull" an embedding model:

 ```bash
 ollama pull nomic-embed-text
 ```

To create your embedder, call `get_embedder` with the `ollama` backend, the name of the model, and the url of the host running the model:

```python
embedder = get_embedder(
    "ollama",
    model="nomic-embed-text",
    host="http://localhost:11434",
)
```

You can also instantiate an `OllamaEmbedder` directly if needed.

For Digital Humanities experimentation on a standard laptop using Ollama, a good starting model is [`nomic-embed-text`](https://ollama.com/library/nomic-embed-text){target="_blank"} for long English passages (such as full letters or chapters) and [`bge-m3`](https://ollama.com/library/bge-m3){target="_blank"} or [`qwen3-embedding:0.6b`](https://ollama.com/batiai/qwen3-embedding){target="_blank"} for multilingual corpora. [`mxbai-embed-large`](https://ollama.com/library/mxbai-embed-large){target="_blank"} performs well for sentence- or paragraph-level clustering, provided chunks stay under ~350 words.

!!! tip
    Watch out for task prefixes: Several Ollama embedding models expect a short instruction prefix prepended to your text. For example, `nomic-embed-text` performs noticeably better when you prefix texts with `clustering:`  or `classification:`  (or `search_document:`  / `search_query:` ), while `mxbai-embed-large` expects `Represent this sentence for searching relevant passages:`  on search queries. For further information, see Morphllm.com's ["Best Ollama Embedding Models 2026"](https://www.morphllm.com/ollama-embedding-models){target="_blank"} and Matt Williams' video [Don't Embed Wrong](https://www.youtube.com/watch?v=76EIC_RaDNw&t=79){target="_blank"}.

---

### SentenceTransformers

[SentenceTransformers](https://sbert.net/) is a popular open-source Python framework built on top of PyTorch and Hugging Face `transformers` (see below) that specializes in turning whole sentences, paragraphs, and short documents into high-quality, ready-to-use embeddings.

While standard transformer models like BERT are trained primarily to predict missing individual words — and require extra setup to produce good passage-level vectors — `SentenceTransformers` modifies and fine-tunes those models specifically so that passages with similar meanings land close together in vector space.

The `SentenceTransformers` backend is a good choice when you want high-quality semantic embeddings out of the box, when you are doing similarity search, clustering, or retrieval tasks, or when you may need multilingual sentence-level models.

To install Lexos with `SentenceTransformers` support, use:

```bash
uv add "lexos[embeddings-st]"
```

or

```bash
pip install lexos[embeddings-st]
```

Example:

```python
embedder = get_embedder("sentence_transformers", model_name="all-MiniLM-L6-v2")
```

You can use "st" as an alias of "sentence_transformers" when creating the embedder. You can also instantiate a `SentenceTransformersEmbedder` directly if needed.

Here are some suggested `sentence_transformers` models hosted on [Hugging Face](https://huggingface.co/models?library=onnx){target="_blank"}. To use them, just pass the repo ID into `model_name`:

- `sentence-transformers/all-MiniLM-L6-v2`
- `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- `intfloat/multilingual-e5-base`
- `intfloat/multilingual-e5-large`
- `BAAI/bge-base-en-v1.5`
- `BAAI/bge-m3`

As a practical recommendation, it makes sense to start with `intfloat/multilingual-e5-base` (multilingual) or `sentence-transformers/all-MiniLM-L6-v2` (English). Move to `transformers` when you need a specialized historical/domain checkpoint or deeper control over embedding behavior.

---

### Transformers

[Hugging Face `transformers`](https://huggingface.co/docs/transformers/index){target="_blank"} is the foundational open-source Python library for downloading, loading, and running pre-trained transformer models (like BERT, RoBERTa, DeBERTa, ModernBERT, and GPT) directly from the [Hugging Face Hub](https://huggingface.co/docs/hub/index){target="_blank"}. The Lexos `transformers` backend allows the use of this library directly, as opposed to using higher-level wrapper libraries built on top of it (like `SentenceTransformers` or `spacy-transformers`).

When you use standard `transformers`, you interact directly with two core building blocks:

- `AutoTokenizer`: Takes your raw text, splits it into subword tokens, adds special boundary markers (like `[CLS]` and `[SEP]`), and converts them into numerical token IDs and attention masks.
- `AutoModel`: Loads the raw neural network weights (typically via [PyTorch](https://pytorch.org/){target="_blank"}) and passes your token IDs through the model's self-attention layers.

Unlike `SentenceTransformers` or `FastEmbed`, `AutoModel` does not hand you a finished sentence or document vector. Instead, it outputs a raw 3D tensor (`batch_size × sequence_length × hidden_size`) containing individual contextual embeddings for every single subword token across every layer of the network.

While higher-level libraries are faster to set up for modern English, standard transformers is the go-to choice when you need precision or domain-specific models such as latincy/latin-bert for Latin. These models are almost always published as base checkpoints designed for `AutoTokenizer` and `AutoModel`. It also has no extra pipeline to run, so, in comparison to some other backends, it gives you raw embeddings with less memory and processing overhead. The trade-off is that your code has handle the chunking, normalisation, and pooling manually. The Lexos `TransformersEmbedder` class provides settings to handle these steps.

The `transformers` backend is a good choice when you need direct access to Hugging Face checkpoints, when you are working with specialized or historical-language models, or when you want an explicit pooling choice (`mean` or `cls`).

To install Lexos with support for the `transformers` backend, use:

```bash
uv add "lexos[embeddings-hf]"
```

or

```bash
pip install lexos[embeddings-hf]
```

This will install Hugging Face/PyTorch support.

Example:

```python
embedder = get_embedder(
    "transformers",
    model_name="roberta-base",
    pooling="mean",
)
```

You can use "hf" as an alias of "transformers" when creating the embedder. You can also instantiate a `TransformersEmbedder` directly if needed.

Here are some suggested `transformers` models hosted on [Hugging Face](https://huggingface.co/models){target="_blank"}. To use them, just pass the repo ID into `model_name`:

- `roberta-base`: Use when your corpus is exclusively English and you want faster CPU execution and smaller model downloads.
- `roberta-large`: Use when your corpus is exclusively English and you need maximum sensitivity to complex syntax, tone, or literary nuance over raw speed.
- `FacebookAI/xlm-roberta-base`: Use when working with non-English texts, multilingual archives, or comparative translations. Note that many popular multilingual sentence-embedding models are fine-tuned directly from `xlm-roberta-base`.
- `FacebookAI/xlm-roberta-large`: Use when working with non-English, multilingual, or low-resource languages where subtle semantic nuance matters—and you can tolerate slower CPU speeds.
- `bert-base-multilingual-cased`: Use as a fast, lightweight multilingual baseline on a CPU, or when working with code-switching and capitalization-sensitive texts (like German nouns or proper names) where `xlm-roberta-large` is too heavy.

---

## Practical model selection checklist

Before committing to one model, check its metadata or publication details for the following:

- Language coverage (is your corpus language represented?)
- Embedding dimension (larger is not always better for your machine)
- Context length (important for long documents)
- Licence and usage restrictions
- Benchmark notes for retrieval/similarity tasks
