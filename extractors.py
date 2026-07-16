"""Simple deterministic extractors for job descriptions and resumes."""

import re
from typing import TypedDict

from skill_normalizer import extract_skills


PREFERRED_MARKERS = ("preferred", "nice to have", "bonus", "加分", "优先")
REQUIRED_MARKERS = ("required", "must", "requirement", "必需", "必须", "要求")
NO_REQUIRED_SKILL_MARKERS = (
    "no specific skills required",
    "no required skills",
    "无技能要求",
)
NO_EXPERIENCE_MARKERS = ("no experience required", "无需经验", "不限经验")
EXPERIENCE_EXPRESSION_PATTERNS = (
    re.compile(r"\bexperience(?:d)?\b", re.IGNORECASE),
    re.compile(r"\bfamiliar(?:ity)?\b", re.IGNORECASE),
    re.compile(r"\b\d+\s*\+?\s*years?\b", re.IGNORECASE),
    re.compile(r"经验"),
)
NO_EDUCATION_MARKERS = (
    "no degree required",
    "no education requirement",
    "学历不限",
    "无学历要求",
)
NO_PREFERRED_SKILL_MARKERS = (
    "no preferred skills",
    "no bonus skills",
    "无加分技能",
)

DEGREE_RANKS = {
    "high_school": 1,
    "associate": 2,
    "bachelor": 3,
    "master": 4,
    "doctorate": 5,
}
DEGREE_TERMS = {
    "high_school": ("high school", "高中"),
    "associate": ("associate", "大专", "专科"),
    "bachelor": ("bachelor", "本科", "学士"),
    "master": ("master", "硕士", "研究生"),
    "doctorate": ("doctorate", "doctoral", "phd", "博士"),
}
MAJOR_TERMS = {
    "computer science": ("computer science", "计算机科学", "计算机相关"),
    "software engineering": ("software engineering", "软件工程"),
    "data science": ("data science", "数据科学"),
    "artificial intelligence": ("artificial intelligence", "人工智能"),
}
EXPERIENCE_TERMS = {
    "api development": ("api development", "develop api", "api 开发", "开发 api"),
    "backend development": ("backend", "后端"),
    "data analysis": ("data analysis", "数据分析"),
    "deployment": ("deployment", "deploy", "部署"),
    "machine learning": ("machine learning", "机器学习"),
    "model training": ("model training", "train models", "模型训练"),
    "web development": ("web development", "web application", "web 开发"),
}


class EducationInfo(TypedDict):
    degree: str | None
    majors: list[str]


class RequirementStatus(TypedDict):
    required_skills: str
    preferred_skills: str
    education: str
    experience: str


class JobProfile(TypedDict):
    required_skills: list[str]
    preferred_skills: list[str]
    unclassified_skills: list[str]
    education_requirements: EducationInfo
    experience_requirements: list[str]
    requirement_status: RequirementStatus


class ResumeProfile(TypedDict):
    skills: list[str]
    education: EducationInfo
    experience: list[str]
    projects: list[str]
    experience_keywords: list[str]


def _contains_any(text: str, markers: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in markers)


def _segments(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"[.;；。\n]+", text) if part.strip()]


def extract_job_minimum_degree(text: str) -> str | None:
    """Return the lowest explicitly accepted degree in a job description."""
    lowered = text.lower()
    matches = [
        degree
        for degree, terms in DEGREE_TERMS.items()
        if any(term in lowered for term in terms)
    ]
    return min(matches, key=DEGREE_RANKS.get) if matches else None


def extract_resume_highest_degree(text: str) -> str | None:
    """Return the candidate's highest recognized degree."""
    lowered = text.lower()
    matches = [
        degree
        for degree, terms in DEGREE_TERMS.items()
        if any(term in lowered for term in terms)
    ]
    return max(matches, key=DEGREE_RANKS.get) if matches else None


def _extract_majors(text: str) -> list[str]:
    lowered = text.lower()
    return sorted(
        major
        for major, terms in MAJOR_TERMS.items()
        if any(term in lowered for term in terms)
    )


def _extract_experience_keywords(text: str) -> list[str]:
    lowered = text.lower()
    return sorted(
        keyword
        for keyword, terms in EXPERIENCE_TERMS.items()
        if any(term in lowered for term in terms)
    )


def _has_experience_expression(text: str) -> bool:
    return any(pattern.search(text) for pattern in EXPERIENCE_EXPRESSION_PATTERNS)


def _section_lines(text: str, headings: tuple[str, ...]) -> list[str]:
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and any(heading in line.lower() for heading in headings)
    ]


def extract_job_profile(job_description: str) -> JobProfile:
    """Extract explicitly classified job requirements and their status."""
    required: set[str] = set()
    preferred: set[str] = set()
    unclassified: set[str] = set()
    experience_requirements: set[str] = set()
    explicit_no_experience = _contains_any(job_description, NO_EXPERIENCE_MARKERS)

    for segment in _segments(job_description):
        skills = set(extract_skills(segment))
        is_preferred = _contains_any(segment, PREFERRED_MARKERS)
        if is_preferred:
            preferred.update(skills)
        elif _contains_any(segment, REQUIRED_MARKERS):
            required.update(skills)
        else:
            unclassified.update(skills)

        if (
            not explicit_no_experience
            and not is_preferred
            and _has_experience_expression(segment)
        ):
            experience_requirements.update(_extract_experience_keywords(segment))

    required.difference_update(preferred)
    unclassified.difference_update(required | preferred)

    degree = extract_job_minimum_degree(job_description)
    majors = _extract_majors(job_description)
    explicit_no_education = _contains_any(job_description, NO_EDUCATION_MARKERS)

    return {
        "required_skills": sorted(required),
        "preferred_skills": sorted(preferred),
        "unclassified_skills": sorted(unclassified),
        "education_requirements": {"degree": degree, "majors": majors},
        "experience_requirements": sorted(experience_requirements),
        "requirement_status": {
            "required_skills": (
                "identified"
                if required
                else "explicitly_none"
                if _contains_any(job_description, NO_REQUIRED_SKILL_MARKERS)
                else "insufficient"
            ),
            "preferred_skills": (
                "identified"
                if preferred
                else "explicitly_none"
                if _contains_any(job_description, NO_PREFERRED_SKILL_MARKERS)
                else "insufficient"
            ),
            "education": (
                "identified"
                if degree or majors
                else "explicitly_none"
                if explicit_no_education
                else "insufficient"
            ),
            "experience": (
                "explicitly_none"
                if explicit_no_experience
                else "identified"
                if experience_requirements
                else "insufficient"
            ),
        },
    }


def extract_resume_profile(resume: str) -> ResumeProfile:
    """Extract skills, highest education, and experience/project evidence."""
    return {
        "skills": extract_skills(resume),
        "education": {
            "degree": extract_resume_highest_degree(resume),
            "majors": _extract_majors(resume),
        },
        "experience": _section_lines(resume, ("experience", "work", "经历", "工作")),
        "projects": _section_lines(resume, ("project", "项目")),
        "experience_keywords": _extract_experience_keywords(resume),
    }
