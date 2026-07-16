import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from llm_extractor import LLMRequestError
from main import app


class MatchApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def setUp(self) -> None:
        self.llm_patch = patch(
            "matching_service.extract_job_profile_with_llm",
            side_effect=LLMRequestError("mocked unavailable LLM"),
        )
        self.llm_patch.start()
        self.addCleanup(self.llm_patch.stop)

    def test_legacy_match_endpoint_remains_available(self) -> None:
        response = self.client.post(
            "/match",
            json={"resume": "Python SQL", "job_description": "Python SQL"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.json()),
            {"match_score", "common_words", "matched_count", "total_job_keywords"},
        )

    def test_detail_endpoint_returns_expected_structure(self) -> None:
        response = self.client.post(
            "/match/detail",
            json={
                "resume": "Python and Docker",
                "job_description": "Required: Python\nPreferred: Docker",
            },
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(
            set(body),
            {
                "overall_score",
                "dimension_scores",
                "matched_skills",
                "missing_required_skills",
                "missing_preferred_skills",
                "unclassified_skills",
                "matched_experience_requirements",
                "missing_experience_requirements",
                "strengths",
                "risks",
                "warnings",
            },
        )
        self.assertEqual(
            set(body["dimension_scores"]),
            {"core_skills", "experience", "education", "preferred_skills"},
        )

    @patch("matching_service.extract_resume_profile_with_llm")
    @patch("matching_service.extract_job_profile_with_llm")
    def test_extract_detail_returns_profiles_and_llm_source(
        self, extract_job, extract_resume
    ) -> None:
        extract_job.return_value = {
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
        extract_resume.return_value = {
            "skills": ["python"],
            "education": {"degree": None, "majors": []},
            "experience": [],
            "projects": [],
            "experience_keywords": [],
        }

        response = self.client.post(
            "/extract/detail",
            json={"resume": "Python", "job_description": "Python required"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.json()),
            {"job_profile", "resume_profile", "extraction_source"},
        )
        self.assertEqual(response.json()["extraction_source"], "llm")
        self.assertNotIn("overall_score", response.json())


if __name__ == "__main__":
    unittest.main()
