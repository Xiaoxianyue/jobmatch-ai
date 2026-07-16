import unittest
from unittest.mock import patch

from extractors import extract_job_profile, extract_resume_profile
from llm_extractor import LLMRequestError
from matching_service import generate_detailed_match
from scoring import score_profiles


class ScoringTests(unittest.TestCase):
    def setUp(self) -> None:
        self.llm_patch = patch(
            "matching_service.extract_job_profile_with_llm",
            side_effect=LLMRequestError("mocked unavailable LLM"),
        )
        self.llm_patch.start()
        self.addCleanup(self.llm_patch.stop)

    def test_all_required_skills_match(self) -> None:
        result = generate_detailed_match(
            "Skills: Python, FastAPI and PostgreSQL",
            "Required: Python, FastAPI and SQL",
        )
        self.assertEqual(result.dimension_scores.core_skills, 40.0)
        self.assertEqual(result.missing_required_skills, [])

    def test_partial_required_skills_match(self) -> None:
        result = generate_detailed_match(
            "Skills: Python and SQL",
            "Required: Python, FastAPI, SQL and PyTorch",
        )
        self.assertEqual(result.dimension_scores.core_skills, 20.0)
        self.assertEqual(result.missing_required_skills, ["fastapi", "pytorch"])

    def test_preferred_skills_are_scored_separately(self) -> None:
        result = generate_detailed_match(
            "Python and Docker Compose",
            "Required: Python\nPreferred: Docker and AWS",
        )
        self.assertEqual(result.dimension_scores.core_skills, 40.0)
        self.assertEqual(result.dimension_scores.preferred_skills, 7.5)
        self.assertEqual(result.missing_preferred_skills, ["aws"])

    def test_unrecognized_requirements_do_not_receive_full_scores(self) -> None:
        result = generate_detailed_match(
            "Experienced candidate with broad responsibilities.",
            "Join our innovative and collaborative team.",
        )
        self.assertEqual(result.overall_score, 0.0)
        self.assertTrue(result.warnings)

    def test_empty_input_returns_zero_scores(self) -> None:
        result = generate_detailed_match("", "Required: Python")
        self.assertEqual(result.overall_score, 0.0)
        self.assertEqual(result.matched_skills, [])
        self.assertTrue(result.risks)

    def test_no_recognized_resume_skills_marks_requirements_missing(self) -> None:
        result = generate_detailed_match(
            "General office administration experience.",
            "Required: Python and SQL",
        )
        self.assertEqual(result.dimension_scores.core_skills, 0.0)
        self.assertEqual(result.matched_skills, [])
        self.assertEqual(result.missing_required_skills, ["python", "sql"])

    def test_overall_is_sum_of_dimensions(self) -> None:
        result = generate_detailed_match(
            "Bachelor in Computer Science. Python. Backend experience.",
            "Required: Python and FastAPI.\nBachelor in Computer Science required.\n"
            "Backend experience required.\nPreferred: Docker.",
        )
        scores = result.dimension_scores.model_dump()
        self.assertEqual(result.overall_score, round(sum(scores.values()), 2))

    def test_strengths_and_risks_follow_evidence(self) -> None:
        result = generate_detailed_match(
            "Bachelor in Computer Science. Python. Backend experience.",
            "Required: Python and FastAPI.\nBachelor in Computer Science required.\n"
            "Backend experience required.\nPreferred: Docker.",
        )
        self.assertTrue(any("python" in item for item in result.strengths))
        self.assertTrue(any("fastapi" in item for item in result.risks))
        self.assertEqual(result.missing_preferred_skills, ["docker"])

    def test_duplicate_case_and_alias_skills_are_deduplicated(self) -> None:
        job = extract_job_profile("Required: SQL and PostgreSQL")
        resume = extract_resume_profile("sql SQL PostgreSQL")
        result = score_profiles(job, resume)
        self.assertEqual(job["required_skills"], ["postgresql", "sql"])
        self.assertEqual(result.matched_skills, ["postgresql", "sql"])

    def test_mysql_does_not_fully_match_postgresql(self) -> None:
        result = generate_detailed_match(
            "Skills: MySQL",
            "PostgreSQL is required.",
        )
        self.assertLess(result.dimension_scores.core_skills, 40.0)
        self.assertEqual(result.missing_required_skills, ["postgresql"])

    def test_no_education_requirement_does_not_create_strength(self) -> None:
        result = generate_detailed_match(
            "Master in Computer Science and Python experience.",
            "Python is required. No education requirement. No experience required. "
            "No preferred skills.",
        )
        self.assertNotIn("Education requirements are satisfied.", result.strengths)

    def test_partial_experience_lists_matches_and_missing_items(self) -> None:
        result = generate_detailed_match(
            "Work Experience: Backend development.",
            "Backend development and deployment experience are required.",
        )
        self.assertEqual(
            result.matched_experience_requirements, ["backend development"]
        )
        self.assertEqual(result.missing_experience_requirements, ["deployment"])
        self.assertEqual(result.dimension_scores.experience, 15.0)


if __name__ == "__main__":
    unittest.main()
