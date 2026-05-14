from __future__ import annotations

from researchgraph.models import Claim


def default_review_flags(_claims: list[Claim]) -> list[str]:
    """Static boundaries reminder for generated artifacts (MVP)."""
    return [
        "Legal, medical, and financial conclusions require human approval before external use.",
        "Scientific certainty must not be asserted without strong, cited evidence.",
        "SEO estimates are not facts — label and benchmark where possible.",
    ]
