def normalize_text(text: str) -> str:
    """Normalize whitespace and case while preserving Khmer and mixed scripts."""
    return " ".join(text.casefold().strip().split())
