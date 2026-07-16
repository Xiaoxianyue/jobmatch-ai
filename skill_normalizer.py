"""Exact, deterministic skill extraction and normalization."""

import re
from collections.abc import Iterable


SKILL_ALIASES = {
    "amazon web services": "aws",
    "docker compose": "docker",
    "fast api": "fastapi",
    "js": "javascript",
    "postgres": "postgresql",
    "py": "python",
    "pytorch lightning": "pytorch",
}

SKILL_PARENTS = {
    "aws lambda": "aws",
    "mysql": "sql",
    "postgresql": "sql",
}

CANONICAL_SKILLS = {
    "aws",
    "aws lambda",
    "docker",
    "fastapi",
    "git",
    "javascript",
    "langchain",
    "linux",
    "machine learning",
    "mongodb",
    "mysql",
    "open source",
    "postgresql",
    "python",
    "pytorch",
    "redis",
    "sql",
    "tensorflow",
}

_KNOWN_SKILLS = sorted(
    CANONICAL_SKILLS | set(SKILL_ALIASES), key=len, reverse=True
)


def normalize_skill(skill: str) -> str:
    """Normalize one skill name without fuzzy matching."""
    cleaned = " ".join(skill.lower().split())
    return SKILL_ALIASES.get(cleaned, cleaned)


def normalize_skills(skills: Iterable[str]) -> list[str]:
    """Normalize, deduplicate, and retain specific and parent skills."""
    normalized = {
        normalize_skill(skill) for skill in skills if skill.strip()
    }
    normalized.update(
        parent
        for skill, parent in SKILL_PARENTS.items()
        if skill in normalized
    )
    return sorted(normalized)


def extract_skills(text: str) -> list[str]:
    """Extract known skills using token-boundary exact phrase matching."""
    normalized_text = " ".join(text.lower().split())
    found: list[str] = []

    for skill in _KNOWN_SKILLS:
        pattern = rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9])"
        if re.search(pattern, normalized_text):
            found.append(skill)

    return normalize_skills(found)
