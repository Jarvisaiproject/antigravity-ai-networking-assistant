from typing import Dict, Any
from src.database.models import CandidateProfile

class AIProfileAnalyzer:
    """
    Parses and summarizes raw candidate profiles, extracting key skills, domain experience,
    and opportunity insights.
    """

    @staticmethod
    def analyze_profile(candidate: CandidateProfile) -> Dict[str, Any]:
        skills_formatted = ", ".join(candidate.skills) if candidate.skills else "General Tech"
        summary = f"{candidate.name} is a {candidate.role} at {candidate.company} based in {candidate.location}."
        insights = [
            f"Expertise in {skills_formatted}",
            f"Seniority Level: {candidate.seniority}",
            f"Field Alignment: {candidate.field} in {candidate.industry}",
            f"Data Source: {candidate.source}"
        ]

        return {
            "candidate_id": candidate.id,
            "summary": summary,
            "insights": insights,
            "verified_skills": candidate.skills,
            "is_valid": True
        }
