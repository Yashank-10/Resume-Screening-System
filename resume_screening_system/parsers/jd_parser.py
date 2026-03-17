import json 
import re
from pathlib import Path
from typing import Dict, Set

class JDParser:
    def __init__(self):
        taxonomy_path = Path(__file__).parent.parent / 'data' / 'skills_taxonomy.json'
        with open(taxonomy_path, 'r', encoding="utf-8") as f:
            self.skills_taxonomy = json.load(f)
    
    def parse(self, jd_text: str) -> Dict:
        required_skills = self._extract_required_skills(jd_text)
        preferred_skills = self._extract_preferred_skills(jd_text)
        experience = self._extract_experience_indicators(jd_text)
        keywords = self._extract_keywords(jd_text)

        return {
            'required_skills': list(required_skills),
            'preferred_skills': list(preferred_skills),
            'experience': list(experience),
            'keywords': list(keywords),
            'total_required': len(required_skills),
            'total_preferred': len(preferred_skills),
        }
    
    def _extract_required_skills(self, text: str) -> Set[str]:
        required_skills = set()
        pattern = r'(?:must\s+have|required)[:\s]+([^\.]*?)(?:preferred|nice|$)'
        matches =  re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            skills = self._find_skills_in_text(match)
            required_skills.update(skills)
        return required_skills

    def _extract_preferred_skills(self, text: str) -> Set[str]:
        preferred_skills = set()
        pattern = r'(?:preferred|nice)[:\s]+([^\.]*?)(?:must\s+have|required|$)'
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            skills = self._find_skills_in_text(match)
            preferred_skills.update(skills)
        return preferred_skills

    def _extract_experience_indicators(self, text: str) -> Set[str]:
        experience = set()
        years_pattern = r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)'
        matches = re.findall(years_pattern, text, re.IGNORECASE)
        for match in matches:
            experience.add(f"{match} years")

        seniority_levels = ['senior', 'junior', 'lead', 'principal', 'staff', 'manager']
        for level in seniority_levels:
            if re.search(r'\b' + level + r'\b', text, re.IGNORECASE):
                experience.add(level)
        return experience

    def _extract_keywords(self, text: str) -> Set[str]:
        keywords = set()
        education_words = ['bachelor', 'master', 'phd', 'degree', 'diploma']
        for word in education_words:
            if re.search(r'\b' + word + r'\b', text, re.IGNORECASE):
                keywords.add(word)

        soft_skills = ['communication', 'teamwork', 'problem-solving', 'leadership', 'adaptability']
        for skill in soft_skills:
            if re.search(r'\b' + skill + r'\b', text, re.IGNORECASE):
                keywords.add(skill)
        return keywords

    def _find_skills_in_text(self, text: str) -> Set[str]:
        found_skills = set()
        text_lower = text.lower()

        for category, skills_dict in self.skills_taxonomy.items():
            for skill_name, variations in skills_dict.items():
                for variation in variations:
                    pattern = r"\b" + re.escape(variation) + r"\b"
                    if re.search(pattern, text_lower, re.IGNORECASE):
                        found_skills.add(skill_name)
                        break
        return found_skills
