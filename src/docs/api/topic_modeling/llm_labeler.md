# LLM Topic Labeling

`llm_labeler` provides utilities for assigning concise labels to MALLET topic clusters using OpenAI-compatible, Gemini, Claude, or custom providers.

## Package API

### ::: lexos.topic_modeling.mallet.llm_labeler.LLMLabelingError
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.RequestSpec
    rendering:
      show_root_heading: true
      heading_level: 3

## Shared client

`TopicLabelerClient` is the abstract base class for all providers. Each concrete provider implements:

- `_build_request(prompt)` to define URL/headers/payload
- `_parse_response(response_json)` to normalize provider output into a label string

Shared retry, rate-limit backoff, and transport error handling are implemented once in the base class.

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient.generate_label
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient.generate_labels
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient._build_request
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient._parse_response
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient._call_api
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient._post_with_retry
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.TopicLabelerClient._raise_request_error
    rendering:
      show_root_heading: true
      heading_level: 3

## Provider implementations

### ::: lexos.topic_modeling.mallet.llm_labeler.openai_compatible.OpenAICompatible
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.gemini.Gemini
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.claude.Claude
    rendering:
      show_root_heading: true
      heading_level: 3

## Provider factory

`factory.py` maintains a provider registry and exposes:

- `create_topic_labeler_client(provider, **client_kwargs)`
- `register_provider(name, client_cls)`
- `get_registered_providers()`

Built-in registry entries:

- `openai`
- `gemini`
- `claude`

Provider failures raise `LLMLabelingError` inside client calls.

### ::: lexos.topic_modeling.mallet.llm_labeler.create_topic_labeler_client
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.register_provider
    rendering:
      show_root_heading: true
      heading_level: 3

### ::: lexos.topic_modeling.mallet.llm_labeler.get_registered_providers
    rendering:
      show_root_heading: true
      heading_level: 3

## Batch labeling

`label_mallet_topics(topic_keys_path, client, topic_nums=None)`:

1. Reads MALLET `topic_keys.txt`
2. Extracts top terms for each topic
3. Calls `client.generate_label(top_words)`
4. Returns `dict[int, str]` topic ID to generated label

`label_mallet_topics` catches exceptions per-topic and falls back to:
  `Topic <id> (Labelling failed: <error>)`

### ::: lexos.topic_modeling.mallet.llm_labeler.label_mallet_topics
    rendering:
      show_root_heading: true
      heading_level: 3
