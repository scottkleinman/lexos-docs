# Understanding Embeddings

This page provides essential background for using the Lexos [Embeddings module](embeddings.md), as well as useful concepts for understanding the use and limitations of the [document-term matrix](../the_document_term_matrix.md).

To analyse texts with machine learning, we first have to translate human language into numbers. In Digital Humanities, you will frequently hear two terms used to describe this translation: **word vectors** and **word embeddings**.
While people often use them interchangeably, they represent two very different ways of teaching a computer to read.

A "word vector" is simply any list of numbers used to represent a word so a computer can process it.

!!! note
    By "word", we really mean a token, but the term "word vector" is so ubiquitous that we will continute to refer to tokens as "words" on this page.

Historically, text analysis relied on **counting-based vectors** (such as Document-Term Matrices or TF-IDF). Imagine creating a giant spreadsheet with a column for every single word in a 10,000-word vocabulary. For any given word, its “vector” is a row of 9,999 zeros and a single 1 in its own column. In Lexos, you can implement count-based vectors with the `dtm` module.

Counting-based vectors capture exact word *presence* and *frequency*. As an analogy, imagine a library index or concordance. An index tells you that "monarch" appears on page 12 and "king" appears on page 84, but because they are spelled differently, the index treats them as completely unrelated concepts. Further, counting-based vectors like DTMs implement a bag-of-word approach that tells you how frequent individual terms are in the document, but not the grammatical or rhetorical context in which they appear. They may not capture phenomena such as synonyms (e.g. *dog* and *hound*). Whilst these observations sound like criticisms, they are not necessarily so. Traditional counting-based vectors are computationally cheap and have been shown to be surprisingly effective and revealing linguistic, stylistic, and other patterns.

A **word embedding** is a specific, modern type of word vector created by a neural network. Instead of a massive, mostly empty spreadsheet of word counts, an embedding compresses a word’s usage patterns into a compact list of roughly 300 to 768 decimal numbers.

Rather than counting how often a word appears, the model learns from the company a word keeps. Because words like *king*, *monarch*, and *sovereign* frequently appear alongside words like *crown*, *throne*, and *reign*, the model assigns them very similar lists of numbers (vectors). This captures semantic similarity, nuance, and thematic association. Again, an analogy can help to explain how it works. Imagine a 3D map of a library. On this map, books aren’t shelved alphabetically; they are placed physically close to other books that share similar themes, genres, and ideas. Even if two texts never use the exact same vocabulary, their embeddings will sit right next to each other on the map. This map may be more effective than traditional counting vectors at recognising synonyms, themes, and nuance.

When you use embeddings in a machine learning workflow — whether to cluster novels by genre, group archival letters by topic, or search a corpus by concept — you are measuring how close texts sit to one another in meaning space, not just whether they share identical spelling.

You will generally encounter two types of embeddings in use for Digital Humanities work.

1. **Static Embeddings** (e.g., Word2Vec, GloVe): Every word gets one fixed address on the map. The word *bank* sits in a single spot halfway between *river* and *money*. These are great for studying broad historical shifts—such as tracking how the associations around *liberty* or *science* changed between 1750 and 1900.
2. **Contextual Embeddings** (e.g., BERT, RoBERTa): A word’s coordinates shift dynamically depending on the sentence around it. The model gives *bank* in "river bank" a completely different embedding number than "bank" in "savings bank". These are ideal for close reading at scale, clustering passages by tone, or disambiguating complex historical terms.

## How Word Embeddings Map Meaning

Word embeddings are learned automatically by a neural network reading millions (or billions) of sentences. Nobody tells the computer what words mean; instead, the computer figures it out through a massive game of fill-in-the-blank.

There are generally two methods.

1. During training, a machine learning model reads through a massive collection of texts (called a training corpus) and repeatedly tries to guess the neighbours of each target word. For instance, the model may look at "sonnet" and try to predict the words most like to appear next to it (e.g. "Shakespeare," "lines," "poem," "rhyme"). This is the method used in static models like Word2Vec.
2. The model tries guess a missing word. For instance, given a sentence with a word hidden, such as "The queen placed the golden [MASK] upon her head", the model will try to fill in the masked word. At the beginning of training, the model's guesses are completely random and wrong. Every time it guesses wrong, an algorithm slightly nudges the word's list of numbers (its embedding) so that it makes a better guess next time. After repeating this process billions of times across vast amounts of text, words that fit into the same kinds of blanks naturally end up with nearly identical coordinates on the meaning map. This is the method used in contextual models like BERT.

Because training an embedding model from scratch requires immense computing power and huge datasets, humanities researchers rarely build one from the ground up. Instead, we rely on a two-step workflow:

1. **Pre-Training (Done by AI labs or research teams)**: A model is trained on a massive general corpus—such as Wikipedia, digitized books, or web archives—to learn the general patterns of a language.
2. **Inference/Extraction** (What you will do): You download that pre-trained model and feed your research texts through it. The model doesn't update its map; it simply looks at your passages and outputs the corresponding coordinates so you can cluster, compare, or classify them.

For example, you might use a model like BERT, which was trained on Wikipedia articles, and use them to generate embeddings for Shakespeare's plays (a much smaller corpus than BERT's training corpus).

## Mapping Long Texts

In the previous sections, we looked at how a model turns individual words into lists of numbers. However, in humanities research, you rarely want to analyze one word at a time — you want to compare whole sentences, archival letters, poems, or chapters.

To turn dozens or thousands of word embeddings into one single coordinate for an entire passage, machine learning workflows rely on two key steps: **pooling** and **chunking**.

### Mean Pooling

When you feed a sentence into a model like BERT, it first produces a separate embedding (list of numbers) for every single word in that sentence. To represent the entire sentence as a single point on the meaning map, the most common technique is **mean pooling** (averaging). Imagine every word in your sentence is a pin placed on our 3D library map. Mean pooling simply finds the exact center of gravity (the average coordinates) of all those pins combined. Even though individual words pull the point in slightly different directions, the average lands right in the middle of the sentence's overall theme, tone, and subject matter.

!!! note
    Some models also use a special summary token — often called a `[CLS]` token — or specialized sentence-embedding training to capture the whole sentence at once, though averaging word embeddings remains the standard workhorse across most text analysis tools.

### Chunking

Unlike a human reader who can (theoretically) hold an entire 400-page novel in memory, most embedding models have a strict **context window** — a maximum number of words (or subword pieces, called tokens) they can read at one time. For many standard models, this limit is 512 tokens (roughly 350–400 English words, or about one long paragraph). When a historical letter, essay, or novel exceeds that limit, you have to make a methodological choice about how to handle the overflow:

1. Truncating (Cutting off the end): The model reads the first 512 tokens and simply ignores the rest of the document. This is fast, but risky: if the thesis of an essay or the turning point of a story happens on page three, the model never sees it.
2. Chunking + Pooling (Document-Level): You slice a long document into overlapping 500-token chunks, create an embedding for each chunk, and then average all of those chunk embeddings together into one single embedding for the entire document. This works well when you want to compare whole novels, speeches, or pamphlets against one another.
3. Chunking as Separate Units (Passage-Level): You slice your texts into equal-sized chunks (e.g., 250-word segments) and keep each chunk as its own separate data point on the map. This is ideal for tracking how themes shift from the beginning to the end of a book, or seeing whether chunks from the same author naturally cluster together.

## Choosing the Right Scale for Your Research Question

Moving from word embeddings to document embeddings is always an act of compression. Whether you average a single sentence or slice a novel into 500-word chunks, how you segment your texts is a scholarly decision — just like choosing whether to close-read a stanza or summarize a chapter. Always check your model's token limit before running an analysis so you know exactly how much of your text the model is actually reading.

The table below provides some useful rules of thumb,

| Unit of Analysis | Best For Answering Questions Like... | Trade-Off to Keep in Mind |
|------------------|------------------------------------------|----------------------------|
| Sentence / Short Passage | Which lines across these poems express grief? | Captures sharp, specific moments, but misses broader narrative context |
| Chunk (200–500 words) | Do chapters from Novel A cluster separately from Novel B? | Preserves local context and fits cleanly inside model limits without losing text |
| Whole Document (Averaged) | Which 19th-century pamphlets are most similar overall? | Great for macro-comparisons, but averaging a 300-page book can blur subtle shifts |

## Using SpaCy's Word Embeddings

Since Lexos ships with the spaCy Natural Language Processing library, it can leverage the many models already available from spaCy.

In spaCy, a model (officially called a "trained pipeline") is an all-in-one linguistic toolkit you download for a specific language. When you pass a text through a spaCy model, it doesn't just turn words into numbers; it runs an assembly line of tasks that may (depending on the model) split sentences, identify parts of speech and lemmas, tags names and places, and attach word embeddings to your text automatically.

SpaCy organizes its downloadable language packages by size:

- Small (`_sm`, e.g., `en_core_web_sm`): These models are built for speed and basic grammar tasks. It does not include real word embeddings. If you ask a small model to compare the meaning of two texts, it relies on rough internal guesswork rather than true semantic coordinates.
- Medium and Large (`_md` and `_lg`, e.g., `en_core_web_md`): These models include a built-in dictionary of static word embeddings (300 numbers per word). Every known word has one fixed address on the meaning map, making these fast and reliable on a standard laptop.
- Transformer (`_trf`, e.g., `en_core_web_trf`): These models connect spaCy to modern neural networks (like RoBERTa or BERT) to produce contextual embeddings. These adjust a word's meaning based on the exact sentence around it, offering the highest accuracy at the cost of slower processing speeds. More information on transformer models can be found below.

One of spaCy's biggest advantages for beginners is that it handles pooling (combining word embeddings into passage embeddings) automatically behind the scenes:

- Every word (token) gets its own vector.
- If you slice out a single sentence or paragraph (span), spaCy automatically averages the embeddings of all the words inside that span.
- The entire spaCy `Doc` object receives a single, averaged embedding representing its overall center of gravity.

!!! note
    In `_md` and `_lg` models, if your historical text contains an archaic spelling or rare name that isn't in spaCy's built-in dictionary (making it "out of vocabulary"), spaCy assigns it a list of all zeros — meaning it contributes nothing to the passage's average.

You can use spaCy embeddings in a number of ways:

1. Measuring Conceptual Similarity: Using spaCy's built-in .similarity() method, you can quickly score how close two sentences, poems, or archival letters sit to one another in meaning space (on a scale from 0 to 1), even when they don't share identical words.
2. Semantic Search Across a Corpus: Instead of searching a historical archive for exact keyword matches (which misses synonyms), you can search for a concept—like "maritime disaster" or "political unrest"—and rank paragraphs by how close their embeddings sit to your query.
3. Exporting Vectors for Clustering and Visualization: You can extract spaCy's document or chunk embeddings into a spreadsheet or table and feed them into clustering algorithms or 2D maps — allowing you to see whether texts naturally group together by author, genre, decade, or theme.

### Specialised Models for Historical Texts

SpaCy's pipelines often stumble if you feed them texts like an eighteenth-century pamphlet, a medieval chronicle, or a Classical Latin poem. Standard models are trained primarily on 21st-century web pages, news articles, and blogs. When they encounter unfamiliar historical spelling (like "shew" instead of "show" or the early modern long *s*, *ſ*), archaic grammar, or classical vocabulary, they either mislabel the words or treat them as unknown — assigning them empty vectors of all zeros.

Lexos also allows you to mitigate these issues by fine-tuning spaCy pipelines through its [`language_model`](../language_model/index.md) module. SpaCy also has a rich programming interface for creating embeddings for the more technically minded. However, Digital Humanities researches have already built many historical spaCy pipelines that install and run out of the box with no fine-tuning required. The list below provides some useful examples available at the time of writing:

1. The ARTFL Project maintains a dedicated historical pipelines trained on tens of thousands of sentences from early printed books and historical collections (16th to 20th centuries). These pipelines give you accurate part-of-speech tagging, modern dictionary root forms (lemmas) for archaic spellings, and contextual transformer embeddings powered by encoders such as ModernBERT (English) and ModernCamemBERT (French).
2. LatinCy: A suite of full spaCy pipelines (`la_core_web_sm`, `_md`, `_lg`, and `_trf`) trained on major Latin treebanks (including Perseus, PROIEL, and Dante). This gives you out-of-the-box Latin embeddings (static vectors in `_md`/`_lg`, or contextual `latin-bert` embeddings in `_trf`), morphological analysis, lemmatization, and automatic splitting of Latin enclitics (turning *armaque* into *arma* + *que*).
3. Ancient & Premodern Greek (greCy and OdyCy): Two open-source spaCy ecosystems built specifically for classical and premodern Greek texts (`grc_perseus_lg`, `grc_proiel_trf`, and `grc_odycy_joint_trf`). These provide static word vectors or contextual transformer embeddings (such as `aristoBERTo`), alongside Greek lemmatization and syntactic parsing tuned for Classical prose and poetry.
4. The website Hugging Face hosts a number of historical models that can be used inside of Lexos and spaCy (via a bridge package called `spacy-transformers`.

## Using Transformer Models

Earlier, we saw how static models (like Word2Vec or standard spaCy `_md`/`_lg` pipelines) work like a giant address book: every word in the dictionary gets one fixed coordinate on the meaning map. Modern **transformer models** (like BERT, RoBERTa, and ModernBERT) completely change how computers read text. Instead of looking up words in a static address book, a transformer reads an entire passage at once — paying attention to how every word interacts with its neighbours — and builds custom coordinates on the fly.

Understanding three key differences in how transformers work will help you use them effectively and avoid common pitfalls in your research.

1. **Subword Tokenization:** Traditional models split text into whole words. If a word isn't in the model's pre-built vocabulary list, the model hits a wall—marking it as "unknown" and assigning it an empty vector of all zeros. In humanities research, where texts are full of historical spellings ("shew"), poetic contractions ("o'er"), or minor optical character recognition (OCR) typos from scanned books, whole-word models lose a lot of valuable evidence. Transformers solve this by breaking unfamiliar words into smaller, meaningful building blocks called **subword tokens**. If a transformer encounters a rare or historical word like "unhistorically," it breaks it into recognizable pieces: *un* + *historical* + *ly*. Even if the exact spelling never appeared in the model's training data, the transformer recognizes the root word and its prefixes or suffixes, allowing it to place the word in the right neighborhood on the meaning map instead of throwing it away.
2. **Self-Attention:** In a static model, the word "virtue" always receives the exact same coordinates, whether it appears in a Renaissance treatise on political power (*virtù*), a Victorian novel about personal morality, or a medical recipe describing the healing "virtue" of an herb. Transformers use a mechanism called **self-attention** to solve this problem. As a transformer reads a sentence, every word "looks around" at all the other words in the passage to figure out which ones are most relevant to its meaning in that specific moment. Because every word's embedding shifts dynamically based on its surroundings, transformers allow you to do close reading at scale. You can track how a complex concept like nature, freedom, or honour takes on different shades of meaning across different chapters, speakers, or decades.
3. **Pooling and Context Windows**: Because transformers are much more complex than static address books, working with them requires two practical adjustments when you set up your code or software. First, yYou have to combine the pieces yourself (**explicit pooling**). Unlike a standard spaCy `_lg` model — which automatically hands you a ready-made average for a whole document — a transformer outputs a separate contextual embedding for every single token in a passage. To compare whole sentences or paragraphs, your workflow *must* explicitly average (mean-pool) those token embeddings together. Second, you have to work within a strict page limit (the context window). Paying attention to every word simultaneously requires heavy computing power. As a result, most standard transformers can only read 512 tokens (roughly 350–400 English words, or one long paragraph) at a time. (Newer models like ModernBERT expand this limit to 8,192 tokens, or roughly 15 pages.) Whenever you analyze novels, speeches, or long essays, you must deliberately slice your texts into chunks before feeding them to the model.

Switching from a static model to a transformer is like trading a pocket dictionary for a close-reading seminar. Static models are fast, lightweight, and great for getting a bird's-eye view of a large archive. Transformers take more time and careful text chunking, but their ability to read words in context — and make sense of archaic spellings — makes them indispensable when nuance and syntax matter to your argument.

## Mismatches between Embedding Models and Research Data

An embedding model is not an objective encyclopedia of human knowledge; it is a statistical mirror of its training corpus. Understanding how a model was trained helps you choose the right model for your historical period and interpret your results with the same critical eye you bring to any archival source.

Before using any pre-trained embedding model on a humanities project, always ask three critical questions:

- When was the training data written? A model trained mostly on modern internet text may struggle with 18th-century spelling ("shew" instead of "show") or assume modern meanings for historical terms (treating "gay" or "awful" only in their 21st-century senses).
- Whose voices are represented? If a model was trained primarily on canonical literature, news articles, or Western web pages, it will map associations based on those sources—and may reproduce historical biases, stereotypes, or blind spots present in those texts.
- What language(s) did it read? A model trained mostly on English will produce poor, unreliable maps for other languages unless it was specifically trained as a multilingual model.

In order to address these problems, researchers often **fine-tune** a pre-trained model on a subset of their own data so that its vectors make more accurate predictions for their research corpus. The process of fine-tuning a model is beyond the scope of this user guide, but Lexos provides some methods for fine-tuning spaCy language models in its [`language_model`](../language_model/index.md) module.

## Responsible Use of Embeddings

Once you have run your texts through an embedding model, generated similarity scores, or plotted a colorful cluster map, it is tempting to treat the output as final, objective proof.

In Digital Humanities, however, an embedding visualization is not an argument — it is an invitation to read more closely. Because machine learning models compress complex texts into lists of numbers, they can sometimes group passages together for surprising, superficial, or even misleading reasons. Before you draw historical or literary conclusions from your results, run your findings through this four-step critical checklist.

1. Close-Read Your Clusters: Whenever a clustering algorithm groups two texts together — or flags two passages as having a high similarity score—always pull up the actual text passages and read them side by side. Ask yourself if they are they grouped by theme or by surface features? Sometimes a model groups passages together not because they share deep philosophical ideas, but because they both use first-person pronouns ("I," "my," "me"), contain dialogue quotation marks, share a specific genre format (like a letter salutation or stage direction), or come from the same historical decade's vocabulary. Also consider what the outliers tell you? If 19 chapters of a novel cluster neatly together and Chapter 14 sits all by itself on the map, open Chapter 14. Did the narrator change? Did the genre shift into an embedded letter or dream sequence? Or is that specific chapter full of messy optical character recognition (OCR) errors from a damaged scan?
2. Watch Out for the "Illusion of Similarity": When you compare texts using cosine similarity (a standard score ranging from 0 to 1), beginners often assume that a score of 0.85 means two texts are nearly identical. However, many transformer models can make scores look artificially high by packing all embeddings into a narrow region of vector space. As a result, any two sentences in the same language might score between 0.70 and 0.95, even if they discuss completely different topics. Never judge a similarity score in isolation. Always compare scores relative to your specific corpus — for example, by checking what the average similarity score is across 100 random pairs of passages in your dataset so you know what counts as genuinely high or low for that model.
3. Check for Text Scrubbing and Cutting Artefacts: Often a striking pattern on your chart is actually a reflection of how you prepared your documents. In particular, watch for chunk length bias. If you compare a 50-word poem against a 5,000-word essay without slicing the essay into equal-sized chunks, averaging thousands of words tends to pull long documents toward the "center" of the map, making them look artificially similar to everything else.
4. Look for Model Bias and Historical Blind Spots: Make sure to ask how the process of the model's production might create anachronistic associations or reinforce stereotypes.

When you present embedding results in a paper, presentation, or digital project, strong humanities scholarship always documents four things:

1. The Model: Which exact model did you use (e.g., `en_core_web_lg` or `la_core_web_trf`), and what era/language was it trained on?
2. The Preparation: How did you clean headers/OCR noise, and how did you slice (chunk) or pool your texts?
3. The Validation: Which specific passages did you close-read to verify what each cluster or similarity score actually represents?
4. The Limitations: Where did the model struggle, and what nuances of your texts did the numbers flatten out?

As a final takeaway, remember that embeddings give you a powerful macroscope for exploring archives at a scale no single human could read in a lifetime. Used critically, they don't replace close reading — they sharpen it, pointing you toward unexpected patterns, subtle shifts, and forgotten connections that only careful human interpretation can ultimately explain.
