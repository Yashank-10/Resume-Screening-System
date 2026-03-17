import tempfile
import unittest
from pathlib import Path

try:
    from .main import ResumeScreeningSystem
except ImportError:
    from main import ResumeScreeningSystem


class SmokeTest(unittest.TestCase):
    def test_end_to_end_screening(self):
        system = ResumeScreeningSystem()
        jd_text = "REQUIRED SKILLS: Python, Django, PostgreSQL\nPREFERRED SKILLS: AWS"
        system.process_job_description(jd_text)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8") as tmp:
            tmp.write("Python Django PostgreSQL 5 years experience")
            temp_resume_path = tmp.name

        try:
            ranked = system.screen_resumes([temp_resume_path], resume_names=["candidate.txt"])
            self.assertEqual(len(ranked), 1)
            self.assertEqual(ranked[0]["file_name"], "candidate.txt")
            self.assertGreaterEqual(ranked[0]["score_result"]["total_score"], 0)
        finally:
            Path(temp_resume_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
