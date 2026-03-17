import json
from pathlib import Path

try:
    from .parsers.resume_parser import ResumeParser
    from .parsers.jd_parser import JDParser
    from .extractors.keyword_extractor import KeywordExtractor
    from .matcher.scorer import ResumeScorer
except ImportError:
    from parsers.resume_parser import ResumeParser
    from parsers.jd_parser import JDParser
    from extractors.keyword_extractor import KeywordExtractor
    from matcher.scorer import ResumeScorer


class ResumeScreeningSystem:
    """
    Main orchestrator for resume screening system.

    Coordinates all components: parsers, extractors, and scorer to:
    1. Parse job descriptions and extract requirements
    2. Parse resumes and extract candidate information
    3. Score and rank resumes against JD requirements
    4. Generate reports
    """

    def __init__(self):
        """
        Initialize the Resume Screening System.

        Loads configuration and initializes all components:
        - JDParser: For parsing job descriptions
        - ResumeParser: For extracting text from resume files
        - KeywordExtractor: For finding skills in text
        - ResumeScorer: For calculating weighted scores
        """
        config_path = Path(__file__).parent / "data" / "config.json"
        with open(config_path, "r", encoding="utf-8") as f:
            self.config = json.load(f)

        self.jd_parser = JDParser()
        self.resume_parser = ResumeParser(
            supported_formats=self.config["file_processing"]["supported_formats"],
            text_encoding=self.config["file_processing"]["encoding"],
        )
        self.keyword_extractor = KeywordExtractor()
        self.scorer = ResumeScorer(weights=self.config["scoring"]["weights"])
        self.jd_data = None

    def process_job_description(self, jd_text: str) -> dict:
        """
        Parse job description and extract requirements.

        Analyzes job description text to identify:
        - Required skills for the position
        - Preferred/nice-to-have skills
        - Experience level indicators
        - Keywords (education, certifications, soft skills)

        Args:
            jd_text (str): Job description text from user

        Returns:
            dict: Extracted JD requirements with keys:
                - required_skills: List of required skills
                - preferred_skills: List of preferred skills
                - experience: List of experience indicators
                - keywords: List of keywords
                - total_required: Count of required skills
                - total_preferred: Count of preferred skills
        """
        print("\n[INFO] Processing Job Description...")
        self.jd_data = self.jd_parser.parse(jd_text)
        print(f"[OK] Found {self.jd_data['total_required']} required skills")
        return self.jd_data

    def screen_resumes(self, resume_files: list, resume_names: list[str] | None = None) -> list:
        """
        Screen multiple resumes against job description requirements.

        For each resume:
        1. Extracts text from file (PDF/DOCX/TXT)
        2. Matches skills against JD requirements
        3. Calculates weighted score
        4. Ranks all resumes by score (highest first)

        Args:
            resume_files (list): List of file paths to resume files
            resume_names (list[str] | None): Optional display names for each resume file.

        Returns:
            list: List of dictionaries with keys:
                - rank: Numerical rank (1 = best)
                - file_name: Name of resume file
                - score_result: Dict with scoring breakdown

        Raises:
            ValueError: If job description not processed first
        """
        if not self.jd_data:
            raise ValueError("Job description must be processed before screening resumes.")
        if not resume_files:
            raise ValueError("No resume files provided for screening.")

        print(f"\n[INFO] Screening {len(resume_files)} resumes...")
        scored_resumes = []

        for idx, resume_file in enumerate(resume_files):
            resume_text = self.resume_parser.extract(resume_file)
            resume_skills = self.keyword_extractor.extract_skills(resume_text)
            score_result = self.scorer.score_resume(
                {
                    "required_skills": [s for s in resume_skills if s in self.jd_data["required_skills"]],
                    "preferred_skills": [s for s in resume_skills if s in self.jd_data["preferred_skills"]],
                    "experience": [],
                    "keywords": [],
                }
            )
            scored_resumes.append(
                {
                    "file_name": (
                        resume_names[idx]
                        if resume_names is not None and idx < len(resume_names)
                        else Path(resume_file).name
                    ),
                    "score_result": score_result,
                }
            )

        ranked = sorted(scored_resumes, key=lambda x: x["score_result"]["total_score"], reverse=True)
        for idx, resume in enumerate(ranked, 1):
            resume["rank"] = idx
        return ranked

    def generate_report(self, ranked_resumes: list, output_file: str | None = None) -> None:
        """
        Generate CSV report of screening results.

        Creates a CSV file with one row per resume containing:
        - Rank, File Name, Total Score
        - Counts of matched required/preferred skills
        - Experience and keyword counts

        Args:
            ranked_resumes (list): List of ranked resume results from screen_resumes()
            output_file (str | None): Path to save CSV report.
                Defaults to `<project>/output/report.csv`.

        Returns:
            None
        """
        if output_file is None:
            output_path = Path(__file__).parent / "output" / "report.csv"
        else:
            output_path = Path(output_file)

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("Rank,File Name,Total Score,Required Skills,Preferred Skills,Experience,Keywords\n")
            for resume in ranked_resumes:
                score = resume["score_result"]
                f.write(f"{resume['rank']},{resume['file_name']},{score['total_score']},")
                f.write(f"{score['required_skills_count']},{score['preferred_skills_count']},")
                f.write(f"{score['experience_count']},{score.get('keywords_count', 0)}\n")

        print(f"[OK] Report saved to {output_path}")
