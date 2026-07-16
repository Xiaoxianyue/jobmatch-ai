import unittest

from extractors import extract_job_profile, extract_resume_profile


class ExtractorTests(unittest.TestCase):
    def test_job_requirements_are_classified(self) -> None:
        profile = extract_job_profile(
            "Required: Python and FastAPI.\n"
            "Preferred: Docker Compose and AWS Lambda.\n"
            "Bachelor in Computer Science required.\n"
            "Backend development experience required."
        )
        self.assertEqual(profile["required_skills"], ["fastapi", "python"])
        self.assertEqual(
            profile["preferred_skills"], ["aws", "aws lambda", "docker"]
        )
        self.assertEqual(profile["education_requirements"]["degree"], "bachelor")
        self.assertEqual(
            profile["education_requirements"]["majors"], ["computer science"]
        )
        self.assertEqual(profile["experience_requirements"], ["backend development"])

    def test_resume_sections_are_extracted(self) -> None:
        profile = extract_resume_profile(
            "Bachelor in Software Engineering\n"
            "Skills: PYTHON, PostgreSQL\n"
            "Work Experience: Backend development\n"
            "Project: API development and deployment"
        )
        self.assertEqual(profile["skills"], ["postgresql", "python", "sql"])
        self.assertEqual(profile["education"]["degree"], "bachelor")
        self.assertEqual(profile["education"]["majors"], ["software engineering"])
        self.assertTrue(profile["experience"])
        self.assertTrue(profile["projects"])

    def test_unclassified_skills_are_not_required(self) -> None:
        profile = extract_job_profile("Our technology stack includes Python and Docker.")
        self.assertEqual(profile["required_skills"], [])
        self.assertEqual(profile["unclassified_skills"], ["docker", "python"])

    def test_required_and_preferred_clauses_on_one_line_are_split(self) -> None:
        profile = extract_job_profile("Python is required; Docker is preferred.")
        self.assertEqual(profile["required_skills"], ["python"])
        self.assertEqual(profile["preferred_skills"], ["docker"])

    def test_job_uses_lowest_accepted_and_resume_uses_highest_degree(self) -> None:
        job = extract_job_profile("Bachelor's or Master's degree required.")
        resume = extract_resume_profile("Bachelor degree, later completed a Master degree.")
        self.assertEqual(job["education_requirements"]["degree"], "bachelor")
        self.assertEqual(resume["education"]["degree"], "master")

    def test_experience_without_required_marker_is_extracted(self) -> None:
        profile = extract_job_profile(
            "3+ years of backend development experience. "
            "Experience building and deploying machine learning models. "
            "Familiarity with data analysis."
        )
        self.assertEqual(
            profile["experience_requirements"],
            ["backend development", "data analysis", "deployment", "machine learning"],
        )
        self.assertEqual(profile["requirement_status"]["experience"], "identified")

    def test_preferred_experience_is_not_a_hard_requirement(self) -> None:
        profile = extract_job_profile("Preferred: backend development experience.")
        self.assertEqual(profile["experience_requirements"], [])
        self.assertEqual(profile["requirement_status"]["experience"], "insufficient")

    def test_no_experience_required_overrides_experience_extraction(self) -> None:
        profile = extract_job_profile(
            "No experience required. Backend development experience is welcome."
        )
        self.assertEqual(profile["experience_requirements"], [])
        self.assertEqual(profile["requirement_status"]["experience"], "explicitly_none")

    def test_chinese_experience_expression_is_extracted(self) -> None:
        profile = extract_job_profile("具备机器学习模型训练经验，有后端开发经验。")
        self.assertEqual(
            profile["experience_requirements"],
            ["backend development", "machine learning", "model training"],
        )


if __name__ == "__main__":
    unittest.main()
