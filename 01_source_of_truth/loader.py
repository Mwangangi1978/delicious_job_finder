"""Load the source of truth into a single context string.

Module 01 is read-only to the rest of the pipeline. Everything downstream
consumes it through this function and nothing else.
"""

from pathlib import Path

HERE = Path(__file__).parent

# Order matters: the model reads these top to bottom.
CORE_FILES = [
    "profile.md",
    "resume_master.md",
    "writing_style.md",
    "iep.md",
]


def load(include_examples: bool = True) -> str:
    """Return the whole source of truth as one markdown string."""
    parts: list[str] = []

    for name in CORE_FILES:
        path = HERE / name
        if not path.exists():
            raise FileNotFoundError(
                f"Missing source-of-truth file: {path}. "
                "See 01_source_of_truth/INDEX.md."
            )
        parts.append(f"<source_of_truth file='{name}'>\n{path.read_text()}\n</source_of_truth>")

    if include_examples:
        for path in sorted((HERE / "examples").glob("*.md")):
            parts.append(
                f"<employer_example file='{path.name}'>\n{path.read_text()}\n</employer_example>"
            )

    return "\n\n".join(parts)


def load_iep() -> str:
    """Just the IEP — used by module 02 for LLM-assisted second-pass scoring."""
    return (HERE / "iep.md").read_text()


if __name__ == "__main__":
    text = load()
    print(f"Loaded {len(text):,} chars / ~{len(text) // 4:,} tokens from source of truth")
