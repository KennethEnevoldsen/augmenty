import random
from collections.abc import Iterator
from functools import partial

import spacy
from spacy.language import Language
from spacy.tokens import Doc
from spacy.training import Example

from augmenty.augment_utilities import make_text_from_orth
from augmenty.util import Augmenter


def _expand_to_whole_spans(
    doc: Doc,
    start: int,
    end: int,
    respect_sentences: bool,
) -> tuple[int, int]:
    """Expand [start, end) so that no entity, span group span or (if
    respect_sentences) sentence is cut by its boundaries."""
    spans = list(doc.ents) + [span for group in doc.spans.values() for span in group]
    changed = True
    while changed and start < end:
        changed = False
        if respect_sentences:
            sent_start, sent_end = doc[start].sent.start, doc[end - 1].sent.end
            changed = (sent_start, sent_end) != (start, end)
            start, end = sent_start, sent_end
        for span in spans:
            if span.start < start < span.end:
                start, changed = span.start, True
            if span.start < end < span.end:
                end, changed = span.end, True
    return start, end


def _cuts_a_sentence(doc: Doc, start: int, end: int) -> bool:
    """Whether [start, end) starts or ends inside a sentence."""
    starts_inside = start < len(doc) and not doc[start].is_sent_start
    ends_inside = 0 < end < len(doc) and not doc[end].is_sent_start
    return starts_inside or ends_inside


def paragraph_subset_augmenter_v1(
    nlp: Language,
    example: Example,
    *,
    min_paragraph: float | int,
    max_paragraph: float | int,
    respect_sentences: bool,
) -> Iterator[Example]:
    reference = example.reference
    if respect_sentences:
        units = [(sent.start, sent.end) for sent in reference.sents]
    else:
        units = [(i, i + 1) for i in range(len(reference))]
    n = len(units)
    if n == 0:
        yield example
        return

    min_n = (
        int(min_paragraph * n) if isinstance(min_paragraph, float) else min_paragraph
    )
    max_n = (
        int(max_paragraph * n) if isinstance(max_paragraph, float) else max_paragraph
    )
    min_n = min(min_n, n)
    max_n = min(max(max_n, min_n), n)
    n_to_keep = random.randint(min_n, max_n)
    start_n = random.randint(0, n - n_to_keep)
    if n_to_keep == 0:
        start, end = 0, 0
    else:
        start = units[start_n][0]
        end = units[start_n + n_to_keep - 1][1]
        start, end = _expand_to_whole_spans(reference, start, end, respect_sentences)

    example_dict = example.to_dict()
    token_anno = example_dict["token_annotation"]
    doc_anno = example_dict["doc_annotation"]

    for k in token_anno:
        token_anno[k] = token_anno[k][start:end]
    doc_anno["entities"] = doc_anno["entities"][start:end]
    if reference.has_annotation("DEP") and not _cuts_a_sentence(
        reference,
        start,
        end,
    ):
        token_anno["HEAD"] = [head - start for head in token_anno["HEAD"]]
    else:
        # The parse is removed if a sentence is cut, as a parse can't be partly
        # removed without also changing the sentence boundaries, which spaCy
        # derives from the heads. The sentence boundaries are kept explicitly.
        del token_anno["HEAD"], token_anno["DEP"]
        if reference.has_annotation("SENT_START"):
            token_anno["SENT_START"] = [
                1 if i == start or reference[i].is_sent_start else -1
                for i in range(start, end)
            ]

    # span groups and entity links are given as character offsets
    if start < end:
        char_start = reference[start].idx
        char_end = reference[end - 1].idx + len(reference[end - 1])
    else:
        char_start = char_end = 0

    def _in_subset(span_start: int, span_end: int) -> bool:
        return char_start <= span_start and span_end <= char_end

    doc_anno["spans"] = {
        key: [
            (s - char_start, e - char_start, *rest)
            for s, e, *rest in spans
            if _in_subset(s, e)
        ]
        for key, spans in doc_anno["spans"].items()
    }
    doc_anno["links"] = {
        (s - char_start, e - char_start): kb
        for (s, e), kb in doc_anno["links"].items()
        if _in_subset(s, e)
    }

    text = make_text_from_orth(example_dict)
    doc = nlp.make_doc(text)
    yield Example.from_dict(doc, example_dict)


@spacy.registry.augmenters("paragraph_subset_augmenter_v1")
def create_paragraph_subset_augmenter_v1(
    min_paragraph: float | int = 1,
    max_paragraph: float | int = 1.00,
    respect_sentences: bool = True,
) -> Augmenter:
    """Create an augmenter that extracts a random contiguous part of a
    document.

    The size of the part is drawn uniformly between min_paragraph and
    max_paragraph, and its start uniformly among the possible starts. Note that
    this keeps sentences in the middle of a document more often than those at
    its edges (e.g. for a three-sentence document with the default settings,
    the middle sentence is kept ~78% of the time and the others ~61%). To only
    augment some of the documents, which also reduces this bias, wrap the
    augmenter in `augmenty.set_doc_level`.

    Entities and span group spans are never cut: the part is expanded to
    include them, so it can be slightly larger than max_paragraph. If
    respect_sentences is False and a sentence is cut, the dependency parse is
    removed from the part (its sentence boundaries are kept), as spaCy can't
    represent a partial parse without changing the sentence boundaries.
    Document labels (cats) are copied to the part unchanged.

    Args:
        min_paragraph: The minimum size of the part, either as a number of
            sentences (tokens if respect_sentences is False) if an int, or as a
            fraction of the document if a float. Defaults to 1.
        max_paragraph: The maximum size of the part, as for min_paragraph.
            Defaults to 1.0, i.e. the whole document.
        respect_sentences: Should the part consist of whole sentences? Requires
            the documents to have sentence boundaries. Defaults to True.

    Returns:
        The augmenter.

    Example:
        >>> import augmenty
        >>> import spacy
        >>> nlp = spacy.blank("en")
        >>> nlp.add_pipe("sentencizer")
        >>> augmenter = augmenty.load("paragraph_subset_augmenter_v1", max_paragraph=2)
        >>> text = "Augmenty is a tool. It has many augmenters. It uses spaCy."
        >>> list(augmenty.texts([text], augmenter, nlp))
        ["Augmenty is a tool. It has many augmenters. "]
    """
    return partial(
        paragraph_subset_augmenter_v1,
        respect_sentences=respect_sentences,
        min_paragraph=min_paragraph,
        max_paragraph=max_paragraph,
    )


def sentence_chunk_augmenter_v1(
    nlp: Language,
    example: Example,
    *,
    n_sents: int,
) -> Iterator[Example]:
    reference = example.reference
    if not (reference.has_annotation("SENT_START") or reference.has_annotation("DEP")):
        yield example
        return
    sents = list(reference.sents)
    for i in range(0, len(sents), n_sents):
        chunk = sents[i : i + n_sents]
        chunk_reference = reference[chunk[0].start : chunk[-1].end].as_doc()
        yield Example(nlp.make_doc(chunk_reference.text), chunk_reference)


@spacy.registry.augmenters("sentence_chunk_augmenter_v1")
def create_sentence_chunk_augmenter_v1(n_sents: int = 1) -> Augmenter:
    """Create an augmenter that splits a document into chunks of n consecutive
    sentences.

    Unlike the paragraph subset augmenter, which extracts a single random part of a
    document, this augmenter returns every chunk of the document, in order, so it
    can be used to evaluate a pipeline on inputs of a given length. The sentence
    boundaries are taken from the reference document. Documents without sentence
    boundaries are returned unchanged, and the last chunk of a document can have
    fewer than n_sents sentences.

    Args:
        n_sents: The number of sentences in each chunk. Defaults to 1.

    Returns:
        The augmenter.

    Example:
        >>> import augmenty
        >>> import spacy
        >>> nlp = spacy.blank("en")
        >>> nlp.add_pipe("sentencizer")
        >>> augmenter = augmenty.load("sentence_chunk_augmenter_v1", n_sents=2)
        >>> text = "Augmenty is a tool. It has many augmenters. It uses spaCy."
        >>> list(augmenty.texts([text], augmenter, nlp))
        ["Augmenty is a tool. It has many augmenters. ", "It uses spaCy."]
    """
    if n_sents < 1:
        raise ValueError(f"n_sents must be at least 1, got {n_sents}")
    return partial(sentence_chunk_augmenter_v1, n_sents=n_sents)
