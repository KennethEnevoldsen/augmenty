# Overview of Augmenters

The tables below list all augmenters available in augmenty, grouped by what they augment. Click an augmenter's name to see its parameters.

- **Use** is a recommendation for whether the augmenter is suited for training, evaluation or both. Augmenters marked *Evaluation* produce text that is useful for testing robustness but rarely helps as training data.
- **Breaks** lists the annotations an augmenter does not preserve; all other annotations (token labels, dependency parsing, entity labels and document labels) are kept. For instance, an augmenter that breaks dependency parsing should not be used to train a dependency parser.

## Character

| Augmenter | Description | Use | Breaks |
| --- | --- | --- | --- |
| {py:func}`char_replace_random_v1 <augmenty.character.replace.create_char_random_augmenter_v1>` | Replaces a character with a random character from the keyboard. | Both |  |
| {py:func}`char_replace_v1 <augmenty.character.replace.create_char_replace_augmenter_v1>` | Replaces a character with a random character from replace dict. | Both |  |
| {py:func}`char_swap_v1 <augmenty.character.swap.create_char_swap_augmenter_v1>` | Swaps two neighbouring characters in a token with a given probability. | Both |  |
| {py:func}`keystroke_error_v1 <augmenty.character.replace.create_keystroke_error_augmenter_v1>` | Augments a text with plausible typos based on keyboard distance. | Both |  |
| {py:func}`random_casing_v1 <augmenty.character.casing.create_random_casing_augmenter_v1>` | Randomly changes the casing of characters. | Both |  |
| {py:func}`remove_spacing_v1 <augmenty.character.spacing.create_remove_spacing_augmenter_v1>` | Removes spacing with a given probability. | Evaluation |  |

## Token

| Augmenter | Description | Use | Breaks |
| --- | --- | --- | --- |
| {py:func}`conditional_token_casing_v1 <augmenty.token.casing.create_conditional_token_casing_augmenter_v1>` | Conditionally cases the first letter of a token based on the getter. | Both |  |
| {py:func}`duplicate_token_v1 <augmenty.token.insert.create_duplicate_token_augmenter_v1>` | Randomly duplicates tokens. | Both | Dependency parsing |
| {py:func}`letter_spacing_augmenter_v1 <augmenty.token.spacing.create_letter_spacing_augmenter_v1>` | Randomly adds letter spacing emphasis to words (e.g. "e m p h a s i s"). | Evaluation |  |
| {py:func}`random_starting_case_v1 <augmenty.token.casing.create_starting_case_augmenter_v1>` | Randomly cases the first letter in each token. | Both |  |
| {py:func}`random_synonym_insertion_v1 <augmenty.token.insert.create_random_synonym_insertion_augmenter_v1>` | Randomly inserts a WordNet synonym of a token from its context. | Both | Dependency parsing |
| {py:func}`spacing_insertion_v1 <augmenty.token.spacing.create_spacing_insertion_augmenter_v1>` | Randomly adds a space after a character. | Evaluation |  |
| {py:func}`token_dict_replace_v1 <augmenty.token.replace.create_token__dict_replace_augmenter_v1>` | Swaps a token with its synonym based on a dictionary. | Both |  |
| {py:func}`token_insert_random_v1 <augmenty.token.insert.create_token_insert_random_augmenter_v1>` | Randomly inserts tokens, either from a list or sampled from the vocabulary. | Both | Dependency parsing |
| {py:func}`token_insert_v1 <augmenty.token.insert.create_token_insert_augmenter_v1>` | Randomly inserts a token generated based on an insert function. | Both | Dependency parsing |
| {py:func}`token_replace_v1 <augmenty.token.replace.create_token_replace_augmenter_v1>` | Replaces a token based on a replace function. | Both |  |
| {py:func}`token_swap_v1 <augmenty.token.swap.create_token_swap_augmenter_v1>` | Randomly swaps two neighbouring tokens.[^usage-wei-and-zou-2019] | Both |  |
| {py:func}`word_embedding_v1 <augmenty.token.replace.create_word_embedding_augmenter_v1>` | Replaces a token with one of its nearest neighbours in a word embedding. | Training |  |
| {py:func}`wordnet_synonym_v1 <augmenty.token.replace.create_wordnet_synonym_augmenter_v1>` | Swaps a token with a WordNet synonym.[^data-miller-1998][^package-bird-2006][^usage-wei-and-zou-2019] | Both |  |

## Span

| Augmenter | Description | Use | Breaks |
| --- | --- | --- | --- |
| {py:func}`ents_format_v1 <augmenty.span.entities.create_ent_format_augmenter_v1>` | Reorders and formats an entity according to reordering and formatting functions. | Both |  |
| {py:func}`ents_replace_v1 <augmenty.span.entities.create_ent_augmenter_v1>` | Replaces an entity based on a dictionary lookup. | Both |  |
| {py:func}`per_replace_v1 <augmenty.span.entities.create_per_replace_augmenter_v1>` | Replaces a name (PER) with a new one sampled from the names dictionary. | Both |  |

## Document

| Augmenter | Description | Use | Breaks |
| --- | --- | --- | --- |
| {py:func}`paragraph_subset_augmenter_v1 <augmenty.doc.subset.create_paragraph_subset_augmenter_v1>` | Extracts a random contiguous part of a document. | Both |  |
| {py:func}`sentence_chunk_augmenter_v1 <augmenty.doc.subset.create_sentence_chunk_augmenter_v1>` | Splits a document into chunks of n consecutive sentences. | Evaluation |  |
| {py:func}`spongebob_v1 <augmenty.doc.casing.create_spongebob_augmenter_v1>` | Converts documents to SpOnGeBoB casing. | Evaluation |  |
| {py:func}`upper_case_v1 <augmenty.doc.casing.create_upper_casing_augmenter_v1>` | Converts documents to uppercase. | Evaluation |  |

## Language-specific

| Augmenter | Description | Use | Breaks |
| --- | --- | --- | --- |
| {py:func}`da_historical_noun_casing_v1 <augmenty.lang.da.augmenters.create_da_historical_noun_casing_augmenter_v1>` | Capitalizes nouns. | Both |  |
| {py:func}`da_æøå_replace_v1 <augmenty.lang.da.augmenters.create_da_æøå_replace_augmenter_v1>` | Augments æ, ø, and å into their spelling variants ae, oe, aa. | Both |  |

## spaCy built-ins

| Augmenter | Description | Use | Breaks |
| --- | --- | --- | --- |
| [`spacy.combined_augmenter.v1`](https://spacy.io/usage/training#data-augmentation) | Combines lowercasing, orth-variant replacement and whitespace variation. | Both |  |
| [`spacy.lower_case.v1`](https://spacy.io/usage/training#data-augmentation) | Converts documents to lowercase. | Both |  |
| [`spacy.orth_variants.v1`](https://spacy.io/usage/training#data-augmentation) | Uses orth-variant replacement. | Training |  |

[^usage-wei-and-zou-2019]: Usage: [Wei and Zou (2019)](https://arxiv.org/abs/1901.11196)
[^data-miller-1998]: Data: [Miller (1998)](https://books.google.com/books?id=Rehu8OOzMIMC)
[^package-bird-2006]: Package: [Bird (2006)](https://www.nltk.org)
