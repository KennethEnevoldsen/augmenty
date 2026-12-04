"""Generate docs/augmenters_overview.md from the augmenter registry and meta.json."""

import os
import re
from collections.abc import Callable
from pathlib import Path

import augmenty

print("Running create_augmenters_table.py")

os.chdir(os.path.dirname(os.path.abspath(__file__)))  # noqa

LABELS = ["token labels", "dependency parsing", "entity labels", "document labels"]

# (section title, module prefix), in the order the sections are shown
SECTIONS = [
    ("Character", "augmenty.character"),
    ("Token", "augmenty.token"),
    ("Span", "augmenty.span"),
    ("Document", "augmenty.doc"),
    ("Language-specific", "augmenty.lang"),
    ("spaCy built-ins", "spacy"),
]

SPACY_AUGMENTERS_DOCS = "https://spacy.io/usage/training#data-augmentation"

_BOILERPLATE = re.compile(
    r"^creates? (an? )?(augmenter|data augmentation callback) (that|which) ",
    flags=re.IGNORECASE,
)


def description(func: Callable, about: dict) -> str:
    if "description" in about:
        return about["description"]
    summary = (func.__doc__ or "").split("\n\n")[0]
    summary = " ".join(summary.split())  # collapse docstring indentation
    summary = _BOILERPLATE.sub("", summary)
    summary = re.split(r"(?<=\.)\s", summary, maxsplit=1)[0]  # first sentence
    return summary[:1].upper() + summary[1:]


def augmenter_link(name: str, func: Callable) -> str:
    if func.__module__.startswith("spacy"):
        return f"[`{name}`]({SPACY_AUGMENTERS_DOCS})"
    target = f"{func.__module__}.{func.__qualname__}"
    return f"{{py:func}}`{name} <{target}>`"


def use(about: dict) -> str:
    training, evaluation = "training" in about["use"], "evaluation" in about["use"]
    if training and evaluation:
        return "Both"
    return "Training" if training else "Evaluation"


def breaks(about: dict) -> str:
    broken = [label for label in LABELS if label not in about["respects"]]
    return ", ".join(broken).capitalize()


# footnote label -> footnote text, filled in as the tables are written so that a
# reference shared by several augmenters becomes a single footnote
footnotes: dict[str, str] = {}


def footnote_refs(about: dict) -> str:
    """Return footnote markers for an augmenter's references, registering them."""
    markers = []
    for kind, ref_or_refs in about.get("references", {}).items():
        ref_dicts = ref_or_refs if isinstance(ref_or_refs, list) else [ref_or_refs]
        for ref in ref_dicts:
            text = f"{kind}: [{ref['authors']} ({ref['year']})]({ref['link']})"
            label = re.sub(
                r"\W+", "-", f"{kind} {ref['authors']} {ref['year']}"
            ).lower()
            footnotes.setdefault(label, text)
            markers.append(f"[^{label}]")
    return "".join(markers)


def description_cell(func: Callable, about: dict) -> str:
    return description(func, about) + footnote_refs(about)


meta = augmenty.meta()
augmenters = sorted(augmenty.augmenters().items())

lines = [
    "# Overview of Augmenters",
    "",
    "The tables below list all augmenters available in augmenty, grouped by what they "
    "augment. Click an augmenter's name to see its parameters.",
    "",
    "- **Use** is a recommendation for whether the augmenter is suited for training, "
    "evaluation or both. Augmenters marked *Evaluation* produce text that is useful for "
    "testing robustness but rarely helps as training data.",
    "- **Breaks** lists the annotations an augmenter does not preserve; all other "
    "annotations (token labels, dependency parsing, entity labels and document labels) "
    "are kept. For instance, an augmenter that breaks dependency parsing should not be "
    "used to train a dependency parser.",
    "",
]

covered = set()
for title, prefix in SECTIONS:
    section = [(n, f) for n, f in augmenters if f.__module__.startswith(prefix)]
    if not section:
        continue
    lines += [f"## {title}", ""]
    lines += ["| Augmenter | Description | Use | Breaks |", "| --- | --- | --- | --- |"]
    for name, func in section:
        about = meta[name]
        row = [
            augmenter_link(name, func),
            description_cell(func, about),
            use(about),
            breaks(about),
        ]
        lines.append("| " + " | ".join(row) + " |")
        covered.add(name)
    lines.append("")

missing = {n for n, _ in augmenters} - covered
if missing:
    raise ValueError(f"Augmenters not assigned to a section: {sorted(missing)}")

lines += [f"[^{label}]: {text}" for label, text in footnotes.items()]

Path("augmenters_overview.md").write_text("\n".join(lines) + "\n")
