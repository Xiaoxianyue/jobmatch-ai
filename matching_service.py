"""Application service for detailed resume-to-job matching."""

import logging

from extractors import extract_job_profile, extract_resume_profile
from llm_extractor import (
    LLMExtractionError,
    extract_job_profile_with_llm,
    extract_resume_profile_with_llm,
)
from schemas import DetailedMatchResponse, DimensionScores, ExtractionDetailResponse
from scoring import score_profiles


logger = logging.getLogger(__name__)


def extract_profiles(resume: str, job_description: str) -> ExtractionDetailResponse:
    """Extract both profiles with the LLM, falling back atomically to rules."""
    try:
        job = extract_job_profile_with_llm(job_description)
        candidate = extract_resume_profile_with_llm(resume)
        source = "llm"
    except LLMExtractionError as exc:
        logger.exception(
            "LLM profile extraction failed; falling back to rule-based extraction: %s",
            exc,
        )
        job = extract_job_profile(job_description)
        candidate = extract_resume_profile(resume)
        source = "rule_fallback"

    return ExtractionDetailResponse(
        job_profile=job,
        resume_profile=candidate,
        extraction_source=source,
    )


def generate_detailed_match(
    resume: str, job_description: str
) -> DetailedMatchResponse:
    """Extract profiles and calculate a deterministic detailed match."""
    if not resume.strip() or not job_description.strip():
        return DetailedMatchResponse(
            overall_score=0.0,
            dimension_scores=DimensionScores(
                core_skills=0.0,
                experience=0.0,
                education=0.0,
                preferred_skills=0.0,
            ),
            matched_skills=[],
            missing_required_skills=[],
            missing_preferred_skills=[],
            unclassified_skills=[],
            matched_experience_requirements=[],
            missing_experience_requirements=[],
            strengths=[],
            risks=["Resume and job description must both contain text."],
            warnings=["Detailed matching could not run because input is missing."],
        )

    extraction = extract_profiles(resume, job_description)
    return score_profiles(
        extraction.job_profile.model_dump(), extraction.resume_profile.model_dump()
    )
