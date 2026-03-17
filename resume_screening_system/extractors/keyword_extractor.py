import json
import re
from pathlib import Path
from typing import Set

class KeywordExtractor:
    def __init__(self):
        taxonomy_path = Path(__file__).parent.parent / 'data' / 'skills_taxonomy.json'
        with open(taxonomy_path, 'r', encoding="utf-8") as f:
            self.skills_taxonomy = json.load(f)
    
    def extract_skills(self, text: str) -> Set[str]:
        text_lower = text.lower()
        found_skills = set()

        for category, skills_dict in self.skills_taxonomy.items():
            for skill_name, variations in skills_dict.items():
                for variation in variations:
                    pattern = r"\b" + re.escape(variation) + r"\b"
                    if re.search(pattern, text_lower):
                        found_skills.add(skill_name)
                        break
        return found_skills
