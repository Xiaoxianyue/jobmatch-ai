import unittest

from skill_normalizer import extract_skills, normalize_skill, normalize_skills


class SkillNormalizerTests(unittest.TestCase):
    def test_aliases_are_normalized(self) -> None:
        self.assertEqual(normalize_skill("js"), "javascript")
        self.assertEqual(normalize_skill("Postgres"), "postgresql")
        self.assertEqual(normalize_skill("mysql"), "mysql")
        self.assertEqual(normalize_skill("Docker Compose"), "docker")
        self.assertEqual(normalize_skill("AWS Lambda"), "aws lambda")
        self.assertEqual(normalize_skill("PyTorch Lightning"), "pytorch")

    def test_case_spaces_and_duplicates_are_normalized(self) -> None:
        skills = normalize_skills(["  PYTHON  ", "python", "Fast   API"])
        self.assertEqual(skills, ["fastapi", "python"])

    def test_extraction_uses_token_boundaries(self) -> None:
        self.assertEqual(extract_skills("JavaScript and SQL"), ["javascript", "sql"])
        self.assertNotIn("javascript", extract_skills("javascripted"))

    def test_database_specific_and_parent_skills_are_retained(self) -> None:
        self.assertEqual(extract_skills("MySQL"), ["mysql", "sql"])
        self.assertEqual(extract_skills("PostgreSQL"), ["postgresql", "sql"])


if __name__ == "__main__":
    unittest.main()
