"""Pydantic request and response schemas for matching APIs."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    def __getitem__(self, key: str):
        """Keep read compatibility with the dictionaries used by scoring."""
        return getattr(self, key)

    def __contains__(self, key: str) -> bool:
        """Support existing profile membership checks during the migration."""
        return key in type(self).model_fields


class EducationInfo(StrictModel):
    degree: Literal["high_school", "associate", "bachelor", "master", "doctorate"] | None
    majors: list[str]


class RequirementStatus(StrictModel):
    required_skills: Literal["identified", "explicitly_none", "insufficient"]
    preferred_skills: Literal["identified", "explicitly_none", "insufficient"]
    education: Literal["identified", "explicitly_none", "insufficient"]
    experience: Literal["identified", "explicitly_none", "insufficient"]


class JobProfile(StrictModel):
    required_skills: list[str]
    preferred_skills: list[str]
    unclassified_skills: list[str]
    education_requirements: EducationInfo
    experience_requirements: list[str]
    requirement_status: RequirementStatus


class ResumeProfile(StrictModel):
    skills: list[str]
    education: EducationInfo
    experience: list[str]
    projects: list[str]
    experience_keywords: list[str]


class MatchRequest(BaseModel):
    resume: str
    job_description: str


class DimensionScores(BaseModel):
    core_skills: float = Field(ge=0, le=40)
    experience: float = Field(ge=0, le=30)
    education: float = Field(ge=0, le=15)
    preferred_skills: float = Field(ge=0, le=15)


class DetailedMatchResponse(BaseModel):
    overall_score: float = Field(ge=0, le=100)
    dimension_scores: DimensionScores
    matched_skills: list[str]
    missing_required_skills: list[str]
    missing_preferred_skills: list[str]
    unclassified_skills: list[str]
    matched_experience_requirements: list[str]
    missing_experience_requirements: list[str]
    strengths: list[str]
    risks: list[str]
    warnings: list[str]


class ExtractionDetailResponse(BaseModel):
    job_profile: JobProfile
    resume_profile: ResumeProfile
    extraction_source: Literal["llm", "rule_fallback"]
