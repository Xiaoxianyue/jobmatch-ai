"""Deterministic and explainable matching score rules."""

from extractors import DEGREE_RANKS, JobProfile, ResumeProfile
from schemas import DetailedMatchResponse, DimensionScores


def _coverage_score(matched: int, total: int, maximum: float) -> float:
    if total == 0:
        return 0.0
    return round(matched / total * maximum, 2)


def _education_score(job: JobProfile, resume: ResumeProfile) -> float:
    requirements = job["education_requirements"]
    candidate = resume["education"]
    required_degree = requirements["degree"]
    required_majors = set(requirements["majors"])

    degree_score = 10.0
    if required_degree is not None:
        candidate_degree = candidate["degree"]
        degree_score = (
            10.0
            if candidate_degree is not None
            and DEGREE_RANKS[candidate_degree] >= DEGREE_RANKS[required_degree]
            else 0.0
        )

    major_score = 5.0
    if required_majors:
        major_score = 5.0 if required_majors & set(candidate["majors"]) else 0.0

    return degree_score + major_score


def score_profiles(job: JobProfile, resume: ResumeProfile) -> DetailedMatchResponse:
    """Calculate all dimensions and build evidence-based explanations."""
    status = job["requirement_status"]
    required = set(job["required_skills"])
    preferred = set(job["preferred_skills"])
    candidate = set(resume["skills"])

    matched_required = required & candidate
    matched_preferred = preferred & candidate
    missing_required = required - candidate
    missing_preferred = preferred - candidate
    matched_skills = sorted(matched_required | matched_preferred)

    core_score = (
        40.0
        if status["required_skills"] == "explicitly_none"
        else _coverage_score(len(matched_required), len(required), 40.0)
    )
    preferred_score = (
        15.0
        if status["preferred_skills"] == "explicitly_none"
        else _coverage_score(len(matched_preferred), len(preferred), 15.0)
    )

    experience_requirements = set(job["experience_requirements"])
    matched_experience = experience_requirements & set(
        resume["experience_keywords"]
    )
    missing_experience = experience_requirements - matched_experience
    experience_score = (
        30.0
        if status["experience"] == "explicitly_none"
        else _coverage_score(
            len(matched_experience), len(experience_requirements), 30.0
        )
    )
    education_score = (
        15.0
        if status["education"] == "explicitly_none"
        else _education_score(job, resume)
        if status["education"] == "identified"
        else 0.0
    )

    dimensions = DimensionScores(
        core_skills=core_score,
        experience=experience_score,
        education=education_score,
        preferred_skills=preferred_score,
    )
    overall = min(
        100.0,
        max(0.0, round(sum(dimensions.model_dump().values()), 2)),
    )

    strengths: list[str] = []
    risks: list[str] = []
    warnings: list[str] = []

    if matched_required:
        strengths.append(
            "Matched required skills: " + ", ".join(sorted(matched_required)) + "."
        )
    if matched_experience:
        strengths.append(
            "Relevant experience evidence: "
            + ", ".join(sorted(matched_experience))
            + "."
        )
    if status["education"] == "identified" and education_score == 15.0:
        strengths.append("Education requirements are satisfied.")
    if matched_preferred:
        strengths.append(
            "Matched preferred skills: " + ", ".join(sorted(matched_preferred)) + "."
        )

    if missing_required:
        risks.append(
            "Missing required skills: " + ", ".join(sorted(missing_required)) + "."
        )
    if missing_experience:
        risks.append(
            "Missing experience requirements: "
            + ", ".join(sorted(missing_experience))
            + "."
        )
    if status["education"] == "identified" and education_score < 15.0:
        risks.append("Education requirements are not fully satisfied.")

    warning_labels = {
        "required_skills": "Required skill requirements could not be identified.",
        "preferred_skills": "Preferred skill requirements could not be identified.",
        "experience": "Experience requirements could not be identified.",
        "education": "Education requirements could not be identified.",
    }
    for field, message in warning_labels.items():
        if status[field] == "insufficient":
            warnings.append(message)

    if job["unclassified_skills"]:
        warnings.append(
            "Unclassified mentioned skills were not scored: "
            + ", ".join(job["unclassified_skills"])
            + "."
        )

    return DetailedMatchResponse(
        overall_score=overall,
        dimension_scores=dimensions,
        matched_skills=matched_skills,
        missing_required_skills=sorted(missing_required),
        missing_preferred_skills=sorted(missing_preferred),
        unclassified_skills=job["unclassified_skills"],
        matched_experience_requirements=sorted(matched_experience),
        missing_experience_requirements=sorted(missing_experience),
        strengths=strengths,
        risks=risks,
        warnings=warnings,
    )
