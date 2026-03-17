class ResumeScorer:
    """
    Resume scoring engine using weighted criteria.
    
    Implements the scoring formula:
    Total Score = (S_req × 0.50) + (S_pref × 0.25) + (E_exp × 0.15) + (K_key × 0.10)
    
    Where:
    - S_req: Count of matched required skills (weight: 50%)
    - S_pref: Count of matched preferred skills (weight: 25%)
    - E_exp: Count of experience indicators (weight: 15%)
    - K_key: Count of matched keywords (weight: 10%)
    """
    
    def __init__(self, weights=None):
        """Initialize scorer with predefined weights."""
        default_weights = {
            "required_skills": 0.50,
            "preferred_skills": 0.25,
            "experience": 0.15,
            "keywords": 0.10
        }
        self.weights = weights or default_weights
    
    def calculate_score(self, required_skills_count: int, preferred_skills_count: int, experience_count: int, keyword_count: int) -> float:
        """
        Calculate weighted score for a resume.
        
        Applies weights to each criterion and sums them:
        Score = (req × 0.50) + (pref × 0.25) + (exp × 0.15) + (key × 0.10)
        
        Args:
            required_skills_count (int): Number of required skills matched
            preferred_skills_count (int): Number of preferred skills matched
            experience_count (int): Number of experience indicators found
            keyword_count (int): Number of keywords matched
        
        Returns:
            float: Weighted score (rounded to 2 decimal places)
        """
        score = (
            (required_skills_count * self.weights["required_skills"]) +
            (preferred_skills_count * self.weights["preferred_skills"]) +
            (experience_count * self.weights["experience"]) +
            (keyword_count * self.weights["keywords"])
        )
        return round(score, 2)
    
    def score_resume(self, extracted_data: dict) -> dict:
        """
        Score a single resume based on extracted data.
        
        Args:
            extracted_data (dict): Dictionary from resume extraction containing:
                - required_skills: List of matched required skills
                - preferred_skills: List of matched preferred skills
                - experience: List of experience indicators
                - keywords: List of matched keywords
        
        Returns:
            dict: Scoring results with keys:
                - required_skills_count: Number of required skills matched
                - preferred_skills_count: Number of preferred skills matched
                - experience_count: Number of experience indicators
                - keywords_count: Number of keywords matched
                - total_score: Final weighted score
                - breakdown: Dict with individual weighted scores for each criterion
        """
        req_count = len(extracted_data.get('required_skills', []))
        pref_count = len(extracted_data.get('preferred_skills', []))
        exp_count = len(extracted_data.get('experience', []))
        key_count = len(extracted_data.get('keywords', []))

        total_score = self.calculate_score(req_count, pref_count, exp_count, key_count)

        return {
            'required_skills_count': req_count,
            'preferred_skills_count':pref_count,
            'experience_count': exp_count,
            'keywords_count': key_count,
            'total_score': total_score,
            'breakdown':{
                'required_skills_score': round(req_count * self.weights['required_skills'],2),
                'preferred_skills_score': round(pref_count * self.weights['preferred_skills'],2),
                'experience_score': round(exp_count * self.weights['experience'],2),
                'keywords_score': round(key_count * self.weights['keywords'],2),
            }
        }
    def rank_resumes(self, resumes_with_scores: list) -> list:
        return sorted(resumes_with_scores,
                      key=lambda x: x["score_result"]["total_score"],
                      reverse=True)
