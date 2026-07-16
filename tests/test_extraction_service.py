import unittest
from unittest.mock import patch

from llm_extractor import LLMRequestError
from matching_service import extract_profiles


VALID_JOB = {
    "required_skills": ["python"],
    "preferred_skills": [],
    "unclassified_skills": [],
    "education_requirements": {"degree": None, "majors": []},
    "experience_requirements": [],
    "requirement_status": {
        "required_skills": "identified",
        "preferred_skills": "insufficient",
        "education": "insufficient",
        "experience": "insufficient",
    },
}
VALID_RESUME = {
    "skills": ["python"],
    "education": {"degree": None, "majors": []},
    "experience": [],
    "projects": [],
    "experience_keywords": [],
}


class ExtractionServiceTests(unittest.TestCase):
    @patch("matching_service.extract_resume_profile_with_llm", return_value=VALID_RESUME)
    @patch("matching_service.extract_job_profile_with_llm", return_value=VALID_JOB)
    def test_success_source_is_llm(self, _job, _resume) -> None:
        result = extract_profiles("Python", "Python required")
        self.assertEqual(result.extraction_source, "llm")
        self.assertEqual(result.job_profile["required_skills"], ["python"])

    @patch(
        "matching_service.extract_job_profile_with_llm",
        side_effect=LLMRequestError("timeout"),
    )
    def test_request_failure_falls_back_to_valid_rule_profiles(self, _job) -> None:
        result = extract_profiles("Skills: Python", "Required: Python")

        self.assertEqual(result.extraction_source, "rule_fallback")
        self.assertEqual(result.job_profile["required_skills"], ["python"])
        self.assertEqual(result.resume_profile["skills"], ["python"])
        self.assertIn("education_requirements", result.job_profile)
        self.assertIn("experience_keywords", result.resume_profile)


if __name__ == "__main__":
    unittest.main()
