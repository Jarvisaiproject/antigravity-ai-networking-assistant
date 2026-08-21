from typing import Dict, Any, List
from src.database.models import CandidateProfile, UserPreference

class AIMatchEngine:
    """
    Calculates multi-factor AI match scores and rationale based on legitimate profile alignment.
    The match score is an AI recommendation, not an objective fact.
    """

    @staticmethod
    def calculate_match(candidate: CandidateProfile, preferences: UserPreference) -> Dict[str, Any]:
        user_skills = set(s.lower() for s in (preferences.skills or []))
        cand_skills = set(s.lower() for s in (candidate.skills or []))

        # 1. Skills Match
        if user_skills:
            overlap = user_skills.intersection(cand_skills)
            skills_score = round(min(100.0, (len(overlap) / len(user_skills)) * 100.0), 1)
            if not overlap and cand_skills:
                skills_score = 65.0
        else:
            skills_score = 80.0

        # 2. Field Match
        user_field = (preferences.industry or "").lower()
        cand_field = (candidate.field or candidate.industry or "").lower()
        field_score = 95.0 if (user_field in cand_field or cand_field in user_field) else 75.0

        # 3. Role Match
        user_role = (preferences.current_role or "").lower()
        cand_role = (candidate.role or "").lower()
        role_keywords = ["engineer", "developer", "architect", "lead", "founder", "cto", "recruiter", "manager"]
        common_roles = [kw for kw in role_keywords if kw in user_role and kw in cand_role]
        role_score = 90.0 if common_roles else 75.0

        # 4. Industry Match
        user_ind = (preferences.industry or "").lower()
        cand_ind = (candidate.industry or "").lower()
        industry_score = 90.0 if user_ind == cand_ind else 80.0

        # 5. Experience Match
        user_exp = (preferences.experience_level or "").lower()
        cand_exp = (candidate.experience or "").lower()
        exp_score = 90.0 if user_exp == cand_exp else 85.0

        # 6. Company Match
        target_companies = [c.lower() for c in (preferences.target_companies or [])]
        cand_company = (candidate.company or "").lower()
        company_score = 98.0 if any(tc in cand_company for tc in target_companies) else 82.0

        # 7. Location Match
        user_city = (preferences.city or "").lower()
        cand_city = (candidate.city or candidate.location or "").lower()
        location_score = 100.0 if (user_city and user_city in cand_city) else 85.0

        # Weighted Total Score
        total_score = round(
            (field_score * 0.20) +
            (skills_score * 0.25) +
            (role_score * 0.20) +
            (industry_score * 0.15) +
            (experience_score * 0.10) +
            (location_score * 0.10),
            1
        )

        # Factual Explanation
        primary_skill = candidate.skills[0] if candidate.skills else "engineering"
        explanation = (
            f"Strong match ({total_score}% alignment)! {candidate.name} brings valuable expertise in {primary_skill} "
            f"at {candidate.company} in {candidate.location}, directly supporting your {preferences.industry} networking goals."
        )

        return {
            "total_score": total_score,
            "field_match": field_score,
            "role_match": role_score,
            "skills_match": skills_score,
            "industry_match": industry_score,
            "experience_match": exp_score,
            "company_match": company_score,
            "location_match": location_score,
            "explanation": explanation,
            "breakdown_json": {
                "Field Match": f"{field_score}%",
                "Skills Match": f"{skills_score}%",
                "Role Match": f"{role_score}%",
                "Industry Match": f"{industry_score}%",
                "Experience Match": f"{exp_score}%",
                "Company Match": f"{company_score}%",
                "Location Match": f"{location_score}%"
            }
        }
