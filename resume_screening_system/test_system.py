try:
    from .main import ResumeScreeningSystem
except ImportError:
    from main import ResumeScreeningSystem

# Initialize system
system = ResumeScreeningSystem()

# Sample JD
jd_text = """
REQUIRED SKILLS:
- Python
- PostgreSQL
- Django

PREFERRED SKILLS:
- Docker
- AWS

REQUIREMENTS:
- 5+ years of experience
- Bachelor's degree in Computer Science
- Strong problem-solving skills
"""

# Process JD
jd_data = system.process_job_description(jd_text)
print("\nExtracted JD:")
print(f"Required Skills: {jd_data['required_skills']}")
print(f"Preferred Skills: {jd_data['preferred_skills']}")
print(f"Experience: {jd_data['experience']}")
