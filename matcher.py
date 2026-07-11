import re

SYNONYMS = {
    "ai": "ai",
    "artificial": "ai",
    "intelligence": "ai",
    "ml": "ml",
    "machine": "ml",
    "learning": "ml",
    "js": "javascript",
    "postgres": "postgresql",
    "tf": "tensorflow",
    "py": "python"
}


def clean_text(text: str):
    stop_words = {
        "the", "a", "an", "and", "or", "to", "of",
        "in", "for", "with", "is", "are", "on"
    }
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    words = text.split()
    words = set(words) - stop_words
    normalized_words = set()

    for word in words:
        normalized_words.add(SYNONYMS.get(word, word))

    return normalized_words


def calculate_match(resume: str, job_description: str):
    resume_words = clean_text(resume)
    job_words = clean_text(job_description)
    common_words = sorted(resume_words & job_words)
    matched_count = len(common_words)
    total_job_keywords = len(job_words)

    if total_job_keywords == 0:
        match_score = 0
    else:
        match_score = round(matched_count / total_job_keywords * 100, 2)

    return {
        "match_score": match_score,
        "common_words": common_words,
        "matched_count": matched_count,
        "total_job_keywords": total_job_keywords
    }
